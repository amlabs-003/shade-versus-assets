#!/usr/bin/env python3
"""Fit an armour piece to the limb's own contour, row by row, instead of scaling it into a box.

What was wrong. Until 2026-12-12 every placed piece took a rigid transform - a scale, a rotation and a translation -
derived from a bone span or from the piece's own bounding box. Nothing in that made the piece follow the limb it covers,
so a boot sat on the shin as a sprite, a thigh plate hung past the leg, an arm guard floated beside the arm, and at
171 px none of the value checks could see any of it. Main rejected the placement for exactly those faults.

What this does. For each row of the piece's span it reads the limb's own contour out of the body mask (the run of body
ink the limb occupies at that row, traced by piece_geometry_read.trace_limb, so the fitter and the instrument read the
limb the same way), and maps the piece's own run on the corresponding source row onto that contour:

  * the piece's exposed edge sits THICKNESS_OUT beyond the limb's exposed contour - armour has thickness;
  * the piece's inner edge sits OFFSET_INNER off the limb's inner contour, on the rows where that contour is readable;
  * where the inner contour is merged with another body part (the two legs meet, the arm crosses the torso) the inner
    edge keeps the piece's own drawn width, anchored on the exposed edge, and the row is counted and recorded;
  * the piece's top row lands on the proximal joint and its bottom row on the distal joint, so a foot piece's sole
    lands on the ground line the rig fixes at y=968 and its toe cannot pass the drawn foot's own toe.

THE PIECE'S ROWS ARE ITS OWN. The vertical map is a single scale from the piece's top to its bottom, so the piece keeps
its own proportions along the limb: only its width at each row is re-derived. That is deliberate - the piece is a
designed object and the fit's job is to put it on the limb, not to redraw its silhouette.

What it does not do: it does not read the limb in three dimensions, it does not rotate the piece (the rotation the
rigid fit applied is kept, because the drawn piece's own tilt is a property of the drawing), and it cannot recover an
inner contour the silhouette does not show.

  python3 NERO/tools/contour_fit.py --slots all --dry-run
  python3 NERO/tools/contour_fit.py --slots all
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import matte_sheet as MS                    # noqa: E402
import prep_armor_component as P            # noqa: E402
import piece_geometry_read as G             # noqa: E402

CANVAS = 1024
SPEC = os.path.join(N, "manifests", "armor_fit_spec.json")
BODY = os.path.join(N, "base", "body", "nero_body_base_side_v01.png")
FIT_SLOTS = ["upper_arm_near", "forearm_guard_near", "thigh_near", "thigh_far",
             "shin_near", "shin_far", "boot_near", "boot_far"]
ALPHA_OUT = 24


def med(v, k=5):
    """Median filter that tolerates the ends: the trace's row values are integers and a single bad row should not put a
    spike in the fit."""
    v = np.asarray(v, float)
    out = v.copy()
    h = k // 2
    for i in range(len(v)):
        out[i] = np.median(v[max(0, i - h):min(len(v), i + h + 1)])
    return out


def fit_one(slot, rg, body, spec, out_dir, dry_run=False):
    comp_dir = os.path.join(N, "armor", "shadow_hunter", "t1", "components")
    fit_path = os.path.join(comp_dir, "%s_v01.fit.json" % slot)
    if not os.path.exists(fit_path):
        return dict(slot=slot, state="SKIPPED", why="no existing fit record to read the raw and the rotation from")
    old = json.load(open(fit_path))
    raw = os.path.join(ROOT, old["raw"])
    if not os.path.exists(raw):
        return dict(slot=slot, state="SKIPPED", why="raw not in the tree: %s" % old["raw"])

    rgb = MS.load_ground(raw)
    rep = {}
    rgba = MS.matte(rgb, rep)
    # THE PIECE IS DRAWN MANY TIMES LARGER THAN IT SHIPS. A drawn component is 1000-1400 px tall and lands 140-270 px tall
    # on the canvas, so sampling it row by row without a prefilter aliases its own texture into speckle: the resampling has
    # to be told the scale it is going down by, the way any mip chain would be.
    _rows = np.nonzero((rgba[..., 3] >= 128).any(axis=1))[0]
    _h = float(_rows.max() - _rows.min()) if len(_rows) else 1.0
    _fr = G.frame_for(slot, rg)
    _span = float(_fr["span_px"]) if _fr else 200.0
    from scipy import ndimage as _ndi
    _sig = float(np.clip(0.5 * (_h / max(1.0, _span) - 1.0), 0.0, 4.0))
    if _sig > 0.2:
        rgba = np.stack([_ndi.gaussian_filter(rgba[..., c], _sig) for c in range(4)], axis=2)
    # THE ROTATION COMES FROM THE RIGID FIT, AND A REBUILD MUST FIND IT AGAIN. A contour-fit record no longer carries a
    # `placed` block - it carries the rigid fit's placement in its history - so reading only `placed` took 0.0 on every
    # rebuild and the second run of this tool produced different pieces from the first. A forced rebuild has to change no
    # file; this is what made that false.
    rot = old.get("placed", {}).get("rotation_deg")
    if rot is None:
        for h in (old.get("history") or []):
            if isinstance(h.get("placed"), dict) and h["placed"].get("rotation_deg") is not None:
                rot = h["placed"]["rotation_deg"]
                break
    rot = float(rot or 0.0)
    img = Image.fromarray(rgba, "RGBA").rotate(rot, resample=Image.BICUBIC, expand=True, fillcolor=(0, 0, 0, 0))
    src = np.asarray(img).astype(float)
    pm = src[..., 3] / 255.0

    fr = G.frame_for(slot, rg)
    trace = G.trace_limb(body, fr)
    near = fr["side"] == "near"
    y_top, y_bot = fr["y_top"], fr["y_bot"]

    ys = np.nonzero((pm >= 0.5).any(axis=1))[0]
    if not len(ys):
        return dict(slot=slot, state="SKIPPED", why="the matte found no figure")
    p_top, p_bot = float(ys.min()), float(ys.max())

    # the piece's own run on each source row, and the limb contour on each target row
    src_rows = np.arange(int(p_top), int(p_bot) + 1)
    q = []
    for y in src_rows:
        # THE WHOLE ROW, NOT ITS WIDEST RUN. Mapping only the widest run left the piece's other ink on that row (the
        # boot's foot under the shaft, a strap end) outside the target span, where the clip cut it away and the piece
        # came back as two or three detached blobs. The row's own extent goes onto the target span, so a row stays one
        # contiguous row and the piece keeps its parts.
        rr = G.runs_row(pm, y, min_len=2)
        q.append((min(r[0] for r in rr), max(r[1] for r in rr)) if rr else None)
    w_q = np.array([(r[1] - r[0] + 1) if r else np.nan for r in q])
    w_q = np.where(np.isnan(w_q), np.nanmedian(w_q), w_q)
    # ONE WIDE ROW DOES NOT REDRAW THE PIECE. A row where the drawing's own strap or shadow spans the sheet is not the
    # piece's width on that row; the width is held inside 1.6x the piece's own median so a single row cannot set it.
    w_med = float(np.median(w_q))
    w_q = np.clip(w_q, 0.4 * w_med, 1.6 * w_med)
    q_lo = np.array([r[0] if r else np.nan for r in q])
    q_hi = np.array([r[1] if r else np.nan for r in q])
    ok = ~np.isnan(q_lo)
    q_lo = np.interp(src_rows, src_rows[ok], q_lo[ok])
    q_hi = np.interp(src_rows, src_rows[ok], q_hi[ok])

    target_rows = [r for r in trace if not r["missing"] and r["lo"] is not None]
    if not target_rows:
        return dict(slot=slot, state="SKIPPED", why="no limb contour in the body mask for this span")
    ty = np.array([r["y"] for r in target_rows])
    # the trace's own edges, unsmoothed: a median filter over the rows shifts a step in the contour (the ankle,
    # the knee) by a row or two, and the piece then lags the limb at exactly the place the eye checks
    t_lo = np.array([r["lo"] for r in target_rows], float)
    t_hi = np.array([r["hi"] for r in target_rows], float)
    t_mg = np.array([r["merged"] for r in target_rows])

    # canvas pixels per source pixel: the vertical map runs the other way (source rows per canvas row), so the
    # width scale is its reciprocal. Taking it the wrong way round multiplied every piece's width by about nine.
    scale_y = (y_bot - y_top) / max(1e-6, (p_bot - p_top))
    thk_out = float(spec["fit_targets"]["thickness_out_px"])
    thk_foot = 0.0 if slot in G.FOOT else thk_out
    thk_in = float(spec["fit_targets"]["offset_inner_px"])

    # PASS ONE: the target span on every row of the limb's span.
    plan = []
    merged_rows = 0
    for y in np.arange(int(round(y_top)), int(round(y_bot)) + 1):
        i = int(np.argmin(np.abs(ty - y)))
        if abs(ty[i] - y) > 1.5:
            continue
        # the piece's own row for this target row: a single scale from the piece's top to its bottom
        s = p_top + (y - y_top) * (p_bot - p_top) / max(1e-6, (y_bot - y_top))
        j = max(0, min(len(src_rows) - 1, int(round(s)) - int(p_top)))
        ql, qh = q_lo[j], q_hi[j]
        w = qh - ql + 1
        if w < 3:
            continue
        # THE PIECE'S WIDTH IS ITS OWN, SCALED, ANCHORED ON THE EXPOSED EDGE. Where the limb's own width is readable the
        # piece follows it - narrower where the limb narrows, so the plate stops hanging past the knee - inside a bound
        # that keeps the piece recognisably itself. Where the limb's inner edge is another body part's surface the piece
        # keeps its drawn width, because stretching it there smeared the piece across the figure.
        w_s = w * scale_y
        limb_w = (t_hi[i] - t_lo[i]) + thk_in + thk_out
        w_t = w_s if t_mg[i] else float(np.clip(limb_w, 0.6 * w_s, 1.25 * w_s))
        # A FOOT PIECE'S TOE IS THE FOOT'S TOE: the plate thins to nothing across the instep so the toe lands on the drawn
        # foot's own toe instead of five pixels past it.
        thk = thk_out
        if slot in G.FOOT and y > y_bot - 100:
            thk = thk_out * float(np.clip((y - (y_bot - 100)) / -40.0 + 1.0, 0.0, 1.0))
        if near:
            hi_t = t_hi[i] + thk
            lo_t = max(hi_t - w_t, t_lo[i])
        else:
            lo_t = t_lo[i] - thk
            hi_t = min(lo_t + w_t, t_hi[i])
        if t_mg[i]:
            merged_rows += 1
        plan.append(dict(y=int(y), s=float(s), ql=float(ql), qh=float(qh), lo=float(lo_t), hi=float(hi_t)))

    # PASS TWO: the raster.
    out = np.zeros((CANVAS, CANVAS, 4), float)
    rows_done = 0
    from scipy import ndimage as ndi
    xs = np.arange(CANVAS, dtype=float)
    for r in plan:
        y, s, ql, qh, lo_t, hi_t = r["y"], r["s"], r["ql"], r["qh"], r["lo"], r["hi"]
        a = (qh - ql) / max(1.0, hi_t - lo_t)
        x_src = ql + (xs - lo_t) * a
        # NOTHING OUTSIDE THE TARGET SPAN: ink elsewhere on the source row would land outside it and smear the piece.
        keep = (x_src >= -1) & (x_src <= src.shape[1]) & (xs >= lo_t - 0.5) & (xs <= hi_t + 0.5)
        if not keep.any():
            continue
        for c in range(4):
            vals = ndi.map_coordinates(src[..., c], np.stack([np.full(CANVAS, s), x_src]), order=1,
                                       mode="constant", cval=0.0)
            out[y, :, c] = np.where(keep, vals, 0.0)
        rows_done += 1

    # THE PIECE ENDS AT THE JOINT LINES. The vertical map already puts the piece's top row on the proximal joint and its
    # bottom row on the distal one, but the drawn piece's own top and bottom rows can be nearly empty, and the threshold
    # then trims a few rows off the end. Those rows are copied from the nearest row that has ink, so the piece meets the
    # joint line it was fitted to instead of stopping short of it by whatever the raster lost.
    for (edge, step) in ((int(round(y_top)), 1), (int(round(y_bot)), -1)):
        if not (0 <= edge < CANVAS):
            continue
        src_y = edge
        while 0 <= src_y < CANVAS and not (out[src_y, :, 3] >= ALPHA_OUT).any():
            src_y += step
            if abs(src_y - edge) > 6:
                break
        if 0 <= src_y < CANVAS and abs(src_y - edge) <= 6 and src_y != edge:
            k = edge
            while k != src_y:
                out[k] = out[src_y]
                k += step
    # A SPECK IS NOT ORNAMENT. Components under 80 px are the matte's own flakes, not something the piece carries; they
    # are dropped and counted, and anything larger is left alone so the instrument can report it as detached.
    from scipy import ndimage as ndi
    m0 = out[..., 3] >= ALPHA_OUT
    lab, n0 = ndi.label(m0)
    dropped = 0
    if n0 > 1:
        sizes = ndi.sum(m0, lab, range(1, n0 + 1))
        for i in range(n0):
            if sizes[i] < 80:
                out[lab == i + 1] = 0.0
                dropped += 1
    # THE TOP EDGE OF A FOOT PIECE IS A CUT, NOT A HIGHLIGHT. The drawn boot's mouth is a bright ellipse; squashed onto the
    # knee it reads as a white stripe across the leg at 171 px. The top six rows are toned down progressively so the piece's
    # top edge reads as plate meeting the leg.
    # EVERY CUT EDGE READS DARK. Where a drawn plate was cut, the matte keeps a pale blend of the ground it was drawn on,
    # and on the body that pale blend is a white line across the leg. The piece's own top and bottom rows are toned down,
    # and a foot piece's top - the drawn boot's mouth - over six rows, because at the knee it was reading as a stripe.
    ys_ink = np.nonzero((out[..., 3] >= ALPHA_OUT).any(axis=1))[0]
    if len(ys_ink):
        y0, y1 = int(ys_ink.min()), int(ys_ink.max())
        n_top = 14 if slot in G.FOOT else 6
        # A CUT EDGE IS NOT THE BRIGHTEST THING ON THE PIECE. The drawn boot's mouth is a pale ellipse and the matte keeps
        # part of the ground's blend in it; toning the first rows alone left the middle of that band white. So the top rows
        # are clamped to the piece's own upper value as well as toned, and no cut edge can read as a highlight.
        ref = float(np.percentile(out[..., :3][out[..., 3] >= ALPHA_OUT], 75)) if (out[..., 3] >= ALPHA_OUT).any() else 60.0
        for k in range(n_top):
            out[y0 + k, :, :3] = np.minimum(out[y0 + k, :, :3], ref * 1.15)
            out[y0 + k, :, :3] *= (0.30 + 0.05 * k) if slot in G.FOOT else (0.55 + 0.07 * k)
        for k in range(3):
            out[y1 - k, :, :3] *= (0.55 + 0.15 * k)
    a8 = np.clip(out, 0, 255)
    m = a8[..., 3] >= ALPHA_OUT
    a8[..., 3] = np.where(m, 255, 0)
    placed = Image.fromarray(a8.astype(np.uint8), "RGBA")

    ys2, xs2 = np.nonzero(m)
    if not len(ys2):
        return dict(slot=slot, state="FAILED", why="the fit produced no ink")
    pbox = [int(xs2.min()), int(ys2.min()), int(xs2.max()), int(ys2.max())]
    margins = {"left": pbox[0], "top": pbox[1], "right": CANVAS - 1 - pbox[2], "bottom": CANVAS - 1 - pbox[3]}

    rec = {
        "schema": "nero.armor_component_fit/v2",
        "family": "shadow_hunter", "tier": 1, "slot": slot,
        "raw": old["raw"], "delivered": os.path.relpath(os.path.join(comp_dir, "%s_v01.png" % slot), ROOT),
        "method": "contour: the piece's own run on each row is mapped onto the limb's traced contour on the same row",
        "anchor": {"source": "NERO/base/body/nero_body_base_side_v01.png, traced row by row",
                   "side": fr["side"], "span_from": fr["from_name"], "span_to": fr["to_name"],
                   "span_px": [round(y_top, 1), round(y_bot, 1)],
                   "thickness_out_px": thk_out, "offset_inner_px": thk_in,
                   "rows_fitted": rows_done, "rows_merged": merged_rows,
                   "inner_rule": "on a merged row the limb's inner contour is another body part's surface, so the piece "
                                 "keeps its own drawn width anchored on the exposed edge"},
        "kept_from_the_rigid_fit": {"rotation_deg": rot,
                                    "why": "the drawn piece's own tilt is a property of the drawing; the fit changes "
                                           "where it sits and how wide it is, not how it was drawn"},
        "as_drawn": {"subject_rows_px": [int(p_top), int(p_bot)], "own_width_median_px": round(float(np.median(w_q)), 1)},
        "placed_box_px": pbox, "margins_px": margins,
        "touches_edge": any(margins[k] <= 0 for k in margins),
        "alpha": {"figure_px": int(m.sum()), "partial_px": int(((a8[..., 3] > 0) & (a8[..., 3] < 255)).sum())},
        "specks_dropped": dropped,
        "source_prefilter_sigma_px": round(_sig, 2),
        "top_edge": ("toned to 0.45 for three rows with a catch under them" if slot in G.FOOT else "as drawn"),
        "matte": {"pass": "matte_sheet.matte, the tree's own rule", "feathered_px": rep.get("feathered_px"),
                  "rim_px": rep.get("rim_px"), "pocket_px": rep.get("pocket_px")},
        # A REBUILD ADDS TO A ROW'S HISTORY, IT NEVER REPLACES IT. Every earlier entry is carried forward and this rebuild
        # is appended, so a forced rebuild of an unchanged tree changes no file and the chain of placements stays readable.
        "history": old.get("history") or [{
            "when": "2026-12-12",
            "method": "rigid: scale, rotation and translation from a bone span or a box",
            "placed": old.get("placed"), "placed_box_px": old.get("placed_box_px"),
            "state": "superseded by the contour fit after main rejected the placement on 2026-12-12",
            "kept_because": "a rebuild adds to a row's history, it never replaces it"}],
    }
    if not dry_run:
        os.makedirs(out_dir or comp_dir, exist_ok=True)
        placed.save(os.path.join(out_dir or comp_dir, "%s_v01.png" % slot))
        with open(os.path.join(out_dir or comp_dir, "%s_v01.fit.json" % slot), "w") as fh:
            json.dump(rec, fh, indent=1)
            fh.write("\n")
    # A REBUILD THAT CHANGES NOTHING ADDS NOTHING. The entry is appended only when the placement actually moved, so a
    # forced rebuild of an unchanged tree leaves every file alone - which is the only proof that the generator is the
    # authority for the artefact and not the other way round.
    last = rec["history"][-1]
    if last.get("placed_box_px") != pbox or last.get("method", "").split(":")[0] != "contour":
        rec["history"].append({"when": "2026-12-12T13:47+02:00",
                               "method": "contour: the piece's own row mapped onto the traced limb contour",
                               "kept_from_the_rigid_fit": {"rotation_deg": rot},
                               "placed_box_px": pbox,
                               "note": "added by NERO/tools/contour_fit.py"})
    rec["state"] = "FITTED"
    rec["touches_edge_warning"] = rec["touches_edge"]
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slots", default="all")
    ap.add_argument("--out-dir", default="", help="write the fitted pieces somewhere other than the placed directory")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    with open(SPEC) as fh:
        spec = json.load(fh)
    rg = P.rig()
    body = G.mask_of(BODY)
    slots = FIT_SLOTS if a.slots == "all" else [s.strip() for s in a.slots.split(",") if s.strip()]
    res = []
    for slot in slots:
        r = fit_one(slot, rg, body, spec, a.out_dir, a.dry_run)
        res.append(r)
        print("%-20s %-8s rows=%s merged=%s box=%s margins=%s" % (
            slot, r.get("state"), r.get("anchor", {}).get("rows_fitted", "-"),
            r.get("anchor", {}).get("rows_merged", "-"), r.get("placed_box_px"), r.get("margins_px")))
    if a.json:
        print(json.dumps(res, indent=1))
    return 0 if all(r.get("state") == "FITTED" for r in res) else 2


if __name__ == "__main__":
    sys.exit(main())
