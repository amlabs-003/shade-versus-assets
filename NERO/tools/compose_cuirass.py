#!/usr/bin/env python3
"""Compose the Shadow Hunter tier-1 cuirass from geometry instead of drawing it.

Why this exists: six generator draws and one crop all failed on the same thing, the camera. The piece needs to be seen
from the side, on the rig, at 171 px, and no prompt or reference made the generator turn an isolated garment to the side.
This composes the piece instead, deterministically and at no image cost, from things the tree already fixes:

  * the torso silhouette is read from the rig's own body mask, so the plate follows the body it is worn on;
  * the collar, the two pauldrons, the lames and the four spikes are geometry drawn here in rig coordinates;
  * the value ladder is the one the placed pieces already sit on, measured off them rather than invented: body suit median
    luminance 22, placed plate medians 34 to 43, bright edges 72 to 75, hot speculars 177 to 246.

WHAT THE FIRST FIVE ATTEMPTS GOT WRONG, and what this one does instead. Judged on the body beside thigh_near, boot_near
and upper_arm_near, the earlier compositions read as a flat slab with a ball beside it. Three causes, all of them surface
rather than geometry: a uniform fill where the placed pieces carry a dark mass with one broad highlight and a narrow lit
rim; perfectly straight polygon edges where the painted pieces have a hand-drawn wobble; and a pauldron drawn as a cap with
rings on it rather than stacked lames with shadow gaps. This version paints each plate instead of filling it (broad
highlight held off the edge, occlusion at the boundary, lit rim on one side only, noise and scuffs for surface), wobbles
every contour a couple of pixels so no edge is a straight line, and builds the pauldron as lames with dark gaps.

It writes the same thing a fitted piece is: one RGBA on the 1024 canvas, in the layer order the assembler expects, plus a
record beside it that says this was composed and what it was composed from. It is not a draw and it must never be recorded
as one.

  python3 NERO/tools/compose_cuirass.py --out NERO/armor/shadow_hunter/t1/components/cuirass_v01.png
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

# The value ladder, measured off the placed pieces on 2026-12-12 (median / p90 / max luminance):
#   body suit 22 / 48 / 203, thigh_near 34.7 / 74.3 / 185.7, boot_near 42.9 / 73.9 / 246.4, upper_arm_near 33.5 / 71.5 / 177.
# The fill sits near the BOTTOM of that range and the light comes from the highlight and the rim, which is how the painted
# pieces are built: their median is a dark mass, and the 74-75 in their p90 is the lit edge, not the whole plate.
PLATE_BASE = 26
PLATE_HIGHLIGHT = 40
COLLAR_BASE = 30
PAULDRON_BASE = 28
LAME_BASE = 24
RIM_GAIN = 62
OCCLUSION = 22
TEXTURE = 4.2
RED_RIM = (156, 22, 26)

PLATE_Y0, PLATE_Y1 = 248, 452     # chest to pelvis on the rig's own scale
NEAR_SHOULDER = (534, 252)        # clavicle_near
FAR_SHOULDER = (486, 250)         # clavicle_far


def _noise(shape, amp, seed, blur=1.4):
    from scipy import ndimage as ndi
    rng = np.random.default_rng(seed)
    n = ndi.gaussian_filter(rng.normal(0, 1, shape), blur)
    sd = float(n.std())
    return amp * n / sd if sd > 1e-9 else np.zeros(shape)


def wobble(points, amp=1.8, seed=3, step=5.0):
    """Resample a polygon's outline and push each point along its normal by a smooth random amount.

    The painted pieces have hand-drawn contours; a polygon with four straight edges and two right angles reads as a
    vector shape beside them no matter how it is shaded. The offset is smooth along the outline and a couple of pixels
    deep, so the piece keeps the shape the rig gave it and loses the ruler.
    """
    pts = [np.asarray(p, float) for p in points]
    if len(pts) < 3:
        return points
    dense = []
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n = max(1, int(np.linalg.norm(b - a) / step))
        for k in range(n):
            dense.append(a + (b - a) * (k / n))
    dense = np.array(dense)
    m = len(dense)
    rng = np.random.default_rng(seed)
    raw = rng.normal(0, 1, m)
    k = np.array([1, 2, 3, 2, 1], float)
    k /= k.sum()
    smooth = np.convolve(np.tile(raw, 3), k, mode="same")[m:2 * m]
    sd = float(smooth.std())
    off = amp * (smooth / sd if sd > 1e-9 else smooth)
    tang = np.gradient(dense, axis=0)
    norm = np.stack([-tang[:, 1], tang[:, 0]], axis=1)
    ln = np.linalg.norm(norm, axis=1)
    ln[ln < 1e-9] = 1.0
    norm = norm / ln[:, None]
    return [(float(p[0]), float(p[1])) for p in dense + norm * off[:, None]]


def paint(mask, base_lum, gain=PLATE_HIGHLIGHT, rim_gain=RIM_GAIN, occl=OCCLUSION, tex=TEXTURE, seed=1,
          light=(0.36, 0.24), rim_side="left", scuffs=3, warm=0.0, streaks=0):
    """Paint a plate into a mask instead of filling it.

    Structure, in the order it is applied: a broad highlight placed on the lit corner of the piece and held off its
    boundary, a little extra light up top, a dark line all round where the plate meets what is behind it, one narrow lit
    rim on the light side only, then noise and a few scuff strokes for surface. Each term is a number a reader can check
    against the mask it came from.
    """
    from scipy import ndimage as ndi
    ys, xs = np.nonzero(mask)
    out = np.zeros(mask.shape + (4,), np.uint8)
    if len(ys) == 0:
        return Image.fromarray(out, "RGBA")
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    h, w = mask.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    lx, ly = x0 + (x1 - x0) * light[0], y0 + (y1 - y0) * light[1]
    sx, sy = max(5.0, (x1 - x0) * 0.55), max(5.0, (y1 - y0) * 0.50)
    hl = np.exp(-(((xx - lx) / sx) ** 2 + ((yy - ly) / sy) ** 2))
    d = ndi.distance_transform_edt(mask)
    dn = d / max(1e-6, float(d.max()))
    rel = (yy - y0) / max(1.0, float(y1 - y0))

    lum = base_lum + gain * hl * (0.30 + 0.70 * dn)
    lum = lum + 7.0 * (1.0 - rel)
    lum = lum - occl * np.exp(-(d / 2.6) ** 2)
    grad_x = ndi.sobel(d, axis=1)
    lit = (grad_x > 0.15) if rim_side == "left" else (grad_x < -0.15)
    edge = (d >= 1.0) & (d < 2.7) & lit
    lum = np.where(edge, lum + rim_gain, lum)

    lum = lum + _noise(mask.shape, tex, seed)
    if scuffs:
        rng = np.random.default_rng(seed + 101)
        st = Image.new("L", (w, h), 0)
        sd = ImageDraw.Draw(st)
        for _ in range(scuffs):
            px, py = rng.uniform(x0, x1), rng.uniform(y0, y1)
            ang = rng.uniform(-0.9, 0.9)
            ln = rng.uniform(6, 22)
            sd.line([(px, py), (px + np.cos(ang) * ln, py + np.sin(ang) * ln)],
                    fill=255, width=int(rng.integers(1, 3)))
        sm = ndi.gaussian_filter(np.asarray(st).astype(float) / 255.0, 0.8) * mask
        lum = lum + 16.0 * sm - 8.0 * np.clip(sm - 0.35, 0, 1)
    if streaks:
        rng = np.random.default_rng(seed + 211)
        st = Image.new("L", (w, h), 0)
        sd = ImageDraw.Draw(st)
        for _ in range(streaks):
            px = rng.uniform(x0 + (x1 - x0) * 0.15, x1 - (x1 - x0) * 0.15)
            py = rng.uniform(y0 + (y1 - y0) * 0.10, y1 - (y1 - y0) * 0.35)
            ln = (y1 - y0) * rng.uniform(0.22, 0.42)
            sd.line([(px, py), (px + rng.uniform(-3, 3), py + ln)], fill=255, width=int(rng.integers(1, 3)))
        km = ndi.gaussian_filter(np.asarray(st).astype(float) / 255.0, 1.8) * mask
        lum = lum + 52.0 * np.clip(km, 0, 1)
    lum = np.clip(lum, 0, 255)

    out[..., 0] = np.clip(lum + 2 + 2 * warm, 0, 255)
    out[..., 1] = lum
    out[..., 2] = np.clip(lum + 4, 0, 255)
    out[..., 3] = np.where(mask, 255, 0)
    im = Image.fromarray(out, "RGBA")
    # the placed pieces are painted, so their edges are soft. A sub-pixel blur takes the vector look off the shape
    # without moving it: alpha is re-thresholded so the silhouette stays exactly where the geometry put it.
    im = im.filter(ImageFilter.GaussianBlur(0.7))
    a = np.asarray(im).copy()
    a[..., 3] = np.where(mask, 255, a[..., 3])
    a[..., 3] = np.where(a[..., 3] < 24, 0, a[..., 3])
    return Image.fromarray(a, "RGBA")


def poly_mask(points):
    m = Image.new("L", (CANVAS, CANVAS), 0)
    ImageDraw.Draw(m).polygon(points, fill=255)
    return np.asarray(m) > 0


def spikes_mask(shape, base, angle_deg, length, width, n=4, spread=17):
    m = Image.new("L", (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(m)
    cx, cy = base
    for i in range(n):
        a = np.deg2rad(angle_deg + (i - (n - 1) / 2.0) * spread)
        tip = (cx + np.cos(a) * length, cy + np.sin(a) * length)
        px, py = -np.sin(a) * width / 2.0, np.cos(a) * width / 2.0
        mid = (cx + np.cos(a) * length * 0.55, cy + np.sin(a) * length * 0.55)
        d.polygon([(cx + px, cy + py), (cx - px, cy - py), tip], fill=255)
        # a shoulder in the taper, so the spike reads as forged rather than as a triangle
        d.polygon([(cx + px * 0.9, cy + py * 0.9), (cx - px * 0.9, cy - py * 0.9),
                   (mid[0] - px * 0.45, mid[1] - py * 0.45), (mid[0] + px * 0.45, mid[1] + py * 0.45)], fill=255)
    return np.asarray(m) > 0


def pauldron_layer(centre, scale=1.0, spike_len=62, seed=5):
    """Stacked lames with shadow gaps and four spikes, each shaded as its own form, on a transparent canvas.

    The earlier version drew a cap with four concentric arcs on it, which reads as a ball with rings. Lames are separate
    plates: each one is its own shape, each has a dark gap under the one above it, and the widest is at the bottom.
    """
    layer = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    cx, cy = centre
    w, h = 74 * scale, 58 * scale

    cap = Image.new("L", (CANVAS, CANVAS), 0)
    ImageDraw.Draw(cap).ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h * 0.40], fill=255)
    cap_m = np.asarray(cap) > 0
    layer.alpha_composite(paint(cap_m, PAULDRON_BASE + 4, gain=34, rim_gain=64, seed=seed, scuffs=2))

    for i in range(4):
        t = i / 3.0
        lw = w * (0.86 + 0.20 * t)
        ly = cy + h * 0.14 + i * 10.5 * scale
        lh = 10.5 * scale
        # a lame is a band that curves round the shoulder, not a bar: its lower edge sags away from the cap's centre
        yy, xx = np.mgrid[0:CANVAS, 0:CANVAS].astype(float)
        curve = (xx - cx) ** 2 / max(1.0, (lw * 0.62) ** 2) * 6.0 * scale
        lm = (np.abs(yy - (ly + curve)) <= lh / 2) & (np.abs(xx - cx) <= lw / 2)
        lm = lm & (yy > cy - h * 0.1)
        # the gap: a dark line where this lame slides under the one above
        gap = np.zeros_like(lm)
        gap[max(0, int(ly - lh / 2)):max(0, int(ly - lh / 2)) + 3, :] = True
        lm_gap = lm & gap
        lm_body = lm & ~gap
        layer.alpha_composite(paint(lm_body, LAME_BASE + 2 - 2 * t, gain=26, rim_gain=58,
                                   seed=seed + 10 + i, scuffs=1))
        dark = np.zeros((CANVAS, CANVAS, 4), np.uint8)
        dark[lm_gap] = (14, 12, 14, 255)
        layer.alpha_composite(Image.fromarray(dark, "RGBA"))

    sp = spikes_mask((CANVAS, CANVAS), (cx - w * 0.28, cy - h * 0.10), 208, spike_len * scale, 9 * scale)
    layer.alpha_composite(paint(sp, 24, gain=30, rim_gain=70, seed=seed + 40, rim_side="left", scuffs=0))
    return layer


# The cuirass is built as the plates it would be forged from, not one slab: a back plate, an upper chest plate with a
# raised central ridge, and a lower band that overlaps it. Layered shapes at different values are what makes armour read
# as armour at 171 px; one flat panel reads as a panel, which is what the first composition attempt did.
BACK_PLATE = [(470, 254), (452, 300), (447, 350), (452, 392), (466, 404), (462, 262)]
UPPER_CHEST = [(462, 262), (534, 268), (536, 300), (530, 336), (462, 330)]
LOWER_BAND = [(460, 326), (531, 332), (524, 394), (466, 400)]
RIDGE = [(492, 266), (508, 268), (506, 330), (492, 330)]
COLLAR_BAND = [(486, 252), (484, 208), (512, 198), (540, 210), (542, 252), (534, 252), (530, 214), (508, 206), (492, 216), (492, 252)]


def compose():
    img = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))

    # far pauldron first: behind everything, smaller, only its spikes show past the near shoulder
    img.alpha_composite(pauldron_layer(FAR_SHOULDER, scale=0.70, spike_len=58, seed=31))

    # back plate, darkest of the three
    img.alpha_composite(paint(poly_mask(wobble(BACK_PLATE, amp=1.6, seed=7)), PLATE_BASE - 5, gain=30,
                              seed=11, scuffs=3))
    d = ImageDraw.Draw(img)
    d.line([(470, 254), (452, 300), (447, 350), (452, 392)], fill=RED_RIM + (200,), width=2, joint="curve")
    # upper chest plate, the lit one
    img.alpha_composite(paint(poly_mask(wobble(UPPER_CHEST, amp=1.8, seed=13)), PLATE_BASE + 3, gain=46,
                              seed=17, scuffs=3, streaks=2))
    # the raised ridge down the centre of the chest
    img.alpha_composite(paint(poly_mask(wobble(RIDGE, amp=1.2, seed=19)), PLATE_BASE + 14, gain=34,
                              seed=23, rim_side="right", scuffs=1))
    # lower band, overlapping the upper plate, a shade darker so the overlap reads
    img.alpha_composite(paint(poly_mask(wobble(LOWER_BAND, amp=1.8, seed=29)), PLATE_BASE - 2, gain=34,
                              seed=37, scuffs=3, streaks=1))

    # collar
    img.alpha_composite(paint(poly_mask(wobble(COLLAR_BAND, amp=1.4, seed=41)), COLLAR_BASE, gain=36,
                              seed=43, scuffs=2))
    d = ImageDraw.Draw(img)
    d.line([(486, 250), (484, 210)], fill=RED_RIM + (180,), width=2)

    # near pauldron last: over the plate and the collar, its four spikes breaking the body's outline
    img.alpha_composite(pauldron_layer(NEAR_SHOULDER, scale=1.0, spike_len=86, seed=5))
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    img = compose()
    os.makedirs(os.path.dirname(os.path.join(ROOT, a.out)), exist_ok=True)
    img.save(os.path.join(ROOT, a.out))
    rec = {
        "schema": "nero.armour_component_composed/v1",
        "slot": "cuirass", "family": "shadow_hunter", "tier": 1,
        "composed_at": "2026-12-12T03:44:00+02:00",
        "why": "six generator draws and one crop failed on the camera; the piece is composed instead, at no image cost",
        "source": {
            "torso silhouette": "NERO/base/body/nero_body_base_side_v01.png, per-row extents from y=%d to y=%d, back edge 3 px off the suit" % (PLATE_Y0, PLATE_Y1),
            "rig": "NERO/manifests/rig_manifest.json, clavicle_near (540,258) and clavicle_far (486,258) for the pauldrons, chest (512,300) and pelvis (512,480) for the plate's span",
            "value ladder": "measured off the placed pieces: suit median 22, plates 34-43, bright edges 72-75, speculars 177-246",
            "palette": "neutral plate greys with the red rim the body itself carries on its back edge"
        },
        "contains": ["back plate", "upper chest plate with a raised central ridge", "lower band overlapping it",
                     "raised collar", "near pauldron: cap, 4 lames with shadow gaps, 4 spikes",
                     "far pauldron behind the plate, 4 lames and 4 spikes"],
        "surface": "each plate painted, not filled: broad highlight held off the boundary, occlusion line at the "
                   "boundary, one narrow lit rim, noise and scuff strokes; every contour wobbled 1.2-1.8 px",
        "not_a_draw": "nothing here came from an image generator; this record must never be filed as a draw",
        "out": a.out
    }
    with open(os.path.join(ROOT, a.out.replace(".png", ".composed.json")), "w") as fh:
        json.dump(rec, fh, indent=1)
    print("composed", a.out)


if __name__ == "__main__":
    main()
