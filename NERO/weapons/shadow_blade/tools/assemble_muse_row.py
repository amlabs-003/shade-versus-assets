#!/usr/bin/env python3
"""Assemble one animation row from Muse's raw frames: key, convert, build, measure.

usage: assemble_muse_row.py --anim JUMP --frames 6 [--family shadow_blade] [--dry-run]

Muse delivers each frame as a 1600 px square with a white ground and no alpha, so a row cannot go
straight into build_anim_sheets: the builder refuses content that would hang below the ground line,
and correctly. This script does the three steps between the delivery and the builder, in the order
the lane agreed on 2026-12-09:

1. Key. frameops.key_auto picks the light key from the border (these frames are white ground).
2. Convert. One factor per row, never per frame: factor = target body height / the row's tallest
   body height, measured on the weapon-removed body mask. One factor keeps the row's internal
   proportions, so the conversion cannot introduce frame-to-frame scale drift.
3. Build. build_anim_sheets.py at the family scale, then measure what came out.

The factor, the body height before and after, and the method are written to
NERO/manifests/canvas_conversion_<date>.json so the conversion is auditable rather than a number
someone has to trust. Muse's originals are never modified: the keyed and converted frames are
written to NERO/weapons/<family>/raw/, which is where a row's raws live beside its sheet.

Nothing here judges the artwork. It refuses to proceed when a measurement it depends on is missing,
and it reports numbers for a person to read.

Two measures are reported beside every row and neither is a pass line:

- The body-centroid y reversal count, using band_motion.stats with the instrument's own deadband.
  It is reported on every row and it is a flag for a person, not a pass line on any class, because
  the whole-silhouette centroid is cruder and noisier than the instrument's band series. Measured on
  the assembled rows: FALL 2 reversals over steps +48.1, -61.9, +17.4, which is the "variations on
  one stance" failure stated as a number; GET_UP 0 reversals over steps -25.1, -17.7, -12.3, -1.0,
  a body rising monotonically; and JUMP 4 reversals over +10.9, -45.6, +12.9, -17.3, +54.4, which is
  a correct jump. That last number is why this cannot be scored here: a jump alternates by nature and
  the raw centroid is jittery, so a limit on this series would fail a good row. The scored direction
  check stays with the instrument's own band series.

- NOT silhouette overlap. Adjacent-frame IoU was measured on 2026-12-09 and does not work as a
  repetition proxy on this rig: the flagged FALL row has the lowest overlap in the family at 0.385
  median while the breathing IDLE has the highest at 0.730, so an overlap test would clear the row
  that fails and fail the row that is correct. Do not re-propose it without beating those numbers.
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "NERO", "tools"))
sys.path.insert(0, "/downloads/work")

import band_motion as BM  # noqa: E402

FAMILY_SCALE = {"shadow_blade": 0.6991, "twin_fangs": 0.8138}
TARGET_BODY_HEIGHT = 1150.0   # stance_manifest family_figure_height for shadow_blade
FRAME = 1024
BASELINE = 968
MARGIN = 20
BUDGET = FRAME - 2 * MARGIN


def body_height(a):
    """Height of the weapon-removed body mask, in raw pixels. Raises when the mask is empty."""
    mask, _note = BM.body_mask(a, family=None)
    ys, _xs = np.nonzero(mask)
    if not len(ys):
        raise SystemExit("body mask is empty; refusing to measure this frame")
    return int(ys.max() - ys.min() + 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", default="shadow_blade")
    ap.add_argument("--anim", required=True)
    ap.add_argument("--frames", type=int, required=True)
    ap.add_argument("--target-body-height", type=float, default=TARGET_BODY_HEIGHT)
    ap.add_argument("--date", default="2026-12-09")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    if a.family not in FAMILY_SCALE:
        raise SystemExit("no family scale recorded for %r; add it rather than guessing one" % a.family)

    src = sorted(glob.glob(os.path.join(REPO, "NERO", "raws", a.family, a.anim, "*_raw.png")))
    if len(src) != a.frames:
        raise SystemExit("%s %s: %d raw frames on disk, %d expected. Refusing to build a partial row."
                         % (a.family, a.anim, len(src), a.frames))

    import frameops as F

    keyed, before = [], []
    for p in src:
        img, _frac, mode = F.key_auto(p)
        if mode == "alpha":
            raise SystemExit("%s already carries alpha; this script is for Muse's white-ground frames"
                             % os.path.basename(p))
        arr = np.asarray(img.convert("RGBA"))
        keyed.append(arr)
        before.append(body_height(arr))

    factor = a.target_body_height / max(before)
    after = []
    out_dir = os.path.join(REPO, "NERO", "weapons", a.family, "raw")
    for p, arr in zip(src, keyed):
        im = Image.fromarray(arr)
        w, h = im.size
        nw, nh = int(round(w * factor)), int(round(h * factor))
        small = im.resize((nw, nh), Image.LANCZOS)
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        canvas.paste(small, ((w - nw) // 2, (h - nh) // 2))
        after.append(body_height(np.asarray(canvas)))
        if not a.dry_run:
            n = os.path.basename(p).split("_")[0]
            canvas.save(os.path.join(out_dir, "%s_%s_%s.png" % (a.family, a.anim, n)))

    report = dict(family=a.family, anim=a.anim, frames=a.frames, factor=round(factor, 4),
                  body_height_before=dict(max=max(before), median=int(np.median(before)), per_frame=before),
                  body_height_after=dict(max=max(after), median=int(np.median(after)), per_frame=after),
                  dry_run=a.dry_run)
    if a.dry_run:
        print(json.dumps(report, indent=1))
        return

    # the builder takes every png in the directory it is given, so hand it a directory holding this
    # row and nothing else: the family raw dir carries every row's frames
    row_dir = tempfile.mkdtemp(prefix="assemble_%s_" % a.anim)
    for p in glob.glob(os.path.join(out_dir, "%s_%s_*.png" % (a.family, a.anim))):
        shutil.copy2(p, row_dir)
    sub = subprocess.run([sys.executable, os.path.join(REPO, "NERO", "tools", "build_anim_sheets.py"),
                          "--family", a.family, "--anim", a.anim, "--frames", str(a.frames),
                          "--frames-dir", row_dir, "--tier", "t1"],
                         capture_output=True, text=True)
    shutil.rmtree(row_dir, ignore_errors=True)
    if sub.returncode != 0:
        raise SystemExit("builder refused: %s" % (sub.stderr.strip() or sub.stdout.strip()))

    sheet = os.path.join(REPO, "NERO", "anim", a.family,
                         "anim_%s_%s_%dx1024_v01.png" % (a.family, a.anim, a.frames))
    im = Image.open(sheet)
    widest, clipped, heights = 0, [], []
    for c in range(im.width // FRAME):
        alpha = np.array(im.crop((c * FRAME, 0, (c + 1) * FRAME, im.height)))[:, :, 3]
        ys, xs = np.nonzero(alpha > 24)
        w = int(xs.max() - xs.min() + 1)
        widest = max(widest, w)
        heights.append(int(ys.max() - ys.min() + 1))
        if xs.min() < MARGIN or xs.max() > FRAME - 1 - MARGIN:
            clipped.append(c + 1)
    cy = []
    for c in range(im.width // FRAME):
        alpha = np.array(im.crop((c * FRAME, 0, (c + 1) * FRAME, im.height)))[:, :, 3]
        ys, _xs = np.nonzero(alpha > 24)
        cy.append(round(float(ys.mean()), 1))
    st = BM.stats(cy, loop=False)
    report.update(sheet=os.path.relpath(sheet, REPO), widest_cell_px=widest, budget_px=BUDGET,
                  clipped_frames=clipped, cell_heights=heights,
                  centroid_y=cy, vertical_travel_px=round(max(cy) - min(cy), 1),
                  centroid_y_reversals=st["reversals"],
                  centroid_y_steps=st["steps_px"],
                  repetition_note="reversals are a scored check only where the class has a "
                                  "direction requirement; elsewhere context, row unjudged")
    if clipped or widest > BUDGET:
        raise SystemExit("clip gate failed: widest %d against %d, clipped frames %s"
                         % (widest, BUDGET, clipped))

    rec_path = os.path.join(REPO, "NERO", "manifests", "canvas_conversion_%s.json" % a.date)
    rec = {}
    if os.path.exists(rec_path):
        rec = json.load(open(rec_path))
    rec.setdefault("taken_at", a.date)
    rec.setdefault("measure", "band_motion.body_mask, weapon removed, alpha>24, bounding-box height in raw px")
    rec.setdefault("target", "family figure height 1150 raw px")
    rec.setdefault("method", "one factor per row from the row's tallest body height, applied to every "
                             "frame of that row, LANCZOS, figure kept centred on its canvas; Muse "
                             "originals untouched at NERO/raws/<family>/<ANIM>/")
    rec.setdefault("rows", {})[a.anim] = dict(frames=a.frames, factor=round(factor, 4),
                                              body_height_before=report["body_height_before"],
                                              body_height_after=report["body_height_after"],
                                              widest_cell_px=widest)
    json.dump(rec, open(rec_path, "w"), indent=1)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
