"""Duplicate-frame check for delivered sprite sheets.

The brief's completion checklist (NERO_modular_asset_prompts.md, line 97)
lists "frames are duplicated" as a defect. A duplicated frame in a sprite row is a
frame that does not animate, and it survives every per-frame gate we have, because
each frame passes on its own. This measures it directly.

Two passes:

1. Within a row. Every frame against every other frame in the same row, at full
   resolution. Two frames are a duplicate pair when fewer than MIN_CHANGED_FRAC of
   the pixels differ by more than PIXEL_DELTA on any channel. The same measure is
   reported for consecutive frames, which is the "does this row animate at all"
   number.

2. Across the library. Every frame hashed and compared against every frame in every
   other sheet, so a frame reused between rows or between families shows up too.
   That is also the raw material for the brief's "no generic sword animation reused"
   item (line 470), which is the same comparison pointed across families instead of
   within one row.

Measured 2026-12-09 over 33 delivered sheets / 180 frames:
  within-row duplicate pairs: 0
  smallest consecutive change anywhere: 6.11% of pixels (void_spear VICTORY, last step)
  identical frames shared between different rows or families: 0
  byte-identical sheet files: 1 pair, void_spear ATTACK_1 v01 and v02
      (same sha256, both 6144x1024, 1,166,468 opaque px, all six frames equal).
      v02 is not a second attempt; it is a copy of v01 under a version name.

The threshold is a judgement, stated here so it can be argued with: a frame that
changes less than 0.05% of the canvas is not animating. Nothing delivered came close.
"""
from __future__ import annotations

import glob
import hashlib
import itertools
import os
import sys

import numpy as np
from PIL import Image

FRAME = 1024
PIXEL_DELTA = 8
MIN_CHANGED_FRAC = 0.0005


def load(path):
    """Return (sheet as int16 HxWx4, frame count)."""
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    if w % FRAME:
        raise SystemExit(f"{path}: width {w} is not a multiple of {FRAME}")
    return np.asarray(im, dtype=np.int16), w // FRAME


def _cell(a, i):
    return a[:, i * FRAME:(i + 1) * FRAME]


def changed_frac(a, b):
    """Fraction of pixels whose max-channel difference exceeds PIXEL_DELTA."""
    d = np.abs(a - b).max(axis=2)
    return float((d > PIXEL_DELTA).mean())


def row_report(path):
    """Consecutive steps and duplicate pairs for one sheet."""
    a, n = load(path)
    steps = [changed_frac(_cell(a, i), _cell(a, i + 1)) for i in range(n - 1)]
    dups = []
    for i, j in itertools.combinations(range(n), 2):
        f = changed_frac(_cell(a, i), _cell(a, j))
        if f < MIN_CHANGED_FRAC:
            dups.append((i + 1, j + 1, f))
    return {"path": path, "frames": n, "steps": steps, "duplicate_pairs": dups}


def library_scan(paths):
    """Identical frames anywhere, and byte-identical sheet files."""
    seen = {}
    files = {}
    for p in paths:
        files[p] = hashlib.sha256(open(p, "rb").read()).hexdigest()
        a, n = load(p)
        for i in range(n):
            h = hashlib.sha256(_cell(a, i).astype(np.uint8).tobytes()).hexdigest()
            seen.setdefault(h, []).append(f"{p} f{i + 1:02d}")
    shared = [v for v in seen.values() if len(v) > 1]
    by_hash = {}
    for p, h in files.items():
        by_hash.setdefault(h, []).append(p)
    same_file = [v for v in by_hash.values() if len(v) > 1]
    return {"shared_frames": shared, "identical_files": same_file}


def sheets(root="NERO/anim"):
    return [p for p in sorted(glob.glob(os.path.join(root, "*", "*.png")))
            if "/_pre_" not in p]


def main(argv):
    paths = argv[1:] or sheets()
    bad = 0
    for p in paths:
        r = row_report(p)
        print(f"{os.path.relpath(p)} | {r['frames']} frames | steps "
              + " ".join(f"{s * 100:.2f}" for s in r["steps"]))
        for i, j, f in r["duplicate_pairs"]:
            bad += 1
            print(f"   DUPLICATE f{i:02d} vs f{j:02d}  differing {f * 100:.4f}%")
    scan = library_scan(paths)
    for group in scan["shared_frames"]:
        bad += 1
        print("   IDENTICAL FRAMES: " + ", ".join(group))
    for group in scan["identical_files"]:
        bad += 1
        print("   IDENTICAL SHEET FILES: " + ", ".join(group))
    print(f"sheets {len(paths)} | duplicate findings {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
