#!/usr/bin/env python3
"""Adjacent-frame silhouette step: the smallest and largest change between neighbours in a row.

A row that repeats a pose stutters and a row that jumps too far snaps, and both are one number
between neighbours. The measure is the same one audit_row.py uses for duplicate poses, the XOR of
two frames' alpha masks as a fraction of the frame, applied to neighbours only, so a number here and
a number in the audit mean the same thing.

No weapon, no socket, no pose model, no image call. It works on every family.

Usage:
  python3 NERO/tools/frame_step.py                 # every delivered sheet, worst stutter first
  python3 NERO/tools/frame_step.py --family X --anim A
  python3 NERO/tools/frame_step.py --json PATH

Read it as: min is the tightest step in the row and the pair that owns it, max is the widest, and
ratio is min over the row's own median step. Ratio is what separates a stutter from a quiet row: a
breathing idle can sit at 1 to 3 percent on every pair and be correct, while one pair at a fifth of
the row's own median is a repeated pose whatever the absolute number is.
"""
import argparse, glob, json, os, re, statistics, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
FRAME = 1024
ALPHA_MIN = 24
NAME = re.compile(r"anim_(.+?)_([A-Z_0-9]+)_(\d+)x1024_v01\.png$")


def masks(path):
    im = Image.open(path).convert("RGBA")
    n = im.width // FRAME
    return [np.array(im.crop((i * FRAME, 0, (i + 1) * FRAME, FRAME)))[:, :, 3] > ALPHA_MIN
            for i in range(n)]


def row_steps(path):
    ms = masks(path)
    steps = [(i + 1, i + 2, float(np.logical_xor(ms[i], ms[i + 1]).mean()))
             for i in range(len(ms) - 1)]
    if not steps:
        return None
    vals = [s[2] for s in steps]
    lo = min(steps, key=lambda s: s[2])
    hi = max(steps, key=lambda s: s[2])
    med = statistics.median(vals)
    return {"frames": len(ms), "min": lo[2], "min_pair": [lo[0], lo[1]],
            "max": hi[2], "max_pair": [hi[0], hi[1]], "median": med,
            "ratio": (lo[2] / med) if med else None, "steps": steps}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family")
    ap.add_argument("--anim")
    ap.add_argument("--json")
    a = ap.parse_args()
    paths = []
    if a.family:
        paths = sorted(glob.glob(os.path.join(N, "anim", a.family, "anim_%s_%s_*x1024_v01.png"
                                              % (a.family, a.anim))))
    else:
        for fam in sorted(os.listdir(os.path.join(N, "anim"))):
            d = os.path.join(N, "anim", fam)
            if fam.startswith("_") or not os.path.isdir(d):
                continue
            paths += sorted(glob.glob(os.path.join(d, "anim_*.png")))
    out = {}
    rows = []
    for p in paths:
        m = NAME.match(os.path.basename(p))
        if not m:
            continue
        r = row_steps(p)
        if r is None:
            continue
        out["%s/%s" % (m.group(1), m.group(2))] = r
        rows.append((m.group(1), m.group(2), r))
    rows.sort(key=lambda t: t[2]["min"])
    print("%-28s %5s %8s %10s %8s %8s" % ("row", "min%", "pair", "max%", "pair", "min/median"))
    for fam, anim, r in rows:
        print("%-28s %5.2f  f%d-f%d   %5.2f  f%d-f%d   %6.2f"
              % (fam + "/" + anim, r["min"] * 100, r["min_pair"][0], r["min_pair"][1],
                 r["max"] * 100, r["max_pair"][0], r["max_pair"][1], r["ratio"]))
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)
        print("wrote %s" % a.json)


if __name__ == "__main__":
    main()
