#!/usr/bin/env python3
"""The sheets the fit is judged on: four panels at inspection scale and at ship size, and one crop per piece.

Main's bar is the assembled side figure at 171 px, and his way of looking at a piece is a zoomed crop of it on the body.
So this writes, from the placed components and nothing else:

  <out>_900.png   four panels: the whole figure, the near leg, the near arm, the cuirass - each on the studio ground
  <out>_171.png   the same four panels at the 171 px ship size, enlarged with nearest neighbour so the pixels judged are
                  the pixels that ship
  <out>_crop_<slot>.png   one crop per placed piece, the body plus that piece alone, enlarged 3x

Nothing is drawn here. Every panel is the body base composited with placed components, in the assembly's declared order.
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
CANVAS, FIG_H, SPRITE_H = 1024, 900, 171
BODY = os.path.join(N, "base", "body", "nero_body_base_side_v01.png")
COMP = os.path.join(N, "armor", "shadow_hunter", "t1", "components")
GROUND = (38, 38, 44, 255)
WINDOW = (400, 50, 640, 990)

PANELS = [
    ("all placed", ["upper_arm_near", "forearm_guard_near", "thigh_near", "thigh_far", "shin_near", "shin_far",
                    "boot_near", "boot_far", "cuirass", "hair", "head_face"]),
    ("near leg", ["thigh_near", "shin_near", "boot_near", "thigh_far", "shin_far", "boot_far"]),
    ("near arm", ["upper_arm_near", "forearm_guard_near"]),
    ("cuirass", ["cuirass"]),
]


def font(sz=18):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", sz)
    except Exception:
        return ImageFont.load_default()


def label(im, text, sz=18):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.size[0], sz + 8], fill=(24, 24, 28, 255))
    d.text((6, 3), text, fill=(230, 230, 235, 255), font=font(sz))
    return im


def panel(slots, comp=COMP):
    fig = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    fig.alpha_composite(Image.open(BODY).convert("RGBA"))
    for s in slots:
        p = os.path.join(comp, "%s_v01.png" % s)
        if os.path.exists(p):
            fig.alpha_composite(Image.open(p).convert("RGBA"))
    g = Image.new("RGBA", (CANVAS, CANVAS), GROUND)
    g.alpha_composite(fig)
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(N, "previews", "armor_fit_shadow_hunter_t1"))
    ap.add_argument("--pieces", default=COMP,
                    help="directory of <slot>_v01.png pieces to composite; the default is the fitted set, and a cut "
                         "set (NERO/tools/cut_painted_set.py --out-dir) is already in the rig frame so it sheets as is")
    a = ap.parse_args()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)

    big, small = [], []
    for name, slots in PANELS:
        p = panel(slots, a.pieces).crop(WINDOW)
        big.append(label(p, name))
        sc = panel(slots, a.pieces).resize((SPRITE_H, SPRITE_H), Image.LANCZOS)
        w = tuple(int(v * SPRITE_H / FIG_H) for v in WINDOW)
        small.append(label(sc.crop(w).resize(((w[2] - w[0]) * 4, (w[3] - w[1]) * 4), Image.NEAREST), name, 20))

    for suffix, ims in (("_900", big), ("_171", small)):
        h = max(i.size[1] for i in ims)
        sheet = Image.new("RGB", (sum(i.size[0] for i in ims) + 10 * (len(ims) - 1), h), (18, 18, 22))
        x = 0
        for i in ims:
            sheet.paste(i, (x, 0), i)
            x += i.size[0] + 10
        out = a.out + suffix + ".png"
        sheet.save(out)
        print("wrote", os.path.relpath(out, ROOT), sheet.size)

    # one crop per placed piece, the body plus that piece alone
    crops = 0
    for f in sorted(os.listdir(a.pieces)):
        if not f.endswith("_v01.png"):
            continue
        slot = f[:-8]
        c = panel([slot], a.pieces).crop(WINDOW)
        c = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
        out = a.out + "_crop_" + slot + ".png"
        label(c, slot, 26).save(out)
        crops += 1
    print("wrote %d crops beside %s" % (crops, os.path.relpath(a.out, ROOT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
