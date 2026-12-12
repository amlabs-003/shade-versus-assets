#!/usr/bin/env python3
"""Read a placed armour piece's FIT: does it follow the limb it covers, in geometry?

Why this exists. Every check this tree had before 2026-12-12 reads VALUE - the piece's median, its roughness, its
brightest row, its separation from the suit. None of them can see that a boot is floating off the shin, that a thigh
plate hangs past the leg, or that a pauldron reaches over the neck. Main rejected the whole placement on exactly those
faults. A piece that measures well in value and does not follow the limb is not fitted.

WHAT THE ANCHOR IS. The limb's own contour, read row by row from NERO/base/body/nero_body_base_side_v01.png: the run of
body ink that the limb occupies at that row. The near limb is traced from its distal end upward as the run nearest the
previous row's centre, seeded at the most forward run for a near limb and the most rearward for a far one. Two things
follow from that and both are recorded rather than papered over:

  * THE RIG'S PIVOTS ARE NOT ON THIS ART'S ANATOMY. Measured 2026-12-12: the body base's spine is at x~487 while the rig
    puts the chest at x=512, the drawn near arm's forearm is at x 568-586 while the rig puts the elbow at 556, and the
    drawn near shin is at x 484-524 while the rig puts the knee at 536. A piece anchored on a rig pivot therefore lands
    off the limb it is meant to cover. This instrument anchors on the art, and the disagreement is reported in
    NERO/manifests/rig_vs_body_2026-12-12.json rather than silently fixed on either side.
  * WHERE THE LIMB IS MERGED WITH ANOTHER BODY PART the limb's own inner contour is not in the silhouette at all. The
    row is marked merged, the exposed side is still read, and the measures that need the inner contour are reported as
    not applicable on those rows instead of borrowing a denominator.

MEASURES, per piece, along its own span:
  gap_px            how far the piece stands off the limb where it does not touch it at all (a floating piece)
  bare_px           limb cross-section left uncovered inside the piece's span, on the exposed side
  thickness_px      how far the piece's exposed edge sits beyond the limb's exposed contour (armour has thickness, and
                    a constant one)
  over_inner_px     how far the piece runs past the limb's inner contour, on the rows where that contour is readable
  joint_overshoot   how far the piece runs past the joint at either end of its span
  sole / toe        for a foot piece, the sole's distance to the ground line and the toe past the drawn foot's own toe
  detached_parts    parts of the mask not joined to the piece's body: ornament that floats instead of sitting on it

THREE STATES, NOT TWO: PASS, FAIL, INCOMPLETE. INCOMPLETE is never a pass.

The bands are declared in NERO/manifests/armor_fit_spec.json before any of this was measured, and are not touched to make
a row pass. --self-test runs the same measures on synthetic cases whose answers are known, including one that must fail.

  python3 NERO/tools/piece_geometry_read.py --slots all
  python3 NERO/tools/piece_geometry_read.py --components /tmp/components_before --out /tmp/before.json
  python3 NERO/tools/piece_geometry_read.py --self-test
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import prep_armor_component as P  # noqa: E402

CANVAS = 1024
BODY = os.path.join(N, "base", "body", "nero_body_base_side_v01.png")
SPEC = os.path.join(N, "manifests", "armor_fit_spec.json")
ALPHA = 0.5
GROUND_Y = 968.0
CORRIDOR = 35          # px either side of the limb's own centre line: the runs its cross-section can be in
MIN_RUN = 12           # px: a run shorter than this is a fold or a speck in the drawing, not a body part
MERGE_JUMP = 1.35      # a run this much wider than the limb's own narrow width has taken in another body part

IDENTITY = {"hair", "head_face"}
TORSO = {"cuirass", "chest_plate", "torso_underlayer", "collar", "belt", "skirt_front", "skirt_back",
         "hip_tasset_near", "hip_tasset_far", "cape", "scarf", "back_attachment", "pauldron_near", "pauldron_far"}
FOOT = {"boot_near", "boot_far"}
HEAD = {"hair", "head_face", "helmet"}


def mask_of(path):
    a = np.asarray(Image.open(path).convert("RGBA"))
    return (a[..., 3] / 255.0).astype(float)


def runs_row(mask, y, min_len=MIN_RUN):
    """Ink runs on one row, as (x0, x1) pairs."""
    xs = np.nonzero(mask[int(y)] >= ALPHA)[0]
    if not len(xs):
        return []
    out, s, p = [], xs[0], xs[0]
    for x in xs[1:]:
        if x > p + 1:
            if p - s + 1 >= min_len:
                out.append((float(s), float(p)))
            s = x
        p = x
    if p - s + 1 >= min_len:
        out.append((float(s), float(p)))
    return out


def frame_for(slot, rg):
    """The span a slot covers: the rig's joint heights, and which side of the limb faces the camera."""
    piv = {b["id"]: (float(b["pivot"]["x"]), float(b["pivot"]["y"])) for b in rg["bones"]}
    span = P.bone_span(rg, slot)
    if span is not None:
        (ax, ay), (bx, by), L, na, nb = span
        kind = "bone"
    elif slot in TORSO:
        ax, ay = piv["chest"]
        bx, by = piv["pelvis"]
        na, nb = "chest", "pelvis"
        kind = "torso"
    elif slot in HEAD:
        ax, ay = piv["head"]
        bx, by = float(rg["scale"]["body_center_x"]), float(rg["scale"]["crown_y"])
        na, nb = "head", "crown"
        kind = "head"
    else:
        return None
    side = "near" if ax >= float(rg["scale"]["body_center_x"]) else "far"
    if kind == "torso":
        # THE TORSO'S EXPOSED CONTOUR IS ITS BACK. Below the chest the arm hangs in front of the torso, so the front of
        # the silhouette at those rows is the arm and not the torso; the back is the suit's own back on every row.
        side = "far"
    elif kind != "bone":
        side = "near"
    seed_end = float(bx) if kind == "bone" else float(ax)
    return dict(y_top=float(min(ay, by)), y_bot=float(max(ay, by)), side=side, kind=kind,
                from_name=na, to_name=nb, span_px=float(abs(by - ay)), seed_x=float(ax), seed_x_end=seed_end)


def corridor_centre(body, fr):
    """Where the limb actually is: the centre of the widest body run near the bone at the middle of the span.

    THE RIG'S PIVOTS ARE NOT ON THIS ART. Measured 2026-12-12, the drawn limbs sit 20-30 px behind the rig's pivots, so a
    corridor round the pivot either misses the limb or takes in the hand that hangs in front of the thigh. One row at
    mid-span decides the corridor for the whole limb: the widest run within 60 px of the pivot is the limb's own mass,
    and its centre is recorded in every row of the fit and of the read.
    """
    ym = 0.5 * (fr["y_top"] + fr["y_bot"])
    cs = []
    for y in np.arange(ym - 3, ym + 4):
        cand = [q for q in runs_row(body, y) if abs((q[0] + q[1]) / 2.0 - fr["seed_x"]) <= 60.0]
        if cand:
            q = max(cand, key=lambda t: t[1] - t[0])
            cs.append((q[0] + q[1]) / 2.0)
    return float(np.median(cs)) if cs else float(fr["seed_x"])


def trace_limb(body, fr, step=1.0):
    """Follow one limb along its own span, row by row, and say which rows are merged with another body part.

    The limb is found by OVERLAP, not by distance. A limb is a connected object: the run on the next row that overlaps
    the run on this row is the same limb. Distance alone fails here - the hand hangs in front of the thigh, the arm
    hangs beside the hip, the two feet overlap - because the nearest run is often another body part.

    The walk starts at mid-span, where the limb is widest and most its own, and runs both ways. The seed is the widest
    run within 60 px of the rig's pivot. Where the run on the next row is wider than the one before it, the limb has
    taken in another body part: the row is marked merged, and only its exposed edge is the limb's own.

    For a foot piece the bottom of the span is the foot, and the drawn foot is sometimes two runs - the ankle mass and
    the toe box, with a sliver of background between them. Those rows take the union of every run within 90 px of the
    foot's centre, because the foot is one object and the piece is fitted to the foot.
    """
    def seed_row(y):
        cand = [q for q in runs_row(body, y) if abs((q[0] + q[1]) / 2.0 - fr["seed_x"]) <= 60.0] or runs_row(body, y)
        return max(cand, key=lambda t: t[1] - t[0]) if cand else None

    ym = int(round(0.5 * (fr["y_top"] + fr["y_bot"])))
    seed = seed_row(ym)
    if seed is None:
        return []
    rows = {ym: seed}
    for direction in (-1, 1):
        prev = seed
        y = ym + direction
        while fr["y_top"] - 0.5 <= y <= fr["y_bot"] + 0.5:
            rr = runs_row(body, y)
            if not rr:
                y += direction
                continue
            def ov(q):
                return min(q[1], prev[1]) - max(q[0], prev[0])
            best = max(rr, key=ov)
            if ov(best) <= 0:
                # nothing overlaps: the limb has ended or the drawing breaks. Take the nearest run rather than nothing,
                # and let the merge rule mark it.
                best = min(rr, key=lambda q: min(abs(q[0] - prev[1]), abs(q[1] - prev[0])))
            rows[y] = best
            prev = best
            y += direction

    out = []
    for y in sorted(rows):
        q = rows[y]
        if fr["kind"] == "torso":
            # THE TORSO IS ONE OBJECT ACROSS ITS OWN RUNS. The suit's shading puts a one-pixel background line through the
            # torso on some rows, so following one run put the read on the front half and reported the plate's back edge
            # 70 px out instead of 4. The torso's contour is the whole silhouette on the row.
            rr = runs_row(body, y)
            if rr:
                q = (min(t[0] for t in rr), max(t[1] for t in rr))
        if fr["kind"] == "bone" and fr["side"] in ("near", "far") and y > fr["y_bot"] - 70:
            # THE FOOT IS ONE OBJECT even where the drawing splits it into an ankle mass and a toe box
            near = [t for t in runs_row(body, y) if abs((t[0] + t[1]) / 2.0 - (q[0] + q[1]) / 2.0) <= 90.0]
            if near:
                q = (min(t[0] for t in near), max(t[1] for t in near))
        out.append(dict(y=float(y), lo=q[0], hi=q[1], centre=(q[0] + q[1]) / 2.0, width=q[1] - q[0] + 1,
                        merged=False, missing=False))
    # A LIMB'S SILHOUETTE DOES NOT OSCILLATE. Row by row the walk can flip between the limb's own run and a run that
    # has taken in the hand or the far leg, and the exposed edge then jumps tens of pixels between adjacent rows. The
    # edge is median-filtered over eleven rows - short enough to keep the real steps (the ankle, where the drawn foot
    # begins, holds for far more than five rows) and long enough to drop the alternation. The foot rows take a five-row
    # window so the toe keeps its own shape.
    hi_s = med([r["hi"] for r in out], 11)
    lo_s = med([r["lo"] for r in out], 11)
    # A LIMB'S CONTOUR CAN STEP; NOTHING THAT READS IT ROW BY ROW CAN JUMP. Where the drawn foot begins the exposed edge
    # moves sixty pixels in one row, and a row map that follows it leaves a seam. The edge is rate-limited to twelve
    # pixels a row here, in the trace itself, so the fit and the read both see the same contour - a step becomes a short
    # bevel and neither of them is measuring a shape the other one did not use.
    MAX_STEP = 12.0
    for _ in range(2):
        for k in range(1, len(out)):
            for key in ("lo", "hi"):
                d = out[k][key] - out[k - 1][key]
                if abs(d) > MAX_STEP:
                    out[k][key] = out[k - 1][key] + np.sign(d) * MAX_STEP
        for k in range(len(out) - 2, -1, -1):
            for key in ("lo", "hi"):
                d = out[k][key] - out[k + 1][key]
                if abs(d) > MAX_STEP:
                    out[k][key] = out[k + 1][key] + np.sign(d) * MAX_STEP
    for i, r in enumerate(out):
        if r["y"] > fr["y_bot"] - 70:
            r["hi"] = float(np.median([q["hi"] for q in out[max(0, i - 2):i + 3]]))
            r["lo"] = float(np.median([q["lo"] for q in out[max(0, i - 2):i + 3]]))
        else:
            r["hi"], r["lo"] = float(hi_s[i]), float(lo_s[i])
        r["width"] = r["hi"] - r["lo"] + 1
        r["centre"] = 0.5 * (r["hi"] + r["lo"])
    ws = med([r["width"] for r in out], 9)
    good = ws[~np.isnan(ws)]
    own = float(np.median(np.sort(good)[:max(5, len(good) // 4)])) if len(good) else np.nan
    for i, r in enumerate(out):
        r["merged"] = bool(own and not np.isnan(ws[i]) and ws[i] > MERGE_JUMP * own)
    return out


def row_of(rows, y):
    best = min(rows, key=lambda r: abs(r["y"] - y))
    return best if abs(best["y"] - y) <= 1.5 else None


def med(v, k=5):
    """Median filter tolerant of NaNs and the ends: the trace's widths are noisy row to row, the merge it looks for is not."""
    v = np.asarray(v, float)
    out = v.copy()
    h = k // 2
    for i in range(len(v)):
        win = v[max(0, i - h):min(len(v), i + h + 1)]
        win = win[~np.isnan(win)]
        out[i] = np.median(win) if len(win) else np.nan
    return out


def _stats(v):
    v = np.asarray([x for x in v if x is not None], float)
    if not len(v):
        return None
    return dict(mean=round(float(v.mean()), 2), min=round(float(v.min()), 2), max=round(float(v.max()), 2),
                sd=round(float(v.std()), 2), n=int(len(v)))


def detached_parts(pm, min_px=40, bridge=5):
    """Parts of the mask that are not joined to the piece's body, counting a part as joined when it is within `bridge`
    pixels of the body. A one-pixel seam where the row map steps is not ornament floating in the air; a spike ten pixels
    off the shoulder is."""
    from scipy import ndimage as ndi
    m = ndi.binary_closing(pm >= ALPHA, structure=np.ones((bridge, bridge)))
    # a seam between two adjacent rows is a raster artefact of the row map, not a part floating in the air
    m = ndi.binary_closing(m, structure=np.ones((3, 1)))
    lab, n = ndi.label(m)
    if n <= 1:
        return dict(count=0, sizes_px=[], largest_px=int((pm >= ALPHA).sum()))
    sizes = ndi.sum(m, lab, range(1, n + 1))
    order = np.argsort(sizes)[::-1]
    loose = []
    for i in order[1:]:
        if sizes[i] < min_px:
            continue
        ys, xs = np.nonzero(lab == i + 1)
        loose.append(dict(px=int(sizes[i]), box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]))
    return dict(count=len(loose), sizes_px=[d["px"] for d in loose], parts=loose, largest_px=int(sizes[order[0]]),
                bridge_px=bridge)


def measure(body, piece, slot, rg, spec, trace=None, frame=None):
    fr = frame or frame_for(slot, rg)
    if fr is None:
        return dict(slot=slot, state="INCOMPLETE", why="no rig span for this slot and not in a declared region")
    if trace is None:
        trace = trace_limb(body, fr)
    near = fr["side"] == "near"
    out = dict(slot=slot, anchor_kind=fr["kind"], span_from=fr["from_name"], span_to=fr["to_name"],
               span_px=round(fr["span_px"], 1), side=fr["side"],
               role="identity" if slot in IDENTITY else "armour")

    gap, bare, thk, over_in = [], [], [], []
    merged_rows = readable = 0
    for r in trace:
        if r["missing"] or r["lo"] is None:
            continue
        pr = runs_row(piece, r["y"])
        if not pr:
            continue
        readable += 1
        if r["merged"]:
            merged_rows += 1
        # A FOOT PIECE'S THICKNESS IS A SHAFT PROPERTY. Below the instep the plate's exposed edge IS the toe, which the
        # sole and toe measures govern; measuring plate thickness there would count the deliberate taper as a thin plate.
        foot_row = (slot in FOOT) and r["y"] > fr["y_bot"] - 100
        def overlap(t):
            return min(t[1], r["hi"]) - max(t[0], r["lo"])
        p = max(pr, key=overlap)
        if overlap(p) <= 0:
            p = min(pr, key=lambda t: min(abs(t[0] - r["hi"]), abs(t[1] - r["lo"])))
        p_lo, p_hi = p
        exp_limb = r["hi"] if near else r["lo"]          # the limb's own exposed contour on this row
        exp_piece = p_hi if near else p_lo               # the piece's edge on that same side
        if near:
            if p_lo > r["hi"]:
                gap.append(p_lo - r["hi"])
                continue
            if p_hi < r["lo"]:
                gap.append(r["lo"] - p_hi)
                continue
        else:
            if p_hi < r["lo"]:
                gap.append(r["lo"] - p_hi)
                continue
            if p_lo > r["hi"]:
                gap.append(p_lo - r["hi"])
                continue
        # thickness beyond the limb's exposed contour, and the limb left bare under the piece on that side
        if foot_row:
            continue
        thk.append((exp_piece - exp_limb) if near else (exp_limb - exp_piece))
        bare.append(max(0.0, (exp_limb - p_hi) if near else (p_lo - exp_limb)))
        if not r["merged"] and near:
            # THE INNER CONTOUR IS ONLY A MEASUREMENT ON A NEAR PIECE. A near piece's inner edge faces the far leg and
            # the background, so the row's other edge is the limb's own back. A far piece's inner edge faces the NEAR
            # limb, which is in front of it, so what is read there is the near limb's surface and not the far limb's:
            # the measure is not applicable and the row says so instead of reporting a number against the wrong anchor.
            over_in.append(r["lo"] - p_lo)
    if not readable:
        out["state"] = "INCOMPLETE"
        out["why"] = "no row had both a limb contour and a piece run"
        return out

    out["rows_read"] = int(readable)
    out["rows_total"] = int(len(trace))
    out["rows_merged"] = int(merged_rows)
    out["inner_contour_readable"] = int(readable - merged_rows)
    gap = gap or [0.0]
    out["gap_px"] = _stats(gap)
    out["gap_px"]["max"] = round(float(max(gap)), 2)
    out["bare_px"] = _stats(bare)
    out["thickness_px"] = _stats(thk)
    out["over_inner_px"] = _stats(over_in) if over_in else None

    ys, xs = np.nonzero(piece >= ALPHA)
    out["piece_rows_px"] = [int(ys.min()), int(ys.max())]
    out["joint_overshoot_px"] = round(float(max(0.0, fr["y_top"] - ys.min(), ys.max() - fr["y_bot"])), 1)
    out["joint_shortfall_px"] = round(float(max(0.0, ys.min() - fr["y_top"], fr["y_bot"] - ys.max())), 1)

    if slot in FOOT:
        # the drawn foot's own toe: the most forward body pixel in the foot band, which for the near foot is the toe and
        # for the far foot is its own rearward run read at the sole
        # THE FOOT'S OWN EXTENT OVER THE WHOLE FOOT BAND, not one row: the drawn foot's toe is not at the sole row, it is
        # a few rows above it, and reading only the sole row would compare the piece's toe with the foot's heel.
        band = np.arange(int(fr["y_bot"]) - 70, int(fr["y_bot"]) + 1)
        toe_limb = None
        for y in band:
            rr = runs_row(body, y)
            if not rr:
                continue
            v = max(t[1] for t in rr) if near else min(t[0] for t in rr)
            toe_limb = v if toe_limb is None else (max(toe_limb, v) if near else min(toe_limb, v))
        out["foot"] = dict(ground_y=GROUND_Y, sole_y=float(ys.max()),
                           sole_to_ground_px=round(float(ys.max()) - GROUND_Y, 1),
                           toe_x_piece=float(xs.max()) if near else float(xs.min()),
                           toe_x_limb=toe_limb,
                           toe_overshoot_px=round(float(xs.max() - toe_limb) if near else float(toe_limb - xs.min()), 1))

    det = detached_parts(piece)
    out["detached_parts"] = det

    # A TORSO PIECE IS NOT A LIMB WRAP. Its fit is its two offsets from the body's own contours - the back edge just
    # outside the suit's back, the front edge just inside the suit's front - and the ornament's attachment. The wrap
    # thickness the limb pieces are judged by does not apply, and saying so is part of the read.
    if fr["kind"] == "torso":
        offs_back, offs_front = [], []
        for r in trace:
            if r["missing"] or r["lo"] is None:
                continue
            pr = runs_row(piece, r["y"])
            if not pr:
                continue
            p = max(pr, key=lambda t: min(t[1], r["hi"]) - max(t[0], r["lo"]))
            offs_back.append(r["lo"] - p[0])
            offs_front.append(p[1] - r["hi"])
        out["torso_offsets_px"] = dict(back=_stats(offs_back), front=_stats(offs_front),
                                       rule="declared: back edge 4 px outside the suit's back contour, front edge 3 px "
                                            "inside its front contour")
        out["not_applicable"] = ["gap_px", "bare_px", "thickness_px", "over_inner_px",
                                 "a torso piece wraps the torso; the wrap measures are for a limb"]
        b = spec["bands"]
        fails = []
        if offs_back:
            mb = out["torso_offsets_px"]["back"]["mean"]
            mf = out["torso_offsets_px"]["front"]["mean"]
            if not (2.0 <= mb <= 8.0):
                fails.append("back offset mean %.1f outside [2, 8]" % mb)
            if not (-8.0 <= mf <= 2.0):
                fails.append("front offset mean %.1f outside [-8, 2]" % mf)
        if det["count"] > b["detached_parts_max"]:
            fails.append("detached_parts %d > %d" % (det["count"], b["detached_parts_max"]))
        out["fails"] = fails
        out["state"] = "FAIL" if fails else "PASS"
        return out

    fails, unread = [], []
    b = spec["bands"]
    if out["gap_px"]["max"] > b["gap_px_max"]:
        fails.append("gap_px %.1f > %.1f" % (out["gap_px"]["max"], b["gap_px_max"]))
    if out["bare_px"] is None:
        unread.append("bare_px: no row where the piece and the limb overlap")
    elif out["bare_px"]["max"] > b["bare_px_max"]:
        fails.append("bare_px %.1f > %.1f" % (out["bare_px"]["max"], b["bare_px_max"]))
    th = out["thickness_px"]
    if th is None:
        unread.append("thickness_px: no row read")
    else:
        if not (b["thickness_px_mean"][0] <= th["mean"] <= b["thickness_px_mean"][1]):
            fails.append("thickness mean %.1f outside %s" % (th["mean"], b["thickness_px_mean"]))
        if th["sd"] > b["thickness_px_sd_max"]:
            fails.append("thickness sd %.1f > %.1f" % (th["sd"], b["thickness_px_sd_max"]))
    if out["over_inner_px"] is None:
        (out.setdefault("not_applicable", [])).append("over_inner_px: not applicable - %s" % ("the inner contour is merged with another body part on "
                                                             "every row" if near else
                                                             "a far piece's inner side faces the near limb, which is "
                                                             "in front of it, so the far limb's own inner contour is "
                                                             "not in the silhouette"))
    elif out["over_inner_px"]["max"] > b["over_inner_px_max"]:
        fails.append("over_inner_px %.1f > %.1f" % (out["over_inner_px"]["max"], b["over_inner_px_max"]))
    if out["joint_overshoot_px"] > b["joint_overshoot_px_max"]:
        fails.append("joint_overshoot_px %.1f > %.1f" % (out["joint_overshoot_px"], b["joint_overshoot_px_max"]))
    if out["joint_shortfall_px"] > b["joint_shortfall_px_max"]:
        fails.append("joint_shortfall_px %.1f > %.1f" % (out["joint_shortfall_px"], b["joint_shortfall_px_max"]))
    if "foot" in out:
        if abs(out["foot"]["sole_to_ground_px"]) > b["sole_to_ground_px_max"]:
            fails.append("sole_to_ground_px %.1f" % out["foot"]["sole_to_ground_px"])
        if out["foot"]["toe_overshoot_px"] > b["toe_overshoot_px_max"]:
            fails.append("toe_overshoot_px %.1f > %.1f" % (out["foot"]["toe_overshoot_px"], b["toe_overshoot_px_max"]))
    if det["count"] > b["detached_parts_max"]:
        fails.append("detached_parts %d > %d" % (det["count"], b["detached_parts_max"]))
    if slot in IDENTITY:
        out["state"] = "RECORD"
    else:
        out["state"] = "FAIL" if fails else ("INCOMPLETE" if unread else "PASS")
    out["fails"] = fails
    out["unread"] = unread
    return out


# ----------------------------------------------------------------------------------------------------------- self test
def _capsule(shape=(900, 200), x0=70, x1=130, y0=100, y1=800):
    m = np.zeros(shape, float)
    m[y0:y1, x0:x1] = 1.0
    return m


def self_test(spec):
    import types
    rg = types.SimpleNamespace(bones=[], scale={"body_center_x": 100})
    body = _capsule()
    fr = dict(y_top=100.0, y_bot=800.0, side="near", kind="bone", from_name="a", to_name="b", span_px=700.0, seed_x=100.0)
    cases, ok = [], True
    for name, box, expect in (("flush+5", (69, 100, 135, 800), "PASS"),
                              ("pushed 12 px out", (95, 120, 165, 780), "FAIL"),
                              ("covers half", (65, 120, 100, 780), "FAIL")):
        x0, y0, x1, y1 = box
        piece = np.zeros(body.shape, float)
        piece[y0:y1, x0:x1] = 1.0
        m = measure(body, piece, "thigh_near", rg, spec, trace=trace_limb(body, fr), frame=fr)
        cases.append(dict(case=name, expect=expect, got=m["state"],
                          gap=m.get("gap_px", {}).get("max"), bare=(m.get("bare_px") or {}).get("max"),
                          thickness=(m.get("thickness_px") or {}).get("mean")))
        ok = ok and m["state"] == expect
    piece = np.zeros(body.shape, float)
    piece[120:780, 65:135] = 1.0
    piece[20:40, 60:80] = 1.0
    det = detached_parts(piece)
    cases.append(dict(case="detached flake", expect=1, got=det["count"]))
    ok = ok and det["count"] == 1
    print(json.dumps({"self_test": "pass" if ok else "FAIL", "cases": cases}, indent=1))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slots", default="all")
    ap.add_argument("--family", default="shadow_hunter")
    ap.add_argument("--tier", type=int, default=1)
    ap.add_argument("--components", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--label", default="", help="what this table reads, e.g. before / after")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    with open(SPEC) as fh:
        spec = json.load(fh)
    if a.self_test:
        return self_test(spec)

    rg = P.rig()
    comp = a.components or os.path.join(N, "armor", a.family, "t%d" % a.tier, "components")
    if a.slots == "all":
        paths = sorted(glob.glob(os.path.join(comp, "*_v01.png")))
        slots = [os.path.basename(p)[:-8] for p in paths]
    else:
        slots = [s.strip() for s in a.slots.split(",") if s.strip()]
        paths = [os.path.join(comp, "%s_v01.png" % s) for s in slots]

    body = mask_of(BODY)
    traces = {}
    table = []
    for slot, path in zip(slots, paths):
        if not os.path.exists(path):
            table.append(dict(slot=slot, state="INCOMPLETE", why="no placed component at %s" % path))
            continue
        fr = frame_for(slot, rg)
        if fr is not None and fr["kind"] == "bone" and slot not in traces:
            traces[slot] = trace_limb(body, fr)
        table.append(measure(body, mask_of(path), slot, rg, spec,
                             trace=traces.get(slot) if fr is not None and fr["kind"] == "bone" else None))

    counts = {}
    for r in table:
        counts[r["state"]] = counts.get(r["state"], 0) + 1
    doc = dict(schema="nero.armor_fit_read/v1", read_at="2026-12-12", label=a.label,
               components=os.path.relpath(comp, ROOT), spec=os.path.relpath(SPEC, ROOT),
               bands=spec["bands"], counts=counts, rows=table)
    if a.out:
        out = os.path.join(ROOT, a.out)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w") as fh:
            json.dump(doc, fh, indent=1)
            fh.write("\n")
    if a.json:
        print(json.dumps(doc, indent=1))
    else:
        print("%-20s %-4s %-10s %6s %6s %6s %6s %6s %5s %s" % ("slot", "role", "state", "gap", "bare", "thk",
                                                             "thkSD", "ovIn", "jnt", "fails"))
        for r in table:
            if r["state"] == "INCOMPLETE":
                print("%-20s %-4s %-10s %s" % (r["slot"], r.get("role", "-"), r["state"], r.get("why", "")))
                continue
            print("%-20s %-4s %-10s %6s %6s %6s %6s %6s %5s %s" % (
                r["slot"], "id" if r["role"] == "identity" else "arm", r["state"],
                r["gap_px"]["max"], (r["bare_px"] or {}).get("max", "n/a"),
                (r["thickness_px"] or {}).get("mean", "n/a"), (r["thickness_px"] or {}).get("sd", "n/a"),
                (r["over_inner_px"] or {}).get("max", "n/a"), r["joint_overshoot_px"],
                "; ".join(r["fails"])[:64]))
        print(json.dumps(counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
