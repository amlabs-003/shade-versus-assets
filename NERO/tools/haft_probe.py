"""Measure the drawn haft of a delivered row, frame by frame, and refuse rather than guess.

Why this exists
---------------
A hand has to sit inside the weapon's rendered extent, and the containment gate can only test that
when the extent is recorded. For doom_axe the number came from a probe of the master. For a family
whose rows are already delivered there is a second source: the frames themselves. This measures the
haft as it was actually drawn, so a recorded length is a fact about the art rather than about the
prompt that asked for it.

Method
------
The haft is the longest straight thin run of figure in the frame. Erode the figure by a haft's
half-thickness, and what survives is the blade, the head and the body; what is removed is the haft,
the fingers and the edges. Sweep an axis over the whole circle, project the removed pixels onto the
axis normal, take the densest band, and the span of that band along the axis is the haft's drawn
length. The blade end of the run is the socket, so the span excludes the socket to head-centre
offset, which the caller must add from the head box before recording a haft_px.

Refusals are named, never returned as a guess: no_thin, no_band, too_short.
"""
import os
import sys
import math

import numpy as np
from PIL import Image, ImageFilter
import imgload

THIN_HALF = 12          # px: half-thickness of a haft; erosion by this removes it and keeps the head
BAND = 3                # px: the width of the band the haft's pixels are counted in
MIN_SPAN = 120          # px: shorter than this is not a haft
MIN_INLIERS = 60        # px: fewer than this along the span is not a straight run


class Refuse(Exception):
    pass


def figure(arr):
    """The figure as a boolean mask: alpha when the sheet carries it, otherwise everything off white."""
    if arr.ndim != 3 or arr.shape[2] < 3:
        raise Refuse("not_an_image")
    alpha = arr[:, :, 3] if arr.shape[2] == 4 else None
    if alpha is not None and alpha.min() < 250:
        return alpha > 128
    rgb = arr[:, :, :3].astype(np.int16)
    return (rgb.min(axis=2) < 245)


def thin_pixels(mask, half=THIN_HALF):
    img = Image.fromarray((mask * 255).astype(np.uint8), mode="L")
    eroded = img.filter(ImageFilter.MinFilter(2 * half + 1))
    kept = np.array(eroded) > 127
    thin = mask & ~kept
    ys, xs = np.nonzero(thin)
    if len(xs) < 200:
        raise Refuse(f"no_thin ({len(xs)} px)")
    return xs.astype(np.float64), ys.astype(np.float64)


def haft_length(arr):
    """(length px, angle deg, ends) for the longest straight thin run in one frame."""
    mask = figure(arr)
    xs, ys = thin_pixels(mask)
    best = None
    for deg in range(0, 180, 1):
        th = math.radians(deg)
        ux, uy = math.cos(th), math.sin(th)
        s = xs * ux + ys * uy
        p = -xs * uy + ys * ux
        bins = np.floor(p / BAND).astype(np.int64)
        counts = np.bincount(bins - bins.min())
        k = int(counts.argmax())
        sel = bins - bins.min() == k
        n = int(sel.sum())
        if n < MIN_INLIERS:
            continue
        span = float(s[sel].max() - s[sel].min())
        if span < MIN_SPAN:
            continue
        score = (n, span)
        if best is None or score > best[0]:
            best = (score, span, deg, (s[sel].min(), s[sel].max()))
    if best is None:
        raise Refuse("no_band (no straight thin run long enough to be a haft)")
    _score, span, deg, ends = best
    return span, deg, ends


def rows(family, root):
    d = os.path.join(root, "NERO", "anim", family)
    if not os.path.isdir(d):
        raise Refuse(f"no_sheets: {d}")
    return sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".png"))


def measure_sheet(path):
    im = Image.fromarray(imgload.open_rgba(path).astype(np.uint8), "RGBA")
    w, h = im.size
    frames = w // 1024
    out = []
    for i in range(frames):
        arr = np.array(im.crop((i * 1024, 0, (i + 1) * 1024, h)))
        try:
            span, deg, ends = haft_length(arr)
            out.append(("ok", i + 1, round(span, 1), deg))
        except Refuse as e:
            out.append(("refused", i + 1, str(e)))
    return out


def main(argv):
    family = argv[1] if len(argv) > 1 else "soul_reaper"
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    ok, refused, per_row = [], [], []
    for path in rows(family, root):
        res = measure_sheet(path)
        good = [r[2] for r in res if r[0] == "ok"]
        bad = [r for r in res if r[0] == "refused"]
        ok += good
        refused += bad
        name = os.path.basename(path).replace(f"anim_{family}_", "").replace("_v01.png", "")
        if good:
            med = sorted(good)[len(good) // 2]
            spread = max(good) - min(good)
            per_row.append((name, len(good), len(bad), med, spread))
            print(f"{name:22s} {len(good):2d} measured {len(bad):2d} refused  median {med:6.1f}  "
                  f"spread {spread:5.1f}  {[r[2] for r in res if r[0]=='ok']}")
        else:
            per_row.append((name, 0, len(bad), None, None))
            print(f"{name:22s}  0 measured {len(bad):2d} refused  {[r[2] for r in bad][:2]}")
    total = len(ok) + len(refused)
    print()
    print(f"frames: {total}  measured {len(ok)}  refused {len(refused)}  "
          f"refusal rate {100.0 * len(refused) / total:.0f}%" if total else "no frames")
    if ok:
        print(f"per-frame haft length: min {min(ok):.0f}  median {sorted(ok)[len(ok)//2]:.0f}  "
              f"max {max(ok):.0f}")
    whole = [r for r in per_row if r[3] is not None and r[1] >= 2]
    if whole:
        print(f"rows with two or more frames measured: {len(whole)} of {len(per_row)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
