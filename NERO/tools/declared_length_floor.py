#!/usr/bin/env python3
"""What is the noise floor of the declared-angle length measure, and does the wrong anchoring still fail?

The measure is `declared_length(frame, hand, angle)`: grip to the outermost ink projected onto the row's own declared
blade angle. On a composed row it is a distance compared with itself under a rigid transform, so it can only move with the
raster. This proves how far, in both directions:

  RIGHT anchoring, the bar's own angle. A rigid rotation of a known bar cannot change its length, so any spread here is
  the measure's floor: rasterisation at the row's scale, and nothing else.

  WRONG anchoring, an angle off by e degrees or the page axis. Projected onto an axis wrong by e degrees, the same bar
  reads cos(e) of its length, which is the same both-ways test the haft measure met: flat where the anchoring is right and
  visibly failing where it is wrong.

A bar of known length is drawn, rotated, downsampled to a row scale and measured. No locator, no window, no drawing.

    python3 NERO/tools/declared_length_floor.py [--length 300] [--width 24] [--step 10]
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weapon_gate as WG

SS = 4          # supersample, then downsample to get the resampling a composer puts on a row
CANVAS = 1400


def bar(length, width, angle_deg, scale=1.0):
    """A bar of the given length whose grip (the centre of its base edge) is at the canvas centre."""
    c = CANVAS * SS
    im = Image.new("L", (c, c), 0)
    d = ImageDraw.Draw(im)
    th = np.radians(float(angle_deg))
    u = np.array([np.sin(th), np.cos(th)])
    p = np.array([np.cos(th), -np.sin(th)])
    g = np.array([c / 2.0, c / 2.0])
    L, w = length * SS, width * SS / 2.0
    pts = [g - p * w, g + p * w, g + u * L + p * w, g + u * L - p * w]
    d.polygon([tuple(v) for v in pts], fill=255)
    side = int(round(c * scale))
    im = im.resize((side, side), Image.LANCZOS)
    a = np.asarray(im).astype(np.uint8)
    frame = np.zeros((side, side, 4), dtype=np.uint8)
    frame[:, :, 3] = a
    return frame, (side / 2.0, side / 2.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--length", type=float, default=300.0)
    ap.add_argument("--width", type=float, default=24.0)
    ap.add_argument("--step", type=float, default=10.0)
    ap.add_argument("--scale", type=float, default=1.0)
    a = ap.parse_args()
    print("bar of known length %.1f px, width %.1f, scale %.3f, measure %s" %
          (a.length, a.width, a.scale, "declared_length"))
    print("%7s %12s %9s | %12s %9s | %12s %9s" %
          ("angle", "own axis", "dev", "axis +10", "dev", "page axis", "dev"))
    own, wrong, page = [], [], []
    for ang in np.arange(0.0, 360.0, a.step):
        f, g = bar(a.length, a.width, ang, a.scale / SS)
        L_true = a.length * a.scale
        d_own = WG.declared_length(f, g, ang)
        d_10 = WG.declared_length(f, g, ang + 10.0)
        d_pg = WG.declared_length(f, g, 0.0)
        own.append(d_own / L_true - 1.0)
        wrong.append(d_10 / L_true - 1.0)
        page.append(d_pg / L_true - 1.0)
        print("%7.1f %12.2f %8.2f%% | %12.2f %8.2f%% | %12.2f %8.2f%%" %
              (ang, d_own, 100 * own[-1], d_10, 100 * wrong[-1], d_pg, 100 * page[-1]))
    own, wrong, page = np.array(own), np.array(wrong), np.array(page)
    print()
    print("own axis   : %+.3f%% to %+.3f%%, spread %.3f pp, |max| %.3f%%  <- the floor" %
          (100 * own.min(), 100 * own.max(), 100 * (own.max() - own.min()), 100 * np.abs(own).max()))
    print("axis +10   : %+.3f%% to %+.3f%%, spread %.3f pp, |max| %.3f%%" %
          (100 * wrong.min(), 100 * wrong.max(), 100 * (wrong.max() - wrong.min()), 100 * np.abs(wrong).max()))
    print("page axis  : %+.3f%% to %+.3f%%, spread %.3f pp, |max| %.3f%%" %
          (100 * page.min(), 100 * page.max(), 100 * (page.max() - page.min()), 100 * np.abs(page).max()))
    ok = np.abs(own).max() < 0.005 and np.abs(wrong).max() > 0.010 and np.abs(page).max() > 0.010
    print()
    print("VERDICT: %s - right anchoring inside half a percent (%s), wrong anchoring visibly outside it (%s, %s)" %
          ("PASS" if ok else "FAIL", "%.3f%%" % (100 * np.abs(own).max()),
           "%.3f%%" % (100 * np.abs(wrong).max()), "%.3f%%" % (100 * np.abs(page).max())))


if __name__ == "__main__":
    main()
