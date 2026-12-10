#!/usr/bin/env python3
"""Preview a derived weapon row inside a real gameplay frame, over the base body.

This is a preview, not a library cell: the body here is one rigid sprite leaned per frame, because
that is all a flat sprite can do. It exists to show what the weapon layer looks like at true scale in
a 1024 frame, and what happens to the frame when the body has no articulation of its own.
"""
import argparse
import math
import os

import numpy as np
from PIL import Image

import derive_weapon_row as D

# per-frame lean of the whole body about the sole, degrees, positive = leaning into the cut
LEAN = {"ATTACK_1": [-6.0, -8.0, 4.0, 14.0, 18.0, 10.0],
        "IDLE": [-1.0, 0.0, 0.5, 0.0, -0.5, -1.0]}


def rot_about(p, pivot, deg):
    th = math.radians(deg)
    c, s = math.cos(th), math.sin(th)
    x, y = p[0] - pivot[0], p[1] - pivot[1]
    # positive angle leans the top of the body toward +X, the way the character faces
    return (pivot[0] + c * x - s * y, pivot[1] + s * x + c * y)


def place_body(body, deg, dx, canvas=1024):
    """Rotate the whole body about the sole (centre x, ground y), then slide it."""
    piv = (512.0, 968.0)
    th = math.radians(deg)
    c, s = math.cos(th), math.sin(th)
    a, b = c, s
    d, e = -s, c
    cc = piv[0] - (c * piv[0] + s * piv[1]) - dx
    f = piv[1] - (-s * piv[0] + c * piv[1])
    return body.transform((canvas, canvas), Image.AFFINE, (a, b, cc, d, e, f),
                          resample=Image.BICUBIC)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sprite", required=True)
    ap.add_argument("--body", required=True)
    ap.add_argument("--family", default="shadow_blade")
    ap.add_argument("--anim", default="ATTACK_1")
    ap.add_argument("--reach", type=float, default=355.6)
    ap.add_argument("--hand", default="550,460", help="resting hand on the body sprite")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    m = D.measure_sprite(args.sprite)
    sprite = Image.fromarray(m["alpha"], "RGBA")
    blade = D.blade_only(m["alpha"], m["guard_y"])
    scale = args.reach / m["grip_to_tip"]
    body = Image.open(args.body).convert("RGBA")
    hx0, hy0 = [float(v) for v in args.hand.split(",")]
    os.makedirs(args.out, exist_ok=True)

    row = D.arc(args.family, args.anim)
    leans = LEAN[args.anim]
    prev = None
    for i, _, _, ang, beat in row:
        lean = leans[i]
        b = place_body(body, lean, 0.0)
        hand = rot_about((hx0, hy0), (512.0, 968.0), lean)
        weapon = D.place(sprite, m["grip"], ang, scale, hand)
        cell = b
        if prev is not None:
            d = abs(ang - prev[3])
            if d >= 8.0:
                sm = D.smear(prev[3], prev[4], ang, hand, sprite, m["grip"], scale, blade,
                             samples=120, strength=min(1.0, d / 70.0))
                if sm is not None:
                    cell = Image.alpha_composite(cell, sm)
        cell = Image.alpha_composite(cell, weapon)
        cell = D.glow_of(cell)
        cell.save(os.path.join(args.out, "f%02d.png" % (i + 1)))
        prev = (i, None, None, ang, hand)
        print(i + 1, beat, "lean", lean, "hand", [round(v, 1) for v in hand])


if __name__ == "__main__":
    main()
