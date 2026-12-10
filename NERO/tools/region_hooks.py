"""Record a baked effect region as a per-frame RLE mask, so a runtime can modulate it without redrawing frames.

The flame on doom_axe and the chains on soul_reaper are baked into the master drawing and are correct as drawn. A baked
effect that is rigid with the weapon rotates with it, which is fine in a still and reads as a decal in motion. The hook
is the region, recorded exactly, so a runtime can shimmer the flame or swing the chains without a second copy of the
frames. A game that ignores the hook keeps a correct static effect, which is the right default.

Per frame, not per family plus a transform: a single mask plus the frame transform would assert that the region is rigid
with the weapon, and the reason the hook exists is that it should not have to be.

Run: python3 NERO/tools/region_hooks.py --family doom_axe --region flame
"""
import argparse
import base64
import json
import os
import sys
import zlib

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def region_mask(a, region):
    """The region's pixels in one frame, from the drawing's own colour and structure rather than from a box."""
    r, g, b = a[:, :, 0].astype(int), a[:, :, 1].astype(int), a[:, :, 2].astype(int)
    op = a[:, :, 3] > 200
    if region == "flame":
        # cyan-dominant and bright: the only strongly blue-green structure on the weapon
        return op & (b > r + 40) & (g > r + 20) & (g > 110)
    if region == "chains":
        # a chain is a thin low-saturation strand: grey, not the red body, and thin enough that its distance
        # transform never runs deep. The pale rim is grey too, so thinness is what separates them.
        mx = np.maximum(np.maximum(r, g), b).astype(float)
        mn = np.minimum(np.minimum(r, g), b).astype(float)
        sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
        grey = op & (sat < 0.18) & (mx > 45) & (mx < 200)
        dt = ndimage.distance_transform_edt(op)
        return grey & (dt <= 2.2)
    raise SystemExit("unknown region: %s" % region)


def pack(mask, scale):
    """Bit-packed mask at 1/scale resolution, zlib-compressed, base64 for JSON.

    A flat run-length encoding of a dithered full-resolution mask costs about 65 KB a frame, which is not a hook, it is a
    second copy of the frames. A coverage grid at 1/scale keeps the region's shape (a runtime modulating it with noise
    does not need pixel-exact edges) and compresses to a few hundred bytes. The scale is declared rather than chosen for
    size: at 1/4 a hook region is still resolved to four times finer than a runtime would displace it.
    """
    h, w = mask.shape
    hh, ww = h // scale, w // scale
    if hh == 0 or ww == 0:
        return None
    cov = mask[:hh * scale, :ww * scale].reshape(hh, scale, ww, scale).mean(axis=(1, 3))
    small = (cov >= 0.5).astype(np.uint8)
    packed = np.packbits(small.reshape(-1))
    comp = zlib.compress(packed.tobytes(), 9)
    return dict(size=[int(ww), int(hh)], scale=scale, coverage_threshold=0.5,
                packed_bytes=len(comp), bits=base64.b64encode(comp).decode("ascii"))


def rle(mask):
    """Flat-index run-length encoding: [[start, length], ...] over the row-major mask."""
    flat = mask.reshape(-1).astype(np.uint8)
    if not flat.any():
        return []
    d = np.diff(np.concatenate(([0], flat, [0])))
    starts = np.where(d == 1)[0]
    ends = np.where(d == -1)[0]
    return [[int(s), int(e - s)] for s, e in zip(starts, ends)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--region", required=True, choices=["flame", "chains"])
    ap.add_argument("--purpose", default=None)
    ap.add_argument("--overlay", default=None, help="write one frame's region overlay here for inspection")
    ap.add_argument("--scale", type=int, default=4, help="coverage-grid scale for the packed mask (4 = quarter)")
    args = ap.parse_args()
    rows = os.path.join(ROOT, "NERO", "weapons", args.family, "rows")
    entries = []
    tot_runs = tot_bytes = 0
    for name in sorted(f for f in os.listdir(rows) if f.startswith("row_") and f.endswith(".png")):
        prov = json.load(open(os.path.join(rows, name.replace(".png", ".provenance.json"))))
        cw, ch = prov["cell_w"], prov["cell_h"]
        img = Image.open(os.path.join(rows, name)).convert("RGBA")
        a = np.asarray(img)
        n = img.width // cw
        frames = []
        for i in range(n):
            cell = a[:, i * cw:(i + 1) * cw]
            m = region_mask(cell, args.region)
            p = pack(m, args.scale)
            ys, xs = np.where(m)
            frames.append(dict(frame=i + 1, px=int(m.sum()),
                               bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None,
                               mask=p))
            tot_runs += 1
            tot_bytes += (p or {}).get("packed_bytes", 0)
            if args.overlay and i == 0 and name.endswith("_IDLE.png"):
                ov = cell.copy()
                ov[m] = (0, 255, 255, 255)
                Image.fromarray(ov).save(args.overlay)
        entries.append(dict(animation=name[len("row_"):-4], cell=[cw, ch], frames=frames))
    doc = dict(family=args.family, region=args.region,
               purpose=(args.purpose or
                        "the region is baked and correct as drawn; this mask exists so a runtime can modulate it "
                        "(shimmer, flicker, a scrolling noise, a swing) without redrawing frames. A game that ignores "
                        "it keeps a correct static effect."),
               encoding="coverage grid at 1/scale, 50 percent threshold, bit-packed row-major, zlib level 9, base64",
               frames=sum(len(r["frames"]) for r in entries), bytes=tot_bytes, rows=entries)
    out = os.path.join(ROOT, "NERO", "weapons", args.family, "hooks_%s.json" % args.region)
    json.dump(doc, open(out, "w"))
    print("%s %s: %d rows, %d frames, %.1f KB of packed masks at 1/%d (%.0f bytes a frame)"
          % (args.family, args.region, len(entries), tot_runs, tot_bytes / 1024.0, args.scale, tot_bytes / max(1, tot_runs)))
    print("written", os.path.relpath(out, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
