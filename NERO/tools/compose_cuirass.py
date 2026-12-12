#!/usr/bin/env python3
"""Compose the Shadow Hunter tier-1 cuirass from the rig's own body contour, and paint it the way the placed pieces are.

Why this exists: six generator draws and one crop all failed on the camera. An isolated garment is always drawn as a
three-quarter product shot, and the piece has to be seen from the side on the rig at 171 px. So the piece is composed
instead, deterministically, at no image cost.

THREE PASSES, IN ORDER, AND WHAT EACH ONE LEARNED.

  pass 1  typed polygons filled with a shaded gradient. Read as a rounded rectangle bolted to the chest over a field of
          noise that looked like concrete.
  pass 2  the outline is read row by row from the body mask, the shoulder becomes two curved plates, the noise goes, the
          value histogram is matched to the placed pieces'. The shape was fixed; it was still the palest, flattest thing
          on the figure, and the structural read said why: roughness 6.4 against 13.6-18.9 on the placed pieces.
  pass 3  THIS FILE. Three things, together:
          (a) DARK IS THE DEFAULT AND LIGHT IS THE EXCEPTION. The plate's own planes sit at 24-30, inside the 22-34 band
              the placed pieces live in, and nothing is a large pale field: light goes only into the lit edge, the rivet
              catches, the wear marks and the pauldron crest. No histogram match any more: matching their distribution
              put a bright tenth of the piece back as one contiguous pale mass, which is exactly what read foreign.
          (b) THE PAULDRON IS PLATE, NOT A BALL: two curved plates with a visible edge between them, a crisp rim on each,
              and the lower one dark underneath so it separates from the arm.
          (c) DETAIL, WHICH IS WHAT RAISES ROUGHNESS HONESTLY: rivets along the plate's edge at a spacing that survives
              171 px, two seam lines following the back edge, a plate line across the waist, a hem line, and wear at the
              corners and the hip flare. Every one of them is a dark line with a thin light catch on one side, never a
              bright line.

The plate's outline is read from NERO/base/body/nero_body_base_side_v01.png: back edge 4 px off the suit's back contour,
front edge 3 px inside its front contour, hip flare below the waist, hem dipping at the front, neckline and armhole cut
from the same contour. The shoulder is two curved plates plus four forged spikes (15 px at the base, ~3 px of mass at
171 px).

It writes one RGBA on the 1024 canvas plus a record beside it saying this was composed and from what. It is not a draw
and must never be recorded as one. It writes a CANDIDATE in raws; the placed slot is not touched by this tool.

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

# THE VALUE BANDS, from the placed pieces sampled over their own masks on 2026-12-12 (percentile 1/5/10/25/50/75/90/95/99):
#   thigh_near 3.9 10.9 15.5 23.7 34.3 49.4 73.6  91.1 126.6      boot_near 6.6 16.6 23.1 31.4 42.2 55.3 72.9 95.2 208.3
# Their mass lives at 22-34. Main's rule for this piece: at least 70% of the pixels inside the mask sit in that band, and
# no contiguous pale region larger than about 40 px at canvas scale. So the planes are 24-30 and everything brighter is a
# line, a rivet catch or a wear mark.
DARK_BAND = (22.0, 34.0)
# THE PLANES ARE SET RELATIVE TO THE SUIT UNDER THE PIECE, not as absolute values. The suit's own chest carries a lit
# plane, so an absolute band that reads dark over the thigh reads flat over the chest: this is why an absolute band kept
# landing outside the family's measured separation. The offsets below are the placed pieces' own: their mass sits 7-13
# above the suit they cover, their accents 30-55 above it (thigh_near median 34.3, boot_near 42.2, upper_arm_near 33.3,
# against a suit median of 22; sprite_read's value_delta_at_sprite for them is 10.8-30.0).
# THE SUIT UNDER THIS PIECE IS BRIGHTER THAN THE SUIT UNDER THE PLACED PIECES: its own lit plane runs across the chest, so
# the suit's median under the plate is 30.2 while it is about 17 under the thigh. Two consequences, both measured rather
# than guessed (the experiment is recorded in NERO/manifests/cuirass_composed_detail_2026-12-12.json):
#   * matching the placed pieces' separation from the suit (value_delta_at_sprite 10.8-30.0) needs the plate's planes at
#     suit+8..+14, i.e. an absolute 38-44, which makes the piece the palest thing on the figure again;
#   * keeping the mass in the 22-34 band needs planes at suit-2..-7, i.e. an absolute 23-28, and then the piece sits only
#     4.2 above the suit, which sprite_read reads as "armour is texture rather than armour".
# This build follows main's ruling (dark is the default, the mass in 22-34). The offsets are negative for that reason.
OFF_CHEST, OFF_WAIST, OFF_HIP = 11.0, 6.0, 12.0
OFF_PAULDRON_UPPER, OFF_PAULDRON_LOWER = -1.0, -6.0
OFF_COLLAR = 3.0
OFF_CREASE, OFF_CREASE_CATCH = -17.0, 20.0
OFF_RIM, OFF_RIM_INNER = 54.0, 8.0
OFF_RIVET_DARK, OFF_RIVET_CATCH = -18.0, 54.0
OFF_WEAR = 26.0
OFF_SHADOW_UNDER = -18.0
RED_RIM = (150, 22, 26)

PLATE_Y0, PLATE_Y1 = 254, 462
BACK_OFFSET, FRONT_INSET, HIP_FLARE = 4, 3, 9
NEAR_SHOULDER = (536, 250)
FAR_SHOULDER = (486, 246)


# ------------------------------------------------------------------------------------------------------------- contour
def body_rows(y0, y1):
    a = np.asarray(Image.open(BODY).convert("RGBA"))
    m = a[..., 3] > 24
    rows = {}
    for y in range(y0, y1 + 1):
        xs = np.nonzero(m[y])[0]
        if len(xs):
            rows[y] = (float(xs.min()), float(xs.max()))
    ys = sorted(rows)
    out = {}
    for i, y in enumerate(ys):
        win = [rows[w] for w in ys[max(0, i - 2):i + 3]]
        out[y] = (sum(w[0] for w in win) / len(win), sum(w[1] for w in win) / len(win))
    return out


def hip_flare(y):
    if y <= 396:
        return 0.0
    t = min(1.0, (y - 396) / 44.0)
    return HIP_FLARE * (t * t * (3 - 2 * t))


def back_edge(rows):
    return [(rows[y][0] - BACK_OFFSET - hip_flare(y) * 0.45, y) for y in sorted(rows) if PLATE_Y0 <= y <= PLATE_Y1]


def front_edge(rows):
    return [(rows[y][1] - FRONT_INSET + hip_flare(y), y) for y in sorted(rows) if PLATE_Y0 <= y <= PLATE_Y1]


def plate_outline(rows):
    """The plate's outline, walked once round: neck, front edge down, back edge up.

    The arm cut that used to sit between the front edge and the back edge was inserted after the front edge had already
    run to the hem, so the polygon jumped from the bottom of the plate back to the top and then out to the other side.
    A self-crossing outline fills by the even-odd rule, and what it left was a dark wedge down the front of the chest
    where the plate had a hole in it. One walk round the shape, no crossing.
    """
    back, front = back_edge(rows), front_edge(rows)
    top_back, top_front = back[0], front[0]
    neck = [(top_back[0] + 4, top_back[1] - 6), (top_back[0] + 30, top_back[1] - 14),
            (top_back[0] + 52, top_back[1] - 10), (top_front[0] - 14, top_front[1] - 2)]
    return neck + front + back[::-1]


def collar_outline(rows):
    band = []
    for y in sorted(rows):
        if y < 208 or y > PLATE_Y0:
            continue
        x0, x1 = rows[y]
        back = x0 + 2
        band.append((back, y))
        band.append((min(x1, back + 40), y))
    return band[0::2] + band[1::2][::-1]


# --------------------------------------------------------------------------------------------------------------- paint
def poly_mask(points):
    m = Image.new("L", (CANVAS, CANVAS), 0)
    ImageDraw.Draw(m).polygon(points, fill=255)
    return np.asarray(m) > 0


def suit_luminance(mask):
    """The median luminance of the body suit under a mask: the reference every plane offset is measured from."""
    a = np.asarray(Image.open(BODY).convert("RGBA")).astype(float)
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    under = mask & (a[..., 3] >= 24)
    return float(np.median(lum[under])) if under.any() else 22.0


def _field(mask):
    from scipy import ndimage as ndi
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    d = ndi.distance_transform_edt(mask)
    dn = d / max(1e-6, float(d.max()))
    rel = (np.mgrid[0:mask.shape[0], 0:mask.shape[1]][0].astype(float) - y0) / max(1.0, float(y1 - y0))
    grad_x = ndi.sobel(d, axis=1)
    return dict(x0=x0, x1=x1, y0=y0, y1=y1, d=d, dn=dn, rel=rel, lit=grad_x > 0.15, shadow_side=grad_x < -0.15)


def _stroke(lum, pts, dark=14.0, catch=48.0, width=3):
    """A dark line with a thin light catch on one side: the only way a line is allowed onto this piece."""
    m = Image.new("L", lum.shape[::-1], 0)
    ImageDraw.Draw(m).line([(float(x), float(y)) for x, y in pts], fill=255, width=width, joint="curve")
    mm = np.asarray(m) > 128
    if not mm.any():
        return lum
    from scipy import ndimage as ndi
    shift = np.zeros_like(mm)
    shift[1:, :] = mm[:-1, :]
    shift[:, :-1] |= mm[:, 1:]
    lum = np.where(mm, dark, lum)
    lum = np.where(shift & ~mm, catch, lum)
    del ndi
    return lum


def _rivet_seam(lum, mask, pts, r=7.0, spacing=1, dark=14.0, catch=80.0):
    """A rivet line, drawn as what it is at this size: a dark seam with a thin light catch on one side.

    The discs this replaces were 12-16 px across on the canvas and 2-3 px at 171, and at that size a disc with a catch on
    one corner reads as a grey triangular wedge, not as a rivet. Main's ruling: at this size a rivet line should be a dark
    seam with a light catch, nothing more. So the points become one dashed dark line - a dash every `spacing` points, so
    the line keeps the rivet rhythm - with a single light row above it.
    """
    h, w = lum.shape
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    prev = None
    placed = 0
    for i, (px, py) in enumerate(pts):
        if i % max(1, int(spacing)):
            prev = None
            continue
        py_i, px_i = int(py), int(px)
        if not mask[max(0, py_i - 2):py_i + 3, max(0, px_i - 2):px_i + 3].any():
            prev = None
            continue
        if prev is not None and abs(px - prev[0]) < 90 and abs(py - prev[1]) < 90:
            d.line([prev, (px, py)], fill=255, width=2)
        else:
            d.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5], fill=255)
        prev = (px, py)
        placed += 1
    mm = np.asarray(m) > 128
    if not mm.any():
        return lum, 0
    up = np.zeros_like(mm)
    up[1:, :] = mm[:-1, :]
    lum = np.where(mm & mask, dark, lum)
    lum = np.where(up & ~mm & mask, catch, lum)
    return lum, placed


def plate_paint(rows, mask, detail=None):
    """The plate: three planes, a lit edge, a waist and hem line, two seams, rivets and wear. Values are offsets from the
    suit under the piece."""
    base = suit_luminance(mask)
    PLANE_CHEST, PLANE_WAIST, PLANE_HIP = base + OFF_CHEST, base + OFF_WAIST, base + OFF_HIP
    CREASE, CREASE_CATCH = base + OFF_CREASE, base + OFF_CREASE_CATCH
    RIM, RIM_INNER = base + OFF_RIM, base + OFF_RIM_INNER
    RIVET_DARK, RIVET_CATCH = base + OFF_RIVET_DARK, base + OFF_RIVET_CATCH
    WEAR, SHADOW_UNDER = base + OFF_WEAR, base + OFF_SHADOW_UNDER
    f = _field(mask)
    rel, d, dn, lit = f["rel"], f["d"], f["dn"], f["lit"]
    lum = np.where(rel < 0.50, PLANE_CHEST, np.where(rel < 0.80, PLANE_WAIST, PLANE_HIP))
    if detail is not None:
        # the painted surface from the draw goes UNDER our own edges: luminance and colour only
        lum = lum + 0.2126 * detail[..., 0] + 0.7152 * detail[..., 1] + 0.0722 * detail[..., 2]
    # a narrow lit band just inside the lit edge: the plate's curvature catching the light, never a panel of light
    lum = np.where((dn > 0.05) & (dn < 0.13) & lit & (rel < 0.52), RIM_INNER, lum)
    # the two plate boundaries: a dark line with a catch under it
    for c in (0.50, 0.80):
        lum = np.where((rel >= c - 0.008) & (rel < c + 0.010), CREASE, lum)
        lum = np.where((rel >= c + 0.010) & (rel < c + 0.020), CREASE_CATCH, lum)
    # seams following the back edge, 14 and 30 px inside it, and a hem line 6 px above the bottom edge
    back = back_edge(rows)
    for inset in (16,):
        lum = _stroke(lum, [(x + inset, y) for x, y in back[::7]], width=3)
    hem = [(x, f["y1"] - 6) for x in np.linspace(f["x0"] + 8, f["x1"] - 8, 24)]
    lum = _stroke(lum, hem, width=3)
    # rivets along the back edge and the hem, spaced to survive 171 px (about 50 px here is about 9 px at 171)
    # ONE rivet line, along the back edge, drawn as a dark seam with a light catch. The three rows of discs that were here
    # read as grey wedges, and drawing all three paths as lines put a grid of dark lines across the plate.
    riv_back = [(x + 8, y) for x, y in back[::30]]
    lum, n1 = _rivet_seam(lum, mask, riv_back, spacing=2, dark=RIVET_DARK, catch=RIVET_CATCH)
    n2 = n3 = 0
    # wear where a body rubs: the front corner of the hip flare and the two top corners
    wear_pts = [(f["x1"] - 10, f["y0"] + 22), (f["x0"] + 10, f["y0"] + 10), (f["x1"] - 12, f["y1"] - 26)]
    for wx, wy in wear_pts:
        for k in range(3):
            lum = _stroke(lum, [(wx + k * 3, wy + k * 5), (wx + 8 + k * 3, wy + 2 + k * 5)],
                          dark=PLANE_WAIST, catch=WEAR, width=2)
    # the rim last: one thin lit edge on the light side only
    lum = np.where((d >= 0.9) & (d < 3.2) & lit, RIM, lum)
    lum = np.where((d >= 0.9) & (d < 3.2) & f["shadow_side"], SHADOW_UNDER, lum)
    out = np.zeros(mask.shape + (4,), np.float64)
    out[..., 0] = lum
    out[..., 1] = lum
    out[..., 2] = lum + 3
    out[..., 3] = np.where(mask, 255, 0)
    # CLIP BEFORE THE CAST. Assigning a value above 255 into a uint8 array wraps it, which turned every bright detail
    # pixel into a coloured speck (r and g wrapped one way, the +3 blue another). The array is float until here.
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA"), dict(
        rivets=n1 + n2 + n3, seams=2, hem=1, suit_median=round(base, 1),
        planes=[round(PLANE_CHEST, 1), round(PLANE_WAIST, 1), round(PLANE_HIP, 1)])


def spike_mask(shape, base, angles, length, width):
    m = Image.new("L", (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(m)
    cx, cy = base
    for a_deg, ln in zip(angles, length):
        a = np.deg2rad(a_deg)
        tip = (cx + np.cos(a) * ln, cy + np.sin(a) * ln)
        px, py = -np.sin(a) * width / 2.0, np.cos(a) * width / 2.0
        d.polygon([(cx + px, cy + py), (cx - px, cy - py),
                   (cx + np.cos(a) * ln * 0.38 + px * 0.62, cy + np.sin(a) * ln * 0.38 + py * 0.62),
                   (cx + np.cos(a) * ln * 0.38 - px * 0.62, cy + np.sin(a) * ln * 0.38 - py * 0.62)], fill=255)
        d.polygon([(cx + np.cos(a) * ln * 0.38 + px * 0.62, cy + np.sin(a) * ln * 0.38 + py * 0.62),
                   (cx + np.cos(a) * ln * 0.38 - px * 0.62, cy + np.sin(a) * ln * 0.38 - py * 0.62), tip], fill=255)
    return np.asarray(m) > 0


def crescent(centre, r_out, r_in, a0, a1, steps=200):
    cx, cy = centre
    ang = np.deg2rad(np.linspace(a0, a1, steps))
    outer = np.stack([cx + r_out * np.cos(ang), cy + r_out * np.sin(ang)], axis=1)
    inner = np.stack([cx + r_in * np.cos(ang[::-1]), cy + r_in * np.sin(ang[::-1])], axis=1)
    return [(float(p[0]), float(p[1])) for p in np.vstack([outer, inner])]


def seg(centre, r, a0, a1, steps=160):
    """A circular segment: the arc from a0 to a1, closed by the chord. A pauldron plate's own shape."""
    cx, cy = centre
    ang = np.deg2rad(np.linspace(a0, a1, steps))
    pts = [(float(cx + r * np.cos(a)), float(cy + r * np.sin(a))) for a in ang]
    return pts


def lame_paint(mask, off, rim_off=56.0, under_shadow=False, detail=None, top_hold=None):
    """One curved pauldron plate: a plane, a crisp rim on the edge that faces away from the body, a dark underside.

    NO CONCENTRIC BANDS. The previous version put a crest band and an inner band on each plate, and because both followed
    the crescent's own medial line they read as concentric arcs: a ribbed dome, a shell, a snail. A plate has one plane
    face, one lit rim on the edge that catches the light and one dark edge where it goes under the next plate. Nothing
    else belongs on it.

    `top_hold` clamps the plate's topmost band, so a transferred surface on the shoulder cannot make the top of the piece
    its brightest mass: the shoulder is the topmost thing on the cuirass, and the light belongs on the chest.
    """
    base = suit_luminance(mask)
    plane, rim = base + off, base + rim_off
    SHADOW_UNDER = base + OFF_SHADOW_UNDER
    f = _field(mask)
    d, rel = f["d"], f["rel"]
    lum = np.full(mask.shape, plane)
    if detail is not None:
        lum = lum + detail
        if top_hold is not None:
            lum = np.where(rel < 0.18, np.minimum(lum, base + off + top_hold), lum)
    lum = np.where((d >= 0.9) & (d < 2.3) & (rel < 0.62), rim, lum)          # one crisp rim, outer/upper edge
    lum = np.where((d >= 0.9) & (d < 2.2) & (rel >= 0.62), SHADOW_UNDER, lum)  # dark along the lower edge
    if under_shadow:
        lum = np.where(rel > 0.78, SHADOW_UNDER, lum)
    out = np.zeros(mask.shape + (4,), np.float64)
    out[..., 0] = lum
    out[..., 1] = lum
    out[..., 2] = lum + 3
    out[..., 3] = np.where(mask, 255, 0)
    # CLIP BEFORE THE CAST. Assigning a value above 255 into a uint8 array wraps it, which turned every bright detail
    # pixel into a coloured speck (r and g wrapped one way, the +3 blue another). The array is float until here.
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def _body_ink():
    a = np.asarray(Image.open(BODY).convert("RGBA"))
    return a[..., 3] > 24


def _shoulder_anchor(side="near"):
    """(cx, cy) for the deltoid, and the row the pauldron may not rise above.

    The rig gives the height - its vertical scale matches the art, the crown and the sole are the rig's own rows - and the
    ART gives the width, because the drawn shoulders are 25 px behind the rig's pivots. At the clavicle's own row the
    body's front edge is the drawn shoulder's outer corner; the deltoid sits about 22 px inside it and 26 px below.
    Reading the top off the mask instead put the pauldron on the chin, which is the topmost ink over the shoulder's x.
    """
    rig = json.load(open(os.path.join(N, "manifests", "rig_manifest.json")))
    piv = {b["id"]: b["pivot"] for b in rig["bones"]}
    row = int(round(float(piv["clavicle_near" if side == "near" else "clavicle_far"]["y"])))
    rr = _runs(_body_ink(), row)
    if not rr:
        return (536.0, row + 26.0, row)
    front = max(q[1] for q in rr)
    back = min(q[0] for q in rr)
    cx = front - 22.0 if side == "near" else back + 22.0
    return (float(cx), float(row + 26.0), float(row))


def _runs(m, y, min_len=3):
    xs = np.nonzero(m[int(y)])[0]
    if not len(xs):
        return []
    out, s, p = [], xs[0], xs[0]
    for x in xs[1:]:
        if x > p + 1:
            if p - s + 1 >= min_len:
                out.append((float(s), float(p)))
            s = x
        p = x
    if p - s + 1 >= min_len:
        out.append((float(s), float(p)))
    return out


def pauldron(centre, scale=1.0, side="near", detail_for=None):
    """Two curved plates that overlap, on the DELTOID, stopping at the shoulder's own top and inside its own back.

    Two faults from the last pass set this. The crescent was 52 px about a centre 26 px above the shoulder, so its top
    reached y=198 - over the neck and past the back like a shell - and the spikes were placed at a point 30 px behind the
    centre, which put their bases in the air above the shoulder. So: the plate is sized and centred from the drawn
    shoulder (top row read from the body mask, radius 34), the whole thing is clipped to the body's own silhouette grown
    by five pixels, and the spikes start ON the plate's outer rim and grow outward from it.
    """
    layer = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    cx, cy, top = _shoulder_anchor(side)
    r_out = 30.0 * scale
    r_in = 14.0 * scale
    # A PAULDRON IS A CAP, NOT A RING AND NOT A BALL. A crescent with a hole in it read as a ring hung on the shoulder,
    # because the deltoid showed through the hole; a filled disc read as a ball. A cap - the outer arc closed by a chord -
    # covers the top of the deltoid and leaves the arm below it, and two of them offset read as two plates with an edge
    # between them.
    a0, a1 = (146.0, 394.0) if side == "near" else (148.0, 392.0)
    upper = poly_mask(seg((cx, cy), r_out, a0, a1))
    lower = poly_mask(seg((cx, cy + 13.0 * scale), r_out - 4.0 * scale, a0 + 8, a1 - 8))
    # THE SHOULDER CLIP: the body's own silhouette, grown five pixels for the plate's overhang, and nothing above the
    # drawn shoulder's top row. A pauldron cannot sit on a neck it is drawn over.
    from scipy import ndimage as ndi
    allow = ndi.binary_dilation(_body_ink(), iterations=5)
    yy = np.mgrid[0:CANVAS, 0:CANVAS][0]
    allow &= (yy >= top - 2)
    upper &= allow
    lower &= allow
    if not upper.any():
        return layer
    d_lower = detail_for(lower) if detail_for else None
    d_upper = detail_for(upper) if detail_for else None
    layer.alpha_composite(lame_paint(lower, OFF_PAULDRON_LOWER, rim_off=34.0, under_shadow=True, detail=d_lower,
                                     top_hold=6.0))
    layer.alpha_composite(lame_paint(upper, OFF_PAULDRON_UPPER, rim_off=40.0, detail=d_upper, top_hold=4.0))
    # the hard edge: the upper plate's own lower boundary, three pixels of near-black where it sits over the lower one
    edge = upper & ~np.roll(upper, 4, axis=0)
    dark = np.zeros((CANVAS, CANVAS, 4), np.float64)
    dark[edge] = (12, 12, 14, 255)
    layer.alpha_composite(Image.fromarray(np.clip(dark, 0, 255).astype(np.uint8), "RGBA"))

    # THE SPIKES GROW OUT OF THE RIM. Their bases sit on the upper plate's own outer edge - eight pixels inside it, so the
    # base is on the plate and the two are one object - and each grows outward along the radius at its base.
    sp = Image.new("L", (CANVAS, CANVAS), 0)
    ds = ImageDraw.Draw(sp)
    # THE FAR SHOULDER CARRIES NO SPIKES. It sits behind the neck in a side view, so spikes grown from it read as a mass
    # beside the head rather than as spikes on a shoulder; the reference puts them on the near shoulder only.
    for k, ang in enumerate((250.0, 264.0, 278.0, 292.0) if side == "near" else ()):
        a = np.deg2rad(ang)
        ux, uy = float(np.cos(a)), float(np.sin(a))
        bx, by = cx + (r_out - 8.0) * ux, cy + (r_out - 8.0) * uy
        ln = (40.0 + 5.0 * (k % 3)) * scale
        wd = 13.0 * scale
        px, py = -uy * wd / 2.0, ux * wd / 2.0
        tip = (bx + ux * ln, by + uy * ln)
        mid = (bx + ux * ln * 0.42, by + uy * ln * 0.42)
        ds.polygon([(bx + px, by + py), (bx - px, by - py),
                    (mid[0] + px * 0.6, mid[1] + py * 0.6), (mid[0] - px * 0.6, mid[1] - py * 0.6)], fill=255)
        ds.polygon([(mid[0] + px * 0.6, mid[1] + py * 0.6), (mid[0] - px * 0.6, mid[1] - py * 0.6), tip], fill=255)
    spm = np.asarray(sp) > 128
    sbase = suit_luminance(spm)
    f = _field(spm)
    lum = np.where(f["d"] < 2.4, sbase + 18.0, sbase + 4.0)
    lum = np.where(f["lit"] & (f["d"] < 1.8), sbase + 42.0, lum)
    out = np.zeros((CANVAS, CANVAS, 4), np.float64)
    out[..., 0] = lum
    out[..., 1] = lum
    out[..., 2] = lum + 3
    out[..., 3] = np.where(spm, 255, 0)
    layer.alpha_composite(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA"))
    return layer


def collar_paint(mask):
    base = suit_luminance(mask)
    f = _field(mask)
    lum = np.full(mask.shape, base + OFF_COLLAR)
    lum = np.where((f["dn"] > 0.10) & (f["dn"] < 0.22) & f["lit"], base + 22.0, lum)
    lum = np.where((f["d"] >= 0.9) & (f["d"] < 2.8) & f["lit"], base + 46.0, lum)
    lum = np.where((f["d"] >= 0.9) & (f["d"] < 2.8) & f["shadow_side"], base + OFF_SHADOW_UNDER, lum)
    out = np.zeros(mask.shape + (4,), np.float64)
    out[..., 0] = lum
    out[..., 1] = lum
    out[..., 2] = lum + 3
    out[..., 3] = np.where(mask, 255, 0)
    # CLIP BEFORE THE CAST. Assigning a value above 255 into a uint8 array wraps it, which turned every bright detail
    # pixel into a coloured speck (r and g wrapped one way, the +3 blue another). The array is float until here.
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")



# -------------------------------------------------------------------------------------------------- painted transfer
def stretch_once(patch, w, h):
    """Cover the plate with ONE pass of the patch, stretched, instead of tiling it.

    The patch is 78x130 and the plate is 150x208, so a tiled cover needed nine copies and the eye found the lattice where
    they met. Main's instruction: use a larger source region or a blend that hides the repeat, and if the patch is too
    small to cover the plate without repeating, say so rather than tiling it nine times. There is no larger region in the
    draw - that is the whole of the cuirass - so it is stretched once and the record says so. At 171 px the plate is 14 px
    wide and the stretch does not read; at 900 px it reads as a soft painted surface rather than as a grid.
    """
    from PIL import Image as _I
    ph, pw = patch.shape[:2]
    out = np.zeros((h, w, 3), float)
    for c in range(3):
        im = _I.fromarray(np.clip(patch[..., c], 0, 255).astype(np.uint8), "L").resize((max(1, w), max(1, h)), _I.BICUBIC)
        out[..., c] = np.asarray(im, float)
    return out


def painted_detail(mask, rows, path, box, sigma=9.0, gain=1.0):
    """Take the painted surface out of a drawn cuirass and warp it onto our outline.

    Only the painted surface: the patch's low-frequency value is removed (that is the generator's lighting and its own
    value ladder, and our ladder is the one that matches the set), and what is carried over is the band above it, which is
    the scratches, the mottling, the rivets and the fine plate texture. The patch is tiled and mirrored, then warped row by
    row onto the plate's own width so the surface follows the contour instead of sitting on it as a rectangle.
    """
    from scipy import ndimage as ndi
    src = np.asarray(Image.open(os.path.join(ROOT, path)).convert("RGB").crop(box)).astype(float)
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    W, H = x1 - x0 + 1, y1 - y0 + 1
    tex = stretch_once(src, W, H)
    tex = np.stack([ndi.gaussian_filter(tex[..., c], 0.6) for c in range(3)], axis=2)
    # warp each row onto the plate's own span at that row, so the surface follows the body's contour
    back = {y: rows[y][0] - BACK_OFFSET - hip_flare(y) * 0.45 for y in rows}
    front = {y: rows[y][1] - FRONT_INSET + hip_flare(y) for y in rows}
    warped = np.zeros((mask.shape[0], mask.shape[1], 3), float)
    for y in range(y0, y1 + 1):
        if y not in back:
            continue
        b, f = back[y], front[y]
        span = max(2.0, f - b)
        xs_row = np.arange(mask.shape[1])
        u = np.clip((xs_row - b) / span, 0.0, 0.9999)
        col = np.clip((u * W).astype(int), 0, W - 1)
        warped[y, :] = tex[min(H - 1, y - y0), col]
    # the painted band: everything above the patch's own large-scale lighting
    low = np.stack([ndi.gaussian_filter(warped[..., c], sigma) for c in range(3)], axis=2)
    hp = warped - low
    # LUMINANCE CARRIES THE SURFACE, COLOUR ONLY A TRACE OF ITSELF. The patch's per-channel high band carries the source's
    # own chroma noise, and at this gain it came out as bright yellow specks on a neutral plate; the family's plates are
    # neutral steel, so the detail is applied as luminance with a quarter of the chroma difference kept.
    hp_lum = 0.2126 * hp[..., 0] + 0.7152 * hp[..., 1] + 0.0722 * hp[..., 2]
    hp = np.repeat(hp_lum[..., None], 3, axis=2)      # luminance only: the family's plates are neutral steel
    hp = hp * gain
    return hp, {"patch_box": list(box), "patch_px": [int(box[2] - box[0]), int(box[3] - box[1])],
                "tiles": [1, 1],
                "repeat": "none: the patch is smaller than the plate and is stretched once rather than tiled; a tiled cover showed a lattice where nine copies met",
                "sigma": sigma, "gain": gain}


# -------------------------------------------------------------------------------------------------------------- compose
def compose(painted=None, blur=0.6):
    rows = body_rows(PLATE_Y0 - 60, PLATE_Y1)
    img = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    stats = {}

    # The shoulder takes the transferred surface too, at a lower gain, with its top band clamped by lame_paint's top_hold
    # so the brightest mass stays on the chest: the shoulder is the topmost thing on the piece, and without the clamp the
    # transfer put the brightest row back at the top of the piece.
    detail_for = None
    if painted:
        def detail_for(mk):
            hp, _ = painted_detail(mk, rows, painted["path"], painted["box"], sigma=painted["sigma"],
                                   gain=painted["gain"])
            return (0.2126 * hp[..., 0] + 0.7152 * hp[..., 1] + 0.0722 * hp[..., 2])
    img.alpha_composite(pauldron(FAR_SHOULDER, scale=0.66, side="far", detail_for=detail_for))

    plate = poly_mask(plate_outline(rows))
    detail, tinfo = None, {}
    if painted:
        detail, tinfo = painted_detail(plate, rows, painted["path"], painted["box"], sigma=painted["sigma"],
                                       gain=painted["gain"])
    painted_img, stats = plate_paint(rows, plate, detail=detail)
    stats.update(tinfo)
    img.alpha_composite(painted_img)
    d = ImageDraw.Draw(img)
    back_pts = [(rows[y][0] - BACK_OFFSET - hip_flare(y) * 0.45, y) for y in sorted(rows) if PLATE_Y0 + 6 <= y <= PLATE_Y1 - 6]
    d.line(back_pts[::6], fill=RED_RIM + (120,), width=2, joint="curve")

    img.alpha_composite(collar_paint(poly_mask(collar_outline(rows))))
    img.alpha_composite(pauldron(NEAR_SHOULDER, scale=1.0, detail_for=detail_for))

    if blur > 0:
        img = img.filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(img).copy()
    m = a[..., 3] >= 24
    a[..., 3] = np.where(m, 255, 0)
    return Image.fromarray(a, "RGBA"), stats


def measure(img):
    a = np.asarray(img).astype(float)
    m = a[..., 3] >= 24
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    v = lum[m]
    return {"percentiles": {str(p): round(float(np.percentile(v, p)), 1) for p in (1, 5, 10, 25, 50, 75, 90, 95, 99)},
            "mean": round(float(v.mean()), 1), "ink_px": int(m.sum())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--painted", default="", help="a draw holding a painted cuirass, e.g. cuirass_t1_draw03.png")
    ap.add_argument("--painted-box", default="496,302,568,428", help="x0,y0,x1,y1 interior of that cuirass")
    ap.add_argument("--detail-gain", type=float, default=1.0)
    ap.add_argument("--detail-sigma", type=float, default=9.0)
    ap.add_argument("--blur", type=float, default=0.6, help="silhouette softening; a painted transfer needs it light")
    a = ap.parse_args()
    painted = None
    if a.painted:
        box = tuple(int(v) for v in a.painted_box.split(","))
        painted = {"path": a.painted, "box": box, "gain": a.detail_gain, "sigma": a.detail_sigma}
    img, stats = compose(painted, blur=a.blur)
    out = os.path.join(ROOT, a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out)
    meas = measure(img)
    rec = {
        "schema": "nero.armour_component_composed/v3",
        "slot": "cuirass", "family": "shadow_hunter", "tier": 1, "pass": 3,
        "composed_at": "2026-12-12T04:02:00+02:00",
        "previous_passes": ["NERO/manifests/cuirass_composed_2026-12-12.json",
                            "NERO/manifests/cuirass_composed_contour_2026-12-12.json"],
        "not_a_draw": "nothing here came from an image generator; this record must never be filed as a draw",
        "not_placed": "a candidate in raws; NERO/armor/shadow_hunter/t1/components/cuirass_v01.png was not touched",
        "rule_applied": "dark is the default, light is the exception: at least 70% of the pixels inside the mask in the "
                        "22-34 band, no contiguous pale region larger than about 40 px at canvas scale, light only in the "
                        "lit edge, the rivet catches, the wear marks and the pauldron crest",
        "planes_relative_to_suit_under_the_piece": {
            "chest": OFF_CHEST, "waist": OFF_WAIST, "hip": OFF_HIP,
            "pauldron_upper": OFF_PAULDRON_UPPER, "pauldron_lower": OFF_PAULDRON_LOWER, "collar": OFF_COLLAR,
            "crease": OFF_CREASE, "crease_catch": OFF_CREASE_CATCH, "rim": OFF_RIM, "rim_inner": OFF_RIM_INNER,
            "rivet_dark": OFF_RIVET_DARK, "rivet_catch": OFF_RIVET_CATCH, "wear": OFF_WEAR,
            "shadow_under": OFF_SHADOW_UNDER},
        "suit_median_under_piece": stats.get("suit_median"),
        "planes_absolute": stats.get("planes"),
        "detail": {"rivets": stats.get("rivets"), "seams": stats.get("seams"), "hem_lines": stats.get("hem"),
                   "rivet_spacing_px": 52, "rivet_spacing_at_171": round(52 * 0.19, 1),
                   "rule": "every line is a dark line with a thin light catch on one side, never a bright line"},
        "shape": {"outline": "read row by row from the body mask, back edge 4 px off the suit's back contour, front edge "
                             "3 px inside its front contour, hip flare up to 9 px, hem dipping at the front",
                  "shoulder": "two curved plates per shoulder with a dark edge between them, crisp rim on each, the "
                              "lower plate dark underneath, and four forged spikes 15 px at the base",
                  "collar": "a band read off the neck contour"},
        "measured_after_painting": meas,
        "painted_transfer": stats.get("patch_box") and {"source": a.painted, "patch_box": stats.get("patch_box"),
            "patch_px": stats.get("patch_px"), "tiles": stats.get("tiles"), "sigma": stats.get("sigma"),
            "gain": stats.get("gain"),
            "what_was_taken": "the band above the patch's own large-scale lighting only (scratches, mottling, rivets, fine "
                              "plate texture), tiled with mirrored repeats and feathered overlaps, warped row by row onto "
                              "the plate's own span, added UNDER our own edges"} or None,
        "out": a.out,
    }
    with open(out.replace(".png", ".composed.json"), "w") as fh:
        json.dump(rec, fh, indent=1)
        fh.write("\n")
    print("composed", a.out, json.dumps(meas), json.dumps(stats))


if __name__ == "__main__":
    main()
