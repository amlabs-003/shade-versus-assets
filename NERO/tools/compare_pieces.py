#!/usr/bin/env python3
"""Put one component at a time on the assembled body, at inspection scale and at ship size, side by side.

The judgement the tree asks for is a component read on the body at 171 px, and the question that follows it is whether a
new piece sits in the same family as the pieces already placed. Both need the same thing: the piece alone on the body, at
two scales, beside the others, so the eye compares like with like instead of a composite against a single piece.

Writes <out>_900.png and <out>_171.png. Each panel is the body plus ONE component; the 171 sheet is the whole 1024 canvas
scaled to the 171 px figure and then enlarged with nearest neighbour, so the pixels judged are the pixels that ship.
"""
import argparse, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
CANVAS, FIG_H, SPRITE_H = 1024, 900, 171
BODY = os.path.join(N, "base", "body", "nero_body_base_side_v01.png")
COMP = os.path.join(N, "armor", "shadow_hunter", "t1", "components")
WINDOW = (398, 58, 622, 982)     # the figure plus a margin, the same window for every panel


def panel(slot):
    """`slot` is a component name in the placed components directory, or `name=path` for a candidate elsewhere."""
    body = Image.open(BODY).convert("RGBA")
    name, _, path = slot.partition("=")
    p = path or os.path.join(COMP, "%s_v01.png" % name)
    if os.path.exists(p):
        body.alpha_composite(Image.open(p).convert("RGBA"))
    return body


def label(im, text):
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    except Exception:
        f = ImageFont.load_default()
    d.rectangle([0, 0, im.size[0], 28], fill=(24, 24, 28, 255))
    d.text((6, 4), text, fill=(230, 230, 235, 255), font=f)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slots", required=True,
                    help="comma-separated slot names, the new piece first; use name=path for a candidate not in the "
                         "placed components directory")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    slots = [s.strip() for s in a.slots.split(",") if s.strip()]

    big, small = [], []
    for s in slots:
        c = panel(s)
        crop = c.crop(WINDOW)
        big.append(label(crop, s.partition("=")[0]))
        sc = c.resize((int(CANVAS * SPRITE_H / FIG_H),) * 2, Image.LANCZOS)
        w = tuple(int(v * SPRITE_H / FIG_H) for v in WINDOW)
        small_crop = sc.crop(w).resize((crop.size[0] * 2, crop.size[1] * 2), Image.NEAREST)
        small.append(label(small_crop, s.partition("=")[0]))

    for name, ims in (("900", big), ("171", small)):
        h = max(i.size[1] for i in ims)
        sheet = Image.new("RGB", (sum(i.size[0] for i in ims) + 8 * (len(ims) - 1), h), (18, 18, 22))
        x = 0
        for i in ims:
            sheet.paste(i, (x, 0), i)
            x += i.size[0] + 8
        out = "%s_%s.png" % (a.out, name)
        sheet.save(out)
        print("wrote", out, sheet.size)


if __name__ == "__main__":
    main()
