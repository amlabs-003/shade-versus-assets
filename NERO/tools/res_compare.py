"""Compare a family's exports at display size, and measure the difference rather than assert it.

The question is not which export looks better magnified; it is whether a player looking at the character at a few
hundred pixels tall can tell them apart. So each export is rendered the way a game would show it: the row is cropped to
its own ink, scaled so the character stands DISPLAY_H tall, and sampled bilinearly. The 1024 render is the reference,
and the other two are differenced against it per channel.

A difference is reported as mean, p99 and max, on the same scale a human sees, and the composite is written beside them
so the numbers can be checked against eyes rather than trusted instead of them.
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DISPLAY_H = 360


def crop_ink(img):
    a = np.array(img)
    ys, xs = np.where(a[:, :, 3] > 8)
    if not len(xs):
        return img
    return img.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))


def cell_of(family, row, res):
    """The row's cell at this resolution, from the provenance of the 1024 build and the export's own factor."""
    import glob
    p = os.path.join(ROOT, "NERO", "weapons", family, "rows", row.replace(".png", ".provenance.json"))
    if not os.path.exists(p):
        return None, None
    d = json.load(open(p))
    f = res / 1024.0
    cw, ch = d.get("cell_w"), d.get("cell_h")
    if not cw or not ch:
        return None, None
    return int(round(cw * f)), int(round(ch * f))


def render(img, h=DISPLAY_H, bg=(24, 24, 28)):
    c = crop_ink(img)
    w = max(1, int(round(c.width * h / float(c.height))))
    s = c.resize((w, h), Image.BILINEAR)
    out = Image.new("RGBA", (w, h), bg + (255,))
    out.alpha_composite(s)
    return out.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--row", default="row_ATTACK_1.png")
    ap.add_argument("--res", default="1024,512,256")
    ap.add_argument("--out", default="/downloads/vs_res_compare.png")
    ap.add_argument("--display-h", type=int, default=DISPLAY_H)
    ap.add_argument("--frame", type=int, default=0,
                    help="which frame of the row to render; a whole row is six cells wide and at display height it "
                         "becomes a strip too wide to judge")
    args = ap.parse_args()
    res_list = [int(r) for r in args.res.split(",")]
    renders, stats = [], []
    ref = None
    for res in res_list:
        p = os.path.join(ROOT, "NERO", "weapons", args.family, "res", str(res), args.row)
        img = Image.open(p).convert("RGBA")
        cw, ch = cell_of(args.family, args.row, res)
        if cw and ch and img.width >= cw:
            n = img.width // cw
            i = min(max(0, args.frame), n - 1)
            img = img.crop((i * cw, 0, (i + 1) * cw, ch))
        r = render(img, h=args.display_h)
        renders.append((res, r))
        a = np.asarray(r, dtype=float)
        if ref is None:
            ref = a
            stats.append(dict(res=res, mean=None, p99=None, max=None))
            continue
        if a.shape != ref.shape:
            a = np.asarray(Image.fromarray(a.astype(np.uint8)).resize((ref.shape[1], ref.shape[0]), Image.BILINEAR),
                           dtype=float)
        d = np.abs(a - ref).mean(axis=2)
        stats.append(dict(res=res, mean=round(float(d.mean()), 2), p99=round(float(np.percentile(d, 99)), 1),
                          max=round(float(d.max()), 1)))
    pad, label_h = 12, 22
    W = sum(r.width for _res, r in renders) + pad * (len(renders) + 1)
    H = max(r.height for _res, r in renders) + pad * 2 + label_h
    sheet = Image.new("RGB", (W, H), (16, 16, 18))
    d = ImageDraw.Draw(sheet)
    x = pad
    for res, r in renders:
        sheet.paste(r, (x, pad + label_h))
        d.text((x, pad + 4), "%d  (%dx%d)" % (res, r.width, r.height), fill=(230, 230, 230))
        x += r.width + pad
    sheet.save(args.out)
    print(json.dumps(dict(family=args.family, row=args.row, display_h=args.display_h, stats=stats,
                          image=args.out), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
