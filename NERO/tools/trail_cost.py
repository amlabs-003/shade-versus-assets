#!/usr/bin/env python3
"""What a weapon row costs when the body is one sprite plus a transform and only the trail is baked.

The body is rigid: `shaft_axis.py` measures the same sprite turning about the declared grip to within 0.77 px across
all 80 void_spear frames, and the blade's own LIT pixels sit in the weapon's frame to within 0.79 px, so the lit fill
does not move independently of the silhouette. A rigid body therefore does not need eighty copies of itself: it needs
one sprite and a per-frame (x, y, angle).

What does need pixels per frame is the trail, because a trail sweeps an arc and cannot be rigid. A trail is soft,
semi-transparent and low-frequency, so the question is how far it can be reduced before anyone can see it. This script
costs both and writes the side-by-side so the answer is looked at rather than asserted.

Usage: python3 NERO/tools/trail_cost.py [family] [animation] [out.png]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "frames"))
sys.path.insert(0, HERE)
from derive_from_declaration import place, load_declaration, reach_for      # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
TRAIL_MIN_DEG = 8.0        # a trail below this is a still frame, the same threshold the delivered rows use


def blade_sprite(fam):
    """The part of the sprite that draws a trail: its lit pixels, more than 45 percent of the reach from the grip."""
    dec, master = load_declaration(fam)
    reach = reach_for(fam)
    m = np.array(Image.open(os.path.join(ROOT, master)).convert("RGBA"))
    al = m[:, :, 3]
    grip = tuple(float(v) for v in dec["declared_point_px"])
    ys, xs = np.nonzero(al >= 200)
    scale = reach / abs(ys.min() - grip[1])
    far = np.hypot(xs - grip[0], ys - grip[1]) > 0.45 * abs(ys.min() - grip[1])
    lit = np.zeros_like(al, bool)
    lit[ys[far], xs[far]] = True
    spr = np.zeros_like(m)
    spr[:, :, :3] = m[:, :, :3]
    spr[:, :, 3] = np.where(lit, al, 0)
    return Image.fromarray(spr, "RGBA"), grip, scale, int(dec["sprite_carry_deg"]), dec


def build_trail(fam, anim, cell_w, cell_h, factor=1.0, sub=6, peak=110):
    blade, grip, scale, carry, _dec = blade_sprite(fam)
    prov = json.load(open(os.path.join(ROOT, "NERO/weapons", fam, "rows", "row_%s.provenance.json" % anim)))
    lay = Image.new("RGBA", (cell_w, cell_h), (0, 0, 0, 0))
    pf = prov["per_frame"]
    for i, f in enumerate(pf):
        if i == 0:
            continue
        a0, a1 = pf[i - 1]["blade_angle_deg"], f["blade_angle_deg"]
        if abs(a1 - a0) < TRAIL_MIN_DEG:
            continue
        for t in range(1, sub + 1):
            fr = t / sub
            img = place(blade, grip, a0 + (a1 - a0) * fr + carry, scale * factor,
                        (f["hand"][0] * factor, f["hand"][1] * factor), (cell_w, cell_h))
            arr = np.array(img)
            arr[:, :, 3] = (arr[:, :, 3].astype(float) * (peak * fr ** 1.5) / 255.0).astype(np.uint8)
            lay = Image.alpha_composite(lay, Image.fromarray(arr))
    return lay.filter(ImageFilter.GaussianBlur(3 * factor)), prov


def main():
    fam = sys.argv[1] if len(sys.argv) > 1 else "void_spear"
    anim = sys.argv[2] if len(sys.argv) > 2 else "SPECIAL_ATTACK"
    out = sys.argv[3] if len(sys.argv) > 3 else "/tmp/trail_compare.png"
    prov = json.load(open(os.path.join(ROOT, "NERO/weapons", fam, "rows", "row_%s.provenance.json" % anim)))
    cw, ch = prov["cell_w"], prov["cell_h"]
    full, _ = build_trail(fam, anim, cw, ch, 1.0)
    small, _ = build_trail(fam, anim, cw // 4, ch // 4, 0.25)
    up = small.resize((cw, ch), Image.BICUBIC)
    rows = Image.open(os.path.join(ROOT, "NERO/weapons", fam, "rows", "row_%s.png" % anim)).convert("RGBA")
    i = len(prov["per_frame"]) - 1
    body = rows.crop((i * cw, 0, (i + 1) * cw, ch))

    def comp(tr):
        c = Image.new("RGBA", (cw, ch), (20, 20, 24, 255))
        c.alpha_composite(body)
        c.alpha_composite(tr)
        return c
    disp = 0.28
    W, H = int(cw * disp), int(ch * disp)
    A = comp(full).resize((W, H), Image.LANCZOS).convert("RGB")
    B = comp(up).resize((W, H), Image.LANCZOS).convert("RGB")
    sheet = Image.new("RGB", (W * 2 + 8, H), (10, 10, 12))
    sheet.paste(A, (0, 0)); sheet.paste(B, (W + 8, 0))
    d = ImageDraw.Draw(sheet)
    d.text((8, 8), "trail at full resolution", fill=(230, 230, 230))
    d.text((W + 16, 8), "trail at quarter linear, upscaled", fill=(230, 230, 230))
    sheet.save(out)
    diff = np.abs(np.array(A, float) - np.array(B, float))
    frames = len(prov["per_frame"])
    print("body: one sprite, %d frames of (x, y, angle)" % frames)
    print("trail full    %4dx%-4d  %6.2f MB RGBA per frame  %6.2f MB for the row" % (cw, ch, cw * ch * 4 / 1e6,
                                                                                    frames * cw * ch * 4 / 1e6))
    print("trail quarter %4dx%-4d  %6.2f MB RGBA per frame  %6.2f MB for the row" % (cw // 4, ch // 4,
                                                                                    cw * ch * 4 / 1e6 / 16,
                                                                                    frames * cw * ch * 4 / 1e6 / 16))
    print("difference at display size: mean %.2f of 255, 99th percentile %.1f, max %.0f"
          % (diff.mean(), np.percentile(diff, 99), diff.max()))
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
