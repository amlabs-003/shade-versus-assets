#!/usr/bin/env python3
"""Compose the contact sheet used to judge a derived row: raw transform, transform + effects,
and a centre-pivot control, on one page."""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

BG = (16, 16, 20, 255)
INK = (232, 232, 236, 255)
DIM = (140, 140, 150, 255)
RED = (214, 60, 52, 255)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CELL = 1024


def font(sz, bold=False):
    return ImageFont.truetype(FB if bold else F, sz)


def main(out_png, title, subtitle, rows, cell_px=286, pad=14):
    n = max(len(r["cells"]) for r in rows)
    head = 118
    rowh = cell_px + 52
    W = pad + n * (cell_px + pad)
    H = head + len(rows) * rowh + 46
    im = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((pad + 2, 20), title, font=font(26, True), fill=INK)
    d.text((pad + 2, 56), subtitle, font=font(15), fill=DIM)
    y = head
    for r in rows:
        d.text((pad + 2, y - 24), r["label"], font=font(15, True), fill=RED if r.get("warn") else INK)
        for i, c in enumerate(r["cells"]):
            x = pad + i * (cell_px + pad)
            f = Image.open(c).convert("RGBA").resize((cell_px, cell_px), Image.LANCZOS)
            im.alpha_composite(f, (x, y))
            d.rectangle([x, y, x + cell_px - 1, y + cell_px - 1], outline=(46, 46, 54, 255))
            lab = r["labels"][i] if i < len(r["labels"]) else ""
            d.text((x + 4, y + cell_px + 6), lab, font=font(13), fill=DIM)
        y += rowh
    d.text((pad + 2, H - 34), rows[-1].get("foot", ""), font=font(13), fill=DIM)
    im.convert("RGB").save(out_png, quality=95)
    print(out_png, im.size)


if __name__ == "__main__":
    main(*sys.argv[1:2], **{})
