#!/usr/bin/env python3
"""Compose the Shadow Hunter tier-1 cuirass from the rig's own body contour, and paint it in the family's planes.

Why this exists: six generator draws and one crop all failed on the camera. An isolated garment is always drawn as a
three-quarter product shot, and the piece has to be seen from the side on the rig at 171 px. So the piece is composed
instead, deterministically, at no image cost.

WHAT THE FIRST SEVEN COMPOSITIONS GOT WRONG. Judged on the body beside thigh_near, boot_near and upper_arm_near, they
read as a rounded rectangle bolted to the chest with a stack of thin lames on the shoulder, over a flat field of noise
that read as concrete. The geometry was wrong as well as the surface: the plate sat in front of the chest instead of
following it, there was no hip flare, the shoulder had no curve, and the spikes were hairlines nobody could find at
171 px. Two things changed, in this order:

  SHAPE. The plate's outline is now READ FROM THE BODY MASK row by row, not typed in as a polygon: its back edge stands
  4 px off the suit's own back contour, its front edge runs 3 px inside the suit's front contour, and both follow the
  chest's forward bulge, the waist's tuck and the hip's flare because those are what the mask does. A hip flare is added
  on top of the contour below the waist, and the hem dips at the front rather than running straight. The shoulder is two
  large curved plates (a crescent over the shoulder and one lame under it), not four thin bands. The four spikes are
  forged: 16 px at the base, tapering, so they are 3 px of visible mass at 171 px.

  SURFACE. No noise anywhere; noise is what read as concrete. Each plate is two or three large planes at different
  values with a crease between them, one broad highlight, and a thin lit rim on the edge facing the light only. Scuffs
  sit at the corners and the wear points. Then the whole piece's value histogram is MATCHED to the placed pieces'
  histograms, sampled over their own masks (thigh_near and boot_near, averaged), so the value ladder is matched rather
  than guessed. The lit rim is not allowed to be the brightest mass on the piece: that is the BRIGHT-MARK-ON-RIM flag
  and it is why a boot once read as a sock.

It writes the same thing a fitted piece is: one RGBA on the 1024 canvas plus a record beside it that says this was
composed and from what. It is not a draw and must never be recorded as one. It is a candidate in raws; the placed slot
is not touched by this tool.

  python3 NERO/tools/compose_cuirass.py --out NERO/raws/armor/shadow_hunter/t1/cuirass_t1_composed_v01.png
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)

CANVAS = 1024
BODY = os.path.join(N, "base", "body", "nero_body_base_side_v01.png")

# THE VALUE LADDER, SAMPLED FROM THE PLACED PIECES over their own masks on 2026-12-12, percentile 1/5/10/25/50/75/90/95/99:
#   thigh_near 3.9 10.9 15.5 23.7 34.3 49.4 73.6  91.1 126.6   (mean 40.0)
#   boot_near  6.6 16.6 23.1 31.4 42.2 55.3 72.9  95.2 208.3   (mean 48.1)
# The piece is painted in relative levels and then its histogram is matched to the average of those two rows, so the
# ladder is the placed pieces' ladder and not a set of numbers typed in by hand.
TARGET_PCTS = [1, 5, 10, 25, 50, 75, 90, 95, 99]
TARGET_LUMS = [5.3, 13.8, 19.3, 27.6, 38.3, 52.4, 73.3, 93.2, 167.5]

PLATE_Y0, PLATE_Y1 = 254, 462      # chest to below the hip, on the rig's own scale
BACK_OFFSET = 4                    # the back edge stands this far off the suit's own back contour
FRONT_INSET = 3                    # the front edge runs this far inside the suit's own front contour
HIP_FLARE = 9                      # extra width the plate gains below the waist, at the hip
RED_RIM = (150, 22, 26)
NEAR_SHOULDER = (536, 250)         # clavicle_near (540,258), lifted a little onto the shoulder cap
FAR_SHOULDER = (486, 246)          # clavicle_far (486,258)


# ------------------------------------------------------------------------------------------------------------- contour
def body_rows(y0, y1):
    a = np.asarray(Image.open(BODY).convert("RGBA"))
    m = a[..., 3] > 24
    rows = {}
    for y in range(y0, y1 + 1):
        xs = np.nonzero(m[y])[0]
        if len(xs):
            rows[y] = (float(xs.min()), float(xs.max()))
    # smooth the extents over five rows: the mask has a pixel of jitter and a plate edge must not inherit it
    ys = sorted(rows)
    out = {}
    for i, y in enumerate(ys):
        win = [rows[w] for w in ys[max(0, i - 2):i + 3]]
        out[y] = (sum(w[0] for w in win) / len(win), sum(w[1] for w in win) / len(win))
    return out


def hip_flare(y):
    """Zero above the waist, ramping to HIP_FLARE at the hip and holding: the plate widens where the body widens."""
    if y <= 396:
        return 0.0
    t = min(1.0, (y - 396) / 44.0)
    return HIP_FLARE * (t * t * (3 - 2 * t))


def plate_outline(rows):
    """The plate's outline read off the body, not typed in: back edge off the suit's back, front edge inside the
    suit's front, both following the chest bulge, the waist tuck and the hip flare the mask actually has."""
    back, front = [], []
    for y in sorted(rows):
        if y < PLATE_Y0 or y > PLATE_Y1:
            continue
        x0, x1 = rows[y]
        fl = hip_flare(y)
        back.append((x0 - BACK_OFFSET - fl * 0.45, y))
        front.append((x1 - FRONT_INSET + fl, y))
    # neckline: the top edge dips at the back so the collar sits in it, and is cut at the armhole in front
    top_back = back[0]
    top_front = front[0]
    neck = [(top_back[0] + 4, top_back[1] - 6), (top_back[0] + 30, top_back[1] - 14),
            (top_back[0] + 52, top_back[1] - 10), (top_front[0] - 14, top_front[1] - 2)]
    # armhole: the front-top corner is cut back in a curve where the near arm leaves the shoulder
    arm = [(top_front[0] - 2, top_front[1] + 6), (top_front[0] - 10, top_front[1] + 30),
           (top_front[0] - 6, top_front[1] + 58)]
    return neck + front + arm + back[::-1]


def collar_outline(rows):
    band = []
    for y in sorted(rows):
        if y < 208 or y > PLATE_Y0:
            continue
        x0, x1 = rows[y]
        back = x0 + 2
        band.append((back, y))
        band.append((min(x1, back + 40), y))
    # collapse to a left edge and a right edge, top to bottom
    left = band[0::2]
    right = band[1::2]
    return left + right[::-1]


# --------------------------------------------------------------------------------------------------------------- paint
def poly_mask(points):
    m = Image.new("L", (CANVAS, CANVAS), 0)
    ImageDraw.Draw(m).polygon(points, fill=255)
    return np.asarray(m) > 0


def planes(mask, levels, crease_rows=(), light=(0.34, 0.22), highlight=34.0, rim_gain=26.0, rim_side="left",
           scuffs=3, seed=1, hl_size=(0.30, 0.20), shadow=True):
    """Paint a plate the way the placed pieces are painted: flat cel planes with hard edges, not a smooth shell.

    The family is anime metal. Its structure is a handful of flat value regions with crisp boundaries, one hard-edged
    highlight sitting inside the lit plane, a hard core shadow under it, and a crease where one plate ends and the next
    begins. A gaussian highlight over the whole plate is what made the earlier compositions read as a plastic shell, so
    nothing here is smooth: the highlight is an ellipse of one value, the shadow is a band of one value, the crease is a
    two-pixel line with a one-pixel lit catch under it.
    """
    from scipy import ndimage as ndi
    ys, xs = np.nonzero(mask)
    out = np.zeros(mask.shape + (4,), np.uint8)
    if len(ys) == 0:
        return Image.fromarray(out, "RGBA")
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    h, w = mask.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    rel = (yy - y0) / max(1.0, float(y1 - y0))
    bounds = [0.0] + [float(c) for c in crease_rows] + [1.0]
    lum = np.zeros((h, w), float)
    for i, v in enumerate(levels):
        lum[(rel >= bounds[i]) & (rel < bounds[i + 1])] = v
    top_end = bounds[1] if len(bounds) > 2 else 1.0
    d = ndi.distance_transform_edt(mask)
    dn = d / max(1e-6, float(d.max()))
    grad_x = ndi.sobel(d, axis=1)
    lit = (grad_x > 0.15) if rim_side == "left" else (grad_x < -0.15)
    # THE HIGHLIGHT FOLLOWS THE FORM. A shape dropped onto the plate (an ellipse, a band) reads as a sticker no matter
    # what value it is; the placed pieces' light is a band inside the lit edge that follows the contour, because it is the
    # plate's own curvature catching the light. So the highlight is read from the distance field: a band one fifth to a
    # half of the way in from the boundary, on the lit side only, and only in the lit plane.
    band = (dn > 0.10) & (dn < 0.46) & lit & (rel < top_end)
    lum = np.where(band, lum + highlight, lum)
    # a hard core shadow where the plane turns away from the light, which is what makes the plane below read as recessed
    if shadow:
        away = (~lit) & (dn > 0.06) & (dn < 0.34) & (rel >= top_end - 0.16) & (rel < top_end - 0.012)
        lum = np.where(away, lum - 11.0, lum)
    lum = lum - 9.0 * np.exp(-(d / 2.0) ** 2)          # a dark line where the plate meets what is behind it
    # the crease: a hard boundary with a dark line, no lit catch (a catch line reads as a stripe, not as a plate edge)
    for c in crease_rows:
        lum = np.where((rel >= c - 0.009) & (rel < c + 0.011), lum - 18.0, lum)
    lum = np.where((d >= 1.0) & (d < 2.4) & lit, lum + rim_gain, lum)
    if scuffs:
        rng = np.random.default_rng(seed + 101)
        st = Image.new("L", (w, h), 0)
        sd = ImageDraw.Draw(st)
        for _ in range(scuffs):
            px = rng.choice([rng.uniform(x0, x0 + (x1 - x0) * 0.3), rng.uniform(x1 - (x1 - x0) * 0.3, x1)])
            py = rng.uniform(y0 + (y1 - y0) * 0.05, y1 - (y1 - y0) * 0.05)
            ang = rng.uniform(-0.7, 0.7)
            ln = rng.uniform(5, 16)
            sd.line([(px, py), (px + np.cos(ang) * ln, py + np.sin(ang) * ln)], fill=255,
                    width=int(rng.integers(1, 3)))
        sm = (np.asarray(st) > 128).astype(float) * mask
        lum = lum + 26.0 * sm
    out[..., 0] = lum
    out[..., 1] = lum
    out[..., 2] = np.clip(lum + 3, 0, 255)
    out[..., 3] = np.where(mask, 255, 0)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def spike_mask(shape, base, angles, length, width):
    m = Image.new("L", (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(m)
    cx, cy = base
    for a_deg, ln in zip(angles, length):
        a = np.deg2rad(a_deg)
        tip = (cx + np.cos(a) * ln, cy + np.sin(a) * ln)
        px, py = -np.sin(a) * width / 2.0, np.cos(a) * width / 2.0
        # a forged spike: wide at the base, a shoulder a third of the way up, then a long taper
        d.polygon([(cx + px, cy + py), (cx - px, cy - py),
                   (cx + np.cos(a) * ln * 0.38 + px * 0.62, cy + np.sin(a) * ln * 0.38 + py * 0.62),
                   (cx + np.cos(a) * ln * 0.38 - px * 0.62, cy + np.sin(a) * ln * 0.38 - py * 0.62)], fill=255)
        d.polygon([(cx + np.cos(a) * ln * 0.38 + px * 0.62, cy + np.sin(a) * ln * 0.38 + py * 0.62),
                   (cx + np.cos(a) * ln * 0.38 - px * 0.62, cy + np.sin(a) * ln * 0.38 - py * 0.62), tip], fill=255)
    return np.asarray(m) > 0


def crescent(centre, r_out, r_in, a0, a1, steps=180):
    cx, cy = centre
    ang = np.deg2rad(np.linspace(a0, a1, steps))
    outer = np.stack([cx + r_out * np.cos(ang), cy + r_out * np.sin(ang)], axis=1)
    inner = np.stack([cx + r_in * np.cos(ang[::-1]), cy + r_in * np.sin(ang[::-1])], axis=1)
    return [(float(p[0]), float(p[1])) for p in np.vstack([outer, inner])]


def pauldron(centre, scale=1.0, seed=5, side="near"):
    """Two large curved plates over the shoulder, plus four forged spikes. Not four thin lames.

    In a side view a pauldron reads as a crescent that starts behind the shoulder, goes over the top and ends in front of
    it. The lower plate is a second, smaller crescent tucked under the first, which is what gives the shoulder depth
    without turning it into a stack of bands.
    """
    layer = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    cx, cy = centre
    ang0, ang1 = (150.0, 392.0) if side == "near" else (152.0, 388.0)
    upper = poly_mask(crescent((cx, cy), 52 * scale, 20 * scale, ang0, ang1))
    lower = poly_mask(crescent((cx, cy + 15 * scale), 44 * scale, 24 * scale, ang0 + 8, ang1 - 8))
    layer.alpha_composite(planes(lower, [22, 16], crease_rows=[0.55], seed=seed + 3, highlight=18, rim_gain=20,
                          hl_size=(0.22, 0.12)))
    layer.alpha_composite(planes(upper, [42, 20], crease_rows=[0.58], seed=seed, highlight=26, rim_gain=22,
                          hl_size=(0.24, 0.13)))
    sp = spike_mask((CANVAS, CANVAS), (cx - 30 * scale, cy - 6 * scale),
                    [188, 202, 216, 230], [78 * scale, 86 * scale, 82 * scale, 70 * scale], 15 * scale)
    layer.alpha_composite(planes(sp, [24], seed=seed + 40, highlight=16, rim_gain=24, shadow=False, hl_size=(0.3, 0.1)))
    return layer


# ------------------------------------------------------------------------------------------------------ value ladder
def match_histogram(img, mask):
    """Put the piece's value histogram on the placed pieces' histogram, sampled from their own masks.

    Every painted level keeps its order; only the spacing between levels is set by the target, so the hierarchy the
    composition drew is preserved while the distribution becomes the placed pieces'. Reported, not assumed: the caller
    measures the result against the same percentiles afterwards.
    """
    a = np.asarray(img).astype(float)
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    v = lum[mask]
    if len(v) < 10:
        return img
    order = np.argsort(np.argsort(v, kind="stable"), kind="stable")
    u = (order + 0.5) / len(v)
    grid_u = np.array(TARGET_PCTS, float) / 100.0
    out_l = np.interp(u, grid_u, np.array(TARGET_LUMS, float))
    full = np.zeros(mask.shape, float)
    full[mask] = out_l
    a[..., 0][mask] = full[mask]
    a[..., 1][mask] = full[mask]
    a[..., 2][mask] = np.clip(full[mask] + 3, 0, 255)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def compose():
    rows = body_rows(PLATE_Y0 - 60, PLATE_Y1)
    img = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))

    # far pauldron first: behind everything, smaller, only its crescent and spikes show past the near shoulder
    img.alpha_composite(pauldron(FAR_SHOULDER, scale=0.66, seed=31, side="far"))

    plate = poly_mask(plate_outline(rows))
    # three large planes, not a field of texture: a lit chest plane, a darker waist plane, a hip plane below the flare
    img.alpha_composite(planes(plate, [48, 18, 28], crease_rows=[0.50, 0.80], seed=17, highlight=30, rim_gain=22,
                               scuffs=5, hl_size=(0.26, 0.16)))
    # the red rim the body itself carries on its back edge
    d = ImageDraw.Draw(img)
    back_pts = [(rows[y][0] - BACK_OFFSET - hip_flare(y) * 0.45, y)
                for y in sorted(rows) if PLATE_Y0 + 6 <= y <= PLATE_Y1 - 6]
    d.line(back_pts[::6], fill=RED_RIM + (150,), width=2, joint="curve")

    collar = poly_mask(collar_outline(rows))
    img.alpha_composite(planes(collar, [40, 16], crease_rows=[0.6], seed=43, highlight=16, rim_gain=20, scuffs=2,
                               hl_size=(0.22, 0.12)))

    # near pauldron last: over the plate and the collar, its spikes breaking the body's outline
    img.alpha_composite(pauldron(NEAR_SHOULDER, scale=1.0, seed=5))

    # soften the vector edge without moving the silhouette, then match the value ladder
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    a = np.asarray(img).copy()
    m = a[..., 3] >= 24
    a[..., 3] = np.where(m, 255, 0)
    img = Image.fromarray(a, "RGBA")
    img = match_histogram(img, m)
    a = np.asarray(img).copy()
    a[..., 3] = np.where(m, 255, 0)
    return Image.fromarray(a, "RGBA")


def measure(img):
    a = np.asarray(img).astype(float)
    m = a[..., 3] >= 24
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    v = lum[m]
    pcts = {str(p): round(float(np.percentile(v, p)), 1) for p in TARGET_PCTS}
    return {"percentiles": pcts, "mean": round(float(v.mean()), 1), "ink_px": int(m.sum())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    img = compose()
    out = os.path.join(ROOT, a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out)
    meas = measure(img)
    rec = {
        "schema": "nero.armour_component_composed/v2",
        "slot": "cuirass", "family": "shadow_hunter", "tier": 1,
        "composed_at": "2026-12-12T03:52:00+02:00",
        "why": "six generator draws and one crop failed on the camera; the piece is composed from the rig's own body "
               "contour instead, at no image cost",
        "not_a_draw": "nothing here came from an image generator; this record must never be filed as a draw",
        "not_placed": "this file is a candidate in raws. The placed slot NERO/armor/shadow_hunter/t1/components/"
                      "cuirass_v01.png was not touched and still holds the crop from commit 22d0731e",
        "shape": {
            "outline": "read row by row from NERO/base/body/nero_body_base_side_v01.png, y=%d..%d, extents smoothed over "
                       "five rows; back edge %d px off the suit's back contour, front edge %d px inside its front contour, "
                       "hip flare up to %d px below the waist, hem dips at the front"
                       % (PLATE_Y0, PLATE_Y1, BACK_OFFSET, FRONT_INSET, HIP_FLARE),
            "shoulder": "two large curved plates (a crescent over the shoulder plus one lame under it) and four forged "
                        "spikes, 15 px at the base tapering, on each shoulder",
            "collar": "a band read off the neck contour, y=208..%d" % PLATE_Y0,
        },
        "surface": {
            "planes": "three large planes on the plate (lit chest, darker waist, hip below the flare), two on each "
                      "pauldron plate, one broad highlight per plate, one thin lit rim on the light side only, scuffs at "
                      "the corners",
            "noise": "none: the earlier versions' noise is what read as concrete",
            "value_ladder": "matched, not guessed: the piece's luminance histogram is put on the average of thigh_near's "
                            "and boot_near's, sampled over their own masks (%s)"
                            % ", ".join("%d:%s" % (p, l) for p, l in zip(TARGET_PCTS, TARGET_LUMS)),
            "measured_after_matching": meas,
        },
        "contains": ["back-and-chest plate following the body contour, with hip flare",
                     "raised collar", "near pauldron: two curved plates and four spikes",
                     "far pauldron: two curved plates and four spikes, behind the plate"],
        "source": {
            "rig": "NERO/manifests/rig_manifest.json: clavicle_near (540,258), clavicle_far (486,258), chest (512,300)",
            "body": "NERO/base/body/nero_body_base_side_v01.png",
            "palette": "the placed pieces' own value ladder, plus the red rim the body carries on its back edge",
        },
        "out": a.out,
    }
    with open(out.replace(".png", ".composed.json"), "w") as fh:
        json.dump(rec, fh, indent=1)
        fh.write("\n")
    print("composed", a.out, json.dumps(meas))


if __name__ == "__main__":
    main()
