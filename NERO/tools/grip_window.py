"""Find the run of bare shaft below the hand, with the collar's start MEASURED rather than assumed.

Why
---
The grip window used to start at the grip point and run a fixed span, which on a winged or collared weapon walks into
the collar and measures the collar's width as the haft's. The ruling was to declare the span short and place it entirely
on bare shaft, below where the collar begins - and the collar's start has to be measured off the drawing, not assumed
from a pixel count.

Method
------
Walk the alpha cross-section along the row's own declared blade angle, station by station, away from the blade. The
first stations are the shaft: the plateau is the median of the stations from 2 to 6, and its spread is the shaft's own
noise. The collar begins at the first station whose width exceeds the plateau by COLLAR_RISE - a widening that a player
would see as a change of part, declared as 25 percent for that reason and not from the spread of the population.

The window is then the longest run of stations, from station 1 up to but not including the collar's start, over which
every station is within PLATEAU_TOL of the plateau. It must be a SINGLE plateau from edge to edge: a window that contains
a step, a notch or a second structure is refused loudly rather than measured, because a median across two structures is
a number about neither of them.

Run: python3 NERO/tools/grip_window.py --image <png> --grip x,y --angle <deg>
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import head_box as HB  # noqa: E402

COLLAR_RISE = 0.25     # a widening past the shaft's own width that reads as a different part
PLATEAU_TOL = 0.15     # a station inside the window that is this far off the plateau is not the same part
MIN_WINDOW = 6         # stations: below this there is not enough run to be a window


class Refuse(Exception):
    pass


def profile(a, grip, angle_deg, hi=160, step=1):
    pr = HB.grip_profile_alpha(a, tuple(grip), float(angle_deg), lo=1, hi=hi, step=step)
    return [(s, w) for s, w in pr]


def window(pr):
    got = [(s, w) for s, w in pr if w is not None]
    if len(got) < MIN_WINDOW + 6:
        raise Refuse("profile too short: %d stations with ink" % len(got))
    shaft = [w for s, w in got if 2 <= s <= 6]
    if len(shaft) < 3:
        raise Refuse("no shaft stations below the hand")
    plateau = float(np.median(shaft))
    collar = None
    for s, w in got:
        if s < 7:
            continue
        if w > plateau * (1.0 + COLLAR_RISE):
            collar = s
            break
    if collar is None:
        raise Refuse("no collar rise found within the walked stations: the collar's start is not measured, so no "
                     "window can be placed clear of it")
    run = []
    for s, w in got:
        if s >= collar:
            break
        if abs(w - plateau) <= plateau * PLATEAU_TOL:
            run.append((s, w))
        else:
            break
    if len(run) < MIN_WINDOW:
        raise Refuse("bare shaft run is %d stations before the collar at %d, shorter than %d"
                     % (len(run), collar, MIN_WINDOW))
    widths = np.array([w for _s, w in run], dtype=float)
    # the loud failure: one plateau from edge to edge, or no number
    inside = [w for _s, w in run]
    spread = (max(inside) - min(inside)) / float(np.median(inside))
    if spread > PLATEAU_TOL:
        raise Refuse("the window is not one plateau: stations %.0f to %.0f run %.1f to %.1f px, %.1f percent spread"
                     % (run[0][0], run[-1][0], min(inside), max(inside), 100 * spread))
    return dict(plateau=round(plateau, 2), collar_start=int(collar), window=[int(run[0][0]), int(run[-1][0])],
                stations=len(run), width=round(float(np.median(widths)), 2),
                spread_pct=round(100 * spread, 2), profile=[(int(s), None if w is None else round(w, 1)) for s, w in got])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--grip", required=True)
    ap.add_argument("--angle", type=float, required=True)
    ap.add_argument("--hi", type=int, default=160)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    a = np.array(Image.open(args.image).convert("RGBA"))
    gx, gy = [float(v) for v in args.grip.split(",")]
    pr = profile(a, (gx, gy), args.angle, hi=args.hi)
    try:
        w = window(pr)
    except Refuse as e:
        print("REFUSED: %s" % e)
        print("profile: " + " ".join("%d:%s" % (s, "-" if v is None else "%.1f" % v) for s, v in pr))
        return 2
    if args.json:
        print(json.dumps(w))
    else:
        print("shaft plateau %.2f px, collar starts at station %d, window stations %d-%d (%d stations), "
              "width %.2f px, spread %.2f percent" % (w["plateau"], w["collar_start"], w["window"][0], w["window"][1],
                                                      w["stations"], w["width"], w["spread_pct"]))
        print("profile: " + " ".join("%d:%s" % (s, "-" if v is None else "%.1f" % v) for s, v in w["profile"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
