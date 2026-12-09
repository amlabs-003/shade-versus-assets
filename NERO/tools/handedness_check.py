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
3. Blade glow = the largest saturated-red component (R - max(G,B) > 70, closed 5x5) whose bounding box is at
   least 200 px wide and whose centroid sits above the figure's mid-height. The blade's cutting edge is the
   only red feature that wide; the socket star and the counter-blade tips are compact. The band is not cut
   tight around the head: a tight cut splits the arc and the halves stop being comparable.
4. Side = the side the glow reaches further on: left reach = axis - glow x start, right reach = glow x stop -
   axis. A crescent blade is a long arm out to a tip, so its sweep side reaches far further than the socket
   side does. The centroid is not used: on an arc that spans the head it lands near the axis and calls
   nothing.

Refusals, because a silent number is worse than none:
  - no figure mask, or a figure under 300 px tall;
  - no red component 200 px wide in the upper band (glow missing or merged into something else);
  - the two reaches are within a factor of 1.3 of each other: the blade is not clearly on one side.

Usage
    NERO_FAMILY=soul_reaper python3 NERO/tools/handedness_check.py FILE [FILE ...]

Exit 0 when every file passes, 1 when any file is mirrored or refused.
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weapon_model as WM

INK_MAX = 245
RED_MIN = 70
MIN_BLADE_W = 200
MIN_FIG_H = 300
REACH_RATIO = 1.3


def measure(path):
    rgba = np.array(Image.open(path).convert("RGBA")).astype(int)
    a = rgba[:, :, :3]
    h, w = a.shape[:2]
    opaque = np.ones((h, w), bool) if (rgba[:, :, 3] == 255).all() else rgba[:, :, 3] > 10
    ink = (a.min(axis=2) < INK_MAX) & opaque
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
    body = fig.copy()
    body[: y1 - int(0.55 * fig_h), :] = False
    body_axis = float(np.nonzero(body)[1].mean())

    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    red = (R - np.maximum(G, B)) > RED_MIN
    red = ndimage.binary_closing(red, np.ones((5, 5)))
    mid_y = y0 + 0.5 * fig_h
    rlab, rn = ndimage.label(red)
    best = None
    for i, sl in enumerate(ndimage.find_objects(rlab), 1):
        if sl is None:
            continue
        bw = sl[1].stop - sl[1].start
        if bw < MIN_BLADE_W:
            continue
        comp = rlab[sl] == i
        size = int(comp.sum())
        comp_y = sl[0].start + float(np.nonzero(comp)[0].mean())
        if comp_y > mid_y:
            continue
        if best is None or size > best[0]:
            best = (size, sl[1].start, sl[1].stop, bw)
    if best is None:
        return {"refused": "no red blade glow %d px wide or wider above the figure's mid-height" % MIN_BLADE_W}
    size, gx0, gx1, glow_w = best
    left_reach = body_axis - gx0
    right_reach = gx1 - body_axis
    fig_w = xs.max() - xs.min()
    side = None
    if max(left_reach, right_reach) >= REACH_RATIO * max(1.0, min(left_reach, right_reach)):
        side = "right" if right_reach > left_reach else "left"
    return {
        "body_axis_x": round(body_axis, 1),
        "glow_x": "%d-%d" % (gx0, gx1),
        "glow_w": glow_w,
        "glow_px": size,
        "left_reach": round(left_reach, 1),
        "right_reach": round(right_reach, 1),
        "fig_h": fig_h,
        "fig_w": fig_w,
        "side": side,
        "refused": None if side else "blade glow reaches %.1f px left and %.1f px right of the body axis, under the %.1fx ratio" % (left_reach, right_reach, REACH_RATIO),
    }


def main(argv):
    if not argv:
        print("give at least one master to test")
        return 2
    fam = os.environ.get("NERO_FAMILY")
    if not fam:
        print("set NERO_FAMILY to the family whose declared side you are testing")
        return 2
    declared = WM.blade_side(fam)
    if declared is None:
        print("family %s declares no side, so handedness cannot be tested" % fam)
        return 2
    print("family %s: block declares the blade on the %s" % (fam, declared))
    bad = 0
    for path in argv:
        m = measure(path)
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
