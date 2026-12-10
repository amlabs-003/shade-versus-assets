"""Export a composed family at a chosen build resolution, with 1024 as the ceiling and the export as arithmetic.

The drawings are the expensive part; the export is a downscale. The pipeline therefore carries resolution as a
parameter rather than baking one into the art. 1024 is the ceiling because that is the size the source drawings were
made at: an export above 1024 would not be a downscale and would need new drawings, not a bigger number here.

The resample is a BOX filter, i.e. a true area average, when the factor divides the row's cell exactly, and PIL's
integer `reduce` in that case, which is the same operation without interpolation. Where the factor does not divide, the
row is resized with BOX on the fractional factor, which averages over the source pixels a destination pixel covers.
Nothing here invents detail, and nothing sharpens: a Lanczos downscale would ring around a hard alpha edge, and a ring on
an alpha edge becomes a halo on every frame.

Run: python3 NERO/tools/export_res.py --family void_spear --res 1024,512,256
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CEILING = 1024


def rows_dir(family):
    d = os.path.join(ROOT, "NERO", "weapons", family, "rows")
    if not os.path.isdir(d):
        raise SystemExit("no rows for %s: %s" % (family, d))
    return sorted(f for f in os.listdir(d) if f.endswith(".png") and not f.startswith("row_")
                  or (f.startswith("row_") and f.endswith(".png")))


def downscale(img, res):
    if res >= CEILING:
        return img.copy()
    f = CEILING / float(res)
    w, h = img.size
    if abs(f - round(f)) < 1e-9 and int(round(f)) > 0:
        k = int(round(f))
        if w % k == 0 and h % k == 0:
            return img.reduce(k)
    return img.resize((max(1, int(round(w / f))), max(1, int(round(h / f)))), Image.BOX)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--res", default="1024,512,256")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res_list = [int(r) for r in args.res.split(",")]
    d = os.path.join(ROOT, "NERO", "weapons", args.family, "rows")
    files = sorted(f for f in os.listdir(d) if f.endswith(".png") and f.startswith("row_"))
    table = []
    for res in res_list:
        outdir = os.path.join(ROOT, "NERO", "weapons", args.family, "res", str(res))
        os.makedirs(outdir, exist_ok=True)
        png_bytes = rgba_bytes = px = 0
        for f in files:
            img = Image.open(os.path.join(d, f)).convert("RGBA")
            small = downscale(img, res)
            p = os.path.join(outdir, f)
            small.save(p, optimize=True)
            png_bytes += os.path.getsize(p)
            w, h = small.size
            px += w * h
            rgba_bytes += w * h * 4
        table.append(dict(res=res, rows=len(files), px=px, png_bytes=png_bytes,
                          png_mb=round(png_bytes / 1e6, 1), rgba_mb=round(rgba_bytes / 1e6, 1),
                          note="ceiling" if res == CEILING else "export"))
    payload = dict(family=args.family, ceiling=CEILING, table=table,
                   note="1024 is the ceiling: it is the size the sources were drawn at, and an export above it would "
                        "need new drawings rather than a bigger number here.")
    out = os.path.join(ROOT, "NERO", "weapons", args.family, "res", "size_table.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(payload, open(out, "w"), indent=1)
    if args.json:
        print(json.dumps(payload))
    else:
        for r in table:
            print("%5d  %2d rows  %8.2f MP  png %6.1f MB  RGBA %6.1f MB  %s"
                  % (r["res"], r["rows"], r["px"] / 1e6, r["png_mb"], r["rgba_mb"], r["note"]))
        print("table written to", os.path.relpath(out, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
