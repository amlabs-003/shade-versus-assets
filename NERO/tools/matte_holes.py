"""Count the figure's interior that the matte removed, per frame, and say which removals the design wanted.

Why
---
A key that treats a bright pixel as background wherever it sits will eat a lit plate highlight that the
figure surrounds, and the result is invisible on a contact sheet and obvious on a dark ground. The
number that catches it is the enclosed background: pixels that are transparent, are surrounded by the
figure, and are not reachable from the border.

The matte is allowed to remove enclosed pockets: the design punches an enclosed near-white region when
it is big enough to be a hole in the weapon (ENCLOSED_MIN, 120 px) or when the ring around it is dark.
So a raw count of enclosed removals is not a defect count, and a gate that fails on it would fail the
crescent's own hollow. This reports both: every enclosed removal, and the ones the design's own rule
would have kept, which are the defects.

usage:
  matte_holes.py --sheet NERO/anim/shadow_blade/anim_shadow_blade_IDLE_6x1024_v01.png
  matte_holes.py --sweep
"""
import argparse
import glob
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

FRAME = 1024
ENCLOSED_MIN = 120      # px, the matte's own guard: a pocket at least this big may be a real hole
BRIGHT_RING = 200       # mean luminance around a pocket above this is glow, so a small pocket is specular


def luminance(arr):
    return arr[:, :, :3].astype(np.float64).mean(axis=2)


def enclosed_removals(arr):
    """(regions) of transparent pixels inside the figure: [(size, ring_lum, cx, cy)]."""
    alpha = arr[:, :, 3]
    bg = alpha < 8
    if not bg.any():
        return []
    seed = np.zeros_like(bg)
    seed[0, :] = bg[0, :]
    seed[-1, :] = bg[-1, :]
    seed[:, 0] = bg[:, 0]
    seed[:, -1] = bg[:, -1]
    reach = ndimage.binary_propagation(seed, mask=bg)
    enclosed = bg & ~reach
    if not enclosed.any():
        return []
    lab, n = ndimage.label(enclosed, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
    lum = luminance(arr)
    fig = ~bg
    out = []
    for i in range(1, n + 1):
        m = lab == i
        size = int(m.sum())
        if size >= ENCLOSED_MIN:
            # big enough to be a real hole, so the matte was entitled to punch it and its ring does not
            # decide anything; skipping the ring here is what keeps a whole-library sweep affordable
            out.append((size, 255.0, 0, 0))
            continue
        ring = ndimage.binary_dilation(m, iterations=2) & fig
        ring_lum = float(lum[ring].mean()) if ring.any() else 0.0
        ys, xs = np.nonzero(m)
        out.append((size, ring_lum, int(xs.mean()), int(ys.mean())))
    return out


def path_of(arr):
    """Which route this frame took: 'source_alpha' if it arrived with real alpha, else 'keyed'.

    A frame that arrives with its own alpha keeps it and is never composited and keyed, so any interior
    removal in it came from the render and the key is not a suspect. A frame that arrives opaque is
    composited on white and keyed, and only there can the key remove figure. Recording the route per
    frame is what stops a source-alpha frame being read as a keying fault, and the other way round.
    """
    alpha = arr[:, :, 3]
    fig = alpha > 8
    if not fig.any():
        return "empty"
    partial = int(((alpha > 8) & (alpha < 250)).sum())
    return "source_alpha" if partial > 0.01 * int(fig.sum()) else "keyed"


def defects(regions):
    """Removals the matte's own rule would have kept: small, and surrounded by bright glow."""
    return [r for r in regions if r[0] < ENCLOSED_MIN and r[1] >= BRIGHT_RING]


def sheet(path):
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    frames = w // FRAME
    rows = []
    for i in range(frames):
        arr = np.array(im.crop((i * FRAME, 0, (i + 1) * FRAME, h)))
        reg = enclosed_removals(arr)
        rows.append((i + 1, sum(r[0] for r in reg), len(reg), len(defects(reg)),
                     max([r[0] for r in reg], default=0), path_of(arr)))
    return rows


def compare(raw_path, proc_path):
    """The gate: interior removal in the processed frame that the matte did not intend.

    Intended punches are subtracted, because the committed matte deliberately punches enclosed pockets
    (the crescent's hollow is the case it was written for) and a gate that fails on a correct punch
    teaches everyone to ignore the number. The intended figure comes from the matte itself: run it on the
    raw frame and take the pocket_px it reports. A frame that arrives with its own alpha is not keyed at
    all, so its intended punch is zero and any interior removal in it came from the render.
    """
    import matte_sheet as M
    raw = np.array(Image.open(raw_path).convert("RGBA"))
    proc = np.array(Image.open(proc_path).convert("RGBA"))
    route = path_of(raw)
    intended = 0
    if route == "keyed":
        rep = {}
        M.matte(raw[:, :, :3], rep)
        intended = int(rep.get("pocket_px", 0))
    raw_enc = sum(r[0] for r in enclosed_removals(raw))
    proc_enc = sum(r[0] for r in enclosed_removals(proc))
    unintended = proc_enc - raw_enc - intended
    return route, raw_enc, proc_enc, intended, unintended


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet")
    ap.add_argument("--sweep", action="store_true")
    ap.add_argument("--raw")
    ap.add_argument("--proc")
    a = ap.parse_args(argv[1:])
    if a.raw and a.proc:
        route, raw_enc, proc_enc, intended, bad = compare(a.raw, a.proc)
        print(f"route {route}: raw enclosed {raw_enc}, processed {proc_enc}, intended punch {intended}, "
              f"unintended {bad}")
        return 1 if bad > 8 else 0
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    paths = [a.sheet] if a.sheet else sorted(glob.glob(os.path.join(root, "NERO", "anim", "*", "*.png")))
    paths = [p for p in paths if "/_pre_" not in p]
    total_bad = 0
    print(f"{'sheet':58s} {'frames':>6s} {'enclosed px':>11s} {'worst':>6s} {'%':>5s} {'defects':>7s}")
    for p in paths:
        try:
            rows = sheet(p)
        except Exception as e:
            print(f"{os.path.basename(p):58s} refused: {type(e).__name__} {e}")
            continue
        enc = sum(r[1] for r in rows)
        worst = max(rows, key=lambda r: r[1]) if rows else (0, 0, 0, 0, 0)
        bad = sum(r[3] for r in rows)
        total_bad += bad
        pct = 100.0 * worst[1] / (FRAME * FRAME)
        routes = sorted({r[5] for r in rows})
        print(f"{os.path.relpath(p, root):58s} {len(rows):6d} {enc:11d} {worst[1]:6d} {pct:5.2f} {bad:7d}"
              f"   {','.join(routes)}  worst frame {worst[0]}, largest region {worst[4]} px", flush=True)
    print(f"\ntotal regions the design would keep (small, bright ring): {total_bad}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
