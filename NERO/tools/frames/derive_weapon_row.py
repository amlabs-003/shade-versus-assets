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
MARGIN = 20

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


def smear(prev_angle, prev_hand, angle, hand, sprite, grip, scale, blade, samples=120, strength=1.0):
    """Rotational motion blur: sub-frame copies of the blade between the previous pose and this one.

    This is what a rigid object rotating fast actually leaves: the arc, not a directional streak.
    Each sub-sample is laid down with a small alpha so the copies merge into one continuous arc
    instead of a row of ghosts; the newest is strongest.
    """
    d = abs(angle - prev_angle)
    if d < 2.0 or strength <= 0:
        return None
    out = None
    for k in range(samples):
        t = (k + 1) / float(samples)
        ang = prev_angle + (angle - prev_angle) * t
        hx = prev_hand[0] + (hand[0] - prev_hand[0]) * t
        hy = prev_hand[1] + (hand[1] - prev_hand[1]) * t
        cell = place(blade, grip, ang, scale, (hx, hy))
        a = cell.getchannel("A").point(lambda v: int(v * strength * (0.012 + 0.10 * t * t)))
        cell.putalpha(a)
        out = cell if out is None else Image.alpha_composite(out, cell)
    return out.filter(ImageFilter.GaussianBlur(1.1))


# ---------------------------------------------------------------- the arc


def arc(family, anim):
    """Per-frame weapon pose: hand on the 1024 cell, and the blade angle in degrees.

    Angle 0 puts the blade straight down (the sprite's own carry). Positive rotates the blade toward
    +X, the way the character faces. The beats are the brief's: anticipation, active, impact, recovery.
    Hand x/y are cell pixels, so the grip lands there.
    """
    A = {
        "ATTACK_1": [
            # i, hand x, hand y, blade angle, beat
            (0, 620, 360, -115.0, "anticipation"),
            (1, 600, 345, -130.0, "load"),
            (2, 680, 400, -60.0, "accelerate"),
            (3, 735, 445, 20.0, "contact"),
            (4, 672, 470, 62.0, "follow through"),
            (5, 670, 480, 34.0, "recover"),
        ],
        "IDLE": [
            (0, 690, 470, -6.0, "settle"),
            (1, 690, 466, -3.0, "breath in"),
            (2, 690, 463, 0.0, "top"),
            (3, 690, 466, 3.0, "breath out"),
            (4, 690, 470, 6.0, "settle"),
            (5, 690, 470, -6.0, "wrap"),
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
    args = ap.parse_args()

    m = measure_sprite(args.sprite)
    sprite = Image.fromarray(m["alpha"], "RGBA")
    reach = args.reach or 355.6
    scale = reach / m["grip_to_tip"]
    pivot = m["grip"] if args.pivot == "grip" else ((m["top"] + m["tip_y"]) / 2.0, (m["top"] + m["tip_y"]) / 2.0)
    blade = blade_only(m["alpha"], m["guard_y"])

    os.makedirs(args.out, exist_ok=True)
    row = arc(args.family, args.anim)
    prov = {
        "provenance": "derived",
        "drawn": False,
        "generated_by": "derive_weapon_row.py",
        "family": args.family,
        "animation": args.anim,
        "frames": len(row),
        "sprite": {"path": os.path.basename(args.sprite),
                   "sha256": hashlib.sha256(open(args.sprite, "rb").read()).hexdigest()},
        "measured": {"grip_px": [round(m["grip"][0], 1), round(m["grip"][1], 1)],
                     "guard_row": m["guard_y"], "top_row": m["top"], "tip_row": m["tip_y"],
                     "grip_to_tip_px": round(m["grip_to_tip"], 1)},
        "transform": {"kind": "rotate_about_grip", "pivot": args.pivot,
                      "scale": round(scale, 5), "reach_px": reach,
                      "angle_zero": "blade straight down", "positive_angle": "blade toward +X"},
        "per_frame": [],
        "note": ("a derived row carries no new pose information: the sprite is the only source of "
                 "pixels, so this is evidence about the sprite and the arc, not about the character"),
    }

    cells = []
    for i, hx, hy, ang, beat in row:
        base = place(sprite, pivot, ang, scale, (hx, hy))
        cell = base
        if args.effects == "on" and i > 0:
            prev = row[i - 1]
            d = abs(ang - prev[3])
            if d >= 8.0:
                sm = smear(prev[3], (prev[1], prev[2]), ang, (hx, hy), sprite, pivot, scale,
                           blade, samples=120, strength=min(1.0, d / 70.0))
                if sm is not None:
                    cell = Image.alpha_composite(sm, base)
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
            "clips": bool(xs.min() < MARGIN or ys.min() < MARGIN
                          or xs.max() > CELL - 1 - MARGIN or ys.max() > CELL - 1 - MARGIN),
        })
        cells.append(cell)

    # row sheet, transparent, frames edge to edge
    sheet = Image.new("RGBA", (CELL * len(cells), CELL), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        sheet.paste(c, (i * CELL, 0), c)
    sheet.save(os.path.join(args.out, "row_%s_%dx1024.png" % (args.anim, len(cells))))

    json.dump(prov, open(os.path.join(args.out, "provenance.json"), "w"), indent=1)
    print(json.dumps({"scale": round(scale, 4), "grip": prov["measured"]["grip_px"],
                      "clips": [f["i"] for f in prov["per_frame"] if f["clips"]],
                      "tips": [f["tip_est"] for f in prov["per_frame"]]}, indent=1))


if __name__ == "__main__":
    main()
