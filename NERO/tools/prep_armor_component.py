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
}
SLOT_PAIR = {
    "chest_plate": ("chest", "pelvis"),
    "torso_underlayer": ("chest", "pelvis"),
    "collar": ("neck", "chest"),
    # A BOOT IS SIZED BY THE SHAFT, NOT BY THE FOOT. The rig's foot bone runs ankle to toe, 79 px and almost
    # horizontal, while the drawn boot's long axis is its shaft, so sizing it to the foot bone shrank the piece to a
    # stub and then hung it off the bottom of the frame. The shaft covers the shin, so the boot takes the shin's span
    # (knee to ankle, 240 px) and its top lands at the knee; the foot part then comes from the drawing's own
    # proportion, not from a bone length the piece was never drawn along.
    "boot_near": ("shin_near", "sole"),
    "boot_far": ("shin_far", "sole"),
}
SLOT_CROWN = {"head_face", "hair", "helmet"}

# THE NINE SLOTS THE RIG GIVES NO BONE SPAN FOR - gloves, belt, pauldrons, skirt, tassets, cape, scarf - are placed as
# drawn, with no rotation, and scaled to the rig's torso width rather than to a bone. Main's rule, and the reason is
# the pauldron: a pauldron is sized by the shoulder it covers, not by the length of a bone, and a belt by the waist it
# goes round. The torso width is the shoulder yoke the rig already fixes, clavicle_near to clavicle_far, and each piece
# is anchored on the bone of the region it belongs to so it lands on the body rather than at the frame centre.
SLOT_ANCHOR = {
    "pauldron_near": "clavicle_near", "pauldron_far": "clavicle_far",
    "glove_near": "hand_near", "glove_far": "hand_far",
    "belt": "pelvis", "skirt_front": "pelvis", "skirt_back": "pelvis",
    "hip_tasset_near": "thigh_near", "hip_tasset_far": "thigh_far",
    "cape": "chest", "scarf": "neck", "back_attachment": "chest",
}
TORSO_YOKE = ("clavicle_near", "clavicle_far")

# THE WIDTH A PIECE IS SCALED BY IS ITS BODY, NOT ITS ORNAMENT. A slot with no bone span is scaled by the piece's own
# width against the shoulder yoke, and until 2026-12-12 that width was the whole alpha silhouette. On the Shadow Hunter
# cuirass the silhouette's width was two spike fans, 373 px, so the plate inside them came out about 20 px wide on the
# 900 px figure: the ornaments spent the scale the body needed, and the piece was unreadable at 171 px however well it
# was drawn. A spike, a banner, a tassel is thin, so its distance to the background is small beside the mass it is
# mounted on. The body box below is the mask's thick core grown back to the surface; what falls outside it is ornament,
# measured and recorded separately so the record says how far the piece protrudes past its own body.
BODY_CORE_FRACTION = 0.5


def body_box(fig, core_fraction=BODY_CORE_FRACTION):
    """(box, max_thickness) for the piece's own body, with thin protrusions left out."""
    from scipy import ndimage as ndi
    d = ndi.distance_transform_edt(fig)
    dmax = float(d.max())
    ys, xs = np.nonzero(fig)
    full = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    if dmax <= 1.0:
        return full, dmax
    core = d >= core_fraction * dmax
    pad = int(round(core_fraction * dmax))
    cy, cx = np.nonzero(core)
    box = [max(0, int(cx.min()) - pad), max(0, int(cy.min()) - pad),
           min(fig.shape[1] - 1, int(cx.max()) + pad), min(fig.shape[0] - 1, int(cy.max()) + pad)]
    return box, dmax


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
    elif slot in SLOT_PAIR and SLOT_PAIR[slot][1] == "sole":
        # THE BOOT RUNS KNEE TO SOLE. Its shaft covers the shin and its sole stands on the ground line, so the span is
        # the shin's pivot down to the rig's own sole_y, taken under the ankle rather than at the frame centre.
        bone = SLOT_PAIR[slot][0]
        child = "sole"
        piv["sole"] = (float(piv[bone][0]), float(rg["scale"]["sole_y"]))
        notes["sole"] = "sole"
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

    fig_raw = rgba[..., 3] >= ALPHA_FIG

    if span is None:
        # No bone span: place as drawn, no rotation, sized to the torso width and anchored on the region's bone.
        piv = {b["id"]: (float(b["pivot"]["x"]), float(b["pivot"]["y"])) for b in rg["bones"]}
        (x0, y0), (x1, y1) = piv[TORSO_YOKE[0]], piv[TORSO_YOKE[1]]
        yoke = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        ys0, xs0 = np.nonzero(fig)
        full_box = [int(xs0.min()), int(ys0.min()), int(xs0.max()), int(ys0.max())]
        full_w = float(full_box[2] - full_box[0] + 1)
        # THE SCALE COMES FROM THE BODY, NOT FROM THE WIDEST ORNAMENT. See BODY_CORE_FRACTION above.
        bbox, thick = body_box(fig)
        body_w = float(bbox[2] - bbox[0] + 1)
        width = body_w if body_w > 0 else full_w
        s = yoke / width if width else 1.0
        img = Image.fromarray(rgba, "RGBA").convert("RGBa").resize(
            (max(1, round(rgba.shape[1] * s)), max(1, round(rgba.shape[0] * s))), Image.LANCZOS).convert("RGBA")
        anchor = piv.get(SLOT_ANCHOR.get(a.slot, "chest"), (rg["scale"]["body_center_x"], 480.0))
        # THE BODY IS CENTRED ON THE ANCHOR; THE ORNAMENT THEN PROTRUDES WHERE IT PROTRUDES. Centring the silhouette
        # instead would slide the plate off the bone by half of the ornament's overhang.
        bcx = (bbox[0] + bbox[2]) / 2.0
        bcy = (bbox[1] + bbox[3]) / 2.0
        shift = np.array([anchor[0] - bcx * s, anchor[1] - bcy * s])
        placed = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        placed.alpha_composite(img, (int(round(shift[0])), int(round(shift[1]))))
        out["rig"] = {"bone_span": None,
                      "rule": "no bone span: placed as drawn, no rotation, scaled to the rig's torso width (the "
                              "shoulder yoke, %0.1f px) by the piece's own BODY width and centred on the %s"
                              % (yoke, SLOT_ANCHOR.get(a.slot, "chest")),
                      "torso_yoke_px": round(yoke, 1),
                      "scale_width_px": round(width, 1),
                      "body_box_px": bbox,
                      "silhouette_box_px": full_box,
                      "ornament_px": {"left": bbox[0] - full_box[0], "right": full_box[2] - bbox[2],
                                      "top": bbox[1] - full_box[1], "bottom": full_box[3] - bbox[3]},
                      "body_thickness_px": round(thick, 1),
                      "anchor_px": [round(float(anchor[0]), 1), round(float(anchor[1]), 1)]}
        out["placed"] = {"scale": round(float(s), 5), "rotation_deg": 0.0,
                         "translation_px": [int(round(shift[0])), int(round(shift[1]))],
                         "scale_by": "body width, ornament excluded"}
        # what the old silhouette-width rule would have given, so the change is visible in every record
        out["placed"]["scale_if_silhouette_width"] = round(float(yoke / full_w), 5) if full_w else None
    else:
        (ax, ay), (bx, by), rig_len, name_a, name_b = span
        bone = np.array([bx - ax, by - ay], float)
        bone /= np.linalg.norm(bone)
        # ROTATE ONLY WHERE THE PIECE'S OWN LONG AXIS IS THE BONE'S. A limb segment is drawn hanging, so its long axis
        # and its bone agree to within a few degrees and the rotation is a correction. A chest plate or a collar is
        # wider than it is tall: its long axis is across the body, not along the bone, and rotating it onto the bone
        # turned the piece ninety degrees and then sized it off the wrong extent. So a piece whose long axis is more
        # than forty-five degrees off its bone is placed as drawn and scaled by its extent ALONG the bone.
        # both angles in degrees before they are compared: mixing one in radians with one in degrees turned a
        # two-degree disagreement into an eighty-degree one and refused to rotate pieces that should have been
        deg_axis = float(np.degrees(np.arctan2(axis[1], axis[0])))
        deg_bone = float(np.degrees(np.arctan2(bone[1], bone[0])))
        off = abs(((deg_axis - deg_bone + 90.0) % 180.0) - 90.0)
        rotate = off <= 45.0
        # the rotation is normalised into (-90, 90]: a piece whose axis reads as pointing up rather than down is the
        # same axis, and rotating it by -167 degrees turned the thigh pieces upside down while the number still
        # looked like a small disagreement once it was taken modulo 180.
        ang = ((deg_bone - deg_axis + 90.0) % 180.0 - 90.0) if rotate else 0.0
        rotation_rule = ("the piece's long axis is %0.1f degrees off its bone, so %s"
                         % (off, "it is rotated onto the bone" if rotate
                            else "it is placed as drawn and scaled along the bone"))
        img = Image.fromarray(rgba, "RGBA").rotate(-ang, resample=Image.BICUBIC, expand=True,
                                                   fillcolor=(0, 0, 0, 0))
        m = np.asarray(img)[..., 3] >= ALPHA_FIG
        # SCALE FROM THE EXTENT ALONG THE BONE, not from the long axis of the mask: on a piece that is wider than it
        # is tall the long axis is the wrong side of it, and the scale came out of that wrong side.
        ys2, xs2 = np.nonzero(m)
        proj_bone = (np.stack([xs2, ys2], axis=1).astype(float) - np.array([ax, ay])) @ bone
        extent_along = float(proj_bone.max() - proj_bone.min())
        s = rig_len / extent_along
        w2, h2 = img.size
        img = img.convert("RGBa").resize((max(1, round(w2 * s)), max(1, round(h2 * s))), Image.LANCZOS)
        img = img.convert("RGBA")
        m = np.asarray(img)[..., 3] >= ALPHA_FIG
        pts = np.stack(np.nonzero(m)[::-1], axis=1).astype(float)
        proj = (pts - np.array([ax, ay])) @ bone
        lo3, hi3 = float(proj.min()), float(proj.max())
        # the proximal end is the end at the low side of the bone's own axis, and it is placed AT the bone's start.
        # The piece then spans the bone from its first joint to its second, which is what the fit is for: the earlier
        # rule chose whichever end happened to sit nearer the pivot and put the chest plate above the chest.
        proximal = pts[proj < lo3 + 0.02 * (hi3 - lo3)].mean(axis=0)
        perp = np.array([-bone[1], bone[0]])
        off_axis = float(((pts - np.array([ax, ay])) @ perp).mean())
        shift = np.array([ax, ay]) - proximal
        length3 = hi3 - lo3
        placed = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        placed.alpha_composite(img, (int(round(shift[0])), int(round(shift[1]))))
        out["rig"] = {"bone_span_px": round(rig_len, 1),
                      "from": name_a, "to": name_b,
                      "pivot_a": [ax, ay], "pivot_b": [bx, by],
                      "proximal_end_chosen": "the end higher in the image",
                      "proximal_end_px": [round(float(proximal[0]), 1), round(float(proximal[1]), 1)],
                      "off_axis_px": round(off_axis, 1),
                      "rotation_rule": rotation_rule}
        out["placed"] = {"scale": round(float(s), 5), "rotation_deg": round(float(-ang), 2),
                         "translation_px": [int(round(shift[0])), int(round(shift[1]))]}

    # ONE PIECE PER DRAW. A component draw that holds two objects - the chest plate raw draws the same plate from the
    # front and from the back, side by side - gets fitted as one object and lands on the body twice, once either side
    # of the centre line, and nothing in the margins or the edge test notices. So the piece count is measured on the
    # matted raw and a draw holding two comparable pieces is refused by name rather than placed.
    from scipy import ndimage as _ndi
    lab, n_blobs = _ndi.label(fig_raw)
    sizes = sorted((int((lab == i).sum()) for i in range(1, n_blobs + 1)), reverse=True)
    pieces = [z for z in sizes if z >= 0.05 * sizes[0]] if sizes else []
    out["pieces_in_draw"] = {"blobs": int(n_blobs), "comparable_pieces": len(pieces),
                             "sizes_px": sizes[:6],
                             "note": "a piece counts when it is at least 5% of the largest blob's area"}
    if len(pieces) > 1:
        print(json.dumps({"slot": a.slot, "pieces_in_draw": out["pieces_in_draw"]}, indent=1))
        print("FAIL: the draw holds %d pieces; a component draw must hold one" % len(pieces))
        return 2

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
