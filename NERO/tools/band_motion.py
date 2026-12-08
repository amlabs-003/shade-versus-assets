#!/usr/bin/env python3
"""Where the figure is, per horizontal band, per frame of a strip.

The gate for row motion. It replaces the weapon-head locator, which only works where the
weapon head is a large saturated glow and reads armour rim light on the dark-blade families.

Bands are fractions of the FIGURE BOX, never absolute rows, so the same measure works on a
1024 frame, a 1254 raw or a scaled strip:

    head      0.00 - 0.10 of the box height
    shoulder  0.10 - 0.21
    torso     0.21 - 0.39
    hips      0.39 - 0.55   <- primary band
    legs      0.55 - 1.00

The figure box is the bounding box of every pixel whose alpha is over ALPHA_MIN.

Centroid, per band and per frame: the alpha-weighted mean column,

    x = sum(alpha[y, x] * x) / sum(alpha[y, x])       alpha taken as its 0-255 value

so a solid pixel counts 255 times a nearly transparent one. Reported in frame pixels.

A band with less than MIN_WEIGHT of total alpha mass is reported as None (unavailable) rather
than as a centroid: a handful of fringe pixels is not a body part, and a centroid taken from
them moves for reasons that have nothing to do with the pose. A row with any band unavailable
is not gated on that band; the reader sees which band and why.

Cyclic rows have no separate loop-closure quantity. The wrap step, frame N to frame 1, is an
adjacent step and is measured against the same adjacent tolerance as every other step.

usage:  python3 NERO/tools/band_motion.py <strip.png> [frames]
"""
import sys

import numpy as np
from PIL import Image

ALPHA_MIN = 24
MIN_WEIGHT = 500.0
BAND_FRACTIONS = (
    ("head", 0.00, 0.10),
    ("shoulder", 0.10, 0.21),
    ("torso", 0.21, 0.39),
    ("hips", 0.39, 0.55),
    ("legs", 0.55, 1.00),
)
PRIMARY = "hips"


def figure_box(alpha):
    """(x0, y0, x1, y1) of every pixel over ALPHA_MIN, or None for an empty frame."""
    ys, xs = np.where(alpha > ALPHA_MIN)
    if not len(xs):
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def band_rows(box, frac):
    """The (y0, y1) rows of a band, from the figure box and the band's height fractions."""
    _, y0, _, y1 = box
    h = max(1, y1 - y0 + 1)
    return y0 + int(round(frac[0] * h)), y0 + int(round(frac[1] * h))


def centroid_x(alpha):
    """Alpha-weighted mean column, or None when the band carries less than MIN_WEIGHT."""
    w = alpha.astype(float)
    total = w.sum()
    if total < MIN_WEIGHT:
        return None
    return float((w.sum(axis=0) * np.arange(alpha.shape[1])).sum() / total)


def frame_series(frame):
    """{band: centroid x or None} for one frame (H x W x 4 array)."""
    alpha = frame[:, :, 3]
    box = figure_box(alpha)
    out = {}
    for name, lo, hi in BAND_FRACTIONS:
        if box is None:
            out[name] = None
            continue
        r0, r1 = band_rows(box, (lo, hi))
        out[name] = centroid_x(alpha[r0:max(r0 + 1, r1), :])
    return out


def strip_series(path, frames=None):
    """[{band: centroid x or None}] per frame of a horizontal strip."""
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im)
    n = frames or 1
    w = a.shape[1] // n
    return [frame_series(a[:, i * w:(i + 1) * w, :]) for i in range(n)]


def stats(series):
    """Loop and step numbers for one band's series. The wrap step is an adjacent step."""
    vals = [v for v in series if v is not None]
    if len(vals) < 2:
        return {"available": False}
    steps = [round(b - a, 1) for a, b in zip(vals, vals[1:])]
    wrap = round(vals[0] - vals[-1], 1)          # frame N back to frame 1
    signs = [(1 if s > 0.5 else -1 if s < -0.5 else 0) for s in steps + [wrap]]
    reversals = sum(1 for a, b in zip(signs, signs[1:]) if a and b and a != b)
    return {
        "available": True,
        "series_px": [round(v, 1) for v in vals],
        "steps_px": steps,
        "wrap_step_px": abs(wrap),
        "worst_step_px": max(abs(s) for s in steps + [wrap]),
        "reversals": reversals,
    }


def report(path, frames):
    ser = strip_series(path, frames)
    out = {}
    for name, _, _ in BAND_FRACTIONS:
        out[name] = stats([f[name] for f in ser])
    return out


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    res = report(argv[1], int(argv[2]))
    for name, st in res.items():
        if not st["available"]:
            print(f'{name:9s} unavailable')
            continue
        print(f'{name:9s} wrap {st["wrap_step_px"]:6.1f}  worst step {st["worst_step_px"]:6.1f}  '
              f'reversals {st["reversals"]}  steps {st["steps_px"]}')
    p = res[PRIMARY]
    print(f'primary ({PRIMARY}): wrap {p["wrap_step_px"]}  worst step {p["worst_step_px"]}  '
          f'reversals {p["reversals"]}')
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
