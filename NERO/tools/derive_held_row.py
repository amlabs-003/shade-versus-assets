#!/usr/bin/env python3
"""Derive a held row from one drawn frame, by a bounded load parameter.

A hold class (IDLE, BLOCK, VICTORY) is a pose that is held, and drawing each of its frames as a new
generation is what has failed BLOCK three times in a row: the model produces four different stances and
the row becomes two or more blocks alternating. This tool takes one drawn frame and derives the rest
from those same pixels, so the character, the armour, the weapon, the material and the base cannot
drift, and the only thing that changes between cells is the body loading.

Three named shape parameters, each a fraction, each bounded, each independent:

  --compress   how much the body above the hip line shortens, as a fraction of figure height
  --drop       how far the hip line itself descends, as a fraction of figure height
  --widen      how much the stance widens, as a fraction of figure width, about the body's own axis

The load arc says how much of each parameter is applied on each cell:

  --arc 0,0.5,1,0.5    cell 1 is the drawing exactly as delivered, cell 3 is the peak load, cell 4 is
                       on its way back. A hold that loads and recovers, and nothing else.

Everything is recorded next to the strip: the source file and its hash, the three parameters, the arc,
and the applied pixel numbers per cell. Change a number and re-run; nothing is redrawn.

The sole is pinned to the baseline on every cell, so the feet cannot float, and each cell is centred on
its own content box, so the widening happens about the same axis in every cell.

Main's ruling, 2026-12-09: a delivered held row is the uniform method. A knee-led variant that shortens
the shin more than the torso was measured on the same frame and passes the gate, and it is a warp, so it
is not delivered: every cell of a delivered row is a resample of the same pixels. The numbers in
NERO/docs/BLOCK_DERIVATION.md are Muse's starting range, not a limit; main asked for a stronger peak on
2026-12-09 and got one. The clip gate is the
builder's: the widest cell must fit 1024 minus two margins, and content may not touch a cell edge.
"""
import argparse
import hashlib
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_anim_sheets as B

FRAME = B.FRAME
BASELINE = B.BASELINE
MARGIN = B.MARGIN

# Bounds. Past these the derivation stops reading as the same drawing being loaded and starts reading as
# a different pose, which is the failure it exists to prevent.
MAX_COMPRESS = 0.06
MAX_DROP = 0.08
MAX_WIDEN = 0.04
MAX_TOTAL = 0.12          # compress + drop, as a fraction of figure height
# The hip shear, main's ruling 2026-12-09: a bounded shear IS a resample of the same pixels, so it is
# allowed, where the knee-led variant was refused for reading as a different stance. Bounds so it cannot
# quietly become a re-pose: it is a fraction of figure width like the others, it counts against the same
# total cap, the sole stays pinned, and the head's x may not travel more than HEAD_X_TRAVEL_PX across the
# row at 1024. The eye on the contact sheet is still the test.
MAX_SHEAR = 0.02
HEAD_X_TRAVEL_PX = 6.0


def single_figure(rgba):
    """Refuse anything that is not one figure on one canvas.

    A strip handed over by mistake, or a frame with two poses on it, would otherwise be split into
    nonsense silently. The largest connected component has to carry almost all of the ink.
    """
    mask = rgba[:, :, 3] > B.ALPHA_MIN
    if not mask.any():
        raise SystemExit("refusing: the base frame is empty")
    comps = B.components(mask, 60)
    total = int(mask.sum())
    biggest = max(c["n"] for c in comps)
    if biggest < 0.85 * total:
        raise SystemExit(
            "refusing: the largest connected component is %d of %d ink pixels (%.1f%%), so this is not "
            "one figure on one canvas. A derived row needs a single drawn frame as its base."
            % (biggest, total, 100.0 * biggest / total))
    return mask


def remap(sub, drop_px, compress_px, widen_f, hip_f, ankle_f):
    """One drawn crop to one loaded crop, by a three-segment vertical remap and a ramped widening.

    Three vertical segments, four control points, and the two lowest are fixed:

      top      -> moves down by drop + compress
      hip      -> moves down by drop
      ankle    -> does not move
      sole     -> does not move

    So the torso above the hip shortens by compress_px, the shin between hip and ankle shortens by
    drop_px, and the foot below the ankle is carried through unchanged. The foot is the one thing this
    tool must not touch: a squashed boot changes the shape of its own contact patch, and the row's slide
    measure reads that as the foot moving. On the first build the squash alone put the contact group's
    centroid 12.2 px from where it started against a 14.0 px limit, with the sole in the same columns.

    The widening is ramped the same way: zero at the ankle, full at the hip and above, so the feet keep
    their own width and the body widens as it loads. A uniform stretch moved the planted boots outward
    and the row's own slide limit caught it.

    Sampling is bilinear on premultiplied colour, so transparent neighbours cannot bleed a dark fringe
    into the edge at these sizes.
    """
    h, w = sub.shape[:2]
    h_foot = max(2.0, ankle_f * h)
    h_shin = max(2.0, (hip_f - ankle_f) * h)
    h_torso = max(2.0, (1.0 - hip_f) * h)
    new_torso = h_torso - compress_px
    new_shin = h_shin - drop_px
    new_foot = h_foot
    if new_torso < 4 or new_shin < 4:
        raise SystemExit("refusing: the load parameters collapse a segment of the figure (torso %.1f, "
                         "shin %.1f px)" % (new_torso, new_shin))
    new_h = int(round(new_torso + new_shin + new_foot))
    new_w = int(round(w * (1.0 + widen_f)))

    j = np.arange(new_h, dtype=np.float64)
    src_y = np.empty(new_h, dtype=np.float64)
    t_end = new_torso
    s_end = new_torso + new_shin
    a = j < t_end
    b = (j >= t_end) & (j < s_end)
    c = j >= s_end
    src_y[a] = (j[a] + 0.5) * (h_torso / new_torso) - 0.5
    src_y[b] = h_torso + (j[b] - t_end + 0.5) * (h_shin / new_shin) - 0.5
    src_y[c] = h_torso + h_shin + (j[c] - s_end)
    src_y = np.clip(src_y, 0.0, h - 1.0)

    u = ((new_h - 1 - j) / max(1.0, new_h - 1.0) - ankle_f) / max(1e-6, 1.0 - ankle_f)
    ramp = np.clip(u / max(1e-6, hip_f - ankle_f), 0.0, 1.0)
    sx = 1.0 + widen_f * ramp
    xc_out, xc_src = (new_w - 1) / 2.0, (w - 1) / 2.0
    src_x = xc_src + (np.arange(new_w, dtype=np.float64)[None, :] - xc_out) / sx[:, None]
    src_x = np.clip(src_x, 0.0, w - 1.0)

    y0 = np.floor(src_y).astype(int)
    y1 = np.minimum(y0 + 1, h - 1)
    fy = (src_y - y0)[:, None, None]
    x0 = np.floor(src_x).astype(int)
    x1 = np.minimum(x0 + 1, w - 1)
    fx = (src_x - x0)[:, :, None]
    y0b, y1b = y0[:, None], y1[:, None]

    img = sub.astype(np.float64)
    alpha = img[:, :, 3:4] / 255.0
    pre = np.concatenate([img[:, :, :3] * alpha, img[:, :, 3:4]], axis=2)

    def bil(arr):
        top = arr[y0b, x0] * (1 - fx) + arr[y0b, x1] * fx
        bot = arr[y1b, x0] * (1 - fx) + arr[y1b, x1] * fx
        return top * (1 - fy) + bot * fy

    out = bil(pre)
    al = np.clip(out[:, :, 3:4], 0.0, 255.0)
    rgb = np.where(al > 1e-6, out[:, :, :3] * 255.0 / np.maximum(al, 1e-6), 0.0)
    return np.concatenate([np.clip(rgb, 0, 255), al], axis=2).astype(np.uint8)


def remap_uniform(sub, s_v, s_h, shear_px=0.0, hip_f=0.45, ankle_f=0.08, shear_top=0.25):
    """The same load as NERO/docs/BLOCK_DERIVATION.md specifies: one uniform scale per axis, applied to
    the whole layer, vertical anchored on the sole line and horizontal on the figure's centre.

    This exists so the two methods can be measured against each other rather than argued about. A uniform
    vertical scale shortens the boot along with everything else, and a uniform horizontal scale pushes the
    planted boots outward: both move the contact group even though the sole never leaves the ground line.
    """
    h, w = sub.shape[:2]
    new_h = max(4, int(round(h * s_v)))
    new_w = max(4, int(round(w * s_h)))
    j = np.arange(new_h, dtype=np.float64)
    src_y = (h - 1) - (new_h - 1 - j) * (h - 1) / max(1.0, new_h - 1.0)
    xc_out, xc_src = (new_w - 1) / 2.0, (w - 1) / 2.0
    # the hip shear: zero at and below the ankle, full at the hip and above, applied as a horizontal
    # displacement of the sample position so the sole and the boot never move. Positive shear moves the
    # upper body toward the facing side.
    jj = np.arange(new_h, dtype=np.float64)
    uu = ((new_h - 1 - jj) / max(1.0, new_h - 1.0) - ankle_f) / max(1e-6, 1.0 - ankle_f)
    up = np.clip(uu / max(1e-6, hip_f - ankle_f), 0.0, 1.0)          # 0 at the ankle, 1 at the hip
    # Above the hip the displacement tapers back to shear_top, so the hips travel and the head barely
    # does. That taper is what makes this a weight shift rather than a lean: a full-strength shear to the
    # top moved the head 17.2 px on the first run, past the 6 px bound, which is the bound doing its job.
    above = np.clip((uu - hip_f) / max(1e-6, 1.0 - hip_f), 0.0, 1.0)
    g = up * (1.0 - (1.0 - shear_top) * above)
    src_x = (xc_src + (np.arange(new_w, dtype=np.float64)[None, :] - xc_out) / s_h
             - (g * shear_px)[:, None])
    src_x = np.clip(src_x, 0.0, w - 1.0)
    src_y = np.clip(src_y, 0.0, h - 1.0)
    y0 = np.floor(src_y).astype(int); y1 = np.minimum(y0 + 1, h - 1)
    fy = (src_y - y0)[:, None, None]
    x0 = np.floor(src_x).astype(int); x1 = np.minimum(x0 + 1, w - 1)
    fx = (src_x - x0)[:, :, None]
    y0b, y1b = y0[:, None], y1[:, None]
    img = sub.astype(np.float64)
    pre = np.concatenate([img[:, :, :3] * (img[:, :, 3:4] / 255.0), img[:, :, 3:4]], axis=2)

    def bil(arr):
        top = arr[y0b, x0] * (1 - fx) + arr[y0b, x1] * fx
        bot = arr[y1b, x0] * (1 - fx) + arr[y1b, x1] * fx
        return top * (1 - fy) + bot * fy

    out = bil(pre)
    al = np.clip(out[:, :, 3:4], 0.0, 255.0)
    rgb = np.where(al > 1e-6, out[:, :, :3] * 255.0 / np.maximum(al, 1e-6), 0.0)
    return np.concatenate([np.clip(rgb, 0, 255), al], axis=2).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--family", required=True)
    ap.add_argument("--anim", required=True)
    ap.add_argument("--base", required=True, help="the one drawn frame")
    ap.add_argument("--frames", type=int, default=4)
    ap.add_argument("--brace", default="1.000:1.000,0.9775:1.015,0.955:1.030,0.9775:1.015",
                    help="per-cell vertical:horizontal scale, the form the derivation document writes "
                         "them in. The default is the standard main chose for BLOCK on 2026-12-09: the "
                         "peak at 0.955 shorter and 1.030 wider, half-load cells at 0.9775 and 1.015, "
                         "which is exactly half the peak in both axes. "
                         "Pass an empty string to drive the load from compress, drop, widen and arc")
    ap.add_argument("--compress", type=float, default=0.02)
    ap.add_argument("--drop", type=float, default=0.03)
    ap.add_argument("--widen", type=float, default=0.015)
    ap.add_argument("--shear", type=float, default=0.0,
                    help="hip shear, as a fraction of figure width: the upper body moves laterally over "
                         "the planted feet, zero at the ankle and full at the hip. Max %.3f" % MAX_SHEAR)
    ap.add_argument("--shear-top", type=float, default=0.25,
                    help="how much of the hip displacement survives at the top of the figure: the head "
                         "moves this fraction of the hip's travel. Keeps a weight shift from becoming a lean")
    ap.add_argument("--shear-arc", default=None,
                    help="per-cell signed fraction of the shear, for a weight shift that goes one way and "
                         "comes back; defaults to the load arc")
    ap.add_argument("--arc", default="0,0.5,1,0.5",
                    help="per-cell fraction of the peak load, one number per cell")
    ap.add_argument("--hip-fraction", type=float, default=0.45,
                    help="where the hip line sits, as a fraction of figure height above the sole")
    ap.add_argument("--ankle-fraction", type=float, default=0.08,
                    help="the top of the foot, as a fraction of figure height above the sole; nothing "
                         "below it is reshaped")
    ap.add_argument("--out", default=None)
    ap.add_argument("--params-out", default=None)
    ap.add_argument("--scale", type=float, default=None,
                    help="override the family scale recorded in the stance manifest")
    ap.add_argument("--uniform", action="store_true", default=True,
                    help="the delivered method (default): one uniform scale per axis over the whole "
                         "layer, vertical anchored on the sole, horizontal on the figure centre, with "
                         "compress + drop taken as the single vertical amount")
    ap.add_argument("--ramped", action="store_true",
                    help="the knee-led warp: measured, and ruled out by main on 2026-12-09. Every cell "
                         "of a delivered held row must be a resample of the same pixels, and this mode "
                         "warps them. Kept only so the comparison can be reproduced; do not deliver it")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    if not (0 <= a.compress <= MAX_COMPRESS):
        raise SystemExit("refusing: --compress %.4f is outside 0..%.2f" % (a.compress, MAX_COMPRESS))
    if not (0 <= a.drop <= MAX_DROP):
        raise SystemExit("refusing: --drop %.4f is outside 0..%.2f" % (a.drop, MAX_DROP))
    if not (0 <= a.widen <= MAX_WIDEN):
        raise SystemExit("refusing: --widen %.4f is outside 0..%.2f" % (a.widen, MAX_WIDEN))
    if not (0.0 <= a.shear <= MAX_SHEAR):
        raise SystemExit("refusing: --shear %.4f is outside 0..%.3f" % (a.shear, MAX_SHEAR))
    if a.compress + a.drop + a.shear > MAX_TOTAL:
        raise SystemExit("refusing: compress %.4f plus drop %.4f plus shear %.4f is %.4f, past the "
                         "%.2f total" % (a.compress, a.drop, a.shear,
                                         a.compress + a.drop + a.shear, MAX_TOTAL))
    brace = None
    if a.brace:
        brace = []
        for part in a.brace.split(","):
            v, _, hh = part.strip().partition(":")
            brace.append((float(v), float(hh)))
        if len(brace) != a.frames:
            raise SystemExit("refusing: %d brace entries for %d cells" % (len(brace), a.frames))
        # An idle breathes above its base frame as well as settling below it, so on that class the
        # vertical factor may pass 1. Every other hold only ever loads down. The ceiling is 5 percent
        # because past that a breath reads as a hop rather than a breath.
        _limit = 1.05 if a.anim.upper() == "IDLE" else 1.0
        if max(v for v, _ in brace) > _limit or min(v for v, _ in brace) <= 0:
            raise SystemExit("refusing: vertical scales must be above 0 and at most %.2f for %s"
                             % (_limit, a.anim))
    arc = [float(x) for x in a.arc.split(",")]
    shear_arc = [float(x) for x in a.shear_arc.split(",")] if a.shear_arc else list(arc)
    if len(shear_arc) != a.frames:
        raise SystemExit("refusing: %d shear-arc values for %d cells" % (len(shear_arc), a.frames))
    if max(abs(x) for x in shear_arc) > 1.0:
        raise SystemExit("refusing: shear-arc values are fractions of the shear, between -1 and 1")
    if len(arc) != a.frames:
        raise SystemExit("refusing: %d arc values for %d cells" % (len(arc), a.frames))
    if max(arc) > 1.0 or min(arc) < 0.0:
        raise SystemExit("refusing: arc values must be fractions of the peak between 0 and 1")

    rgba, how = B.load_rgba(a.base)
    single_figure(rgba)
    mask = rgba[:, :, 3] > B.ALPHA_MIN
    ys, xs = np.where(mask)
    y0, y1, x0, x1 = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
    sub = rgba[y0:y1 + 1, x0:x1 + 1]
    H = sub.shape[0]

    # Size. A drawn row reaches the sheet in two steps: the assembler scales the raw so the figure
    # stands at the family's own figure height, and the builder then applies the family scale. The
    # product of the two is target_figure_height / the raw figure height, which is what this uses, so a
    # derived row lands at exactly the size the drawn rows of its family land at. Both numbers come
    # from the stance manifest; neither is a constant here.
    fam = B.family_block(a.family) or {}
    if a.scale is not None:
        scale, scale_note = a.scale, "given on the command line"
    else:
        tfh = fam.get("target_figure_height")
        if not tfh:
            raise SystemExit("refusing: the family block for %s has no target_figure_height" % a.family)
        scale = float(tfh) / H
        scale_note = "target_figure_height %s / base figure height %d" % (tfh, H)

    sheet = Image.new("RGBA", (FRAME * a.frames, FRAME), (0, 0, 0, 0))
    report = []
    for i, f in enumerate(arc):
        if brace:
            s_v, s_h = brace[i]
            wid = s_h - 1.0
            drop_px = a.drop * H * f
            comp_px = a.compress * H * f
        else:
            drop_px = a.drop * H * f
            comp_px = a.compress * H * f
            wid = a.widen * f
            s_v = (H - (drop_px + comp_px)) / float(H)
            s_h = 1.0 + wid
        if a.ramped:
            cell = remap(sub, drop_px, comp_px, wid, a.hip_fraction, a.ankle_fraction)
        else:
            shear_px = a.shear * sub.shape[1] * shear_arc[i]
            cell = remap_uniform(sub, s_v, s_h, shear_px=shear_px,
                                 hip_f=a.hip_fraction, ankle_f=a.ankle_fraction,
                                 shear_top=a.shear_top)
        cim = Image.fromarray(cell)
        w = max(1, int(round(cim.width * scale)))
        h = max(1, int(round(cim.height * scale)))
        cim = cim.resize((w, h), Image.LANCZOS)
        if not B.fits_cell(w, FRAME // 2 - w // 2):
            raise SystemExit(
                "refusing: cell %d is %d px wide at the peak load and does not fit one %d px cell inside "
                "a %d px margin" % (i + 1, w, FRAME, MARGIN))
        if BASELINE - h + 1 < MARGIN:
            raise SystemExit("refusing: cell %d is %d px tall and would cross the top margin" % (i + 1, h))
        left = FRAME // 2 - w // 2
        top = BASELINE - h + 1
        sheet.paste(cim, (FRAME * i + left, top), cim)
        report.append({"cell": i + 1, "arc": f, "brace": [round(s_v, 4), round(s_h, 4)],
                       "shear_fraction": round(shear_arc[i], 4),
                       "shear_px": round(shear_px, 2),
                       "shear_out_px": round(shear_px * scale, 2),
                       "drop_px": round(drop_px, 2), "compress_px": round(comp_px, 2),
                       "widen_fraction": round(wid, 4),
                       "drop_out_px": round(drop_px * scale, 2),
                       "compress_out_px": round(comp_px * scale, 2),
                       "content_px": [w, h], "paste": [left, top, left + w, top + h]})

    # What the shear is for, recorded as a number rather than left to the eye: the alpha-weighted
    # centroid of each cell (a weight shift moves it, a symmetric widening cannot) and the x of the top
    # band of the cell (the head), whose travel across the row is the bound.
    arr = np.asarray(sheet.convert("RGBA")).astype(np.float64)
    for i, rec in enumerate(report):
        cell = arr[:, i * FRAME:(i + 1) * FRAME]
        al = cell[:, :, 3]
        ys, xs = np.where(al > B.ALPHA_MIN)
        if not len(xs):
            rec["centroid_x"] = None
            rec["head_x"] = None
            continue
        wsum = al[ys, xs].sum()
        rec["centroid_x"] = round(float((xs * al[ys, xs]).sum() / max(1e-9, wsum)), 2)
        top = ys.min()
        band = ys <= top + max(4, int(0.08 * (ys.max() - top)))
        rec["head_x"] = round(float((xs[band] * al[ys[band], xs[band]]).sum()
                                    / max(1e-9, al[ys[band], xs[band]].sum())), 2)
    heads = [r["head_x"] for r in report if r.get("head_x") is not None]
    cents = [r["centroid_x"] for r in report if r.get("centroid_x") is not None]
    head_travel = (max(heads) - min(heads)) if heads else None
    centroid_travel = (max(cents) - min(cents)) if cents else None
    if head_travel is not None and head_travel > HEAD_X_TRAVEL_PX:
        raise SystemExit("refusing: the head's x travels %.1f px across the row at %d px, past the %.1f "
                         "px bound: that is a lean, not a weight shift"
                         % (head_travel, FRAME, HEAD_X_TRAVEL_PX))

    params = {"family": a.family, "anim": a.anim, "derived_from": a.base,
              "derived_from_sha256": hashlib.sha256(open(a.base, "rb").read()).hexdigest(),
              "keying": how, "frames": a.frames,
              "method": ("three-segment vertical with the foot carried through, ramped widening "
                         "(RULED OUT by main 2026-12-09, do not deliver)" if a.ramped
                         else ("vertical scale about the sole line on a breathing curve, horizontal "
                               "unchanged, per the IDLE section of BLOCK_DERIVATION.md"
                               if a.anim.upper() == "IDLE"
                               else "uniform whole-layer scale per BLOCK_DERIVATION.md")),
              "brace": brace,
              "params": {"compress": a.compress, "drop": a.drop, "widen": a.widen,
                         "shear": a.shear, "shear_top": a.shear_top, "arc": arc, "shear_arc": shear_arc,
                         "hip_fraction": a.hip_fraction,
                         "ankle_fraction": a.ankle_fraction},
              "measured": {"centroid_x_per_cell": [r.get("centroid_x") for r in report],
                           "head_x_per_cell": [r.get("head_x") for r in report],
                           "centroid_travel_px": None if centroid_travel is None else round(centroid_travel, 2),
                           "head_x_travel_px": None if head_travel is None else round(head_travel, 2),
                           "head_x_travel_bound_px": HEAD_X_TRAVEL_PX},
              "scale": round(scale, 4), "scale_from": scale_note,
              "family_scale": fam.get("family_scale"), "figure_height_px": H,
              "content_box_source": [x0, y0, x1, y1],
              "baseline_px": BASELINE, "cells": report,
              "note": "Derived, not drawn. One delivered frame loaded by a bounded parameter; no new "
                      "pixels and no redraw. Change a parameter and re-run."}
    out = a.out or os.path.join(B.N, "anim", a.family,
                                "anim_%s_%s_%dx1024_v01.png" % (a.family, a.anim, a.frames))
    pout = a.params_out or os.path.join(B.N, "manifests", "drafts",
                                        "%s_%s_derived_params.json" % (a.family, a.anim))
    print(json.dumps(params, indent=1))
    if a.dry_run:
        print("dry run: nothing written")
        return
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    os.makedirs(os.path.dirname(pout), exist_ok=True)
    with open(pout, "w") as fh:
        json.dump(params, fh, indent=1)
    strip = sheet.resize((FRAME * a.frames // 3, FRAME // 3), Image.LANCZOS)
    bg = Image.new("RGBA", strip.size, (32, 30, 40, 255))
    bg.alpha_composite(strip)
    prev = os.path.join(os.path.dirname(out), "strip_" + os.path.basename(out))
    bg.convert("RGB").save(prev)
    print("wrote %s\nwrote %s\nwrote %s" % (out, pout, prev))


if __name__ == "__main__":
    main()
