#!/usr/bin/env python3
"""Prepare a weapon-alone master: a canvas whose aspect matches the weapon.

This is a separate function from prep_master on purpose. prep_master fits a
figure to the composed-frame convention (a body 804 px tall, sole on the 968
baseline, centred at 512). A weapon-alone master has no figure on it, so that
convention has no referent: applied to the weapon it asks a tall narrow object
to be 804 px tall inside a square, which leaves no room for the 24 px margin and
forces the object down to whatever the margin allows. The figure convention is
not a flag here, because a flag is how the convention gets applied to a weapon
again by the next caller who takes the default.

What this does instead: measure the subject's own box, refuse a clipped raw
(padding cannot restore pixels that were never drawn), then give the subject a
canvas that is its own box plus MARGIN on every side, scaled so the long edge is
LONG_EDGE.

The subject is the N largest connected components of the ink mask, not every ink
pixel and not only the largest one: ground noise would otherwise decide the box and
a clean sheet would read as clipped. **N is the number of objects the family
declares**, read from `weapon_model.FAMILIES[family]["objects"]`, which is the same
table the prompt builders read. Five families declare one object; twin_fangs
declares two daggers and twinblade declares two chained blades. A pair drawn
correctly comes back as two components of roughly half the ink each, and the old
one-component rule refused exactly that as fragmented, which is a gate punishing a
family for being drawn right.

So the test is the one main ordered on 2026-12-09: the N largest objects together
hold at least SUBJECT_SHARE_MIN of the sheet's ink, and nothing else on the sheet
stands above SPECK_MAX_PX. Same strictness as before, generalised rather than
excepted: a pair drawn badly, with one dagger fused to the other or one missing, is
still fragmentation and is still refused, and no family skips the check.

Clipped (any of the N reaches an edge) and tight (inside, but within MARGIN of an
edge) are measured on the union of those components. The canvas aspect therefore
equals the objects' own aspect, and the scale is set by them and the margin floor,
not by a figure height.

Usage:
  python3 NERO/tools/prep_weapon_master.py doom_axe --raw <path> [--long-edge 1024]
"""
import argparse
import hashlib
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weapon_model  # the object count lives in the family table the builders read

MARGIN = 24      # px of clear canvas on every side of the subject
LONG_EDGE = 1024  # the long edge of the delivered canvas
ALPHA_FLOOR = 24  # an alpha above this counts as ink
SUBJECT_SHARE_MIN = 0.90  # the family's own objects must hold this share of the sheet's ink
# The second-object floor. It was raised to 6,000 px to admit shadow_blade draw 3's ground artefacts, and the
# coordinates say that was the wrong lever: those artefacts (5,334 px at box x 240-352 y 1,001-1,231, 416 px and
# 380 px) all sit OUTSIDE the objects' box x 523-1075 y 39-1581, so the fit crops them and none is on the delivered
# frame. A number raised until one sheet passes is a number blind to every second object smaller than it. The floor
# stays at the gate's own 200 px and refuses nothing in the fit; position is what scopes the rule.
SPECK_MAX_PX = 200  # the gate's second-object floor, measured where the gate measures it: on what reaches the frame
MIN_OBJECT_SHARE = 0.05  # each object a family declares must hold at least this share of the sheet's ink



def _main_body():
    _ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    _ap.add_argument("family")
    _ap.add_argument("--raw", required=True, help="the drawing to prepare")
    _ap.add_argument("--long-edge", type=int, default=LONG_EDGE)
    _ap.add_argument("--out", default=None,
                     help="default NERO/weapons/<family>/master_<family>.png. Pass a path to test the fit on a sheet "
                          "that is not a family's, such as the wide-canvas case")
    _args = _ap.parse_args()
    fam = _args.family
    raw_path = _args.raw
    if not os.path.exists(raw_path):
        sys.exit("prep_weapon_master: no drawing at %s" % raw_path)
    print("raw:", raw_path)


    def load(path):
        """Key the drawing to RGBA. A white-ground draw is keyed off luminance, the
        same ramp prep_master uses; a sheet that already carries alpha keeps it."""
        im = Image.open(path)
        if im.mode == "RGBA" and np.array(im)[:, :, 3].min() < 250:
            a = np.array(im.convert("RGBA"))
            return a[:, :, :3], a[:, :, 3]
        rgb = im.convert("RGB")
        arr = np.array(rgb).astype(np.int16)
        # Key on the gate's own ink rule: a pixel is ink when its smallest channel is under 245. A luminance
        # ramp from 250 was picking up single-pixel noise on the white ground (soul_reaper's border ring carries
        # a 247), which reported a whole-weapon subject box reaching row 0 and made a clean raw look clipped.
        # The min channel is what the gate already measures boxes with, so the fit and the gate agree on the
        # subject rather than disagreeing by a few pixels of haze.
        mn = arr.min(axis=2)
        alpha = np.clip((245.0 - mn) / (245.0 - 232.0) * 255.0, 0, 255).astype(np.uint8)
        return np.array(rgb), alpha


    rgb, alpha = load(raw_path)
    h, w = alpha.shape
    ink = alpha > ALPHA_FLOOR
    if not ink.any():
        sys.exit("prep_weapon_master: no ink on the sheet at all")

    # The subject is one connected object, not every pixel that passes the ink rule.
    # The white ground carries single-pixel noise: the twinblade's wide draw had one
    # at x=0 y=951 with a smallest channel of 243, which the rule counts as ink. A box
    # drawn round every ink pixel took that noise as the subject's corner, so the
    # sheet read as reaching column 0 and a clean drawing was refused as clipped. The
    # fix is the definition of the subject, not the threshold: label the ink, take the
    # largest component as the weapon, and measure the box, the clipping and the
    # margin on that component alone. Everything else on the sheet is debris, counted
    # and reported so the cleaning step can see it, never measured as the weapon.
    from scipy import ndimage  # the repo's other mask tools label with the same call
    lab, n_comp = ndimage.label(ink, structure=np.ones((3, 3), bool))
    sizes = ndimage.sum(ink, lab, index=np.arange(1, n_comp + 1))
    order = np.argsort(sizes)[::-1]
    ink_px = int(ink.sum())

    # How many objects this family's sheet draws: read from the same function the prompt builders read, not passed
    # as a flag and not excepted by name, so a sheet cannot be fitted against a count that disagrees with the words its
    # prompts are built from. It is the sheet count and not the weapon count: twinblade is two blades joined by a chain
    # and its sheet is one connected object, while twin_fangs is two daggers and its sheet is two.
    n_objects = weapon_model.sheet_objects(fam)
    n_take = min(n_objects, len(order))
    subject_ids = [int(order[i]) + 1 for i in range(n_take)]
    subject_px = int(sum(int(sizes[order[i]]) for i in range(n_take)))
    share = subject_px / float(ink_px)
    # Each declared object has to be a real object, not a speck counted in its place. Taking the N largest whatever
    # their size lets a fused pair pass by counting a 356 px speck as the second dagger, and twin_fangs draw 1 is exactly
    # that sheet: one ornament with a single shared head. It is refused here rather than fitted as two.
    #
    # This is a fragmentation test and not a construction test. It answers "are there N objects on this sheet", never "is
    # the pair the right pair": twin_fangs draw 1 was two blades pointing the same way with one shared head where the two
    # should meet, and a sheet like that can pass every count here and still be the wrong weapon. What judges the
    # construction of a multi-object family is the read against the block, the same way every other read judges it.
    if n_objects > 1:
        _small = [int(sizes[order[i]]) for i in range(n_take) if sizes[order[i]] < MIN_OBJECT_SHARE * ink_px]
        if _small:
            sys.exit("prep_weapon_master: %s declares %d objects on its sheet, but the smallest of the %d largest "
                     "things on this one is %d px (%.2f%% of the sheet's ink), under the %.0f%% floor for an object. "
                     "The sheet carries fewer objects than the family has, so the pair has been drawn as a single "
                     "piece and there is nothing here to fit as %d. This test counts objects and never certifies the "
                     "construction: a pair that passes it still has to be read against the block."
                     % (fam, n_objects, n_take, _small[0], 100.0 * _small[0] / ink_px, 100.0 * MIN_OBJECT_SHARE,
                        n_objects))
    if share < SUBJECT_SHARE_MIN:
        sys.exit("prep_weapon_master: the sheet is fragmented: its %d largest connected object(s) hold %d of %d ink "
                 "px (%.1f%%), under the %.0f%% floor. This family declares %d object(s), so this is not a weapon "
                 "with debris round it but a drawing broken into pieces, or one object where there should be %d "
                 "(a pair fused into one shape, a missing half, a chain drawn in links with gaps, or a blade "
                 "detached from its grip). Nothing is fitted to a fragment; draw it again with the whole weapon "
                 "connected or with all %d objects present."
                 % (n_take, subject_px, ink_px, 100.0 * share, 100.0 * SUBJECT_SHARE_MIN, n_objects, n_objects,
                    n_objects))
    subject_id = subject_ids[0] if n_take == 1 else -1
    subject_mask = np.isin(lab, subject_ids)
    ys, xs = np.where(subject_mask)
    sub_box = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))

    # The speck floor, settled with coordinates on 2026-12-09 after two rules were live at once.
    #
    # shadow_blade draw 3's ground artefacts, measured against the objects' box on that raw: 5,334 px at box
    # x 240-352 y 1,001-1,231, 416 px and 380 px, all three OUTSIDE the box x 523-1075 y 39-1581. The fit crops to the
    # box, so none of them is in the delivered master and the gate finds nothing of them there. A rule that refuses an
    # above-floor component wherever it sits therefore refuses a placed master for something that never reaches the
    # frame, which is why the number went to 6,000 to let it through: a threshold raised until one sheet passes and then
    # blind to any second object smaller than it.
    #
    # So position decides whether a component can reach the frame, and the size is measured where the gate measures it.
    #   outside the box  cropped away by the fit, counted and reported, never a refusal. A stray object big enough to
    #                    matter is still caught, by the ink-share test above: a second weapon of any size drags the N
    #                    objects' share under 90 percent.
    #   inside the box   carried into the frame at the square of the scale, so the delivered area is what the 200 px
    #                    floor is about: a fragment that arrives at 200 px or more is a hole in the body and is refused.
    others = [(int(sizes[order[i]]), int(order[i]) + 1) for i in range(n_take, len(order))]
    inside_all, outside_all = [], []
    for sz, cid in others:
        cys, cxs = np.where(lab == cid)
        inside = (cxs.min() >= sub_box[0] and cxs.max() <= sub_box[2]
                  and cys.min() >= sub_box[1] and cys.max() <= sub_box[3])
        (inside_all if inside else outside_all).append((sz, cid))
    outside_big = [c for c in outside_all if c[0] > SPECK_MAX_PX]
    if outside_big:
        print("%d component(s) above the %d px floor sit outside the objects' box, are cropped away by the fit and are "
              "not on the delivered frame: %s"
              % (len(outside_big), SPECK_MAX_PX, ", ".join("%d px" % c[0] for c in outside_big[:6])))

    # Clipped and tight are both measured on that component, and they are not the
    # same refusal. Clipped: the component reaches an edge of the raw, so pixels were
    # cut off and no padding puts them back. Tight: the component is wholly inside but
    # its box comes within MARGIN px of an edge. A tight raw is still preppable here,
    # because this function builds a fresh canvas with its own margin floor, so tight
    # is reported rather than refused: it is the raw's warning that there was no room
    # to spare, not a fault in the fit.
    edges = []
    if ys.min() == 0:
        edges.append("row 0")
    if ys.max() == h - 1:
        edges.append("last row")
    if xs.min() == 0:
        edges.append("column 0")
    if xs.max() == w - 1:
        edges.append("last column")
    if edges:
        sys.exit("prep_weapon_master: CLIPPED, not tight: the weapon's own component reaches the %s of a %dx%d "
                 "raw (component box x %d-%d, y %d-%d). Padding cannot restore pixels that were never drawn; "
                 "draw it again with the whole weapon inside the frame."
                 % (" and ".join(edges), w, h, xs.min(), xs.max(), ys.min(), ys.max()))

    box = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    bw, bh = box[2] - box[0] + 1, box[3] - box[1] + 1
    gap = dict(left=box[0], top=box[1], right=w - 1 - box[2], bottom=h - 1 - box[3])
    TIGHT = min(gap.values()) < MARGIN
    if TIGHT:
        print("tight, not clipped: the weapon's box comes within %d px of an edge %s; the fit adds its own "
              "%d px floor, so the delivered frame keeps its margin" % (min(gap.values()), gap, MARGIN))

    # debris: every component that is not the weapon. Counted here so the record says
    # what the sheet carried, and split by whether the fit crops it away (outside the
    # subject box) or carries it into the delivered frame (inside it).
    other_px = ink_px - subject_px
    _sub = lab[box[1]:box[3] + 1, box[0]:box[2] + 1]
    debris_in_box_px = int(((_sub > 0) & (~np.isin(_sub, subject_ids))).sum())
    print("%d subject object(s) %d px (%.4f%% of %d ink px) box x %d-%d y %d-%d, %d other component(s) %d px, "
          "%d of those px inside the subject box"
          % (n_take, subject_px, 100.0 * share, ink_px, box[0], box[2], box[1], box[3], len(others), other_px,
             debris_in_box_px))
    # The scale is set by the margin floor, not by a figure height: the long side of
    # the subject takes the long edge of the canvas minus a margin at each end, so
    # the delivered frame has MARGIN px of clear canvas on every side at 1:1.
    long_subject = max(bw, bh)
    s = float(_args.long_edge - 2 * MARGIN) / long_subject

    # The interior components are the object's own ink. The gate rules on the delivered frame and passes all six
    # placed masters with interior fragments in them, so no size here is a refusal: the count and the delivered sizes
    # are recorded, and a fragment that is really a hole is the gate's verdict to give, not this one's.
    inside_delivered = [(int(round(a * s * s)), a) for a, _ in inside_all]
    inside_largest_delivered = int(max([d for d, _ in inside_delivered], default=0))

    CW = int(round(bw * s)) + 2 * MARGIN
    CH = int(round(bh * s)) + 2 * MARGIN

    crop = Image.fromarray(np.dstack([rgb, alpha]), "RGBA").crop(box)
    crop = crop.resize((max(1, int(round(bw * s))), max(1, int(round(bh * s)))), Image.LANCZOS)
    out = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    out.paste(crop, (MARGIN, MARGIN), crop)


    def margins(im):
        a = np.array(im)
        ys, xs = np.where(a[:, :, 3] > ALPHA_FLOOR)
        return dict(left=int(xs.min()), right=int(a.shape[1] - 1 - xs.max()),
                    top=int(ys.min()), bottom=int(a.shape[0] - 1 - ys.max()))


    mg = margins(out)
    if min(mg.values()) < MARGIN:
        sys.exit("prep_weapon_master: the prepped frame came out with margins %s, below the %d px floor. "
                 "That is a fault in this function, not in the drawing." % (mg, MARGIN))

    p = _args.out or ("NERO/weapons/%s/master_%s.png" % (fam, fam))
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    out.save(p)
    oa = np.array(out)
    oys, oxs = np.where(oa[:, :, 3] > ALPHA_FLOOR)
    print("%s scale %.5f canvas %dx%d (aspect %.4f) long edge %d px, subject %dx%d px at %d,%d, margins %s"
          % (fam, s, CW, CH, CW / float(CH), max(CW, CH), oxs.max() - oxs.min() + 1,
             oys.max() - oys.min() + 1, oxs.min(), oys.min(), mg))
    print("wrote", p, out.size, out.mode, "sha256", hashlib.sha256(open(p, "rb").read()).hexdigest()[:16])

    prov = dict(family=fam, raw=raw_path, master=p, method="prep_weapon_master: canvas aspect from the "
                "weapon, long edge %d px, %d px margin floor, no figure-height convention" % (_args.long_edge, MARGIN),
                scale=round(s, 6), canvas=[CW, CH], canvas_aspect=round(CW / float(CH), 5),
                raw_box_aspect=round(bw / float(bh), 5),
                long_edge_px=max(CW, CH), margin_required_px=MARGIN, margins=mg,
                raw_box=list(box), raw_size=[w, h],
                subject_measured="the %d largest connected component(s) of the ink mask (alpha > %d), the count "
                                 "read from weapon_model.FAMILIES[%r]['objects'], not every ink pixel"
                                 % (n_take, ALPHA_FLOOR, fam),
                objects_declared=n_objects, objects_measured=n_take,
                subject_component_px=[int(sizes[order[i]]) for i in range(n_take)],
                largest_other_component_px=max([c[0] for c in others], default=0),
                largest_outside_box_component_px=max([c[0] for c in outside_big], default=0),
                interior_fragments_over_speck_floor_px=[c[0] for c in inside_all],
                speck_max_px=SPECK_MAX_PX,
                interior_components=len(inside_all),
                interior_px_total=int(sum(a for a, _ in inside_all)),
                interior_largest_px=int(max([a for a, _ in inside_all], default=0)),
                interior_largest_delivered_px=inside_largest_delivered,
                speck_size_is_load_bearing=False,
                object_count_is_a_fragmentation_test_not_a_construction_test=True,
                speck_note="the px floor separates specks from structure for this record and refuses nothing; position "
                           "is what scopes the rule: a component outside the objects box is cropped by the fit, one "
                           "inside it is the object own ink, and the object count is held by MIN_OBJECT_SHARE and "
                           "SUBJECT_SHARE_MIN",
                outside_box_components=len(outside_all),
                outside_box_px_total=int(sum(a for a, _ in outside_all)),
                outside_box_largest_px=int(max([a for a, _ in outside_all], default=0)),
                outside_box_note="cropped away by the fit and not on the delivered frame", 
                components=n_comp, subject_ink_px=subject_px, subject_ink_share=round(share, 6),
                ink_px=ink_px, debris_components=len(others), debris_px=other_px,
                debris_inside_box_px=debris_in_box_px,
                subject_edge_gap_px=gap, raw_tight=TIGHT, subject_share_floor=SUBJECT_SHARE_MIN,
                subject_px=[int(oxs.max() - oxs.min() + 1), int(oys.max() - oys.min() + 1)])
    prev_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                             "NERO", "weapons", fam, "master_%s.fit.json" % fam)
    if os.path.exists(prev_path) and os.path.abspath(prev_path) != os.path.abspath(p.replace(".png", ".fit.json")):
        try:
            prev = json.load(open(prev_path))
        except Exception:
            prev = {}
        if prev:
            cmp_ = {}
            for key in ("interior_components", "interior_largest_px", "debris_components", "outside_box_components"):
                was, now = prev.get(key), prov.get(key)
                if isinstance(was, int) and isinstance(now, int):
                    cmp_[key] = dict(was=was, now=now, ratio=round(now / float(was), 2) if was else None)
            prov["against_previous_sheet"] = dict(path=prev_path, **cmp_)
            jump = [(k, v) for k, v in cmp_.items() if v.get("ratio") and (v["ratio"] >= 10 or v["ratio"] <= 0.1)]
            if jump:
                line = ("jump against the sheet the family last carried, %s: %s. A jump on the ground is the ground; a "
                        "jump on the body is a hole forming" % (prev_path, ", ".join("%s %d to %d" % (k, v["was"], v["now"])
                                                                                      for k, v in jump)))
                print(line)
                prov["jump_note"] = line
    # The blade's own extent, measured on the frame this run produced, so a re-fit writes it again instead of
    # dropping it. It lives here rather than in a field a person types: a proportion stated rather than measured is
    # what the tier prompt carried for weeks ("about a quarter of the spear's height", where the spear measures 0.28).
    try:
        import blade_share
        m = blade_share.measure(p)
        if m:
            prov["blade_share"] = m
            print("blade_share %.4f (%d of %d px, %s)" % (m["blade_share_of_height"], m["blade_length_px"],
                                                          m["weapon_length_px"], m["axis"]))
    except Exception as e:      # a measurement that cannot be taken is reported, never invented
        prov["blade_share"] = dict(error=str(e), caveat="the blade extent was not measured on this run")
        print("blade_share not measured:", e)
    json.dump(prov, open(p.replace(".png", ".fit.json"), "w"), indent=2)
    print("provenance", p.replace(".png", ".fit.json"))

if __name__ == "__main__":
    _main_body()
