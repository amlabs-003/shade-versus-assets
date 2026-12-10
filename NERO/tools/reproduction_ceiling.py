#!/usr/bin/env python3
"""What is the best score the reproduction measure can reach on a row that is right?

The band must not be calibrated on the rows it judges: if it is "the worst row minus a margin", the first row that composes
wrongly lowers the bar and the measure stays green while the tree gets worse. So the ceiling comes from a case whose answer
is known by construction.

The truth here is a row rendered the way the composer renders one: PIL affine, bicubic, the declared grip as a float. The
reading is the independent inverse map this measure uses, bilinear. Both are handed the same declaration, so the only
difference between truth and reconstruction is the two resamplers. That difference is the instrument's ceiling, and it is a
fact about resampling rather than a fact about our rows.

Run across the scales the families actually use and across the angles the rows use.

    python3 NERO/tools/reproduction_ceiling.py
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "NERO/tools"))
from reproduce_row import ALPHA_INK, component_at, rebuild  # noqa: E402


def composer_render(srcA, grip, angle_deg, scale, hand, CW, CH):
    """The composer's own forward placement: PIL affine, bicubic, one resample. Same coefficients as place()."""
    th = math.radians(angle_deg)
    c, s = math.cos(th), math.sin(th)
    hx, hy = hand
    a, b = c / scale, -s / scale
    d, e = s / scale, c / scale
    cc = grip[0] - (c * hx - s * hy) / scale
    f = grip[1] - (s * hx + c * hy) / scale
    im = Image.fromarray(np.dstack([srcA, srcA]).astype(np.uint8), "LA")
    out = im.transform((CW, CH), Image.AFFINE, (a, b, cc, d, e, f), resample=Image.BICUBIC)
    return np.asarray(out)[:, :, 1]


def main():
    side = json.load(open(os.path.join(ROOT, "NERO/weapons/twin_fangs/rows/row_IDLE_right.provenance.json")))
    sp = np.asarray(Image.open(os.path.join(ROOT, side["sprite"]["path"])).convert("RGBA"))
    grip = tuple(float(v) for v in side["hand"]["declared_point_px"])
    comp = component_at(sp, grip)
    srcA = np.where(comp, sp[:, :, 3], 0).astype(np.float64)
    CW, CH = int(side["cell_w"]), int(side["cell_h"])
    print("sprite component %d px, cell %dx%d, grip %s" % (int(comp.sum()), CW, CH, grip))
    scales = [0.39062, 0.74519, 0.91463, 1.15385, 1.41509]
    angles = [-30, -15, -6, 0, 6, 15, 30]
    print("%8s | %s" % ("scale", "  ".join("%5d" % a for a in angles)))
    worst = (1.0, None)
    for sc in scales:
        row = []
        for ang in angles:
            hand = (CW / 2.0, CH / 2.0)
            truth = composer_render(srcA, grip, ang, sc, hand, CW, CH) >= ALPHA_INK
            recon = rebuild(srcA, grip, sc, ang, hand, CW, CH)
            u = (truth | recon).sum()
            iou = float((truth & recon).sum() / u) if u else 0.0
            row.append(iou)
            if iou < worst[0]:
                worst = (iou, (sc, ang))
        print("%8.5f | %s" % (sc, "  ".join("%.3f" % v for v in row)))
    print()
    print("ceiling over %d combinations: worst %.4f at scale %.5f angle %d; best %.4f"
          % (len(scales) * len(angles), worst[0], worst[1][0], worst[1][1], max(row)))


if __name__ == "__main__":
    main()
