#!/usr/bin/env python3
"""Count the discrete protrusions on one edge of a weapon sheet.

What it measures
----------------
Take the ink mask (alpha > 24 on a PNG, or a luminance/saturation test on a
flattened sheet), read one edge of the object as a height profile across a
column range, and count the runs where the edge stands above its own local
baseline by at least --min-prominence pixels. That is a count of discrete
protrusions: barbs, teeth, spikes, whichever the sheet has.

What it does not do
-------------------
It cannot tell a spine barb from a crown spike or a chain link. The column
range is the caller's statement of which part of the sheet is the edge in
question, and anything else inside that range is counted too. Read the marked
output before trusting the number.

It is also only sound on an edge that is close to horizontal across the range.
On the curved part of a crescent the profile stops being a profile: the method
undercounts there, so measure the straight stretch and count the curve by eye
at the same zoom, or move the range.

Thresholds matter and are the caller's to state. On the soul_reaper reference's
back edge the same sheet counts 5 at --min-prominence 10 and 8 at 6, because
three of the eight stand only 6 to 8 px above the edge: the small barbs the
block describes as sitting between the larger ones.

Usage
-----
  python3 NERO/tools/count_edge_bumps.py --frame REF.jpg --edge top \
      --x 305 700 --y 0 460 --min-prominence 10 --mark /tmp/marked.png
"""
import argparse
import json

import numpy as np
from PIL import Image, ImageDraw


def ink_mask(path):
    im = Image.open(path)
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        alpha = np.array(im.convert("RGBA"))[:, :, 3]
        if (alpha < 250).any():
            return alpha > 24
    rgb = np.array(im.convert("RGB")).astype(int)
    lum = rgb.min(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    return (lum < 205) | (sat > 55)


def profile(mask, x0, x1, y0, y1, edge):
    out = {}
    for x in range(x0, x1):
        col = np.nonzero(mask[y0:y1, x])[0]
        if len(col):
            out[x] = int(col[0] + y0) if edge == "top" else int(col[-1] + y0)
    return out


def bumps(prof, edge, min_prominence, min_separation, window=15):
    xs = sorted(prof)
    if not xs:
        return []
    y = np.array([prof[x] for x in xs], float)
    s = -y if edge == "top" else y          # larger means further out
    found, i = [], 0
    while i < len(s):
        if window <= i < len(s) - window:
            base = np.median(np.concatenate([s[i - window:i - 2], s[i + 3:i + window + 1]]))
            if s[i] - base >= min_prominence:
                j = i
                while j + 1 < len(s) and s[j + 1] - base >= min_prominence * 0.5:
                    j += 1
                k = i + int(np.argmax(s[i:j + 1]))
                found.append([xs[k], float(y[k]), float(s[k] - base)])
                i = j + 1
                continue
        i += 1
    merged = []
    for x, yy, p in found:
        if merged and x - merged[-1][0] < min_separation:
            if p > merged[-1][2]:
                merged[-1] = [x, yy, p]
        else:
            merged.append([x, yy, p])
    return merged


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", required=True)
    ap.add_argument("--edge", choices=["top", "bottom"], required=True)
    ap.add_argument("--x", nargs=2, type=int, required=True, metavar=("X0", "X1"))
    ap.add_argument("--y", nargs=2, type=int, required=True, metavar=("Y0", "Y1"))
    ap.add_argument("--min-prominence", type=float, default=6.0)
    ap.add_argument("--min-separation", type=int, default=9)
    ap.add_argument("--mark", help="write a copy of the sheet with a dot on each counted protrusion")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    mask = ink_mask(a.frame)
    prof = profile(mask, a.x[0], a.x[1], a.y[0], a.y[1], a.edge)
    found = bumps(prof, a.edge, a.min_prominence, a.min_separation)

    if a.mark:
        im = Image.open(a.frame).convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        d = ImageDraw.Draw(bg)
        for n, (x, y, p) in enumerate(found, 1):
            d.ellipse([x - 7, y - 7, x + 7, y + 7], outline=(0, 80, 220), width=2)
            d.text((x + 9, y - 4), str(n), fill=(0, 60, 180))
        bg.convert("RGB").save(a.mark)

    out = {
        "frame": a.frame,
        "edge": a.edge,
        "range": {"x": a.x, "y": a.y},
        "min_prominence_px": a.min_prominence,
        "min_separation_px": a.min_separation,
        "count": len(found),
        "protrusions": [{"x": x, "y": y, "stands_px": round(p, 1)} for x, y, p in found],
    }
    if a.json:
        print(json.dumps(out, indent=1))
    else:
        span = a.x[1] - a.x[0]
        print("%s %s edge, x %d-%d: %d protrusion(s) at %.0f px of prominence"
              % (a.frame, a.edge, a.x[0], a.x[1], len(found), a.min_prominence))
        for n, (x, y, p) in enumerate(found, 1):
            print("  %d. x %d (%.2f of the edge) y %d, stands %.1f px"
                  % (n, x, (x - a.x[0]) / span, y, p))


if __name__ == "__main__":
    main()
