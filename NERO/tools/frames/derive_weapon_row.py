#!/usr/bin/env python3
"""Derive a weapon-animation row from one approved sprite. Transforms and compositing only.

No image generation. Every pixel comes from the sprite: rotation, translation, scale about the
sprite's own grip point, a rotational smear (motion blur) built from the sprite's own blade pixels,
and a bloom of the sprite's own light.

House conventions taken from NERO/docs/animation_set_spec.md and NERO/docs/DERIVED_HOLD_SPEC.md:
cell 1024x1024, RGBA, ground line y=968, body centre line x=512, character faces +X,
alpha floor 24, 20 px margin.

Usage:
    python3 derive_weapon_row.py --sprite S.png --family shadow_blade --anim ATTACK_1 \
        --frames 6 --reach 355.6 --out out/shadow_blade_t3_ATTACK_1

Provenance is written beside the cells, with the sprite sha256 and every per-frame transform.
"""
import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CELL = 1024
GROUND_Y = 968
CENTRE_X = 512
ALPHA_MIN = 24
MARGIN = 20          # legacy: the sheet paste margin. Not the clip standard any more.
EDGE = 40            # the cell's declared edge (limb_spec.EDGE_PX). Every gap is measured against this.

# ---------------------------------------------------------------- sprite measurement


def measure_sprite(path):
    """Grip point, guard row, tip row, on the sprite's own principal (vertical) axis.

    The grip is the hilt rod between the pommel and the guard: the rows above the widest row, which
    on a sword is the crossguard, starting a little below the topmost solid ink. The tip is the last
    solid row. Widths are counted at alpha >= 200 so a soft glow pool does not set the tip.
    """
    a = np.array(Image.open(path).convert("RGBA"))
    al = a[:, :, 3]
    solid = al >= 200
    w = solid.sum(1)
    rows = np.nonzero(w)[0]
    if not len(rows):
        raise SystemExit("sprite is empty")
    top, bottom = int(rows.min()), int(rows.max())
    guard = int(np.argmax(w))
    grip_lo, grip_hi = top + 15, guard - 30
    xs = []
    for y in range(grip_lo, grip_hi):
        xi = np.nonzero(solid[y])[0]
        if len(xi):
            xs.append(xi.mean())
    grip = (float(np.mean(xs)), (grip_lo + grip_hi) / 2.0)
    return dict(alpha=a, grip=grip, guard_y=guard, top=top, tip_y=bottom,
                grip_to_tip=float(bottom - grip[1]), width=CELL)


# ---------------------------------------------------------------- placement


def place(sprite, grip, angle_deg, scale, hand, canvas=CELL):
    """Rotate about the sprite's grip, scale, and put the grip on `hand`. One resample."""
    th = math.radians(angle_deg)
    c, s = math.cos(th), math.sin(th)
    hx, hy = hand
    # forward map: p_out = hand + scale * R(-theta) * (p_in - grip), so positive theta swings the
    # blade toward +X (the way the character faces)
    a = c / scale
    b = -s / scale
    d = s / scale
    e = c / scale
    cc = grip[0] - (c * hx - s * hy) / scale
    f = grip[1] - (s * hx + c * hy) / scale
    return sprite.transform((canvas, canvas), Image.AFFINE, (a, b, cc, d, e, f),
                            resample=Image.BICUBIC)


def blade_only(alpha, guard_y):
    """The sprite with the hilt and guard taken out, so a smear carries the blade and not the pommel."""
    out = alpha.copy()
    out[: guard_y + 6, :, :] = 0
    return Image.fromarray(out, "RGBA")


# ---------------------------------------------------------------- effects


def screen_add(base, layer, weight=1.0):
    """Additive-ish composite in float, so a bloom brightens without punching a hole in alpha."""
    b = np.asarray(base).astype(np.float32)
    l = np.asarray(layer).astype(np.float32)
    la = (l[:, :, 3:4] / 255.0) * weight
    b[:, :, :3] = 255.0 - (255.0 - b[:, :, :3]) * (1.0 - (l[:, :, :3] / 255.0) * la)
    b[:, :, 3:4] = np.maximum(b[:, :, 3:4], l[:, :, 3:4] * weight)
    return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), "RGBA")


def glow_of(cell, radius=18, gain=0.60):
    """Bloom from the sprite's own light: its red-dominant pixels, blurred and screened back on."""
    a = np.asarray(cell).astype(np.float32)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    lit = (r > g + 30) & (r > 70) & (a[:, :, 3] > 40)
    m = np.zeros_like(a)
    m[lit] = a[lit]
    m[:, :, 3] = np.where(lit, a[:, :, 3], 0)
    bloom = Image.fromarray(m.astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(radius))
    ba = np.asarray(bloom).astype(np.float32)
    ba[:, :, :3] *= gain
    ba[:, :, 3] *= 0.85
    return screen_add(cell, Image.fromarray(np.clip(ba, 0, 255).astype(np.uint8), "RGBA"), 1.0)


def smear(prev_angle, prev_hand, angle, hand, sprite, grip, scale, blade, samples=120, strength=1.0,
          canvas=CELL, copy_blur=0.0, flat=None):
    """Rotational motion blur: sub-frame copies of the blade between the previous pose and this one.

    This is what a rigid object rotating fast actually leaves: the arc, not a directional streak.
    Each sub-sample is laid down with a small alpha so the copies merge into one continuous arc
    instead of a row of ghosts; the newest is strongest.
    """
    d = abs(angle - prev_angle)
    if d < 2.0 or strength <= 0:
        return None
    # the smear is soft by construction, so it is integrated at half resolution and scaled up:
    # four times cheaper at a 1536 cell and visually identical after the blur
    half = canvas // 2
    hand = (hand[0] / 2.0, hand[1] / 2.0)
    prev_hand = (prev_hand[0] / 2.0, prev_hand[1] / 2.0)
    scale = scale / 2.0
    canvas = half
    out = None
    for k in range(samples):
        t = (k + 1) / float(samples)
        ang = prev_angle + (angle - prev_angle) * t
        hx = prev_hand[0] + (hand[0] - prev_hand[0]) * t
        hy = prev_hand[1] + (hand[1] - prev_hand[1]) * t
        cell = place(blade, grip, ang, scale, (hx, hy), canvas=canvas)
        if flat is not None:
            # a fast-moving object's surface texture smears out before its silhouette does, so a
            # trail made of textured copies repeats the blade's crackle along the arc and the copies
            # interfere. Fill the silhouette instead: coverage is the only thing the trail carries.
            cell = Image.merge("RGBA", (Image.new("L", cell.size, flat[0]),
                                        Image.new("L", cell.size, flat[1]),
                                        Image.new("L", cell.size, flat[2]),
                                        cell.getchannel("A")))
        if copy_blur > 0:
            cell = cell.filter(ImageFilter.GaussianBlur(copy_blur))
        a = cell.getchannel("A").point(lambda v: int(v * strength * (0.012 + 0.10 * t * t)))
        cell.putalpha(a)
        out = cell if out is None else Image.alpha_composite(out, cell)
    out = out.filter(ImageFilter.GaussianBlur(1.3))
    return out.resize((half * 2, half * 2), Image.LANCZOS)


# ---------------------------------------------------------------- the arc


def arc(family, anim):
    """Per-frame weapon pose: hand on the 1024 cell, and the blade angle in degrees.

    Angle 0 puts the blade straight down (the sprite's own carry). Positive rotates the blade toward
    +X, the way the character faces. Hand x/y are cell pixels, so the grip lands there.

    Beats come from NERO/docs/animation_set_spec.md; the arc is this pipeline's own design, because
    the per-frame limb numbers in the prompts place the weapon with a fixed 70 px head marker and do
    not give a rigid object an unambiguous orientation. Every row keeps the brief's rule that no two
    frames share a pose.
    """
    A = {
        # THE ANGLE TRACK IS AN EVEN OUT-AND-BACK, and it was not. The old track was -6, -3, 0, 3, 6, -6: frame 6
        # returned to frame 1's pose, so the loop ended on a duplicate with 0 px of movement into the loop point and the
        # 129.6 px return happened in one 83 ms frame against a 32 px drift step. A drift, a snap and a dead frame
        # rather than a breath. Six frames kept, symmetry kept, and the return made part of the cycle: every step is
        # 4 degrees, including the one across the loop from frame 6 back to frame 1, and no two frames share a pose.
        # TWELVE FRAMES, because six read as a tick. At six the tip moved two tip-widths per frame; at twelve the step
        # is one tip width, the travel from -6 to +6 is unchanged, and the cycle is one second rather than half a
        # second. Eight at half sway was rejected because it trades a tick for a freeze, and eight at full sway because
        # it halves the tick without removing it. The track is the same even out-and-back, every step 2 degrees
        # including the one across the loop from frame 12 back to frame 1, and no two frames share a pose.
        #
        # The hand height is the breath and follows the sway: 470 px at either extreme of -6 and +6, 463 px at the top,
        # linearly in the angle's magnitude, so the breath cannot disagree with the blade.
        "IDLE": [
            (0, 600, 470.0, -6.0, "settle"),
            (1, 600, 468.8, -4.0, "breath in"),
            (2, 600, 467.7, -2.0, "breath in"),
            (3, 600, 466.5, 0.0, "level"),
            (4, 600, 465.3, 2.0, "breath out"),
            (5, 600, 464.2, 4.0, "breath out"),
            (6, 600, 463.0, 6.0, "top"),
            (7, 600, 464.2, 4.0, "breath out"),
            (8, 600, 465.3, 2.0, "breath out"),
            (9, 600, 466.5, 0.0, "level"),
            (10, 600, 467.7, -2.0, "breath in"),
            (11, 600, 468.8, -4.0, "wrap"),
        ],
        "WALK": [
            (0, 585, 478, -14.0, "contact"),
            (1, 600, 470, -6.0, "down"),
            (2, 615, 462, 2.0, "pass"),
            (3, 625, 458, 10.0, "up"),
            (4, 615, 462, 14.0, "contact far"),
            (5, 600, 470, 6.0, "down far"),
            (6, 585, 478, -2.0, "pass far"),
            (7, 585, 478, -14.0, "wrap"),
        ],
        "RUN": [
            (0, 640, 430, -34.0, "drive"),
            (1, 655, 425, -24.0, "contact"),
            (2, 665, 420, -10.0, "pass"),
            (3, 660, 418, 6.0, "flight"),
            (4, 645, 424, 16.0, "drive far"),
            (5, 630, 430, 8.0, "contact far"),
            (6, 625, 434, -8.0, "pass far"),
            (7, 640, 430, -34.0, "wrap"),
        ],
        "BLOCK": [
            (0, 640, 400, 4.0, "guard entered"),
            (1, 645, 398, 6.0, "held"),
            (2, 652, 402, 12.0, "absorb"),
            (3, 645, 400, 6.0, "held again"),
        ],
        "HIT": [
            (0, 600, 450, -4.0, "impact"),
            (1, 585, 420, -26.0, "recoil"),
            (2, 595, 440, -12.0, "partial recovery"),
        ],
        "ATTACK_1": [
            (0, 620, 360, -115.0, "anticipation"),
            (1, 600, 345, -130.0, "load"),
            (2, 680, 400, -60.0, "accelerate"),
            (3, 735, 445, 20.0, "contact"),
            (4, 672, 470, 62.0, "follow through"),
            (5, 670, 480, 34.0, "recover"),
        ],
        "ATTACK_2": [
            (0, 600, 470, 30.0, "anticipation low"),
            (1, 615, 500, 46.0, "load low"),
            (2, 640, 470, 20.0, "accelerate"),
            (3, 660, 430, -20.0, "through"),
            (4, 665, 395, -60.0, "contact"),
            (5, 650, 375, -95.0, "follow through"),
            (6, 630, 370, -118.0, "settle high"),
            (7, 615, 400, -80.0, "recover"),
        ],
        "SPECIAL_ATTACK": [
            (0, 600, 440, -70.0, "charge"),
            (1, 600, 430, -120.0, "charge deep"),
            (2, 610, 425, -160.0, "wind"),
            (3, 615, 425, 150.0, "spin 1"),
            (4, 620, 428, 90.0, "spin 2"),
            (5, 625, 430, 30.0, "spin 3"),
            (6, 630, 432, -30.0, "spin 4"),
            (7, 640, 440, 20.0, "contact"),
            (8, 630, 460, 55.0, "impact"),
            (9, 620, 470, 30.0, "finish"),
        ],
        "JUMP": [
            (0, 600, 500, -20.0, "crouch"),
            (1, 605, 470, -30.0, "load"),
            (2, 620, 400, -50.0, "launch"),
            (3, 630, 350, -60.0, "rise"),
            (4, 635, 330, -55.0, "apex"),
            (5, 630, 345, -45.0, "hang"),
        ],
        "FALL": [
            (0, 630, 340, -50.0, "descent"),
            (1, 625, 355, -40.0, "descent"),
            (2, 620, 370, -30.0, "descent"),
            (3, 630, 340, -50.0, "wrap"),
        ],
        "GET_UP": [
            (0, 660, 800, -105.0, "on the ground"),
            (1, 655, 720, -95.0, "push"),
            (2, 645, 620, -75.0, "knee"),
            (3, 630, 520, -45.0, "rising"),
            (4, 615, 470, -20.0, "standing"),
        ],
        "DEATH": [
            (0, 600, 460, -6.0, "stagger"),
            (1, 590, 490, -20.0, "give"),
            (2, 600, 560, -45.0, "knee"),
            (3, 615, 660, -75.0, "down"),
            (4, 630, 760, -110.0, "collapse"),
            (5, 640, 820, -140.0, "settle"),
        ],
        "VICTORY": [
            (0, 610, 460, 10.0, "gather"),
            (1, 615, 430, -20.0, "raise"),
            (2, 620, 400, -60.0, "raise high"),
            (3, 625, 390, -100.0, "display"),
            (4, 620, 400, -70.0, "hold"),
            (5, 610, 450, -30.0, "settle"),
        ],
    }
    return A[anim]


# ---------------------------------------------------------------- build


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sprite", required=True)
    ap.add_argument("--family", required=True)
    ap.add_argument("--anim", required=True)
    ap.add_argument("--reach", type=float, default=None,
                    help="blade length in the frame, grip to tip, in cell px")
    ap.add_argument("--out", required=True)
    ap.add_argument("--pivot", choices=["grip", "centre"], default="grip")
    ap.add_argument("--effects", choices=["on", "off"], default="on")
    ap.add_argument("--check", action="store_true", help="print tips and clips only, write nothing")
    ap.add_argument("--cell", type=int, default=CELL, help="square cell size")
    ap.add_argument("--samples", type=int, default=144, help="sub-frame samples in the rotational smear")
    ap.add_argument("--samples-per-deg", type=float, default=0.0, help="raise samples with the step")
    ap.add_argument("--copy-blur", type=float, default=0.0, help="gaussian blur per sub-frame copy, half resolution")
    ap.add_argument("--smear-flat", action="store_true", help="fill the trail with a flat colour taken from the blade instead of repeating its texture")
    ap.add_argument("--sprite-id", default=None, help="repository path of the sprite, recorded in provenance")
    ap.add_argument("--centre-x", type=float, default=None, help="body centre line in the cell")
    ap.add_argument("--ground-y", type=float, default=None, help="ground line in the cell")
    args = ap.parse_args()

    m = measure_sprite(args.sprite)
    sprite = Image.fromarray(m["alpha"], "RGBA")
    reach = args.reach or 355.6
    scale = reach / m["grip_to_tip"]
    pivot = m["grip"] if args.pivot == "grip" else ((m["top"] + m["tip_y"]) / 2.0, (m["top"] + m["tip_y"]) / 2.0)
    blade = blade_only(m["alpha"], m["guard_y"])

    row0 = arc(args.family, args.anim)
    cx = args.centre_x if args.centre_x is not None else args.cell / 2.0
    gy = args.ground_y if args.ground_y is not None else args.cell - (CELL - GROUND_Y)
    # the arc table is authored on the 1024 basis (centre 512, ground 968); map it into this cell
    row = [(i, cx + (hx - CENTRE_X), gy - (GROUND_Y - hy), ang, beat)
           for i, hx, hy, ang, beat in row0]
    if args.check:
        bad = []
        for i, hx, hy, ang, beat in row:
            tip = (hx + reach * math.sin(math.radians(ang)), hy + reach * math.cos(math.radians(ang)))
            cl = not (EDGE <= tip[0] <= args.cell - 1 - EDGE and EDGE <= tip[1] <= args.cell - 1 - EDGE)
            print("%-15s f%-2d %-16s hand %4d,%4d a=%7.1f tip %7.1f,%7.1f %s"
                  % (args.anim, i + 1, beat, hx, hy, ang, tip[0], tip[1], "CLIP" if cl else ""))
            if cl:
                bad.append(i + 1)
        print("clips:", bad)
        return
    os.makedirs(args.out, exist_ok=True)
    prov = {
        "provenance": "derived",
        "layer": "weapon",
        "drawn": False,
        "generated_by": "derive_weapon_row.py",
        "family": args.family,
        "animation": args.anim,
        "frames": len(row),
        "sprite": {"path": args.sprite_id or os.path.basename(args.sprite),
                   "sha256": hashlib.sha256(open(args.sprite, "rb").read()).hexdigest()},
        "measured": {"grip_px": [round(m["grip"][0], 1), round(m["grip"][1], 1)],
                     "guard_row": m["guard_y"], "top_row": m["top"], "tip_row": m["tip_y"],
                     "grip_to_tip_px": round(m["grip_to_tip"], 1)},
        "cell": {"canvas": args.cell, "centre_x": cx, "ground_y": gy, "edge": EDGE,
                 "sole_row": "declared from limb_spec.row_cell ground; a weapon layer has no figure, so this is the declared baseline, not a measured sole"},
        "transform": {"kind": "rotate_about_grip", "pivot": args.pivot,
                      "scale": round(scale, 5), "reach_px": reach,
                      "angle_zero": "blade straight down", "positive_angle": "blade toward +X"},
        "per_frame": [],
        "note": ("a derived row carries no new pose information: the sprite is the only source of "
                 "pixels, so this is evidence about the sprite and the arc, not about the character"),
    }

    flat_col = None
    if args.smear_flat:
        _b = np.asarray(blade)
        _lit = (_b[:, :, 3] >= 200) & (_b[:, :, 0] > _b[:, :, 1] + 30)
        if _lit.sum() > 0:
            flat_col = tuple(int(_b[:, :, c][_lit].mean()) for c in range(3))
        else:
            flat_col = (200, 40, 50)
        print("smear flat colour", flat_col)
    cells = []
    for i, hx, hy, ang, beat in row:
        base = place(sprite, pivot, ang, scale, (hx, hy), canvas=args.cell)
        cell = base
        arc_from = None
        if args.effects == "on" and i > 0:
            prev = row[i - 1]
            # the arc table's angles are raw and wrap at +-180. A raw difference across the wrap
            # reports the long way round (SPECIAL_ATTACK f4 read 310 deg between -160 and +150),
            # which sweeps a smear over an arc the blade never travelled. Take the shortest signed
            # rotation, and declare the raw number beside it so the choice is visible.
            raw = ang - prev[3]
            d_signed = (raw + 180.0) % 360.0 - 180.0
            d = abs(d_signed)
            if d >= 8.0:
                # smear() interpolates between the two angles it is given, so it must be given the
                # unwrapped target or it sweeps the long way round the circle however small the
                # step is. This is the second half of the wrap fix: the step was corrected first
                # and the disc stayed, because the interpolation still ran -160 to +150.
                ang_unwrapped = prev[3] + d_signed
                n_samples = args.samples if args.samples_per_deg <= 0 else max(
                    args.samples, int(math.ceil(d * args.samples_per_deg)))
                sm = smear(prev[3], (prev[1], prev[2]), ang_unwrapped, (hx, hy), sprite, pivot, scale,
                           blade, samples=n_samples, strength=min(1.0, d / 70.0), canvas=args.cell,
                           copy_blur=args.copy_blur, flat=flat_col)
                if sm is not None:
                    cell = Image.alpha_composite(sm, base)
                    # a baked arc extends this frame's ink and its span: declare it rather than
                    # leave the next reader to discover it as an outlier
                    arc_from = {"from_frame": prev[0] + 1, "from_angle_deg": prev[3],
                           "to_angle_deg": ang, "interpolated_to_deg": round(ang_unwrapped, 2),
                           "raw_delta_deg": round(raw, 2),
                           "step_deg": round(d_signed, 2),
                           "note": "this frame carries the swept arc of the pose before it; step_deg is the shortest signed rotation between the two poses, raw_delta_deg is the plain difference and can exceed 180 across the wrap"}
        if args.effects == "on":
            cell = glow_of(cell)
        cell.save(os.path.join(args.out, "f%02d.png" % (i + 1)))
        a = np.asarray(cell)[:, :, 3]
        ys, xs = np.nonzero(a >= ALPHA_MIN)
        tipx = hx + reach * math.sin(math.radians(ang))
        tipy = hy + reach * math.cos(math.radians(ang))
        prov["per_frame"].append({
            "i": i + 1, "beat": beat, "hand": [hx, hy], "blade_angle_deg": ang,
            "tip_est": [round(tipx, 1), round(tipy, 1)],
            "ink_box": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
            "clips": bool(xs.min() < EDGE or ys.min() < EDGE
                          or xs.max() > args.cell - 1 - EDGE or ys.max() > args.cell - 1 - EDGE),
            "arc": arc_from,
            "declared_ground": int(gy),
            "lowest_ink_vs_ground_px": int(ys.max()) - int(gy),
            "edge_gap_px": int(min(xs.min(), ys.min(), args.cell - 1 - xs.max(), args.cell - 1 - ys.max())),
        })
        cells.append(cell)

    # row sheet, transparent, frames edge to edge
    sheet = Image.new("RGBA", (args.cell * len(cells), args.cell), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        sheet.paste(c, (i * args.cell, 0), c)
    sheet.save(os.path.join(args.out, "row_%s.png" % args.anim))

    # why this cell: the arithmetic that sized it, measured from this row's own ink
    deepest = max(f["lowest_ink_vs_ground_px"] for f in prov["per_frame"])
    lowest = max(f["ink_box"][3] for f in prov["per_frame"])
    maxx = max(f["ink_box"][2] for f in prov["per_frame"])
    minx = min(f["ink_box"][0] for f in prov["per_frame"])
    v_need = int(gy + max(0, deepest) + EDGE)
    h_need = int(max(maxx + 1 + EDGE, (args.cell - minx) + EDGE))
    at_1536 = 1536 - (int(gy) + max(0, deepest))
    prov["cell"]["sizing"] = {
        "deepest_ink_below_ground_px": int(deepest),
        "ground_plus_ink_plus_edge_px": v_need,
        "canvas_below_lowest_ink_at_1536_px": int(at_1536),
        "widest_ink_right_px": int(maxx),
        "horizontal_need_px": h_need,
        "note": ("the cell is the declared ground plus the deepest ink in the row plus the 40 edge, "
                 "rounded up to the next multiple of 64 where the row is not already wider: "
                 "%d ground + %d deepest ink + %d edge = %d, and at 1536 the same frame would have "
                 "sat %d px from the bottom edge" % (int(gy), int(max(0, deepest)), EDGE, v_need, int(at_1536))),
    }
    below = [f for f in prov["per_frame"] if f["lowest_ink_vs_ground_px"] > 0]
    prov["ground_crossing"] = {
        "frames_with_ink_below_ground": [f["i"] for f in below],
        "deepest_below_ground_px": int(max([f["lowest_ink_vs_ground_px"] for f in below], default=0)),
        "note": ("the ground line is a placement anchor, not a floor: a weapon may cross it and draws "
                 "in front. A frame listed here has ink below the declared ground by the number in its "
                 "own lowest_ink_vs_ground_px. That is a property of the pose the arc table gives, "
                 "recorded rather than corrected."),
    }
    if args.effects == "on":
        prov["smear"] = {
            "method": "flat silhouette fill" if args.smear_flat else "textured repeat",
            "fill": (("flat colour %s sampled from the blade's own lit pixels (alpha>=200 and red dominant)"
                      % (list(flat_col),)) if args.smear_flat else
                     "the blade's own pixels, surface texture included"),
            "samples": "max(%d, ceil(step_deg * %s))" % (args.samples, args.samples_per_deg),
            "strength": "min(1, step_deg/70)",
            "alpha_per_sample": "strength * (0.012 + 0.10*t*t), tail heavy",
            "why": ("a fast-moving surface texture smears out before its silhouette does, so a trail made "
                    "of textured copies repeats the blade's crackle along the arc and the copies interfere: "
                    "the fan reads as fine radial lines at 1:1, and a texture that repeats along the arc "
                    "will shimmer when the sprite is scaled at runtime. Measured on the widest frames, the "
                    "high-frequency residual inside the fan moved by under 4 percent across four smoothing "
                    "knobs (copy blur 0.8 and 1.6, samples raised with the step, both together), which is "
                    "why the fill was changed instead of the smoothing. A trail carries coverage, not "
                    "texture. Do not restore the textured repeat because it looks richer at 1:1."),
        }
    json.dump(prov, open(os.path.join(args.out, "provenance.json"), "w"), indent=1)
    print(json.dumps({"scale": round(scale, 4), "grip": prov["measured"]["grip_px"],
                      "clips": [f["i"] for f in prov["per_frame"] if f["clips"]],
                      "tips": [f["tip_est"] for f in prov["per_frame"]]}, indent=1))


if __name__ == "__main__":
    main()
