"""Does any cell's content reach the cell edge?

The brief forbids cropping (NERO/docs/NERO_modular_asset_prompts.md, line 154: "No
cropping, filler duplicates, or off-canvas weapon/effects"). A cell whose content box
touches the cell edge has been cut off, whatever the figure height, travel or any other
rule says, so this is a gate on the brief itself and not on a tolerance of ours.

Measured on the content box, which is figure plus weapon, because it is the weapon that
reaches the edge first on a long-blade family.

Margin: EDGE_MARGIN px on every side. A cell is clipped when its content box comes within
that margin of an edge. Two pixels is the anti-aliasing floor: a content box at exactly
1023 on a 1024 cell means the last column carries ink.

What it would miss: content that was cropped before the sheet was written and no longer
reaches the edge because the cell was re-laid out, and an effect drawn outside the alpha
box. It says nothing about whether the figure is the right size.
"""
from __future__ import annotations

import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figure_box as fb
import limb_spec
from PIL import Image

# The cell is not a constant here either: a sheet is one frame tall, so its height is the frame size and its width is a
# whole number of frames. FRAME = 1024 would have sliced a 1536 sheet into 1.5 frames and measured the seam.
# The declared edge is limb_spec's, and no gate carries its own margin. It used to be 2 here, so a pass meant "not
# within 2 px of the edge" while the cell declared 40: the same shape as the width gate, a clean number about a
# different question. Top and sides differ, and both are named in limb_spec: EDGE_PX for the sides and the bottom,
# TOP_MARGIN_PX for the top.
FRAME = None
EDGE_MARGIN = limb_spec.EDGE_PX
TOP_MARGIN = limb_spec.TOP_MARGIN_PX


def frame_px(im):
    return im.size[1]


def cells_clipping(path, margin=EDGE_MARGIN):
    im = Image.open(path).convert("RGBA")
    frame = frame_px(im)
    n = im.size[0] // frame
    if n < 1:
        raise SystemExit("clip_gate: %s is %dx%d, which is not a whole number of frames" % (path, im.size[0], im.size[1]))
    out = []
    for i in range(n):
        b = fb.boxes(im.crop((i * frame, 0, (i + 1) * frame, im.size[1])))["content"]
        if not b:
            out.append((i + 1, "empty"))
            continue
        x0, y0, x1, y1 = b
        edges = []
        if x0 <= margin:
            edges.append("left")
        if x1 >= frame - 1 - margin:
            edges.append("right")
        if y0 <= margin:
            edges.append("top")
        if y1 >= im.size[1] - 1 - margin:
            edges.append("bottom")
        if edges:
            out.append((i + 1, "+".join(edges)))
    return out


def main(argv):
    paths = argv[1:] or [p for p in sorted(glob.glob("NERO/anim/*/*.png")) if "/_pre_" not in p]
    bad = 0
    for p in paths:
        c = cells_clipping(p)
        if c:
            bad += 1
            print(f"{os.path.relpath(p)}: " + ", ".join(f"cell {i} {e}" for i, e in c))
    print(f"rows {len(paths)} | rows with a clipped cell {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
