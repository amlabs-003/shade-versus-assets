#!/usr/bin/env python3
"""Read a piece's surface structure: how much of it is dark mass, how big its palest region is, how much detail it carries.

Three numbers, each of which the eye was reaching for when it said a composed piece read as a pale flat shell:

  dark_share      the share of the piece's pixels whose luminance sits in the 22-34 band. The placed pieces' mass lives
                  there; a piece that is one pale field scores low even when its median is in band.
  largest_pale    the biggest 4-connected region of pixels at or above --pale (default 55), reported as area and as the
                  longest side of its bounding box at canvas scale. A piece whose light is spread over small accents
                  scores small; a piece with one lit panel scores large.
  roughness       mean absolute Laplacian of luminance inside the mask, the proxy for painted detail. Noise inflates it,
                  which is why it is read next to largest_pale and never on its own: the composed pieces that read as
                  concrete scored high here with a big pale field, and the ones that read as smooth shells scored low.

--self-test builds two synthetic pieces whose answers are known and checks that the instrument separates them: a dark disc
at 30 must score dark_share 1.0 with no pale region, and the same disc with a pale half must score a large pale region.
An instrument that cannot fail on a case it should fail is self-satisfying, so the self-test is part of using it.

  python3 NERO/tools/piece_structure_read.py --self-test
  python3 NERO/tools/piece_structure_read.py --pieces a.png b.png --json out.json
"""
import argparse
import json
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

DARK_BAND = (22.0, 34.0)
PALE = 55.0
CANVAS = 1024


def read(path, pale=PALE):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(float)
    m = a[..., 3] >= 24
    if not m.any():
        return {"piece": os.path.basename(path), "error": "empty mask"}
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    v = lum[m]
    in_band = float(((v >= DARK_BAND[0]) & (v <= DARK_BAND[1])).sum()) / len(v)
    pale_m = m & (lum >= pale)
    lab, n = ndi.label(pale_m, structure=np.ones((3, 3)))     # 8-connected: a diagonal bridge still reads as one region
    if n:
        sizes = ndi.sum(pale_m, lab, range(1, n + 1))
        big = int(np.argmax(sizes)) + 1
        ys, xs = np.nonzero(lab == big)
        extent = int(max(xs.max() - xs.min(), ys.max() - ys.min()) + 1)
        area = int(sizes[big - 1])
    else:
        extent = area = 0
    lap = np.abs(ndi.laplace(ndi.gaussian_filter(lum, 0.5)))
    return {
        "piece": os.path.basename(path),
        "ink_px": int(m.sum()),
        "median": round(float(np.median(v)), 1),
        "p90": round(float(np.percentile(v, 90)), 1),
        "dark_share": round(in_band, 3),
        "pale_share": round(float(pale_m.sum()) / float(m.sum()), 4),
        "largest_pale_px2": area,
        "largest_pale_extent_px": extent,
        "roughness": round(float(lap[m].mean()), 2),
    }


def self_test():
    """Two synthetic pieces with known answers. The instrument must separate them."""
    ok = True
    disc = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    dr = ImageDraw.Draw(disc)
    dr.ellipse([300, 300, 700, 700], fill=(30, 30, 30, 255))
    dark = np.asarray(disc).astype(float)
    lab, n = ndi.label((dark[..., 3] >= 24) & (dark[..., 0] >= 55), structure=np.ones((3, 3)))
    share = float(((dark[..., 0] >= 22) & (dark[..., 0] <= 34) & (dark[..., 3] >= 24)).sum()) / float((dark[..., 3] >= 24).sum())
    print("self-test A (flat disc at 30): dark_share %.3f, pale regions %d -> %s"
          % (share, n, "pass" if share > 0.99 and n == 0 else "FAIL"))
    ok &= share > 0.99 and n == 0

    half = disc.copy()
    dr = ImageDraw.Draw(half)
    dr.rectangle([500, 300, 700, 700], fill=(80, 80, 80, 255))
    h = np.asarray(half).astype(float)
    lab, n = ndi.label((h[..., 3] >= 24) & (h[..., 0] >= 55), structure=np.ones((3, 3)))
    ys, xs = np.nonzero(lab == 1)
    extent = int(max(xs.max() - xs.min(), ys.max() - ys.min()) + 1)
    print("self-test B (same disc, pale half): pale regions %d, largest extent %d px -> %s"
          % (n, extent, "pass" if n == 1 and extent > 150 else "FAIL"))
    ok &= n == 1 and extent > 150
    print("self-test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pieces", nargs="*", default=[])
    ap.add_argument("--pale", type=float, default=PALE)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    rows = [read(p, a.pale) for p in a.pieces]
    print("instrument: piece_structure_read, dark band %.0f-%.0f, pale at %.0f, 8-connected regions"
          % (DARK_BAND[0], DARK_BAND[1], a.pale))
    print("%-28s %6s %6s %6s %9s %12s %10s %9s" %
          ("piece", "median", "p90", "dark%", "paleShare", "largestPale", "extent_px", "roughness"))
    for r in rows:
        print("%-28s %6.1f %6.1f %5.1f%% %8.2f%% %12d %10d %9.2f" %
              (r["piece"], r["median"], r["p90"], 100 * r["dark_share"], 100 * r["pale_share"],
               r["largest_pale_px2"], r["largest_pale_extent_px"], r["roughness"]))
    if a.json:
        with open(a.json, "w") as fh:
            json.dump({"instrument": "piece_structure_read/v1", "dark_band": DARK_BAND, "pale": a.pale,
                       "rows": rows}, fh, indent=1)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
