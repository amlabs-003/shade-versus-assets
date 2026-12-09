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
import build_anim_sheets as B  # noqa: E402

FAMILY_SCALE = {"shadow_blade": 0.6991, "twin_fangs": 0.8138}


def family_target_height(family):
    """The family's own figure height from stance_manifest, so no family inherits another's.

    This was a hardcoded 1150 with a comment saying it was shadow_blade's. twin_fangs measures 988,
    and a constant like that is how a row gets converted to the wrong size while every number in the
    record still looks right.
    """
    p = os.path.join(REPO, "NERO", "manifests", "stance_manifest.json")
    fam = json.load(open(p)).get("families", {}).get(family, {})
    h = fam.get("family_figure_height")
    if not h:
        raise SystemExit("stance_manifest records no family_figure_height for %r; refusing to guess one" % family)
    return float(h)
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
    ap.add_argument("--target-body-height", type=float, default=None)
    ap.add_argument("--allow-provisional-reference", action="store_true",
                    help="use a family reference frame the manifest marks provisional and unused")
    ap.add_argument("--ref-frame", type=int, default=None,
                    help="1-based frame whose full silhouette sets the row's conversion factor. "
                         "The frame is chosen by eye as the upright one with the weapons held low, "
                         "and the frame number is recorded with the factor.")
    ap.add_argument("--date", default="2026-12-09")
    ap.add_argument("--src-dir", default=None,
                    help="directory holding the row's raws; default NERO/raws/<family>/<anim>")
    ap.add_argument("--cells", default=None,
                    help="one 1-based source index per cell, comma separated, for a row that spends one "
                         "drawing on more than one cell; default one raw per cell")
    ap.add_argument("--anchor", choices=("content", "sole"), default=None,
                    help="horizontal placement handed to the builder. content centres the content box, "
                         "which lets a weapon that reaches further on one frame drag the character "
                         "sideways; sole centres the feet. Omitted, it resolves by class: sole for a "
                         "grounded row, content for an airborne one, which has no stance to align on")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    # The gate is that the family has a recorded scale, not that this file holds a copy of it. It used
    # to be a two-entry dict here, so soul_reaper's recorded 0.6843 was invisible to the assembler while
    # the builder was already reading it from the manifest: the gate refused a family that had a number,
    # and a second copy is how a family gets converted at two different sizes. The manifest is the one
    # record; FAMILY_SCALE stays as an override for a family whose manifest entry is not written yet.
    _fam = (json.load(open(os.path.join(REPO, "NERO", "manifests", "stance_manifest.json")))
            .get("families", {}).get(a.family) or {})
    if a.family not in FAMILY_SCALE and not _fam.get("family_scale"):
        raise SystemExit("no family scale recorded for %r in stance_manifest and no override here; "
                         "add it rather than guessing one" % a.family)
    if a.anchor is None:
        # Main's ruling, 2026-12-09: every drawn row lands its figure somewhere different on the canvas,
        # so the feet are the reference and centring the content box is the fallback, not the rule. A
        # grounded row is anchored on the sole. An airborne row is not: its lowest mass is a dangling
        # foot or a trailing limb rather than a plant, so it keeps the content box.
        #
        # The anchor changes the pixels, so it is resolved in a fixed order rather than from the class
        # alone. A row whose conversion record carries an anchor re-runs at that anchor, which is what
        # makes a delivered row reproducible. A row with no record and no sheet is new and takes the
        # class rule. A row with a sheet but no recorded anchor was pasted before the anchor existed,
        # which means content, and it refuses rather than re-pasting itself under a new rule: the
        # operator says which one they want. The builder's own default stays content for the same
        # reason, so a direct builder call on an old row still reproduces it.
        _recp = os.path.join(REPO, "NERO", "manifests", "canvas_conversion_%s.json" % a.date)
        _rec_anchor = None
        if os.path.exists(_recp):
            _rec_anchor = ((json.load(open(_recp)).get("rows") or {}).get(a.anim) or {}).get("anchor")
        _sheet = os.path.join(REPO, "NERO", "anim", a.family,
                              "anim_%s_%s_%dx1024_v01.png" % (a.family, a.anim, a.frames))
        if _rec_anchor:
            a.anchor = _rec_anchor
        elif os.path.exists(_sheet):
            raise SystemExit(
                "%s %s already has a sheet and its conversion record carries no anchor, so it was pasted "
                "by centring the content box. Re-pasting it would change its pixels. Pass --anchor content "
                "to reproduce it or --anchor sole to re-align it on the feet, deliberately."
                % (a.family, a.anim))
        else:
            a.anchor = "content" if a.anim in B.AIRBORNE_ANIMS else "sole"
    if a.target_body_height is None:
        a.target_body_height = family_target_height(a.family)

    if a.ref_frame and not a.allow_provisional_reference:
        # A recorded reference that is marked unusable must not be picked up by a later session that
        # only remembers a number. twin_fangs' 1.0411 was measured in published frame space and is
        # provisional and unused until a delivered raw settles it. Checked before the raws are read so
        # the answer is the same whether or not frames have landed.
        try:
            rec_ref = (json.load(open(os.path.join(REPO, "NERO", "manifests", "stance_manifest.json")))
                       .get("families", {}).get(a.family, {}).get("conversion_reference") or {})
        except Exception:
            rec_ref = {}
        if rec_ref.get("usable") is False:
            raise SystemExit(
                "%s has a recorded conversion reference marked provisional and unused: %s Measure the factor on a "
                "delivered raw, or pass --allow-provisional-reference to override that deliberately."
                % (a.family, rec_ref.get("reason_not_used", "no reason recorded.")))

    src_dir = a.src_dir or os.path.join(REPO, "NERO", "raws", a.family, a.anim)
    src = sorted(glob.glob(os.path.join(src_dir, "*_raw.png")))
    if a.cells:
        cells = [int(x) for x in a.cells.split(",") if x.strip()]
        if len(cells) != a.frames:
            raise SystemExit("%d entries in --cells for a %d-cell row. One per cell, 1-based, into the "
                             "%d raws in %s." % (len(cells), a.frames, len(src), src_dir))
        if min(cells) < 1 or max(cells) > len(src):
            raise SystemExit("--cells %s reaches outside the %d raws in %s" % (a.cells, len(src), src_dir))
    else:
        cells = list(range(1, a.frames + 1))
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

    # One frame per family sets the factor, chosen by eye and named in the record. A per-frame measure
    # needs a body mask, and on a paired family the weapon-removed mask removes a blade on one frame
    # and the sash on another, so the per-frame maximum was measuring different things frame to frame.
    if a.ref_frame:
        if not 1 <= a.ref_frame <= len(keyed):
            raise SystemExit("--ref-frame %d is outside the row's %d frames" % (a.ref_frame, len(keyed)))
        ref = keyed[a.ref_frame - 1]
        ys_ref, _xs_ref = np.nonzero(ref[:, :, 3] >= 24)
        if not len(ys_ref):
            raise SystemExit("the reference frame is empty; refusing to derive a factor from it")
        ref_h = int(ys_ref.max() - ys_ref.min() + 1)
        factor = a.target_body_height / ref_h
        ref_note = dict(frame=a.ref_frame, full_silhouette_px=ref_h,
                        measure="full silhouette, alpha>=24, on the keyed raw before conversion")
    else:
        ref_h = None
        factor = a.target_body_height / max(before)
        ref_note = dict(frame=None, full_silhouette_px=None,
                        measure="per-row maximum of the weapon-removed body height; superseded where a "
                                "reference frame is named")
    after = []
    out_dir = os.path.join(REPO, "NERO", "weapons", a.family, "raw")
    converted = []
    for p, arr in zip(src, keyed):
        im = Image.fromarray(arr)
        w, h = im.size
        nw, nh = int(round(w * factor)), int(round(h * factor))
        small = im.resize((nw, nh), Image.LANCZOS)
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        canvas.paste(small, ((w - nw) // 2, (h - nh) // 2))
        converted.append(canvas)
        after.append(body_height(np.asarray(canvas)))
    # Cells, not frames. A row may spend one drawing on more than one cell: the victory row freezes on
    # its last drawn frame, so cells 4 to 6 are that frame again. Writing the same converted canvas into
    # each of those cells is what makes the hold pixel-identical instead of three near-copies, and it is
    # why the cells are named by cell index and the source of each cell is recorded below.
    if not a.dry_run:
        for i, c in enumerate(cells):
            converted[c - 1].save(os.path.join(out_dir, "%s_%s_%02d.png" % (a.family, a.anim, i + 1)))

    _anch = {}
    report = dict(family=a.family, anim=a.anim, frames=a.frames, factor=round(factor, 4),
                  anchor=a.anchor, sole_anchor=_anch,
                  src_dir=os.path.relpath(src_dir, REPO),
                  cell_map=dict(cells=cells, source_file=[os.path.basename(src[c - 1]) for c in cells]),
                  reference_frame=ref_note,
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
                          "--frames-dir", row_dir, "--tier", "t1", "--anchor", a.anchor],
                         capture_output=True, text=True)
    shutil.rmtree(row_dir, ignore_errors=True)
    if sub.returncode != 0:
        raise SystemExit("builder refused: %s" % (sub.stderr.strip() or sub.stdout.strip()))
    # The builder's own per-cell record, kept so the conversion record carries what the paste used: the
    # sole anchor, the same anchor on a narrower band, and the gap between them. No limit is attached to
    # the gap. It is a self-consistency check on the anchor definition, and where the two disagree the
    # strip is the place a person looks.
    try:
        _built = json.loads(sub.stdout)
    except Exception:
        _built = {}

    sheet = os.path.join(REPO, "NERO", "anim", a.family,
                         "anim_%s_%s_%dx1024_v01.png" % (a.family, a.anim, a.frames))
    im = Image.open(sheet)
    widest, clipped, heights, tops, feet = 0, [], [], [], []
    for c in range(im.width // FRAME):
        alpha = np.array(im.crop((c * FRAME, 0, (c + 1) * FRAME, im.height)))[:, :, 3]
        ys, xs = np.nonzero(alpha > 24)
        w = int(xs.max() - xs.min() + 1)
        widest = max(widest, w)
        heights.append(int(ys.max() - ys.min() + 1))
        tops.append(int(ys.min()))
        feet.append(int(ys.max()))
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
                  body_height_after_remeasured_diagnostic=report.pop("body_height_after", None),
                  sole_y=feet, sole_y_note="alpha bounding-box bottom per cell; information beside the "
                                            "strip, not a pass line",
                  centroid_y=cy, vertical_travel_px=round(max(cy) - min(cy), 1),
                  centroid_y_reversals=st["reversals"],
                  centroid_y_steps=st["steps_px"],
                  repetition_note="reversals are a scored check only where the class has a "
                                  "direction requirement; elsewhere context, row unjudged")
    # A fall row is judged on direction and class, not on the centroid series: frame 1 is the highest
    # cell in the row, every following cell sits lower, and the last cell is grounded. The centroid
    # column stays in the report as information for a person.
    fall_gate = None
    if a.anim.upper() == "FALL":
        # A landing is only expressible if the sole pins from contact onward, which the builder now does
        # for a class that ends grounded. The clauses, in order: frame 1 has the highest sole in the
        # row; the sole descends monotonically until the first cell that touches the ground line and
        # every cell from that one onward sits on it; and the body centroid descends monotonically
        # across the whole row, absorb included.
        contact = next((i for i, y in enumerate(feet) if y >= BASELINE - 2), None)
        c1 = feet[0] == min(feet)
        if contact is None:
            c2 = False
        else:
            pre = feet[:contact + 1]
            c2 = all(pre[i] <= pre[i + 1] for i in range(len(pre) - 1)) and \
                 all(y >= BASELINE - 2 for y in feet[contact:])
        c3 = all(cy[i] < cy[i + 1] for i in range(len(cy) - 1))
        fall_gate = dict(name="airborne_fall_direction",
                         clause1_frame1_highest_sole=bool(c1),
                         clause2_descends_to_contact_then_pinned=bool(c2),
                         clause3_centroid_descends_monotonic=bool(c3),
                         contact_cell=(contact + 1) if contact is not None else None,
                         sole_y=feet, centroid_y=cy, ground_line=BASELINE,
                         verdict="PASS" if (c1 and c2 and c3) else "FAIL")
    jump_gate = None
    if a.anim.upper() == "JUMP":
        # A jump starts on the ground, leaves it, and lands on it. The clauses exist to catch a jump
        # that never leaves the ground, which is what a fully pinned paste produces.
        LIFT_MIN = 20   # px above the ground line that counts as clearly off it
        peak = int(np.argmin(feet))
        j1 = feet[0] >= BASELINE - 2 and feet[-1] >= BASELINE - 2
        j2 = any(y <= BASELINE - LIFT_MIN for y in feet[1:-1])
        # a 2 px deadband, the same tolerance the contact test uses: a one-pixel rounding step between
        # two cells that both sit on the line is not a second peak, and a rule without it fails a
        # correct row on the paste's own rounding
        j3 = all(feet[i + 1] <= feet[i] + 2 for i in range(peak)) and \
             all(feet[i + 1] >= feet[i] - 2 for i in range(peak, len(feet) - 1))
        jump_gate = dict(name="airborne_jump_both_ends",
                         clause1_first_and_last_on_ground=bool(j1),
                         clause2_a_cell_clearly_airborne=bool(j2),
                         clause3_single_peak_rising_and_returning=bool(j3),
                         peak_cell=peak + 1, peak_sole_y=int(min(feet)), lift_min_px=LIFT_MIN,
                         deadband_px=2,
                         sole_y=feet, ground_line=BASELINE,
                         verdict="PASS" if (j1 and j2 and j3) else "FAIL")
    report["class_direction_gate"] = fall_gate
    report["class_shape_gate"] = jump_gate
    report["centroid_role"] = "information for a person on every row; a scored check only where a class has a direction requirement"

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
    expected = [round(v * factor, 1) for v in before]
    rec.setdefault("after_measure_note",
                   "body_height_after is not recorded. Re-measuring the converted frames does not "
                   "reconcile with before x factor, because the weapon-removal mask segments differently "
                   "at the converted resolution: on VICTORY 2 of 6 frames matched and 4 did not "
                   "(before 1321/1532/1386/1453/1499/1503 times 0.7507 against a re-measure of "
                   "676/1022/1090/1091/1125/1089). A column that cannot be reproduced is worse than no "
                   "column, so the record carries the measured before heights, the one factor, the "
                   "arithmetic expected heights, and the cell heights measured on the assembled sheet "
                   "(alpha>24 bounding box, weapon included, so larger than body height by design).")
    _bcell = _built.get("cells") or []
    _anch.update(dict(per_cell=[c.get("sole_anchor_px") for c in _bcell],
                 per_cell_2pct=[c.get("sole_anchor_2pct_px") for c in _bcell],
                 delta_px=[c.get("sole_anchor_delta_px") for c in _bcell],
                 note="the anchor the paste used, and the same anchor on the deepest 2 percent instead of "
                      "5. Agreement means the lowest mass is broad and foot-like; a large gap means "
                      "something narrow is down there and the strip is where to look. Recorded, not scored"))
    if any(d is not None for d in _anch["delta_px"]):
        _anch["max_abs_delta_px"] = round(max(abs(d) for d in _anch["delta_px"] if d is not None), 1)
    rec.setdefault("rows", {})[a.anim] = dict(
        frames=a.frames, factor=round(factor, 4), anchor=a.anchor, sole_anchor=_anch,
        cell_map=dict(cells=cells, source_file=[os.path.basename(src[c - 1]) for c in cells]),
        reference_frame=ref_note,
        body_height_before=report["body_height_before"],
        expected_body_height_after=dict(max=max(expected),
                                        median=round(float(np.median(expected)), 1),
                                        per_frame=expected),
        sheet_cell_heights=heights, widest_cell_px=widest)
    json.dump(rec, open(rec_path, "w"), indent=1)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
