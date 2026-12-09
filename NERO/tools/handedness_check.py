#!/usr/bin/env python3
"""Handedness check: does a drawn weapon come out on the side its block declares?

Coordinate space: image pixels of the master as stored, origin top-left, x growing right, y growing down.
Every number printed is in that space, on the full-resolution sheet, no rescaling.

Why this is a weapon measure and not a figure measure
-----------------------------------------------------
The pair draws differ in the weapon, not in the figure: the figures are the same orientation (silhouette
IoU 0.476 direct against 0.295 mirrored) and the weapon is what flips. So the measure anchors on the
figure only to get an axis, and reads the side from the weapon's own ink.

The measure
-----------
1. Figure mask = largest connected ink component: opaque pixels (alpha > 10 where the sheet has an alpha
   channel) whose darkest RGB channel is under 245. Frames in this library are small scenes, so a mask built
   on all ink would include the ground and the haft's shadow. The alpha gate is load bearing: these masters
   are transparent PNGs, and converting straight to RGB turns the whole background into "ink" that swallows
   the frame.
2. Body axis = mean x of the figure mask's bottom 55 % of height. That band is legs and hips, which do not
   move when a weapon is attached.
3. Blade glow = the widest bright coloured component (every channel above GLOW_MIN on its brightest channel
   and at least GLOW_CHROMA between brightest and darkest, closed 5x5) whose bounding box is at least 200 px
   wide and whose centroid sits above the figure's mid-height. The cutting edge is the only lit feature that
   wide; the socket star, the counter-blade tips and the armour's gold fracture lines are compact or thin.
   The colour is not fixed: soul_reaper's edge is red and doom_axe's is cream-white-cyan. The band is not cut
   tight around the head: a tight cut splits the arc and the halves stop being comparable.
4. Side = the side the glow reaches further on: left reach = axis - glow x start, right reach = glow x stop -
   axis. A crescent blade is a long arm out to a tip, so its sweep side reaches far further than the socket
   side does. The centroid is not used: on an arc that spans the head it lands near the axis and calls
   nothing.

Which axis a side is measured against
-------------------------------------
Two measures, and the shape decides which one is honest:

  - A weapon with no haft (soul_reaper's blade, war_claws' claws) is read against the body axis above: its
    lit edge sweeps out from the figure, so the side its glow reaches further on is its side.
  - A hafted crescent (doom_axe) is read against its own chord: the two tips of its pale band, and the bulge
    that is the band's farthest point from the line between them. A crescent's mass side and its opening side
    are opposite, so the body-axis measure cannot say which side its mass is on, and on 2026-12-09 it passed
    a doom_axe draw that was the reference mirrored. The chord needs no figure and no body, so the same
    number means the same thing on the painted reference and on a white-ground draw.

CRESCENT names the families on the chord measure. soul_reaper is not one of them yet: its lit family is the
red blade mass rather than an arc, and on w_soul_reaper.jpg that family is 3,552 px with its two extreme
points coincident at x 728 and a bulge 5 px off the chord, so there is no chord to take. It stays on the
body-axis measure until a mask for its arc exists, and the tool says so rather than guessing.

Refusals, because a silent number is worse than none:
  - no figure mask, or a figure under 300 px tall;
  - no red component 200 px wide in the upper band (glow missing or merged into something else);
  - the two reaches are within a factor of 1.3 of each other: the blade is not clearly on one side.
  - chord measure: no crescent in the family's colour, or a crescent under 200 px long, or two tips that
    coincide, or a band whose farthest point sits within 8 px of its own chord (a straight band has no
    bulge, and a bulge that thin is noise, not a side);
  - chord measure: a chord more than 45 degrees off vertical. The chord's left and right only mean the
    reference's left and right while the chord is upright, so a sheet that turned the weapon is refused
    rather than judged wrong.

Usage
    NERO_FAMILY=soul_reaper python3 NERO/tools/handedness_check.py FILE [FILE ...]
    python3 NERO/tools/handedness_check.py --all     # the gate run: every family, PASS/MIRRORED/SKIP/UNTESTABLE

Exit 0 when every file passes, 1 when any file is mirrored or refused.
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import imgload
import weapon_model as WM

INK_MAX = 245
# The weapon's own lit edge, in the colour the family lights it. A red-only detector was right for
# soul_reaper and silently declared doom_axe untestable, whose edge is a cream-white-cyan band. So the
# predicate is chosen by family, and an unknown family refuses instead of guessing a colour.
GLOW_RED = "red"
GLOW_CYAN = "cyan-cream"
GLOW_KIND = {"soul_reaper": GLOW_RED, "doom_axe": GLOW_CYAN, "war_claws": GLOW_CYAN}


def glow_mask(a, fam=None):
    """The family's lit cutting edge: red for soul_reaper, cream-white-cyan for the axes and claws."""
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    kind = GLOW_KIND.get(fam)
    if kind == GLOW_RED:
        return (R - np.maximum(G, B)) > 70
    if kind == GLOW_CYAN:
        return (B >= 170) & (G >= 140) & (B >= R - 20) & ((a.max(axis=2) - a.min(axis=2)) >= 30)
    raise SystemExit("handedness_check: no glow colour recorded for family %r. Its lit edge colour has to "
                     "come off the block before this measure can read the blade's side." % fam)
MIN_BLADE_EXTENT = 200   # along the band's own long axis, not its width: a vertical blade is narrow and tall
MIN_FIG_H = 300
INK_MAX_WHITE = 245   # on a white-ground sheet the object is anything below this on its darkest channel
REACH_RATIO = 1.3


# --------------------------------------------------------------- the crescent's own chord
# A crescent's side is a fact about the blade's arc: its two tips, and the bulge that is its farthest point
# from the line between them. The chord needs no figure, so it reads the painted reference and a white-ground
# draw the same way: left or right of the chord while the chord is upright, which is the reference's frame.
# The chord is mirror-sensitive and rotation-sensitive, one sensitivity seen from two sides, so the tool
# measures the chord's own angle and refuses past CHORD_MAX_TILT instead of answering where its answer stops
# meaning anything. It is also the reason this measure is not the body axis in disguise: in this pose the
# haft sits near the body axis, so the two measures agree by coincidence on one draw and say nothing.
CRESCENT = {"doom_axe"}
# 25 degrees, not 45. The reference's own chord runs 18.8 degrees off vertical, so the chord's left and right
# mean the reference's left and right within a few degrees of that and no further. At 45 the measure answered a
# draw whose diagonal haft put the chord 31 degrees off vertical, inside the limit, and returned a confident
# 268.5 px on the wrong axis. A refusal is visible and a confident wrong number is not, so the limit is the
# reference's own angle plus a third of it, and a haft that is not upright is refused rather than answered.
# Untested between 21 and 31 degrees, and left that way on purpose: no sheet on disk sits in that band, and
# drawing one to exercise the limit would be manufacturing the case rather than finding it. The first real
# draw that lands in the band is the test.
CHORD_MAX_TILT = 25.0
MIN_BULGE_OFFSET = 8.0
# A band is a stroke, and a mass is not. Measured on the two sheets where both masks can read: the painted
# reference's band is 30 px thick over a 491 px chord, 0.061, and the draw's is 53 px over 1024 px, 0.052. A
# flame that has merged into the pale family reads as a much thicker shape over the same chord, so the ratio is
# what tells a band from a mass, and the limit is twice the reference's own value rather than a number picked
# here. It is also the reason the station now carries the shape: a number quoted without it cannot be checked.
BAND_MAX_THICKNESS_RATIO = 0.12


def crescent_mask(a, fam):
    """The arc whose chord states the side, in the family's own colour."""
    if fam == "soul_reaper":
        return glow_mask(a, fam)
    hsv = np.asarray(Image.fromarray(a.astype(np.uint8)).convert("HSV")).astype(np.float32)
    s = hsv[:, :, 1] / 255.0
    v = hsv[:, :, 2] / 255.0
    return (v > 0.86) & (s > 0.05) & (s < 0.32)


def steel_mask(a, chroma_max=60, dark_floor=25):
    """The same crescent found by material instead of by the pale family. Validated, and it has no caller.

    Built for a master whose crescent is bare dark steel, where the pale family finds 19 px of it. This takes the
    low-chroma material brighter than the sheet's own low-chroma median, the split taken by Otsu on that sheet's
    values rather than by a number chosen here, with the ground excluded, and runs the same chord and the same
    bulge on it. It is not a looser window on the pale family: the property is chroma plus the sheet's own
    brightness split. The gold fracture lines are saturated and fall outside the chroma gate, and the closing in
    chord_side bridges them.

    Validated on the two sheets where both masks can read:
      w_doom_axe.jpg   this mask 201.5 px left of the chord at 20.7 deg; pale band 203.9 px left at 18.8
      paste_e3bd2682   this mask 430.7 px right at 15.2 deg;                 pale band 476.1 px right at 20.3
    Two independent masks agreeing on the painted reference to 2.4 px and 1.9 degrees is the only cross-check the
    chord measure has, which is why this stays in the tree with nothing to run it on.

    It must not be given a caller on master_doom_axe.png. That sheet was withdrawn as a weapon master on
    2026-12-09: its whole head is 199 px on a 1024 frame, and the block asks the band alone to run 19 percent of
    the frame height, 194 px, which cannot fit inside a 199 px head. On that master this mask does not find the
    crescent at all, it finds the armour's bright chest plate and the fracture lines, because the head sits
    inside the figure's silhouette and the plate in front of it is the brightest low-chroma structure in the
    frame. Numbers and the withdrawal: docs/weapon_blocks/doom_axe.md.
    """
    mx = a.max(axis=2)
    mn = a.min(axis=2)
    ch = mx - mn
    val = mx
    ground = (val >= 246) & (ch <= 10)
    lowc = (ch <= chroma_max) & ~ground & (val >= dark_floor)
    if not lowc.any():
        return np.zeros(lowc.shape, bool)
    hist, _ = np.histogram(val[lowc], bins=256, range=(0, 256))
    p = hist / max(1, hist.sum())
    om = np.cumsum(p)
    mu = np.cumsum(p * np.arange(256))
    mt = mu[-1]
    den = om * (1 - om)
    den[den <= 0] = 1e-9
    t = int(np.argmax((mt * om - mu) ** 2 / den))
    return lowc & (val >= t)


def chord_side(a, fam):
    """Side of the crescent's bulge against its own chord. dict(side, number, station, refused).

    Takes no body axis, so unlike measure() it reads a weapon-only sheet as readily as a full figure.
    """
    m = crescent_mask(a, fam)
    m = ndimage.binary_closing(m, np.ones((5, 5)))
    lab, n = ndimage.label(m)
    if n == 0:
        return {"refused": "no crescent in the family's colour: there is no arc to take a chord from"}
    best = None
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        ext = max(sl[1].stop - sl[1].start, sl[0].stop - sl[0].start)
        if best is None or ext > best[0]:
            best = (ext, i)
    ext, i = best
    if ext < MIN_BLADE_EXTENT:
        return {"refused": "the largest crescent in the family's colour runs %d px, under the %d px floor"
                           % (ext, MIN_BLADE_EXTENT)}
    yy, xx = np.nonzero(lab == i)
    comp = lab == i
    half = float(ndimage.distance_transform_edt(comp).max())
    pts = np.stack([xx, yy], 1).astype(float)
    mu = pts.mean(0)
    X = pts - mu
    w, V = np.linalg.eigh(np.cov(X.T))
    axis = V[:, np.argmax(w)]
    t = X @ axis
    p1 = pts[int(np.argmin(t))]
    p2 = pts[int(np.argmax(t))]
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = float(np.hypot(dx, dy))
    if L < 1:
        return {"refused": "the crescent's two extreme points coincide, so there is no chord"}
    tilt = float(np.degrees(np.arctan2(abs(dx), abs(dy))))
    if tilt > CHORD_MAX_TILT:
        return {"refused": "the chord runs %.0f degrees off vertical, past the %.0f degree limit: beyond that "
                           "the chord's left and right stop meaning the reference's left and right, so this "
                           "sheet is not judged on its side" % (tilt, CHORD_MAX_TILT)}
    if abs(dy) < 1e-6:
        return {"refused": "the chord is horizontal, so there is no left and right to report"}
    ratio = 2.0 * half / L
    if ratio > BAND_MAX_THICKNESS_RATIO:
        return {"refused": "the shape on the chord is %.0f px thick over a %.0f px chord, %.3f, past the %.2f limit: "
                           "that is a mass and not a band, which is what a pale flame merged into the band reads as. "
                           "The reference's own band is 0.061 and the draw's is 0.052, so this sheet is not judged "
                           "on its side" % (2 * half, L, ratio, BAND_MAX_THICKNESS_RATIO)}
    nx, ny = -dy / L, dx / L
    d = (pts[:, 0] - p1[0]) * nx + (pts[:, 1] - p1[1]) * ny
    k = int(np.argmax(np.abs(d)))
    bulge = pts[k]
    off = float(abs(d[k]))
    floor = max(MIN_BULGE_OFFSET, 0.01 * L)
    if off < floor:
        return {"refused": "the band's farthest point sits %.1f px off its own chord, under the %.1f px floor: "
                           "the band is straight, so it has no bulge and no side" % (off, floor)}
    chord_x = p1[0] + dx * (bulge[1] - p1[1]) / dy
    side = "left" if bulge[0] < chord_x else "right"
    station = ("chord (%d,%d)-(%d,%d) %.0f deg off vertical, bulge (%d,%d) %.1f px %s of the chord, band %.0f px "
               "thick on a %.0f px chord (%.3f)"
               % (p1[0], p1[1], p2[0], p2[1], tilt, bulge[0], bulge[1], off, side, 2 * half, L, ratio))
    return {"side": side, "number": off, "station": station, "refused": None, "tilt": tilt,
            "tips": [[int(p1[0]), int(p1[1])], [int(p2[0]), int(p2[1])]],
            "bulge": [int(bulge[0]), int(bulge[1])], "chord_len": L}


def measure(path, fam=None, sheet="full-figure"):
    rgba = imgload.open_rgba(path)
    a = rgba[:, :, :3]
    h, w = a.shape[:2]
    # The mask has to be the same object on every sheet kind. A draw from this route comes back as a flattened
    # white-ground PNG (alpha all 255), and the lane's prep keys the white to alpha, so a flattened raw is the
    # normal input rather than a defect. Masking a flattened sheet on alpha alone makes the figure the whole
    # frame and puts the body axis on the frame centre, so a flattened sheet is masked on its white ground
    # instead, exactly as the gate does, and the ground is checked first.
    if rgba[:, :, 3].min() >= 250:
        ring = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
        if ring.min(axis=1).mean() < 245:
            return {"refused": "no silhouette and no white ground: the sheet is opaque and its border is not "
                               "white, so the figure cannot be separated from the background"}
        ink = a.min(axis=2) < INK_MAX_WHITE
        mask_kind = "flattened white ground"
    else:
        ink = (a.min(axis=2) < INK_MAX) & (rgba[:, :, 3] > 10)
        mask_kind = "transparent"
    if fam in CRESCENT:
        # A crescent's side is its own chord's, so this path takes no figure, no body axis and no sheet kind.
        r = chord_side(a, fam)
        r["measure"] = "chord"
        r["mask"] = "the family's crescent colour"
        return r
    lab, n = ndimage.label(ink)
    if n == 0:
        return {"refused": "no ink in the frame"}
    sizes = ndimage.sum(ink, lab, range(1, n + 1))
    fig = lab == (int(np.argmax(sizes)) + 1)
    ys, xs = np.nonzero(fig)
    y0, y1 = ys.min(), ys.max()
    fig_h = y1 - y0
    if fig_h < MIN_FIG_H:
        return {"refused": "figure mask is %d px tall, under the %d px floor" % (fig_h, MIN_FIG_H)}
    # A side needs a body to be a side of. This tool used to take the axis from whatever the frame's largest ink
    # mass was, which on a weapon-only sheet is the weapon itself: it then judged the reference sheet on its own
    # claws and the draw on the hook, one rule with two answers depending on how much body was in the frame.
    # The caller says what the sheet is; a weapon-only sheet refuses rather than inventing an axis.
    if sheet != "full-figure":
        return {"refused": "no body axis: this sheet is %r, and the weapon's side is only defined against a "
                           "body. Judge it on a full-figure sheet." % sheet}
    body = fig.copy()
    body[: y1 - int(0.55 * fig_h), :] = False
    body_axis = float(np.nonzero(body)[1].mean())

    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    red = glow_mask(a, fam)
    red = ndimage.binary_closing(red, np.ones((5, 5)))
    mid_y = y0 + 0.5 * fig_h
    rlab, rn = ndimage.label(red)
    best = None
    for i, sl in enumerate(ndimage.find_objects(rlab), 1):
        if sl is None:
            continue
        bw = sl[1].stop - sl[1].start
        bh = sl[0].stop - sl[0].start
        # The floor is on the band's extent along its OWN long axis, not on its width. A blade held vertically
        # has a lit edge 137 px wide and 634 px tall, and a width floor refused it while the reaches were
        # unambiguous: the floor was measuring the wrong dimension, not finding a bad drawing. A band's
        # length is what says it is a blade; its width says only which way the blade happens to point.
        extent = max(bw, bh)
        if extent < MIN_BLADE_EXTENT:
            continue
        comp = rlab[sl] == i
        size = int(comp.sum())
        # Longest extent wins, not largest: the blade's lit edge is the longest lit feature on the sheet, and
        # on a draw whose sweep runs from the upper right down past the mid-line its centroid sits below
        # mid-height, so a horizontal test rejected exactly the blade it was meant to find.
        if best is None or extent > best[4]:
            best = (size, sl[1].start, sl[1].stop, bw, extent, bw, bh)
    if best is None:
        return {"refused": "no lit blade edge with an extent of %d px or more along either axis in this frame" % MIN_BLADE_EXTENT}
    size, gx0, gx1, glow_w, extent = best[0], best[1], best[2], best[3], best[4]
    glow_h = best[6]
    left_reach = body_axis - gx0
    right_reach = gx1 - body_axis
    fig_w = xs.max() - xs.min()
    side = None
    if max(left_reach, right_reach) >= REACH_RATIO * max(1.0, min(left_reach, right_reach)):
        side = "right" if right_reach > left_reach else "left"
    return {
        "body_axis_x": round(body_axis, 1),
        "glow_x": "%d-%d" % (gx0, gx1),
        "glow_w": int(glow_w),
        "glow_h": int(glow_h),
        "glow_extent_axis": "vertical" if glow_h > glow_w else "horizontal",
        "glow_px": int(size),
        "left_reach": round(left_reach, 1),
        "right_reach": round(right_reach, 1),
        "fig_h": int(fig_h),
        "mask": mask_kind,
        "fig_w": int(fig_w),
        "side": side,
        "refused": None if side else "blade glow reaches %.1f px left and %.1f px right of the body axis, under the %.1fx ratio" % (left_reach, right_reach, REACH_RATIO),
    }


ALL_FAMILIES = ["doom_axe", "shadow_blade", "soul_reaper", "twin_fangs", "twinblade", "void_spear",
                "war_claws", "war_hammer"]

# A family can also have no side for a reason of its own, and then the run should say that reason rather than the
# symmetric-weapon one: war_claws' reference sheet is the gauntlet alone with no figure on it, so no arm is stated
# anywhere, and the block gives the claw row image-relative instead of an arm.
NO_SIDE_BECAUSE = {
    "war_claws": "no declared side: w_war_claws.jpg is the gauntlet alone with no figure, so no arm is stated, "
                 "and the two accepted masters disagree with each other (soul_reaper right, void_spear left). "
                 "The block states the claw row image-relative instead: three long claws on the left of the row, "
                 "hooked claw on the right.",
    "shadow_blade": "no declared side: w_shadow_blade.jpg is the blade alone on its own axis and mirrors onto "
                    "itself at a score of 0.969, so there is no side of it for a drawing to get wrong",
}
NO_SIDE = ("no declared side: the weapon is symmetric about the body axis, or one carried in each hand, or "
           "two mirror-image heads, so a drawing of it cannot be mirrored")


def repo_root():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.abspath(os.path.join(here, "..", ".."))


def masters_for(fam):
    """Every master on disk for a family, from both places one lives, sorted by path.

    Two populations, and leaving either out makes the family line lie. An accepted master is copied into
    NERO/weapons/<fam>/master_<fam>*.png; a draw under review sits in
    NERO/raws/<fam>/MASTER/<attempt>/01_raw_rgba.png until a person accepts it. This read only the first,
    so a family whose newest draw measured on the declared side still reported MIRRORED from its older
    masters: a red line that was stale rather than true, which is how a gate stops being read. Paths are
    returned, not names, because two attempts can both be called 01_raw_rgba.png.
    """
    import glob
    root = repo_root()
    out = glob.glob(os.path.join(root, "NERO", "weapons", fam, "master_%s*.png" % fam))
    out += glob.glob(os.path.join(root, "NERO", "raws", fam, "MASTER", "*", "01_raw_rgba.png"))
    return sorted(out)


def gate_all(quiet=False):
    """Every family's handedness, as the gate run reports it.

    Four outcomes, and only one of them is a failure. SKIP is a family with no declared side: there is
    nothing a mirrored drawing could break. UNTESTABLE is a family that declares a side but has no frame
    the measure can read, and it is reported with the reason rather than counted as a pass, because a
    check that cannot run is not a check that passed.
    """
    rows = []
    for fam in ALL_FAMILIES:
        declared = WM.blade_side(fam)
        if declared is None:
            rows.append({"family": fam, "status": "SKIP", "declared": None,
                         "detail": NO_SIDE_BECAUSE.get(fam, NO_SIDE), "frames": {}})
            continue
        paths = masters_for(fam)
        if not paths:
            rows.append({"family": fam, "status": "UNTESTABLE", "declared": declared,
                         "detail": "no master on disk to measure", "frames": {}})
            continue
        frames, refused = {}, []
        for path in paths:
            m = measure(path, fam)
            name = os.path.relpath(path, repo_root())
            frames[name] = m
            if m["refused"]:
                refused.append("%s: %s" % (name, m["refused"]))
        # The family line follows the newest master on disk, because that is the drawing the family is
        # being judged on now. An older master that measures the other way is named in the same line
        # rather than allowed to colour the verdict: it is history, and a delivered row is never
        # retro-failed for a limit that moved after it.
        # It follows the newest master this measure can READ, because a master it cannot read is neither a
        # pass nor a fail, and it must not hide a newer drawing that can be judged. doom_axe's accepted
        # master is that case: its crescent is dark steel with gold cracks and no pale band, so the chord
        # measure finds a 19 px crescent there and refuses. A refused frame is named in the line as
        # unreadable rather than counted either way.
        readable = [q for q in paths if not frames[os.path.relpath(q, repo_root())]["refused"]]
        newest = max(readable or paths, key=os.path.getmtime)
        nkey = os.path.relpath(newest, repo_root())
        nm = frames[nkey]
        others_bad = [k for k, m in frames.items() if k != nkey and not m["refused"] and m["side"] != declared]
        others_ok = [k for k, m in frames.items() if k != nkey and not m["refused"] and m["side"] == declared]
        tail = ""
        if others_bad:
            tail += "; older master(s) still measure off the %s and are not rebuilt: %s" % (
                declared, ", ".join(others_bad))
        if others_ok:
            tail += "; older master(s) also on the %s: %d" % (declared, len(others_ok))
        unreadable = [k for k, m in frames.items() if k != nkey and m["refused"]]
        if unreadable:
            tail += "; this measure cannot read %s, so it neither passes nor fails there: %s" % (
                ", ".join(unreadable), "; ".join(frames[k]["refused"] for k in unreadable))
        if nm["refused"]:
            rows.append({"family": fam, "status": "UNTESTABLE", "declared": declared,
                         "detail": "the newest master cannot be measured (%s): %s%s"
                                   % (nkey, nm["refused"], tail), "frames": frames, "newest": nkey})
        elif nm["side"] != declared:
            rows.append({"family": fam, "status": "MIRRORED", "declared": declared,
                         "detail": "newest master %s measures on the %s and the declaration says the %s%s"
                                   % (nkey, nm["side"], declared, tail),
                         "frames": frames, "newest": nkey})
        else:
            rows.append({"family": fam, "status": "PASS", "declared": declared,
                         "detail": "newest master %s measures on the %s, which is the declared side%s"
                                   % (nkey, declared, tail),
                         "frames": frames, "newest": nkey})
    if not quiet:
        for r in rows:
            print("%-10s %-12s %s" % (r["status"], r["family"], r["detail"]))
        counts = {}
        for r in rows:
            counts[r["status"]] = counts.get(r["status"], 0) + 1
        print("handedness: " + ", ".join("%s %d" % (k, counts[k]) for k in sorted(counts)))
    return rows


def main(argv):
    if argv == ["--all"]:
        rows = gate_all()
        return 1 if any(r["status"] == "MIRRORED" for r in rows) else 0
    if not argv:
        print("give at least one master to test, or --all for every family")
        return 2
    fam = os.environ.get("NERO_FAMILY")
    if not fam:
        print("set NERO_FAMILY to the family whose declared side you are testing")
        return 2
    declared = WM.blade_side(fam)
    if declared is None:
        print("family %s declares no side, so handedness cannot be tested" % fam)
        return 2
    print("family %s: the declaration puts the weapon on the %s of the body axis" % (fam, declared))
    bad = 0
    for path in argv:
        m = measure(path, fam)
        name = os.path.basename(path)
        if m["refused"]:
            print("REFUSED  %-44s %s" % (name, m["refused"]))
            bad += 1
            continue
        ok = m["side"] == declared
        bad += 0 if ok else 1
        print("%-8s %-44s body axis x %6.1f  blade glow x %s (%3d px wide, %5d px)  reach left %5.1f right %5.1f  -> blade %s"
              % ("PASS" if ok else "MIRRORED", name, m["body_axis_x"], m["glow_x"], m["glow_w"],
                 m["glow_px"], m["left_reach"], m["right_reach"], m["side"]))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
