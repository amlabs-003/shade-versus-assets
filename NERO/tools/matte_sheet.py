#!/usr/bin/env python3
"""Matte a row of opaque frames onto transparency, the way the rest of the folder is stored.

Generated frames come back opaque on white. Every delivered row in NERO/anim is transparent, so a
new row that is opaque is a defect someone finds later. The matte has two rules, both of them there
to protect the drawing rather than to make the background disappear:

  a near-white region becomes transparent when it is connected to the border, or when it is enclosed
  and big enough to be a hole in the weapon rather than a highlight. Border connectivity alone was
  not enough: the crescent's own hollow is enclosed by the blade, the haft and the pauldron, so it
  stayed opaque white and showed as a white pocket the moment the row was composited over a dark
  ground. A highlight inside the glow is small; the hollow is thousands of pixels.
  the figure edge keeps a one pixel feather rather than a hard cut, so the row composites without a
  white halo over a dark background

usage:
  matte_sheet.py --in frames/*.png --out anim_<family>_<anim>_<n>x1024_v01.png
  matte_sheet.py --in sheet.png --out matted.png --single
"""
import argparse, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

FRAME = 1024
# the ground is defined the same way the gate and the audit define it, so all three agree on where
# the figure ends: bright and unsaturated. Connectivity to the border is what protects a white
# highlight inside the glow, not the threshold alone
GROUND_MAX = 242
GROUND_SAT = 26
ENCLOSED_MIN = 120   # px; an enclosed near-white region at least this big is a hole, not a highlight


def matte(rgb):
    """RGBA from an opaque frame: border-connected near-white becomes transparent, edge feathered."""
    h, w = rgb.shape[:2]
    mx = rgb.max(axis=2).astype(int)
    mn = rgb.min(axis=2).astype(int)
    near = (mx >= GROUND_MAX) & ((mx - mn) <= GROUND_SAT)
    # flood the near-white ground from the border, so interior white is left alone
    lab, n = ndimage.label(near, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
    border_labels = set(lab[0, :].tolist()) | set(lab[-1, :].tolist()) | \
                    set(lab[:, 0].tolist()) | set(lab[:, -1].tolist())
    border_labels.discard(0)
    ground = np.isin(lab, list(border_labels)) if border_labels else np.zeros_like(near)
    if n:
        sizes = ndimage.sum(near, lab, index=range(1, n + 1))
        holes = [i + 1 for i in range(n)
                 if (i + 1) not in border_labels and sizes[i] >= ENCLOSED_MIN]
        if holes:
            ground = ground | np.isin(lab, holes)
    alpha = np.where(ground, 0, 255).astype(np.uint8)
    # one pixel feather: a 3x3 box blur of the hard alpha, only where the edge is
    f = ndimage.uniform_filter(alpha.astype(float), size=3)
    edge = (alpha == 255) & (f < 255)
    alpha = np.where(edge, np.clip(f, 40, 235).astype(np.uint8), alpha)
    out = np.dstack([rgb, alpha])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inputs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--single", action="store_true", help="the input is already one sheet")
    args = ap.parse_args()
    if args.single:
        im = Image.open(args.inputs[0]).convert("RGB")
        rgb = np.array(im)
        out = Image.fromarray(matte(rgb), "RGBA")
    else:
        frames = [np.array(Image.open(p).convert("RGB")) for p in args.inputs]
        for i, f in enumerate(frames):
            if f.shape[0] != FRAME:
                raise SystemExit(f"{args.inputs[i]} is {f.shape[1]}x{f.shape[0]}, expected {FRAME} tall")
        sheet = Image.new("RGBA", (FRAME * len(frames), FRAME), (255, 255, 255, 0))
        for i, f in enumerate(frames):
            sheet.paste(Image.fromarray(matte(f), "RGBA"), (i * FRAME, 0))
        out = sheet
    out.save(args.out)
    a = np.array(out)[:, :, 3]
    print(f"{args.out} {out.size[0]}x{out.size[1]}, alpha {int(a.min())}..{int(a.max())}, "
          f"transparent {float((a == 0).mean()):.1%}, feathered {float(((a > 0) & (a < 255)).mean()):.2%}")


if __name__ == "__main__":
    sys.exit(main())
