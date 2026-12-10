#!/usr/bin/env python3
"""Matte one armour component draw, bring it to the rig's own bone length, and place it on the frame.

The component pipeline is three steps and this tool is the second and third of them:

  1. the draw comes back opaque on a white ground, whatever the prompt asked for;
  2. **the matte pass** - `matte_sheet.matte`, the same rule the animated rows use, not a threshold. A
     threshold key leaves the boundary pixels the white blend they were drawn on, so every edge composites
     pale over a dark background. The matte reads the edge pixel as the figure's own colour blended with the
     ground, solves the alpha from that blend, and keeps the figure's colour. This is baked in here rather
     than left for the end, because re-keying fifteen delivered pieces is fifteen chances to keep the old key;
  3. the piece is scaled to the rig's bone length and rotated onto the bone's own axis, because a component
     is only modular if it lands on the rig where the rig says it goes.

Two choices are made from the drawing and are named in the fit record rather than left implicit:

  * **which end is proximal.** The upper end of the draw is taken as the end nearest the body. A limb is drawn
    hanging, so on every piece so far the proximal cut face is the one higher in the image. It is recorded, so
    a piece that came back upside down is visible in the fit file instead of silently reversed;
  * **the piece's long axis** is the principal axis of its own alpha mask, not the axis of its bounding box,
    because a bracer is drawn diagonally and a bounding box would rotate it by the corner.

What it cannot see: whether the piece is drawn well, whether its proportions are right for the family, or
whether the neighbouring piece will overlap it by the 24 px the contract asks for. It measures what it placed
and prints what it assumed.

  python3 NERO/tools/prep_armor_component.py --raw /downloads/draw.png --slot forearm_guard_near \\
      --family shadow_hunter --tier 1 --out NERO/armor/shadow_hunter/t1/<name>.png
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import matte_sheet as MS  # noqa: E402

CANVAS = 1024
MARGIN = 24          # the component contract's clear canvas on every side
ALPHA_FIG = 24       # a pixel is figure at or above this alpha, the same threshold the gates use

# The slots the rig gives two ends for, and how it gives them. A bare bone id takes the bone's own child as the
# second end, which is how every limb segment is already described in the manifest; a pair names both ends where
# the rig's chain does not run the way the piece does (a collar runs neck to chest, a chest plate chest to pelvis,
# a head runs from its pivot to the crown the scale block already fixes). A slot in neither is placed as drawn and
# says so in its record rather than taking a scale this tool invented for it.
SLOT_BONE = {
    "upper_arm_near": "upper_arm_near", "upper_arm_far": "upper_arm_far",
    "forearm_guard_near": "forearm_near", "forearm_guard_far": "forearm_far",
    "thigh_near": "thigh_near", "thigh_far": "thigh_far",
    "shin_near": "shin_near", "shin_far": "shin_far",
    "boot_near": "foot_near", "boot_far": "foot_far",
}
SLOT_PAIR = {
    "chest_plate": ("chest", "pelvis"),
    "torso_underlayer": ("chest", "pelvis"),
    "collar": ("neck", "chest"),
}
SLOT_CROWN = {"head_face", "hair", "helmet"}


def rig():
    with open(os.path.join(ROOT, "NERO", "manifests", "rig_manifest.json")) as fh:
        return json.load(fh)


def bone_span(rg, slot):
    """(pivot_a, pivot_b, length, name_a, name_b) for the piece's bone, or None where the rig gives no second
    end. Read from the manifest so the number is the rig's, not this tool's."""
    piv = {b["id"]: (float(b["pivot"]["x"]), float(b["pivot"]["y"])) for b in rg["bones"]}
    notes = {b["id"]: b.get("notes", "").split(";")[0].replace("near ", "").replace("far ", "")
             for b in rg["bones"]}
    if slot in SLOT_CROWN:
        bone, child = "head", "crown"
        piv["crown"] = (float(rg["scale"]["body_center_x"]), float(rg["scale"]["crown_y"]))
        notes["crown"] = "crown"
    elif slot in SLOT_PAIR:
        bone, child = SLOT_PAIR[slot]
    else:
        bone = SLOT_BONE.get(slot)
        if not bone:
            return None
        child = None
        for b in rg["bones"]:
            if b.get("parent") == bone:
                child = b["id"]
                break
    if child is None or bone not in piv or child not in piv:
        return None
    (x0, y0), (x1, y1) = piv[bone], piv[child]
    length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    return (x0, y0), (x1, y1), length, notes.get(bone, bone), notes.get(child, child)


def principal_axis(mask):
    """The long axis of the piece's own mask, as a unit vector, and the extent along it."""
    ys, xs = np.nonzero(mask)
    pts = np.stack([xs, ys], axis=1).astype(float)
    c = pts.mean(axis=0)
    cov = np.cov((pts - c).T)
    w, v = np.linalg.eigh(cov)
    axis = v[:, np.argmax(w)]
    if axis[0] < 0:                     # a stable sign: pointing right and down, as a hanging limb does
        axis = -axis
    proj = (pts - c) @ axis
    return c, axis, float(proj.max() - proj.min()), float(proj.min()), float(proj.max())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--slot", required=True)
    ap.add_argument("--family", required=True)
    ap.add_argument("--tier", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dry-run", action="store_true", help="measure and report, write nothing")
    a = ap.parse_args()

    rg = rig()
    span = bone_span(rg, a.slot)

    rgb = MS.load_ground(a.raw)
    report = {}
    rgba = MS.matte(rgb, report)
    fig = rgba[..., 3] >= ALPHA_FIG
    if not fig.any():
        raise SystemExit("prep_armor_component: the matte found no figure in %s" % a.raw)

    c, axis, length, lo, hi = principal_axis(fig)
    ys, xs = np.nonzero(fig)
    box = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

    out = {"schema": "nero.armor_component_fit/v1",
           "family": a.family, "tier": a.tier, "slot": a.slot,
           "raw": a.raw, "delivered": None if a.dry_run else a.out,
           "canvas": [CANVAS, CANVAS],
           "matte": {"pass": "matte_sheet.matte, the tree's own rule: edge alpha solved from the blend with the "
                             "ground and the figure's colour kept at the edge",
                     "feathered_px": report.get("feathered_px"),
                     "rim_px": report.get("rim_px"),
                     "pocket_px": report.get("pocket_px"),
                     "rim_note": "rim_px counts semi-transparent edge pixels brighter than 170 luminance after "
                                 "the matte; a high count is a pale rim left on the piece"},
           "as_drawn": {"subject_box_px": box,
                        "long_axis_unit": [round(float(axis[0]), 4), round(float(axis[1]), 4)],
                        "length_px": round(length, 1)},
           "rig": None}

    if span is None:
        # no second rig end: the piece is not scaled, it is placed as drawn and the record says so
        placed = Image.fromarray(rgba, "RGBA")
        out["rig"] = {"bone_span": None,
                      "note": "the rig gives this piece no second end, so no scale is applied and the draw is "
                              "placed as it came; a scale for this slot would be a number this tool invented"}
        out["placed"] = {"scale": 1.0, "rotation_deg": 0.0, "translation_px": [0, 0]}
    else:
        (ax, ay), (bx, by), rig_len, name_a, name_b = span
        scale = rig_len / length
        bone = np.array([bx - ax, by - ay], float)
        bone /= np.linalg.norm(bone)
        # rotate the piece's long axis onto the bone's axis
        ang = np.degrees(np.arctan2(bone[1], bone[0]) - np.arctan2(axis[1], axis[0]))
        img = Image.fromarray(rgba, "RGBA").rotate(-ang, resample=Image.BICUBIC, expand=True,
                                                   fillcolor=(0, 0, 0, 0))
        m = np.asarray(img)[..., 3] >= ALPHA_FIG
        c2, axis2, length2, lo2, hi2 = principal_axis(m)
        # scale to the rig's length, on premultiplied colour so transparent neighbours cannot bleed
        s = rig_len / length2
        w2, h2 = img.size
        img = img.convert("RGBa").resize((max(1, round(w2 * s)), max(1, round(h2 * s))), Image.LANCZOS)
        img = img.convert("RGBA")
        m = np.asarray(img)[..., 3] >= ALPHA_FIG
        c3, axis3, length3, lo3, hi3 = principal_axis(m)
        pts = np.stack(np.nonzero(m)[::-1], axis=1).astype(float)
        proj = (pts - c3) @ axis3
        # proximal end: the end of the piece higher in the image, recorded rather than assumed silently
        low_end = pts[proj < lo3 + 0.02 * length3].mean(axis=0)
        high_end = pts[proj > hi3 - 0.02 * length3].mean(axis=0)
        proximal, distal = (high_end, low_end) if high_end[1] <= low_end[1] else (low_end, high_end)
        perp = np.array([-axis3[1], axis3[0]])
        off_axis = float(((pts - c3) @ perp).mean())
        shift = np.array([ax, ay]) - proximal
        placed = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        placed.alpha_composite(img, (int(round(shift[0])), int(round(shift[1]))))
        out["rig"] = {"bone_span_px": round(rig_len, 1),
                      "from": name_a, "to": name_b,
                      "pivot_a": [ax, ay], "pivot_b": [bx, by],
                      "proximal_end_chosen": "the end higher in the image",
                      "proximal_end_px": [round(float(proximal[0]), 1), round(float(proximal[1]), 1)],
                      "off_axis_px": round(off_axis, 1)}
        out["placed"] = {"scale": round(float(s), 5), "rotation_deg": round(float(-ang), 2),
                         "translation_px": [int(round(shift[0])), int(round(shift[1]))]}

    arr = np.asarray(placed)
    fig = arr[..., 3] >= ALPHA_FIG
    ys, xs = np.nonzero(fig)
    pbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    margins = {"left": pbox[0], "top": pbox[1], "right": CANVAS - 1 - pbox[2], "bottom": CANVAS - 1 - pbox[3]}
    out["placed_box_px"] = pbox
    out["margins_px"] = margins
    out["touches_edge"] = any(margins[k] <= 0 for k in margins)
    out["margin_ok"] = (not out["touches_edge"]) and min(margins.values()) >= MARGIN
    out["alpha"] = {"figure_px": int(fig.sum()),
                    "partial_px": int(((arr[..., 3] > 0) & (arr[..., 3] < 255)).sum())}

    if not a.dry_run:
        os.makedirs(os.path.dirname(a.out), exist_ok=True)
        placed.save(a.out)
        with open(os.path.splitext(a.out)[0] + ".fit.json", "w") as fh:
            json.dump(out, fh, indent=1)
            fh.write("\n")

    print(json.dumps({k: out[k] for k in ("slot", "as_drawn", "rig", "placed", "placed_box_px",
                                          "margins_px", "touches_edge", "margin_ok", "alpha", "matte")},
                     indent=1))
    if out["touches_edge"]:
        print("FAIL: the placed piece touches the frame edge")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
