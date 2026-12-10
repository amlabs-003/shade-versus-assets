#!/usr/bin/env python3
"""band_motion's contact band measures the weapon instead of the foot, proved in two cases.

The band is built from the frame's own lowest ink (rows.max()) rather than from the declared ground, so on a row whose
blade hangs below the soles the band lands on the blade tip and support_x reports the weapon's column as the body's
ground reference. This script builds the case from a delivered grounded frame: the same frame as delivered, and the
same frame with a 153 px blade added below the soles, which is the WALK row's measured hang.

    python3 NERO/tools/band_ground_demo.py

It exits 0 while the fault is open and prints KNOWN OPEN, so it can be run beside the self-test without turning the
self-test red for a fault that is recorded rather than fixed. It exits 1 only if the anchored behaviour appears.
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import band_motion as BM
import limb_spec as L

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(N, "anim", "doom_axe", "anim_doom_axe_IDLE_6x1024_v01.png")
BASELINE_1024 = 968
HANG = 153          # the WALK row's measured blade hang below the soles
MOVE_TOL = 10.0     # px: a ground reference that moves further than this is measuring something else


def cell(path, i=0):
    im = Image.open(path).convert("RGBA")
    f = im.size[1]
    return np.array(im.crop((i * f, 0, (i + 1) * f, f)))


def main():
    a = cell(SRC)
    ys = np.where((a[:, :, 3] > 8).any(axis=1))[0]
    low = int(ys.max())
    delivered = BM.support_x(a[:, :, 3])

    b = a.copy()
    x = int(a.shape[1] * 0.60)
    b[low:low + HANG, x - 2:x + 2] = (200, 60, 60, 255)
    with_blade = BM.support_x(b[:, :, 3])

    print("source %s, cell 0" % os.path.basename(SRC))
    print("  lowest ink row %d, declared baseline %d, offset %d" % (low, BASELINE_1024, low - BASELINE_1024))
    print("  support_x as delivered                     %.1f" % delivered)
    print("  support_x with a %d px blade at x=%d      %.1f" % (HANG, x, with_blade))
    moved = abs(with_blade - delivered)
    print("  moved %.1f px (tolerance %.0f)" % (moved, MOVE_TOL))
    if moved <= MOVE_TOL:
        print("\nanchored: the blade does not move the body's ground reference")
        return 1
    print("\nKNOWN OPEN: the blade below the soles is the ground reference. The band is built from rows.max() rather "
          "than the declared ground; the fix is to anchor it to row_cell's ground and report which reference it used.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
