#!/usr/bin/env python3
"""Assemble the side-view figure from the art that already exists, and render it at both scales from one call.

The bar is that a component is judged on the body at 171 px, not at full resolution. Until now that judgement needed a
figure built by hand each time, which is how a piece gets called good at 2x and reads as cloth at the size it ships at.

This composes: the base body, the identity layers (face plate, hair), and every fitted component for one family and
tier, in a declared layer order. It draws nothing and it needs no image token.

One call writes three files, so nobody has to argue about which one was looked at:
  <out>_assembled_v01.png        1024, the inspection scale
  <out>_sprite_v01.png           the figure at 171 px, exactly as it ships
  <out>_sprite_x4_v01.png        the same 171 px figure enlarged with nearest-neighbour, so the eye judges the pixels
                                 that ship rather than a smoothed version of them

It prints every layer it composited, in order, with the file it came from, and the counts it read. A preview that does
not say what went into it is a picture, not evidence.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")

CANVAS = 1024
FIGURE_HEIGHT_PX = 900
SPRITE_HEIGHT_PX = 171

BASE_LAYERS = [
    (0, "body", "NERO/base/body/nero_body_base_side_v01.png"),
    (10, "head_face", "NERO/base/body/nero_head_face_identity_side_v01.png"),
    (20, "hair", "NERO/base/body/nero_hair_side_v01.png"),
]

# Slot order, near side in front of far side. Declared rather than inferred from a filename sort: a boot drawn before a
# thigh is a boot behind a thigh, and a preview that stacks in glob order is a preview that lies about depth.
SLOT_Z = {
    "head_face": 10, "hair": 20,
    "cape": 1, "back_attachment": 2, "scarf": 4,
    "torso_underlayer": 24, "cuirass": 28, "chest_plate": 30, "collar": 34,
    "pauldron_far": 36, "pauldron_near": 44,
    "upper_arm_far": 46, "upper_arm_near": 50,
    "forearm_guard_far": 52, "forearm_guard_near": 56,
    "glove_far": 58, "glove_near": 62,
    "belt": 64, "skirt_back": 66, "skirt_front": 68,
    "hip_tasset_far": 67, "hip_tasset_near": 69,
    "thigh_far": 70, "thigh_near": 74,
    "shin_far": 76, "shin_near": 80,
    "boot_far": 82, "boot_near": 86,
}


def components(family, tier):
    d = os.path.join(N, "armor", family, "t%d" % tier, "components")
    out = []
    for p in sorted(glob.glob(os.path.join(d, "*_v01.png"))):
        slot = os.path.basename(p)[:-8]
        out.append((SLOT_Z.get(slot, 50), slot, os.path.relpath(p, ROOT)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--tier", type=int, required=True)
    ap.add_argument("--out", default="")
    ap.add_argument("--sprite-height", type=int, default=SPRITE_HEIGHT_PX)
    a = ap.parse_args()

    comps = components(a.family, a.tier)
    # A base identity layer and a fitted component of the same name are the same art twice: the component is the one
    # that was placed against the rig, so it wins and the base layer of that name is not composited again.
    have = {slot for _, slot, _ in comps}
    layers = [(z, name, rel) for z, name, rel in BASE_LAYERS if name not in have]
    layers += comps
    layers.sort(key=lambda t: (t[0], t[1]))

    missing = [rel for _, _, rel in layers if not os.path.exists(os.path.join(ROOT, rel))]
    if missing:
        print("FAIL: layers named but not in the tree: %s" % ", ".join(missing))
        return 2
    if not comps:
        print("FAIL: no fitted components for %s tier %d, so there is nothing to assemble" % (a.family, a.tier))
        return 2

    fig = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    for _, _, rel in layers:
        im = Image.open(os.path.join(ROOT, rel)).convert("RGBA")
        if im.size != (CANVAS, CANVAS):
            im = im.resize((CANVAS, CANVAS), Image.LANCZOS)
        fig.alpha_composite(im)

    out = a.out or os.path.join(N, "previews", "armor_%s_t%d_side" % (a.family, a.tier))
    os.makedirs(os.path.dirname(out), exist_ok=True)

    # inspection scale, on the studio ground so the silhouette can be read
    ground = Image.new("RGBA", (CANVAS, CANVAS), (38, 38, 44, 255))
    ground.alpha_composite(fig)
    ground.convert("RGB").save(out + "_assembled_v01.png")

    scale = a.sprite_height / float(FIGURE_HEIGHT_PX)
    sprite = fig.resize((max(1, round(CANVAS * scale)), max(1, round(CANVAS * scale))), Image.LANCZOS)
    bg = Image.new("RGBA", sprite.size, (38, 38, 44, 255))
    bg.alpha_composite(sprite)
    bg.convert("RGB").save(out + "_sprite_v01.png")
    bg.convert("RGB").resize((bg.width * 4, bg.height * 4), Image.NEAREST).save(out + "_sprite_x4_v01.png")

    print("assembled %s tier %d from %d layers (%d fitted components), no draw" % (a.family, a.tier, len(layers), len(comps)))
    for z, name, rel in layers:
        print("  z%-3d %-22s %s" % (z, name, rel))
    print("figure at %d px in the sprite renders (scale %.4f of the %d canvas)" % (a.sprite_height, scale, CANVAS))
    for suffix in ("_assembled_v01.png", "_sprite_v01.png", "_sprite_x4_v01.png"):
        print("  %s" % os.path.relpath(out + suffix, ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
