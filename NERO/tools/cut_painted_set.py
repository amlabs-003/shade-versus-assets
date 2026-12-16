#!/usr/bin/env python3
"""Cut the whole armour set out of ONE painted full-figure image, then fit and read each piece.

Why this exists. An isolated garment draw comes back as a three-quarter product shot and cannot hold the side camera,
which is why six cuirass draws and a composed plate all failed. A full-figure side view the generator can do - draw 03 is
one. So the set is painted once, on one body, wearing the whole tier-1 armour, and the pieces are cut out of that single
image: one hand across every piece, painted surfaces, proportions that belong to one drawing.

How a piece is cut. The fitted component already says, in rig coordinates, exactly where each slot sits on the body - its
alpha mask IS the slot's region, contour-fitted. So the painted figure is brought onto the rig's own frame (crown to sole,
body centre line) and each slot's pixels are sampled through that alignment. Nothing is re-shaped here: the cut keeps the
generator's own painted edge wherever the mask boundary runs inside the armour, and the contour fit and the geometry read
that follow are the ones already in the tree.

What it cannot do: it cannot invent armour the drawing did not paint. Where the painted figure is bodysuit inside a slot's
region, the cut piece is bodysuit, and the geometry read will still say the piece is fitted - because it is. That is a
drawing failure and it has to be judged on the image, not on the table; the checks for it are in
NERO/manifests/armor_set_style_checks.json.

  python3 NERO/tools/cut_painted_set.py --image NERO/raws/armor/shadow_hunter/t1/cuirass_t1_draw03.png --out-dir /tmp/cut
  python3 NERO/tools/cut_painted_set.py --image <draw.png> --out-dir NERO/raws/armor/shadow_hunter/t1/cut_set_v01
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
from scipy import ndimage                    # noqa: E402
import matte_sheet as MS                     # noqa: E402
import prep_armor_component as P             # noqa: E402
import piece_geometry_read as G              # noqa: E402

CANVAS = 1024
BODY = os.path.join(N, "base", "body", "nero_body_base_side_v01.png")
COMP = os.path.join(N, "armor", "shadow_hunter", "t1", "components")
SPEC = os.path.join(N, "manifests", "armor_fit_spec.json")
ALPHA = 24
WHITE_GROUND_MIN = 200      # a border this bright is the animation route's white ground
GROUND_DIST = 12            # max-channel distance from the border colour that still counts as ground


def key_border_colour(rgb):
    """Alpha from a ground that is not white.

    The armour set brief asks for a flat neutral mid-dark grey ground, and matte_sheet.matte keys near-white only: on a
    grey ground it keys nothing, every pixel stays figure, and the figure box becomes the whole canvas, which puts the
    crown on row 0 and the sole on the last row and scales the whole cut wrong. So the ground colour is read off the
    frame's own border and the figure is everything further than GROUND_DIST from it; the largest connected component is
    kept so compression speckle cannot stretch the box. On the first set master the separation is flat from 8 to 24, so
    12 is not a tuned number, it is the middle of a plateau.
    """
    ring = np.concatenate([rgb[0:8].reshape(-1, 3), rgb[-8:].reshape(-1, 3),
                           rgb[:, 0:8].reshape(-1, 3), rgb[:, -8:].reshape(-1, 3)])
    bg = np.median(ring, axis=0)
    d = np.abs(rgb.astype(float) - bg).max(axis=2)
    fig = d > GROUND_DIST
    lab, n = ndimage.label(fig)
    if not n:
        raise SystemExit("cut_painted_set: the border colour key found no figure")
    sizes = ndimage.sum(fig, lab, index=range(1, n + 1))
    fig = lab == (int(np.argmax(sizes)) + 1)
    alpha = np.where(fig, 255, 0).astype(np.uint8)
    return (np.dstack([rgb.astype(np.uint8), alpha]),
            dict(alpha="border-colour key", ground_rgb=[int(v) for v in bg], ground_dist=GROUND_DIST,
                 figure_px=int(fig.sum())))


def load_figure(path):
    """The painted figure as RGBA on transparency: alpha if the file has it, otherwise the ground keyed off its border."""
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im)
    if (a[..., 3] < 250).any():                       # already carries alpha
        return a, {"alpha": "as delivered"}
    rgb = MS.load_ground(path)
    ring = np.concatenate([rgb[0:8].reshape(-1, 3), rgb[-8:].reshape(-1, 3),
                           rgb[:, 0:8].reshape(-1, 3), rgb[:, -8:].reshape(-1, 3)])
    if float(np.median(ring)) < WHITE_GROUND_MIN:     # not a white ground: key the border colour
        return key_border_colour(rgb)
    rep = {}
    out = MS.matte(rgb, rep)
    return out, {"alpha": "matte_sheet.matte", "feathered_px": rep.get("feathered_px"), "rim_px": rep.get("rim_px")}


def alignment(fig):
    """Where the painted figure's crown, sole and centre line sit, and the transform onto the rig's frame.

    The rig's frame is the one every component is fitted in: crown at y=68, sole at y=968, body centre line x=512. The
    painted figure is scaled by its own crown-to-sole height - one scale for both axes, because a body has one proportion
    - and translated so its sole lands on the rig's sole row and its silhouette's centre lands on the rig's centre line.
    """
    m = fig[..., 3] >= ALPHA
    ys, xs = np.nonzero(m)
    if not len(ys):
        raise SystemExit("cut_painted_set: no figure found in the image")
    crown, sole = int(ys.min()), int(ys.max())
    body = G.mask_of(BODY)
    bys, bxs = np.nonzero(body >= 0.5)
    rig_crown, rig_sole = int(bys.min()), int(bys.max())
    s = (rig_sole - rig_crown) / float(max(1, sole - crown))
    cx_paint = 0.5 * (float(xs.min()) + float(xs.max()))
    cx_rig = 0.5 * (float(bxs.min()) + float(bxs.max()))
    ty = rig_crown - s * crown
    tx = cx_rig - s * cx_paint
    return dict(scale=round(float(s), 5), tx=round(float(tx), 2), ty=round(float(ty), 2),
                painted=dict(crown=crown, sole=sole, centre_x=round(cx_paint, 1),
                             height=sole - crown, box=[int(xs.min()), crown, int(xs.max()), sole]),
                rig=dict(crown=rig_crown, sole=rig_sole, centre_x=round(cx_rig, 1)))


def cut(fig, al, mask):
    """Sample the aligned painted figure through one slot's mask. Bilinear, so a sub-pixel alignment does not stair-step."""
    from scipy import ndimage as ndi
    ys, xs = np.nonzero(mask)
    x_src = (xs - al["tx"]) / al["scale"]
    y_src = (ys - al["ty"]) / al["scale"]
    out = np.zeros((CANVAS, CANVAS, 4), float)
    coords = np.stack([y_src, x_src])
    for c in range(4):
        out[ys, xs, c] = ndi.map_coordinates(fig[..., c].astype(float), coords, order=1, mode="constant", cval=0.0)
    out[..., 3] = np.where(mask, 255.0, 0.0)
    return out


def rig_frame_painted(fig, al):
    """The painted figure resampled onto the rig's own 1024 canvas with the cut's one global transform.

    Everything after this point is decided in rig coordinates: the body mask, the slot masks and the contour traces are
    all there, so a per-limb correction only has to move x within a row, never re-derive the frame.
    """
    ys = np.arange(CANVAS)
    xs = np.arange(CANVAS)
    y_src = (ys - al["ty"]) / al["scale"]
    x_src = (xs - al["tx"]) / al["scale"]
    yy = np.repeat(y_src[:, None], CANVAS, axis=1)
    xx = np.repeat(x_src[None, :], CANVAS, axis=0)
    out = np.zeros((CANVAS, CANVAS, 4), float)
    for c in range(4):
        out[..., c] = ndimage.map_coordinates(fig[..., c].astype(float), np.stack([yy, xx]), order=1,
                                              mode="constant", cval=0.0)
    return out


def per_limb_rows(body, pm, fr):
    """Row by row, the painted limb's own span and the body limb's span, so a piece can be taken from its own limb.

    One crown-to-sole scale puts the painted figure on the rig's canvas, but the painted body is not the rig's body: on
    the first set master it is 20 to 70 px wider from the shoulder to the shin. A slot mask is fitted to the RIG's limb,
    so sampling through it takes whatever painted content happens to lie there. This reads both contours - the body's
    limb and the painted figure's limb - with the same tracer the fit and the geometry read use, and gives each row the
    horizontal map that puts the painted limb's span onto the body limb's span. Vertical position is left alone: the
    sole is pinned by the global transform, and the trace already reports where each limb starts and ends.

    Rows where the painted trace is merged with another body part are dropped, and the map is interpolated across the
    gap, because a merged row's span is the skirt's or the far leg's and would drag the piece sideways.
    """
    tgt = {int(r["y"]): r for r in G.trace_limb(body, fr)}
    src = {int(r["y"]): r for r in G.trace_limb(pm, fr)}
    rows = {}
    for y in sorted(set(tgt) & set(src)):
        t, q = tgt[y], src[y]
        tw = t["hi"] - t["lo"]
        sw = q["hi"] - q["lo"]
        if tw <= 1 or sw <= 1 or q.get("merged"):
            continue
        sc = sw / tw
        if not 0.5 <= sc <= 2.0:                       # a span this far off is the wrong object, not a limb
            continue
        rows[y] = dict(t_lo=t["lo"], s_lo=q["lo"], scale=sc)
    if len(rows) < 10:
        return {}
    ys = sorted(rows)
    lo_t = np.array([rows[y]["t_lo"] for y in ys])
    lo_s = np.array([rows[y]["s_lo"] for y in ys])
    sc_k = np.array([rows[y]["scale"] for y in ys])
    span = np.arange(CANVAS)          # every row gets a map, constant beyond the traced span, so no row is left unsampled
    return {int(y): dict(t_lo=float(a), s_lo=float(b), scale=float(c)) for y, a, b, c in
            zip(span, np.interp(span, ys, lo_t), np.interp(span, ys, lo_s), np.interp(span, ys, sc_k))}


def cut_per_limb(base, fig_rig, mask, rows):
    """Resample one slot from the painted figure with the row's own horizontal map, the vertical left where it landed.

    `base` is the same slot taken with the one global transform; it is what a pixel keeps where the map does not reach.
    """
    ys, xs = np.nonzero(mask)
    out = base.copy()
    have = np.isin(ys, list(rows.keys()))
    for c in range(4):
        vals = np.zeros(len(ys), float)
        src_plane = fig_rig[..., c].astype(float)
        ys_h, xs_h = ys[have], xs[have]
        t_lo = np.array([rows[int(y)]["t_lo"] for y in ys_h])
        s_lo = np.array([rows[int(y)]["s_lo"] for y in ys_h])
        sc = np.array([rows[int(y)]["scale"] for y in ys_h])
        # a row's own map: the painted limb's span is laid onto the body limb's span, edge to edge
        x_src = s_lo + (xs_h - t_lo) * sc
        vals[have] = ndimage.map_coordinates(src_plane, np.stack([ys_h.astype(float), x_src]), order=1,
                                             mode="nearest", cval=0.0)
        out[ys, xs, c] = vals
    out[..., 3] = np.where(mask, 255.0, 0.0)
    return out


def slot_affine(body, pm, fr, al):
    """One scale per axis per slot: the painted limb's own box laid onto the rig limb's box.

    A limb is one rigid object, so the honest question is whether the painted limb, moved and scaled as a whole, lands on
    the rig's limb. Row-by-row stretching was tried first and it shears: adjacent rows of a painted leg differ in width by
    a few pixels, the trace's own rate limit turns that into a different scale per row, and the painting smears. This
    takes one scale for x and one for y from the medians of both traces, so the limb keeps its own shape and only its size
    and position change.
    """
    tgt = G.trace_limb(body, fr)
    src = G.trace_limb(pm, fr)
    if len(tgt) < 10 or len(src) < 10:
        return None
    src_ok = [r for r in src if not r.get("merged")]
    if len(src_ok) < 10:
        return None
    box_s = (float(np.median([r["lo"] for r in src_ok])), float(np.median([r["hi"] for r in src_ok])),
             float(src_ok[0]["y"]), float(src_ok[-1]["y"]))
    box_t = (float(np.median([r["lo"] for r in tgt])), float(np.median([r["hi"] for r in tgt])),
             float(tgt[0]["y"]), float(tgt[-1]["y"]))
    if box_s[1] - box_s[0] < 4 or box_s[3] - box_s[2] < 10 or box_t[1] - box_t[0] < 4:
        return None
    sx = (box_t[1] - box_t[0]) / (box_s[1] - box_s[0])
    sy = (box_t[3] - box_t[2]) / (box_s[3] - box_s[2])
    if not (0.5 <= sx <= 2.0 and 0.5 <= sy <= 2.0):
        return None
    return dict(sx=sx, sy=sy, box_src=box_s, box_tgt=box_t)


def cut_slot_affine(fig, al, mask, aff):
    """Sample one slot from the painted figure through the slot's own box-to-box map, in one resample."""
    ys, xs = np.nonzero(mask)
    x0s, x1s, y0s, y1s = aff["box_src"]
    x0t, x1t, y0t, y1t = aff["box_tgt"]
    xr = x0s + (xs.astype(float) - x0t) / aff["sx"]
    yr = y0s + (ys.astype(float) - y0t) / aff["sy"]
    xp = (xr - al["tx"]) / al["scale"]
    yp = (yr - al["ty"]) / al["scale"]
    out = np.zeros((CANVAS, CANVAS, 4), float)
    coords = np.stack([yp, xp])
    for c in range(4):
        out[ys, xs, c] = ndimage.map_coordinates(fig[..., c].astype(float), coords, order=1, mode="nearest", cval=0.0)
    out[..., 3] = np.where(mask, 255.0, 0.0)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--report", default="")
    ap.add_argument("--no-fit", action="store_true", help="cut only; do not run the contour fit or the read")
    ap.add_argument("--align", default="global", choices=("global", "per-limb", "slot-affine"),
                    help="global puts the painted figure on the rig with one crown-to-sole scale, which is all the first "
                         "master got and what the 2026-12-12 dry run used; per-limb additionally maps each bone slot's own "
                         "painted limb onto the rig's limb row by row")
    a = ap.parse_args()

    fig, alpha_info = load_figure(a.image)
    al = alignment(fig)
    os.makedirs(a.out_dir, exist_ok=True)
    rg = P.rig()
    with open(SPEC) as fh:
        spec = json.load(fh)
    body = G.mask_of(BODY)

    fig_rig = rig_frame_painted(fig, al) if a.align in ("per-limb", "slot-affine") else None
    pm = (fig_rig[..., 3] >= ALPHA) if fig_rig is not None else None
    limb_rows = {}
    rows = []
    for f in sorted(glob.glob(os.path.join(COMP, "*_v01.png"))):
        slot = os.path.basename(f)[:-8]
        mask = G.mask_of(f) >= 0.5
        piece = cut(fig, al, mask)
        if a.align in ("per-limb", "slot-affine"):
            fr = G.frame_for(slot, rg)
            if fr is not None and fr["kind"] == "bone":
                if a.align == "per-limb":
                    limb_rows[slot] = per_limb_rows(body, pm, fr)
                    if limb_rows[slot]:
                        piece = cut_per_limb(piece, fig_rig, mask, limb_rows[slot])
                else:
                    aff = slot_affine(body, pm, fr, al)
                    if aff:
                        limb_rows[slot] = aff
                        piece = cut_slot_affine(fig, al, mask, aff)
        Image.fromarray(np.clip(piece, 0, 255).astype(np.uint8), "RGBA").save(
            os.path.join(a.out_dir, "%s_v01.png" % slot))
        # what was actually painted inside the slot: how much of the cut is not the bodysuit's own value
        lum = 0.2126 * piece[..., 0] + 0.7152 * piece[..., 1] + 0.0722 * piece[..., 2]
        v = lum[mask]
        rows.append(dict(slot=slot, mask_px=int(mask.sum()),
                         cut_median_luminance=round(float(np.median(v)), 1) if len(v) else None,
                         cut_p90_luminance=round(float(np.percentile(v, 90)), 1) if len(v) else None))

    read = []
    if not a.no_fit:
        # the pieces are already in the fitted frame, so the contour fit is a no-op on the masks and the read is the check
        for slot in [r["slot"] for r in rows]:
            p = os.path.join(a.out_dir, "%s_v01.png" % slot)
            fr = G.frame_for(slot, rg)
            tr = G.trace_limb(body, fr) if fr is not None and fr["kind"] == "bone" else None
            read.append(G.measure(body, G.mask_of(p), slot, rg, spec, trace=tr))

    doc = {"schema": "nero.painted_set_cut/v1", "image": os.path.relpath(os.path.abspath(a.image), ROOT),
           "out_dir": os.path.relpath(os.path.abspath(a.out_dir), ROOT), "alpha": alpha_info, "alignment": al,
           "align_mode": a.align,
           "per_slot": {k: ({"rows": len(v), "y_range": [min(v), max(v)],
                             "scale_median": round(float(np.median([r["scale"] for r in v.values()])), 3)}
                            if a.align == "per-limb" and v and isinstance(next(iter(v.values())), dict)
                            and "scale" in next(iter(v.values())) else
                            ({"sx": round(v["sx"], 3), "sy": round(v["sy"], 3),
                              "box_src": [round(x, 1) for x in v["box_src"]],
                              "box_tgt": [round(x, 1) for x in v["box_tgt"]]} if isinstance(v, dict) else None))
                        for k, v in limb_rows.items()},
           "pieces": rows, "geometry_read": read,
           "note": "the cut keeps the generator's own painted edge; a slot the drawing left as bodysuit comes back as "
                   "bodysuit and the style checks, not this table, are what judge that"}
    if a.report:
        out = os.path.join(ROOT, a.report)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w") as fh:
            json.dump(doc, fh, indent=1)
            fh.write("\n")
    print(json.dumps({"alignment": al, "pieces": len(rows)}, indent=1))
    for r in rows:
        print("  %-20s mask=%6d median_lum=%s" % (r["slot"], r["mask_px"], r["cut_median_luminance"]))
    for r in read:
        print("  read %-18s %-10s %s" % (r["slot"], r["state"], "; ".join(r.get("fails", []))[:60]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
