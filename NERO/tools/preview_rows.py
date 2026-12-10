"""Per-row review previews with the shaft marked, so the carry can be checked without fighting the art's own glow.

Why the shaft is marked: a weapon whose effect or head is the brightest thing in the frame pulls the eye, and the
question on review is not whether the effect is pretty but whether the weapon is CARRIED - the haft crossing the hand and
holding its angle to the head across the strip. A drawn line through the hand along the frame's declared blade angle
answers that question in one look, and it is drawn from the provenance rather than by eye.

Run: python3 NERO/tools/preview_rows.py --family soul_reaper
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BG = (26, 28, 34)
MARK = (0, 240, 255)


def load(family, anim):
    d = os.path.join(ROOT, "NERO", "weapons", family, "rows")
    p = os.path.join(d, "row_%s.png" % anim)
    j = os.path.join(d, "row_%s.provenance.json" % anim)
    if not os.path.exists(p):
        return None, None
    prov = json.load(open(j)) if os.path.exists(j) else {}
    return Image.open(p).convert("RGBA"), prov


def cells(img, prov):
    cw, ch = prov.get("cell_w"), prov.get("cell_h")
    if not cw or not ch:
        return [(img, None)]
    n = max(1, img.width // cw)
    return [(img.crop((i * cw, 0, (i + 1) * cw, ch)), i) for i in range(n)]


def draw_cell(cell, pf, label):
    w, h = cell.size
    out = Image.new("RGB", (w, h), BG)
    out.paste(cell, (0, 0), cell)
    d = ImageDraw.Draw(out)
    if pf:
        hand = pf.get("hand")
        ang = pf.get("blade_angle_deg")
        if hand and ang is not None:
            import math
            th = math.radians(float(ang))
            # the frame's own angle: 0 is blade straight down, positive toward +X
            ux, uy = math.sin(th), math.cos(th)
            # The line is drawn only over the weapon's own ink, found by walking the axis and asking the cell where it
            # has alpha. Clipping to the cell is not enough: a line that reaches the cell edge draws into the empty
            # space beside the weapon and, on a contact sheet where the next frame begins there, reads as one line
            # crossing several frames.
            import numpy as _np
            arr = _np.asarray(cell)
            x, y = float(hand[0]), float(hand[1])
            ts = range(-int(min(w, h) * 0.5), int(min(w, h) * 0.5) + 1)
            inked = []
            for tt in ts:
                px_, py_ = int(round(x + ux * tt)), int(round(y + uy * tt))
                if 0 <= px_ < w and 0 <= py_ < h and arr[py_, px_, 3] > 24:
                    inked.append(tt)
            if inked:
                t0, t1 = min(inked), max(inked)
                d.line([(x + ux * t0, y + uy * t0), (x + ux * t1, y + uy * t1)], fill=MARK, width=2)
            r = 7
            d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 90, 90), width=2)
    if label:
        d.text((8, 8), label, fill=(235, 235, 235))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--max-h", type=int, default=420)
    args = ap.parse_args()
    d = os.path.join(ROOT, "NERO", "weapons", args.family, "rows")
    outdir = os.path.join(ROOT, "NERO", "weapons", args.family, "previews")
    os.makedirs(outdir, exist_ok=True)
    anims = sorted(f[4:-4] for f in os.listdir(d) if f.startswith("row_") and f.endswith(".png")
                   and "pre_rebuild" not in f)
    panels = []
    for anim in anims:
        img, prov = load(args.family, anim)
        if img is None:
            continue
        pfs = (prov.get("per_frame") or [])
        strip = []
        for k, (cell, idx) in enumerate(cells(img, prov)):
            pf = pfs[k] if k < len(pfs) else None
            lab = "f%d" % (pf.get("frame") if pf and pf.get("frame") is not None else k + 1)
            strip.append(draw_cell(cell, pf, lab))
        w = sum(c.width for c in strip)
        h = max(c.height for c in strip)
        sheet = Image.new("RGB", (w, h), BG)
        x = 0
        for c in strip:
            sheet.paste(c, (x, 0))
            x += c.width
        p = os.path.join(outdir, "%s.png" % anim)
        sheet.save(p)
        panels.append((anim, sheet))
        print("%-15s %d frames  %dx%d -> %s" % (anim, len(strip), w, h, os.path.relpath(p, ROOT)))
    if panels:
        scale = min(1.0, args.max_h / float(max(s.height for _a, s in panels)))
        rows = [(a, s.resize((max(1, int(s.width * scale)), max(1, int(s.height * scale))), Image.LANCZOS))
                for a, s in panels]
        W = max(s.width for _a, s in rows) + 140
        H = sum(s.height + 6 for _a, s in rows) + 10
        allp = Image.new("RGB", (W, H), (14, 14, 16))
        dd = ImageDraw.Draw(allp)
        y = 6
        for a, s in rows:
            dd.text((6, y + 4), a, fill=(220, 220, 220))
            allp.paste(s, (140, y))
            y += s.height + 6
        allp.save(os.path.join(outdir, "ALL.png"))
        print("ALL %dx%d -> %s" % (allp.width, allp.height, os.path.relpath(os.path.join(outdir, "ALL.png"), ROOT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
