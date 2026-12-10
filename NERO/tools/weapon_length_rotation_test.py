#!/usr/bin/env python3
"""Is the blade length measure rotation-invariant? Rotate a blade of known length and watch the number.

The derivation that puts a weapon on a row is a pure rotation about the grip, and a rotation preserves length exactly. So
if a delivered blade measures 16 percent short of its own master, either the derivation scales (it does not) or the measure
is not rotation-invariant.

`head_geometry` projects the mask onto the haft axis it is given. Projected onto the TRUE axis, a rotation cannot change
the length. Projected onto an axis that is wrong by e degrees, it measures cos(e) of the length - so a 30 degree axis error
reads as a 13 percent shortfall, which is the range the delivered set shows.

This script separates the two with a synthetic blade of known length, so the answer does not depend on a locator that fires
on part of what it is handed:

    python3 NERO/tools/weapon_length_rotation_test.py [--length 400] [--width 40] [--step 15]

Column "true axis" uses the angle the blade was drawn at. Column "error 10" uses an axis 10 degrees off, to show the size
of the effect. Flat in the first column and cosine in the second is the whole answer.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weapon_gate as WG


def blade(length, width):
    a = np.zeros((length + 80, length + 80, 4), np.uint8)
    cy, cx = a.shape[0] // 2, a.shape[1] // 2
    a[cy - width // 2:cy + width // 2, cx - length // 2:cx + length // 2] = (220, 220, 220, 255)
    return a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--length", type=int, default=400)
    ap.add_argument("--width", type=int, default=40)
    ap.add_argument("--step", type=int, default=15)
    args = ap.parse_args()

    base = blade(args.length, args.width)
    img = Image.fromarray(base)
    print("synthetic blade %d px long, %d px wide, rotated about its centre\n" % (args.length, args.width))
    print("%6s %12s %8s %14s %8s" % ("angle", "true_axis_px", "ratio", "axis_off_10_px", "ratio"))
    for deg in range(0, 181, args.step):
        rot = np.array(img.rotate(deg, resample=Image.BICUBIC, center=(base.shape[1] // 2, base.shape[0] // 2)))
        mask = rot[:, :, 3] > 8
        # PIL rotates counter-clockwise in screen coordinates, and screen y grows downward, so the blade's axis in image
        # coordinates is -deg. Passing +deg measured an axis error of 2*deg and read cos(60) = 0.53 at 30 degrees, which
        # is exactly the sign mistake this test exists to catch in the measure.
        g_true = WG.head_geometry(mask, float(-deg))
        g_off = WG.head_geometry(mask, float(-deg + 10))
        print("%6d %12.1f %8.3f %14.1f %8.3f"
              % (deg, g_true["length"], g_true["length"] / args.length,
                 g_off["length"], g_off["length"] / args.length))

    # the whole answer, stated as numbers rather than as a table to read
    print("\ncos(10 degrees) = %.4f, so a 10 degree axis error should read as a %.1f percent shortfall"
          % (np.cos(np.radians(10)), 100 * (1 - np.cos(np.radians(10)))))
    print("cos(30 degrees) = %.4f, so a 30 degree axis error should read as a %.1f percent shortfall"
          % (np.cos(np.radians(30)), 100 * (1 - np.cos(np.radians(30)))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
