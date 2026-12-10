#!/usr/bin/env python3
"""Put a fitted weapon on its delivered 1024 square with a stated clear margin, and verify the margin held.

Why this exists: the fit sets its own margin at 24 px (prep_weapon_master.MARGIN), and the shadow_blade
tier 3 order asked for about 64 px so the pool past the tip has somewhere to go. The step that supplies
that was a three-line script in /tmp, which is not part of the tree and does not survive a restart. This is
the same step, in the tree, with the margin as a number someone can read back.

The rule:

  * the subject is cropped to its own ink box, so a stray empty border on the input cannot be mistaken for
    margin;
  * it is scaled uniformly so the subject's long edge is the canvas edge minus the margin at each end, and
    centred, so the delivered file carries the margin on all four sides at 1:1;
  * the margins are measured on the delivered file after the paste and a shortfall exits non-zero, because
    a pad that reports 64 and delivers 40 is the fault this step exists to prevent;
  * the blade share is a ratio and does not move with a uniform scale. A pad therefore cannot change the
    fit's verdict; it only decides how much room the drawing has around it.

THE CELL IS DECLARED, NOT DEFAULTED SILENTLY. The library has two cells and they are not interchangeable: the gameplay
cell is 1536 px with the figure at 900 and the ground at 1360, and the showcase cell is 1024 at the numbers the showcase
sprites were drawn and approved at. A pad that assumes 1024 puts a gameplay drawing on the wrong square and every
downstream number that reads the cell then disagrees with the pixels. So the cell is named on the command line
(--cell showcase, the default, because this step's own subject is the delivered showcase sprite) and --canvas is a check
against it rather than a second opinion: passing a canvas that disagrees with the named cell is refused.

  python3 NERO/tools/pad_delivery.py <fitted.png> <delivered.png> [--margin 64] [--cell showcase|gameplay]
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

ALPHA = 24
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nero_cells as NC

CELLS = {"showcase": NC.CELL_SHOWCASE, "gameplay": NC.CELL_DEFAULT}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--margin", type=int, default=24)
    ap.add_argument("--cell", choices=sorted(CELLS), default="showcase",
                    help="which declared cell this delivery is for; its canvas size is read from nero_cells")
    ap.add_argument("--canvas", type=int, default=None,
                    help="check, not a second opinion: refused when it disagrees with --cell")
    ap.add_argument("--alpha", type=int, default=ALPHA)
    ap.add_argument("--target-long-edge", type=int, default=None,
                    help="scale the subject so its measured ink long edge reaches this many px, instead of "
                         "deriving the scale from --margin. Use it when the delivered envelope has a floor to "
                         "meet, such as a top tier that must not be shorter than the tier below it.")
    args = ap.parse_args()
    cell = CELLS[args.cell]
    if args.canvas is not None and args.canvas != cell["canvas"]:
        sys.exit("pad_delivery: --canvas %d disagrees with the %s cell's %d px canvas. Name the cell and let its "
                 "numbers decide, or fix whichever of the two is wrong; a pad cannot hold both."
                 % (args.canvas, args.cell, cell["canvas"]))
    args.canvas = cell["canvas"]

    im = Image.open(args.src).convert("RGBA")
    a = np.array(im)
    ink = a[:, :, 3] >= args.alpha
    ys, xs = np.where(ink)
    if not len(ys):
        sys.exit("pad_delivery: %s has no ink at alpha %d. Nothing to pad." % (args.src, args.alpha))
    box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    subj = im.crop(box)
    long_edge = max(subj.width, subj.height)
    target = args.canvas - 2 * args.margin
    if target <= 0:
        sys.exit("pad_delivery: margin %d leaves no room on a %d px canvas." % (args.margin, args.canvas))
    def render(scale):
        w = max(1, int(round(subj.width * scale)))
        h = max(1, int(round(subj.height * scale)))
        im = subj.resize((w, h), Image.LANCZOS)
        c = Image.new("RGBA", (args.canvas, args.canvas), (0, 0, 0, 0))
        c.paste(im, ((args.canvas - w) // 2, (args.canvas - h) // 2), im)
        return c

    def ink_long_edge(c):
        a = np.array(c)
        m = a[:, :, 3] >= args.alpha
        ys, xs = np.where(m)
        return max(int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1))

    s = float(target) / long_edge
    canvas = render(s)
    if args.target_long_edge:
        # a resample moves the alpha edge, so measure the delivered file and correct once, then once more
        for _ in range(3):
            got = ink_long_edge(canvas)
            if got >= args.target_long_edge:
                break
            s *= float(args.target_long_edge) / got
            canvas = render(s)
    canvas.save(args.dst)

    d = np.array(canvas)
    dink = d[:, :, 3] >= args.alpha
    ys, xs = np.where(dink)
    mg = {"left": int(xs.min()), "top": int(ys.min()),
          "right": int(args.canvas - 1 - xs.max()), "bottom": int(args.canvas - 1 - ys.max())}
    out = {"src": args.src, "delivered": args.dst, "cell": args.cell,
           "cell_numbers": cell, "canvas": [args.canvas, args.canvas],
           "target_long_edge": args.target_long_edge, "ink_long_edge": ink_long_edge(canvas),
           "margin_requested": args.margin, "margins": mg, "scale": round(s, 4),
           "subject_box_in_source": list(box), "subject_box_in_delivered": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]}
    print(json.dumps(out))
    if args.target_long_edge:
        if min(mg.values()) < 8:
            sys.exit("pad_delivery: reaching a %d px long edge left %s of margin, under the 8 px edge floor. "
                     "The target and the canvas cannot both hold; say so rather than shipping an edge that "
                     "touches the frame." % (args.target_long_edge, mg))
    elif min(mg.values()) < args.margin - 1:
        sys.exit("pad_delivery: margins %s fall short of the %d px asked for. That is a fault in this step, "
                 "not in the drawing." % (mg, args.margin))


if __name__ == "__main__":
    main()
