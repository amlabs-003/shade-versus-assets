#!/usr/bin/env python3
"""Measure the figure on a drawn frame and say whether it is the same build as the canonical character.

Why this exists
---------------
The character was specified by a paragraph of adjectives, and on 2026-12-09 that paragraph produced three
different builds across three block tests of one family. A paragraph cannot pin a build, so the build is
measured: head width, head height, waist span and leg length, each as a ratio of body height, compared
with the ratios measured on the canonical image.

Coordinate space: every measurement is taken on the frame as drawn, in its own pixels, after the frame's
alpha is read. band_motion.body_mask supplies the figure mask, and on this art it does not separate the
weapon from the figure: measured on five approved masters on 2026-12-09 it removed 0.7 to 1.5 percent of
the opaque pixels, so the weapon stays inside the mask and its silhouette counts toward every row this
measure reads. That is one more reason the ratios are a screen and not a verdict, and it is why a raised
weapon head can move the head-width row. Nothing here converts between frame sizes, and a frame of any
size is measured in its own space and compared as ratios.

What this measure can and cannot see
------------------------------------
Head width, head height, waist span and leg length separate a changed build from a changed pose only
partly: a three-quarter turn narrows the shoulders and a raised arm moves the waist minimum. The ratios
are therefore a screen, not a verdict, and the history file records every run so a tolerance that turns
out to be too tight is visible rather than silent. A frame that fails this screen is worth looking at by
eye; a frame that passes is not thereby certified.
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import band_motion as BM
import nero_data as D
import imgload

REPO = os.path.dirname(os.path.dirname(HERE))
BASELINE = os.path.join(REPO, "NERO", "docs", "character_drift_baseline.json")
HISTORY = os.path.join(REPO, "NERO", "docs", "character_drift_history.csv")

KEYS = ("head_width", "head_height", "waist_span", "leg_length")


def measure(path, family):
    """The four ratios for one frame, in that frame's own pixel space."""
    a = imgload.open_rgba(path)
    # A form sheet carries no weapon by definition, so the finder is not asked and the figure is the body.
    # Asked anyway, it answers on a weaponless sheet too: on the placed front sheet it removed a 44 px sliver
    # of hair and reported "weapon removed", which is a false claim in the record even when it moves no
    # ratio. A weapon family goes to the finder, and a finder that fails is a refusal, not a fallback.
    if family in {f["id"] for f in D.FORMS}:
        mask = a[:, :, 3] >= BM.ALPHA_MIN
        how = "form sheet: no weapon by definition, the body mask is the figure mask"
    else:
        mask, how = BM.body_mask(a, family=family)
        # Even a finder that says it removed the weapon is not trusted to have left the body. On the one
        # weapon frame that can be measured today, shadow_blade JUMP with its alpha rebuilt from its ink,
        # the finder reports "weapon removed" and the mask it leaves has a head 0.033 of its own height and
        # its own full figure height, so what it removed was the head and not the blade. A number from that
        # mask is a confident wrong measurement, so no weapon frame gets a drift number until a finder mask
        # has been shown to be the body: head and shoulder rows matching the drawing, recorded as evidence.
        raise SystemExit("character_drift: %s\n  %s\n  no drift number is reported for a weapon frame: the "
                         "weapon finder is not yet shown to leave the body, see the note in NERO/docs/"
                         "character_block.md" % (path, how))
    # The gate does not report a number it cannot stand behind. If the weapon could not be separated the
    # mask is the figure with the weapon in it, and a drift number taken from that is a measurement of a
    # figure the gate did not measure. Refusing is worth more than a confident wrong number: the caller
    # gets the reason and no ratios.
    if how.startswith("weapon finder refused"):
        raise SystemExit("character_drift: %s\n  %s\n  no drift number is reported: the body mask is the "
                         "figure mask and the weapon, if any, is still in it" % (path, how))
    ys, xs = np.where(mask)
    if len(ys) == 0:
        raise SystemExit("character_drift: empty body mask on %s" % path)
    top, bot = int(ys.min()), int(ys.max())
    h = bot - top
    if h < 100:
        raise SystemExit("character_drift: body is %d px tall on %s, too short to measure" % (h, path))

    def widest_run(y):
        best = cur = 0
        for v in mask[y]:
            if v:
                cur += 1
                if cur > best:
                    best = cur
            else:
                cur = 0
        return best

    rows = [widest_run(y) for y in range(top, bot + 1)]
    head_w = max(rows[: max(6, int(0.12 * h))])
    shoulder_row = next((i for i, r in enumerate(rows) if i > int(0.06 * h) and r >= 1.6 * head_w),
                        int(0.15 * h))
    band = [(r, i) for i, r in enumerate(rows) if int(0.40 * h) <= i < int(0.52 * h) and r > 10]
    waist, waist_row = min(band) if band else (0, int(0.46 * h))
    return dict(head_width=round(head_w / h, 3),
                head_height=round(shoulder_row / h, 3),
                waist_span=round(waist / h, 3),
                leg_length=round((bot - (top + waist_row)) / h, 3),
                body_height_px=h, mask_how=how)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", action="append", required=True, metavar="FAMILY:PATH")
    ap.add_argument("--baseline", default=BASELINE)
    ap.add_argument("--tolerance", type=float, default=None)
    ap.add_argument("--record", action="store_true", help="append this run to the history csv")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    base = json.load(open(args.baseline))
    tol = args.tolerance if args.tolerance is not None else base["tolerance"]
    results, bad = [], 0
    for spec in args.frame:
        if ":" not in spec:
            raise SystemExit("character_drift: --frame wants FAMILY:PATH, got %r" % spec)
        family, path = spec.split(":", 1)
        got = measure(path, family)
        fails = []
        for k in KEYS:
            want = base["ratios"][k]
            rel = (got[k] - want) / want
            if abs(rel) > tol:
                fails.append(dict(measure=k, want=want, got=got[k], rel=round(rel, 3)))
        results.append(dict(frame=path, family=family, ratios=got, fails=fails))
        if fails:
            bad += 1

    if args.record:
        new = not os.path.exists(HISTORY)
        with open(HISTORY, "a") as fh:
            if new:
                fh.write("frame,family,head_width,head_height,waist_span,leg_length,fails\n")
            for r in results:
                g = r["ratios"]
                fh.write("%s,%s,%s,%s,%s,%s,%d\n" % (r["frame"], r["family"], g["head_width"],
                                                     g["head_height"], g["waist_span"],
                                                     g["leg_length"], len(r["fails"])))

    if args.json:
        print(json.dumps(dict(baseline=base, tolerance=tol, results=results), indent=2))
    else:
        print("baseline %s, tolerance %.0f%%" % (os.path.basename(args.baseline), tol * 100))
        for r in results:
            g = r["ratios"]
            print("%-52s head w %.3f h %.3f waist %.3f leg %.3f  %s"
                  % (os.path.basename(r["frame"]), g["head_width"], g["head_height"],
                     g["waist_span"], g["leg_length"],
                     "PASS" if not r["fails"] else "FAIL " + ", ".join(
                         "%s %.3f vs %.3f" % (f["measure"], f["got"], f["want"]) for f in r["fails"])))
    return 0 if bad == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
