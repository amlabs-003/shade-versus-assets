"""Prove the haft's thin-structure threshold both ways, on bars of known width, before any row reads it.

The claim being tested: a half-width threshold written as a fixed number of pixels is a length of the page, so the same
threshold selects a different physical part on every family. The test draws a haft of known width at 1:1 and at 1.41509:1
(its half-width is 19 px at the second scale), and asks the instrument two questions at each scale:

  old  - the threshold as it stood, a flat 16 px whatever the scale
  new  - the threshold multiplied by the row's own scale

What the two directions must show:
  * at 1:1 both readings are identical, so the change is a no-op where the number was originally chosen;
  * at 1.41509:1 the old threshold excludes the haft's own core, so the haft is not found (or is found at the wrong
    thickness) and the new one finds it. A test that only showed the new reading would not show the old one was wrong.

Run: python3 NERO/tools/haft_scale_test.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import head_box as H  # noqa: E402


def bar(width_px, length_px=520, angle_deg=0.0, hand_px=60):
    """A haft of known width with a hand blob at one end, on a transparent field."""
    n = length_px + 200
    a = np.zeros((n, n, 4), dtype=np.uint8)
    c = n // 2
    th = np.radians(angle_deg)
    ux, uy = np.cos(th), np.sin(th)
    px, py = -uy, ux
    yy, xx = np.mgrid[0:n, 0:n]
    dx, dy = xx - c, yy - c
    along = dx * ux + dy * uy
    across = dx * px + dy * py
    body = (np.abs(across) <= width_px / 2.0) & (along >= -length_px / 2) & (along <= length_px / 2)
    a[body] = (170, 180, 200, 255)
    hand = (dx ** 2 + dy ** 2) <= (hand_px / 2.0) ** 2
    a[hand] = (210, 170, 150, 255)
    return a, (c - ux * length_px / 2.0, c - uy * length_px / 2.0)


def reading(a, hand_pt, scale, fixed=None):
    """The haft width this instrument reports, with the threshold either flat (fixed) or scaled."""
    saved = H.HAFT_HALF_MAX
    try:
        if fixed is not None:
            H.HAFT_HALF_MAX = fixed
        f = H.find(a, prefer="blade")
        if not f or not f.get("box"):
            return None
        hf = H.haft(a, f, mask=H._mask(a), scale=scale)
        return None if not hf else round(float(hf.get("width") or 0.0), 2)
    finally:
        H.HAFT_HALF_MAX = saved


def main():
    master_w = 38.0
    rows = []
    for scale in (1.0, 1.41509, 0.74519):
        w = master_w * scale
        a, hand_pt = bar(w, angle_deg=17.0)
        old = reading(a, hand_pt, scale, fixed=16)
        new = reading(a, hand_pt, scale)
        rows.append((scale, w, old, new))
        print("scale %.5f  haft %.1f px on the page (%.1f master)  old %s  new %s"
              % (scale, w, master_w, old, new))
    ok_flat = abs((rows[0][2] or -1) - (rows[0][3] or -2)) < 0.01
    wide = rows[1]
    ok_wide = wide[2] is None and wide[3] is not None and abs(wide[3] - wide[1]) / wide[1] < 0.25
    narrow = rows[2]
    ok_narrow = narrow[2] is not None and narrow[3] is not None and abs(narrow[2] - narrow[3]) < 0.01
    print()
    print("at 1:1 the two readings are identical: %s" % ("PASS" if ok_flat else "FAIL"))
    print("at 1.41509:1 the flat threshold loses the haft and the scaled one finds it within 25 percent: %s"
          % ("PASS" if ok_wide else "FAIL"))
    print("at 0.74519:1 both thresholds still find it, so the fix does not disturb the family it was chosen on: %s"
          % ("PASS" if ok_narrow else "FAIL"))
    return 0 if (ok_flat and ok_wide and ok_narrow) else 1


if __name__ == "__main__":
    sys.exit(main())
