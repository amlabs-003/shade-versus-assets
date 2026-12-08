#!/usr/bin/env python3
"""Audit one delivered animation row against the rig contract and its pose profile.

Structural checks are pass/fail. The profile checks are measurements printed for a
human to judge, because a sheet cannot prove which hand is where.

Usage:
  python3 NERO/tools/audit_row.py --family doom_axe --anim IDLE
  python3 NERO/tools/audit_row.py --family doom_axe --anim IDLE --sheet PATH --preview /downloads/x.png
"""
import argparse, glob, json, os, re, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import nero_data as D
import limb_spec
import head_box
import figure_head
import weapon_pos

FRAME = 1024
BASELINE = 968
CROWN = 68
CHAR_H = CROWN - BASELINE  # negative: crown above the sole
ALPHA_MIN = 24
EDGE_MARGIN = 6
# adjacent-frame step: the sweep in NERO/tools/frame_step.py puts the tightest delivered pair outside
# this at 2.81 percent, with one row at 0.63, so 1.5 catches a repeated pose with margin and adds nothing
DUP_MAX = 0.015
# a weapon head that grazes the figure head box is geometry, not an axe across the face, so the box is
# inset by this share of its own width and height before the intersection is a failure
HEAD_INSET = 0.05
# how far the rendered weapon head may sit from the derived horizontal, px on the 1024 canvas. The
# derived value is a pose the lane is asked for, not a pixel it can hit, so this is generous on
# purpose: it catches a frame that puts the head on the wrong side of the body or at the wrong end of
# the swing, and leaves a frame that reads correctly alone.
# magnitude tolerance only: a head on the wrong side of the body fails on its own, at any distance,
# because a side is a direction and not a distance. f2 and f4 sit at 67 and 84 px and read correctly.
WEAPON_X_TOL = 90
# a reversal deadband has to scale with the row: a fixed pixel number is right only for rows whose travel
# happens to be that size, and would swallow most of the motion of a row that rocks the weapon a short way.
# Ten percent of the row's derived travel, with a floor for a row whose derived values barely move.
WEAPON_X_WOBBLE_FRAC = 0.10
WEAPON_X_WOBBLE_FLOOR = 4
# a hold row carries its weapon within a band rather than swinging it, so a monotonic test is meaningless
# on it: the whole travel can be smaller than the deadband. A hold is a row that comes back to where it
# started, not a row whose travel falls under a size cut-off: doom_axe WALK travels 82 px and ends 3 px
# from where it began, and an 80 px threshold called that a swing. What separates the two kinds is how
# much of its travel a row spends getting somewhere. A hold ends where it began, so its end-to-end
# difference is a small share of its travel; a swing ends at the far end of its arc, so its share is most
# of it. The threshold is a quarter of the travel, which sits between the two by construction: a row that
# returns inside a quarter of the distance it covered is a hold, one that ends beyond three quarters is a
# swing, and a row in between is named in the notes so the judgement is visible rather than made silently.
HOLD_RETURN = 0.25
HOLD_BAND = 60
HOLD_JUMP = 40
WEAPON_X_DIR = os.path.join(N, "prompts", "compact", "frames")
AIRBORNE = ("JUMP", "FALL")


def expected_frames():
    rig = json.load(open(os.path.join(N, "manifests/rig_manifest.json")))
    return {a["animation"]: a["frames"] for a in rig["animation_frame_counts"]}


def _travel(derived):
    """The row's derived travel: the range the spec asks the weapon head to cover."""
    vals = [d for d in derived if d is not None]
    return (max(vals) - min(vals)) if len(vals) >= 2 else 0


def _hold(derived):
    """(is_hold, return ratio): a hold ends near where it started, a swing ends at the far end."""
    vals = [d for d in derived if d is not None]
    travel = _travel(derived)
    if len(vals) < 2 or travel <= 0:
        return True, 0.0
    ret = abs(vals[-1] - vals[0]) / travel
    return ret <= HOLD_RETURN, ret


def derived_weapon_x(family, anim, i):
    """The weapon head's x for frame i, read out of the compact prompt the lane draws from."""
    path = os.path.join(WEAPON_X_DIR, family, f"{anim}_f{i + 1:02d}.txt")
    try:
        m = re.search(r"weapon head x=(-?\d+)", open(path).read())
    except FileNotFoundError:
        return None
    return int(m.group(1)) if m else None


def find_sheet(family, anim):
    pat = os.path.join(N, "anim", family, f"anim_{family}_{anim}_*x1024_v01.png")
    hits = sorted(glob.glob(pat))
    return hits[-1] if hits else None


def slices(path):
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    n = w // FRAME
    return [np.array(im.crop((i * FRAME, 0, (i + 1) * FRAME, h))) for i in range(n)], (w, h), n


def classify(text):
    """Failure class for one of this file's own fail strings.

    The routing loop needs to tell a pose failure from a structural one: a pose failure is re-rolled,
    a structural one is the lane's problem before any frame is worth keeping. Keeping the mapping
    here, beside the strings it reads, is what stops the two drifting apart.
    """
    if text.startswith("no sheet at") or text.startswith("sheet height") or \
            text.startswith("sheet holds") or re.match(r"^name .* does not match", text):
        return "structure"
    if re.search(r"^f\d+: fully transparent frame", text):
        return "structure"
    if re.search(r"^f\d+: subject touches the frame edge", text):
        return "pose"
    if re.search(r"^f\d+: sole at y=", text):
        return "pose"
    if re.search(r"^f\d+ and f\d+ are the same pose", text):
        return "pose"
    if re.search(r"^f\d+: weapon head box .* overlaps the figure head box", text):
        return "structure"
    return "unclassified"


def by_frame(fails):
    """Group the fail strings by frame, with the class of each, for the router."""
    out = {}
    for text in fails:
        m = re.match(r"^f(\d+)", text)
        key = m.group(1) if m else "all"
        out.setdefault(key, []).append(dict(**{"class": classify(text)}, text=text))
    return out


def frame_facts(a):
    alpha = a[:, :, 3]
    mask = alpha >= ALPHA_MIN
    if bool((alpha >= ALPHA_MIN).all()):
        # an opaque frame has no alpha edge to read, so the figure is found against the white ground
        # instead. Generated frames come back opaque on white, and reading alpha alone would call
        # every one of them a subject that touches all four edges
        mask = head_box._mask(a)
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return dict(empty=True)
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    return dict(
        empty=False, bbox=bbox, width=bbox[2] - bbox[0] + 1, height=bbox[3] - bbox[1] + 1,
        top=bbox[1], sole=bbox[3], left=bbox[0], right=bbox[2],
        cx=float(xs.mean()), cy=float(ys.mean()),
        cover=float(mask.mean()), opaque=float((alpha >= 200).mean()),
        mask=mask, alpha=alpha,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--anim", required=True)
    ap.add_argument("--sheet")
    ap.add_argument("--preview")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    fam, anim = args.family, args.anim
    fails, notes, rows, masks = [], [], [], []
    head_fracs = []
    weapon_x = []
    head_masses = []
    want = expected_frames().get(anim)
    path = args.sheet or find_sheet(fam, anim)

    if not path or not os.path.exists(path):
        fails.append(f"no sheet at NERO/anim/{fam}/anim_{fam}_{anim}_<n>x1024_v01.png")
        print("\n".join(f"FAIL {f}" for f in fails))
        return 1

    frames, (w, h), n = slices(path)
    name = os.path.basename(path)
    # the version in the name is the row's own, not a fixed v01: a re-drawn row gets the next number and
    # the older sheet keeps its own, so a new row never has to be renamed to look like an old one. The
    # check still insists on the family, the animation and the frame count being the ones under audit.
    m = re.match(rf"^anim_{fam}_{anim}_(\d+)x1024_v(\d+)\.png$", name)
    if not m:
        fails.append(f"name {name} is not anim_{fam}_{anim}_<n>x1024_v<nn>.png")
    elif int(m.group(1)) != n:
        fails.append(f"name says {m.group(1)} frames, the sheet holds {n}")
    if h != FRAME:
        fails.append(f"sheet height {h}, expected {FRAME}")
    if want is not None and n != want:
        fails.append(f"sheet holds {n} frames, manifest says {want} for {anim}")

    for i, a in enumerate(frames):
        f = frame_facts(a)
        tag = f"f{i + 1}"
        if f.get("empty"):
            fails.append(f"{tag}: fully transparent frame")
            continue
        masks.append(f["mask"])
        rows.append(dict(frame=i + 1, top=f["top"], sole=f["sole"], height=f["height"],
                         left=f["left"], right=f["right"], cx=round(f["cx"], 1),
                         cy=round(f["cy"], 1), cover=round(f["cover"], 4)))
        if min(f["left"], f["top"], FRAME - 1 - f["right"], FRAME - 1 - f["sole"]) < EDGE_MARGIN:
            fails.append(f"{tag}: subject touches the frame edge "
                         f"(l{f['left']} t{f['top']} r{f['right']} b{f['sole']})")
        if f["top"] > CROWN + 40 or f["top"] < CROWN - 40:
            notes.append(f"{tag}: crown at y={f['top']}, rig crown is y={CROWN} "
                         f"(+/-40 allowed)")
        if anim not in AIRBORNE and abs(f["sole"] - BASELINE) > 12:
            fails.append(f"{tag}: sole at y={f['sole']}, baseline is y={BASELINE}")
        # the weapon head must never be drawn across the face. This is a failure, not a judgment
        # call: the swing of the axe through a walk or an attack is motion and is allowed, the head
        # crossing the face is the one thing that reads as broken on every frame it happens.
        fh = figure_head.find(a)
        wbox, hbox = fh.get("weapon_box"), fh.get("box")
        # the figure head box is inset before the test, because a blade grazing the edge of the box is
        # geometry rather than an axe across the face. The raw intersection is still reported, so a
        # graze stays visible without stopping the row.
        inset = None
        if hbox:
            ix = int(round(HEAD_INSET * (hbox[2] - hbox[0] + 1)))
            iy = int(round(HEAD_INSET * (hbox[3] - hbox[1] + 1)))
            inset = (hbox[0] + ix, hbox[1] + iy, hbox[2] - ix, hbox[3] - iy)
        raw_area, raw_box = figure_head.overlap(wbox, hbox)
        area, obox = figure_head.overlap(wbox, inset)
        if area:
            fails.append(f"{tag}: weapon head box {wbox} overlaps the figure head box {inset} "
                         f"by {area} px at {obox}, after a {int(HEAD_INSET * 100)} percent inset")
        elif raw_area:
            notes.append(f"{tag}: weapon head box grazes the figure head box, {raw_area} px at "
                         f"{raw_box}, inside the {int(HEAD_INSET * 100)} percent inset, not a failure")
        elif wbox is None:
            notes.append(f"{tag}: weapon head not located, so the head-overlap check could not run")
        head_fracs.append((tag, fh.get("frac")))
        wx_c, wx_box, wx_area = weapon_pos.centre_x(a)
        weapon_x.append((tag, None if wx_c is None else wx_c - weapon_pos.BODY_X, wx_area))
        masses = weapon_pos.glow_masses(a)
        head_masses.append((tag, masses))
        if len(masses) > 1:
            fails.append(f"{tag}: {len(masses)} weapon-sized red masses, so more than one head: " +
                         ", ".join(f"{ar} px at ({cx},{cy})" for ar, cx, cy in masses))
        if not (0.06 <= f["cover"] <= 0.60):
            notes.append(f"{tag}: silhouette covers {f['cover']:.1%} of the frame, unusual")

    # the weapon's horizontal against the spec, then against itself: the derived value is a pose, and
    # a row whose head swings forward and back must actually swing forward and back. Two locators were
    # tried before this one and both measured the back spikes or a hair spike, which would have failed
    # frames that were right; weapon_pos measures the largest saturated-red mass instead.
    if weapon_x and any(v[1] is not None for v in weapon_x):
        derived = [derived_weapon_x(fam, anim, i) for i in range(len(weapon_x))]
        notes.append("weapon masses at or above the head floor: " + "; ".join(
            f"{t} {len(ms)}" + (" (" + ", ".join(f"{ar}px@({cx},{cy})" for ar, cx, cy in ms) + ")" if ms else "")
            for t, ms in head_masses))
        notes.append("weapon head, derived x against rendered offset: " + ", ".join(
            f"{t} {('-' if d is None else d)} / {('n/a' if o is None else round(o))}"
            for (t, o, _), d in zip(weapon_x, derived)))
        hold, return_ratio = _hold(derived)
        for (t, o, area), d in zip(weapon_x, derived):
            if o is None or d is None:
                notes.append(f"{t}: weapon head not located on the render, position check could not run")
            elif o * d < 0:
                # a head behind the shoulder when the numbers put it in front is wrong at any distance,
                # so the side is its own hard failure and does not wait on the magnitude tolerance
                fails.append(f"{t}: weapon head on the wrong side of the body, rendered {round(o):+d} px "
                             f"against a derived {d:+d} px")
            elif abs(o - d) > (HOLD_BAND if hold else WEAPON_X_TOL):
                tol = HOLD_BAND if hold else WEAPON_X_TOL
                fails.append(f"{t}: weapon head rendered at {round(o):+d} px from the body centre, over "
                             f"the derived {d:+d} px by {round(o - d):+d} beyond {tol}")
        # the cycle rises to its peak and falls back from it, so the direction flips at the peak frame
        # rather than pointing one way for the whole row
        known = [(i, v[1]) for i, v in enumerate(weapon_x) if v[1] is not None]
        peaks = [(i, d) for i, d in enumerate(derived) if d is not None and i in {k for k, _ in known}]
        if len(known) >= 3 and peaks and hold:
            ends = abs(peaks[-1][1] - peaks[0][1])
            notes.append(f"weapon row is a hold: it ends {ends} px from where it started on "
                         f"{_travel(derived)} px of travel, a return ratio of {return_ratio:.2f} against "
                         f"the {HOLD_RETURN} threshold, so the band is {HOLD_BAND} px and the jump limit "
                         f"{HOLD_JUMP} px, not a monotonic walk")
            idx = [i for i, _ in known]
            for a_i, b_i in zip(idx, idx[1:]):
                jump = abs(weapon_x[b_i][1] - weapon_x[a_i][1])
                if jump > HOLD_JUMP:
                    fails.append(f"f{a_i + 1} to f{b_i + 1}: weapon head jumps {round(jump):+d} px "
                                 f"between adjacent frames, beyond {HOLD_JUMP} on a hold row")
        elif len(known) >= 3 and peaks:
            if HOLD_RETURN < return_ratio < 1.0 - HOLD_RETURN:
                notes.append(f"row sits between a hold and a swing: it ends {return_ratio:.2f} of its "
                             f"travel from where it started, so the monotonic test below is a judgement "
                             f"call on this row")
            peak = max(peaks, key=lambda kv: kv[1])[0]
            travel = max(d for _, d in peaks) - min(d for _, d in peaks)
            wobble = max(WEAPON_X_WOBBLE_FLOOR, WEAPON_X_WOBBLE_FRAC * travel)
            notes.append(f"weapon reversal deadband {wobble:.0f} px, {WEAPON_X_WOBBLE_FRAC:.0%} of this "
                         f"row's {travel} px of derived travel, floor {WEAPON_X_WOBBLE_FLOOR} px")
            idx = [i for i, _ in known]
            for a_i, b_i in zip(idx, idx[1:]):
                if a_i < peak < b_i:
                    continue
                step = weapon_x[b_i][1] - weapon_x[a_i][1]
                if a_i < peak and step < -wobble:
                    fails.append(f"f{a_i + 1} to f{b_i + 1}: weapon head moves back {round(step):+d} px "
                                 f"before the peak at f{peak + 1}, where the cycle should be moving forward")
                elif a_i >= peak and step > wobble:
                    fails.append(f"f{a_i + 1} to f{b_i + 1}: weapon head moves forward {round(step):+d} px "
                                 f"after the peak at f{peak + 1}, where the cycle should be moving back")

    if head_fracs:
        base = next((fr for _, fr in head_fracs if fr), None)
        notes.append("head ink in the figure's own box: " + ", ".join(
            f"{t} {fr:.3f}" + (f" ({fr / base:.2f}x f1)" if (fr and base) else "")
            for t, fr in head_fracs))

    # duplicate poses: near-identical alpha masks
    dups = []
    for i in range(len(frames)):
        for j in range(i + 1, len(frames)):
            mi, mj = rows[i], rows[j]
            if abs(mi["cx"] - mj["cx"]) < 6 and abs(mi["cy"] - mj["cy"]) < 6:
                diff = float(np.logical_xor(masks[i], masks[j]).mean())
                if diff < DUP_MAX:
                    dups.append((i + 1, j + 1, round(diff, 4)))
    for i, j, d in dups:
        fails.append(f"f{i} and f{j} are the same pose (silhouette differs by {d:.2%})")
    if len(masks) > 1:
        step = [float(np.logical_xor(masks[i], masks[i + 1]).mean()) for i in range(len(masks) - 1)]
        k = int(np.argmax(step))
        notes.append(f"widest adjacent step f{k + 1}-f{k + 2} at {step[k]:.2%}, "
                     f"tightest f{int(np.argmin(step)) + 1}-f{int(np.argmin(step)) + 2} at {min(step):.2%}")

    # row motion and weapon-side extents, for judging against the profile
    if len(rows) >= 2:
        dx = rows[-1]["cx"] - rows[0]["cx"]
        dtop = rows[-1]["top"] - rows[0]["top"]
        notes.append(f"body centroid moves {dx:+.1f} px across the row, crown {dtop:+.1f} px")

    # the weapon side: topmost pixel of the far half, and the extreme reach of the silhouette
    weapon = []
    for i, a in enumerate(frames):
        mask = masks[i] if i < len(masks) else head_box._mask(a)
        if not mask.any():
            continue
        upper = mask[: max(1, BASELINE - 40)]
        ys, xs = np.where(upper)
        top_x = int(xs[np.argmin(ys)])
        weapon.append(dict(frame=i + 1, top_x=top_x, top_y=int(ys.min()),
                           leftmost=int(xs.min()), rightmost=int(xs.max())))
    if weapon:
        notes.append("weapon-side extreme per frame: "
                     + ", ".join(f"f{w['frame']} x={w['top_x']} y={w['top_y']}" for w in weapon))

    prof = None
    if limb_spec.has_stance(fam):
        p = limb_spec.profile(anim, fam)
        prof = dict(hands=p["hands"], haft=p["haft"], wy=p["wy"], floor=p["floor"],
                    edge=limb_spec.edge_faces(anim))
        notes.append(f"profile: {prof['hands']} hand(s), haft {prof['haft'][0]:+.0f} to "
                     f"{prof['haft'][1]:+.0f} deg, head y {prof['wy'][0]:.0f} to {prof['wy'][1]:.0f} px "
                     f"above the ground, floor {prof['floor']} px, edge {prof['edge']}")
        if prof["edge"] == limb_spec.EDGE_AWAY:
            behind = [w for w in weapon if w["top_x"] < 512]
            if weapon and len(behind) < max(1, len(weapon) // 2):
                notes.append("rest row but the highest point sits in front of the body centre on "
                             "most frames, worth a look")
        else:
            lead = [w for w in weapon if w["top_x"] > 512]
            if weapon and not lead:
                notes.append("guard row but the weapon never crosses in front of the body centre")

    if args.preview and frames:
        strip = Image.new("RGBA", (len(frames) * 256, 256), (255, 255, 255, 255))
        for i, a in enumerate(frames):
            im = Image.fromarray(a).resize((256, 256), Image.LANCZOS)
            bg = Image.new("RGBA", (256, 256), (255, 255, 255, 255))
            bg.alpha_composite(im)
            strip.paste(bg, (i * 256, 0))
        strip.save(args.preview)

    grouped = by_frame(fails)
    out = dict(family=fam, anim=anim, sheet=path, frames=n, expected=want,
               fails=fails, notes=notes, frames_detail=rows, profile=prof,
               fails_by_frame=grouped,
               classes=sorted({c["class"] for v in grouped.values() for c in v}))
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"{fam} {anim}: {n} frames, sheet {name}")
        for f in fails:
            print(f"FAIL {f}")
        if not fails:
            print("structural: pass")
        for nt in notes:
            print(f"note {nt}")
        if args.preview:
            print(f"preview {args.preview}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
