#!/usr/bin/env python3
"""Read a placed armour component at the size it ships at.

The asset is seen at 171 px tall on screen. Judged at full resolution every piece looks like armour; judged at
171 px some of them read as cloth. This instrument does not decide whether a piece is good - that is an eye's job -
it measures the two things the eye was finding and names them, so the next family can be screened before anyone
sits down to look.

For each piece it reports:
  ink_at_sprite      how many pixels of the 171 px figure this piece actually occupies, and its share of the figure
  brightest_rel_y    where the piece's brightest mass sits, as a fraction of the piece's own height (0 = its top
                     edge, 1 = its bottom edge)
  rim_ratio          the mean luminance of the piece's top 10% band over the mean of the whole piece
  flag               BRIGHT-MARK-ON-RIM when the brightest mass sits in the top 15% of the piece, which is the
                     defect that made a boot read as a sock and a shin as a knee-high cuff

Every number is printed next to the geometry it was read from, so a disagreement can be traced to the box or to the
threshold rather than argued about.
"""
import argparse
import glob
import json
import os

import numpy as np
from PIL import Image

CANVAS = 1024
ALPHA_FIG = 24
SPRITE_HEIGHT_PX = 171
FIGURE_HEIGHT_PX = 900          # the rig's own scale: the figure is 900 px on the 1024 canvas
RIM_BAND = 0.10                 # the top tenth of the piece counts as its rim
RIM_FLAG_REL_Y = 0.15           # a brightest mass this close to the top edge is a rim, not a form


def luminance(rgb):
    return 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]


def read_piece(path, body, scale):
    img = np.asarray(Image.open(path).convert("RGBA")).astype(float)
    mask = img[..., 3] >= ALPHA_FIG
    ys, xs = np.nonzero(mask)
    box = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    height = box[3] - box[1] + 1
    lum = luminance(img[..., :3])
    vals = lum[mask]
    # WHERE THE PIECE'S BRIGHT LINE SITS. The first version of this measure took the centroid of the brightest
    # decile and it failed its known-answer test: on every piece in the set that centroid sat at 0.40 to 0.59 of the
    # piece's height, including the boots and the shins whose bright band the eye finds at the top of the piece, so
    # it separated nothing. The bright mark the eye finds is a horizontal LINE, so the measure is the row: the row
    # of the piece whose mean luminance over its own pixels is the highest, with rows of fewer than ten piece pixels
    # ignored because a single hot pixel is not a line.
    counts = mask.sum(axis=1)
    rowmean = np.where(counts >= 10, (lum * mask).sum(axis=1) / np.maximum(1, counts), -1.0)
    peak_row = int(np.argmax(rowmean))
    rel_y = float((peak_row - box[1]) / max(1, height - 1))
    band = mask.copy()
    band[box[1] + max(1, int(round(height * RIM_BAND))):, :] = False
    rim_ratio = float(lum[band].mean() / max(1e-6, vals.mean())) if band.any() else float("nan")
    peak_row_lum = float(rowmean[peak_row])

    # what the piece contributes to the 171 px figure, composited the way it ships
    piece_small = np.asarray(Image.open(path).convert("RGBA").resize(
        (round(CANVAS * scale), round(CANVAS * scale)), Image.LANCZOS)).astype(float)
    body_small = np.asarray(body.convert("RGBA").resize(
        (round(CANVAS * scale), round(CANVAS * scale)), Image.LANCZOS)).astype(float)
    piece_a = piece_small[..., 3] >= ALPHA_FIG
    both = np.zeros_like(piece_a)
    comp = body_small.copy()
    over = piece_small[..., 3] > 0
    comp[over] = piece_small[over]
    both = comp[..., 3] >= ALPHA_FIG
    base = body_small[..., 3] >= ALPHA_FIG
    beyond = int((both & ~base).sum())
    piece_ink = int(piece_a.sum())
    figure_ink = int(base.sum())

    # VALUE SEPARATION AT SPRITE SIZE. Main's read of the assembled figure: the plates and the bodysuit are both
    # near-black, so at 171 px the armour is texture rather than armour. This measures it instead of arguing about it:
    # the piece's own mean luminance at sprite scale against the body's mean luminance under the same pixels.
    piece_l = luminance(piece_small[..., :3])
    body_l = luminance(body_small[..., :3])
    under = over & (piece_small[..., 3] >= ALPHA_FIG)
    value_delta = float(piece_l[under].mean() - body_l[under].mean()) if under.any() else float("nan")

    return {
        "piece": os.path.basename(path),
        "value_delta_at_sprite": round(value_delta, 1),
        "box_px": box,
        "height_px": height,
        "brightest_row_lum": round(peak_row_lum, 1),
        "brightest_row_rel_y": round(rel_y, 3),
        "brightest_row_abs_y": peak_row,
        "rim_ratio": round(rim_ratio, 3),
        "piece_ink_at_sprite_px": piece_ink,
        "beyond_body_at_sprite_px": beyond,
        "figure_ink_at_sprite_px": figure_ink,
        "beyond_body_share": round(beyond / max(1, figure_ink), 4),
        "flag": ("BRIGHT-MARK-ON-RIM" if rel_y <= RIM_FLAG_REL_Y else ""),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--components", required=True, help="directory of placed components, or one PNG")
    ap.add_argument("--body", default="NERO/base/body/nero_body_base_side_v01.png")
    ap.add_argument("--sprite-height", type=int, default=SPRITE_HEIGHT_PX)
    ap.add_argument("--sheet", default="")
    ap.add_argument("--json", default="")
    a = ap.parse_args()

    scale = a.sprite_height / float(FIGURE_HEIGHT_PX)
    body = Image.open(a.body).convert("RGBA")
    paths = ([a.components] if a.components.endswith(".png")
             else sorted(glob.glob(os.path.join(a.components, "*_v01.png"))))
    rows = [read_piece(p, body, scale) for p in paths]

    print("instrument: sprite_read, figure at %d px (scale %.4f of the %d canvas), body %s"
          % (a.sprite_height, scale, CANVAS, a.body))
    print("%-26s %-14s %6s %6s %8s %8s %7s  %s"
          % ("piece", "box", "ownInk", "beyond", "brightRowY", "rimRatio", "valueD", "flag"))
    for r in rows:
        print("%-26s %-14s %6d %6d %8.3f %8.3f %7.1f  %s"
              % (r["piece"], "%d,%d" % (r["box_px"][0], r["box_px"][1]), r["piece_ink_at_sprite_px"],
                 r["beyond_body_at_sprite_px"], r["brightest_row_rel_y"], r["rim_ratio"],
                 r["value_delta_at_sprite"], r["flag"]))
    flagged = [r["piece"] for r in rows if r["flag"]]
    print("flagged %d of %d: %s" % (len(flagged), len(rows), ", ".join(flagged) or "none"))

    if a.sheet:
        tiles = []
        for p, r in zip(paths, rows):
            piece = Image.open(p).convert("RGBA")
            comp = body.copy()
            comp.alpha_composite(piece)
            b = r["box_px"]
            pad = 40
            crop = comp.crop((max(0, b[0] - pad), max(0, b[1] - pad),
                              min(CANVAS, b[2] + pad), min(CANVAS, b[3] + pad)))
            small = crop.resize((max(1, round(crop.width * scale)), max(1, round(crop.height * scale))),
                                Image.LANCZOS)
            tiles.append((os.path.basename(p)[:-8], small.resize(
                (small.width * 5, small.height * 5), Image.NEAREST)))
        from PIL import ImageDraw
        cols = 3
        cell = max(t[1].width for t in tiles) + 10
        cellh = max(t[1].height for t in tiles) + 20
        rows_n = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cell + 10, rows_n * cellh + 10), (16, 16, 18))
        dr = ImageDraw.Draw(sheet)
        for i, (n, im) in enumerate(tiles):
            x = 5 + (i % cols) * cell
            y = 5 + (i // cols) * cellh
            bg = Image.new("RGBA", im.size, (40, 40, 46, 255))
            bg.alpha_composite(im)
            sheet.paste(bg.convert("RGB"), (x, y))
            dr.text((x + 2, y + im.height + 3), n, fill=(225, 225, 225))
        sheet.save(a.sheet)
        print("sheet: %s" % a.sheet)
    if a.json:
        with open(a.json, "w") as fh:
            json.dump({"instrument": "sprite_read/v1", "sprite_height_px": a.sprite_height,
                       "scale": round(scale, 5), "rim_band": RIM_BAND, "flag_rel_y": RIM_FLAG_REL_Y,
                       "rows": rows}, fh, indent=1)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
