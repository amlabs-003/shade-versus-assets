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
LONG_EDGE. The canvas aspect therefore equals the weapon's aspect, and the scale
is set by the weapon and the margin floor, not by a figure height.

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

MARGIN = 24      # px of clear canvas on every side of the subject
LONG_EDGE = 1024  # the long edge of the delivered canvas
ALPHA_FLOOR = 24  # an alpha above this counts as ink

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
ys, xs = np.where(ink)
if len(ys) == 0:
    sys.exit("prep_weapon_master: no ink on the sheet at all")

# Clipped is not tight. A subject that reaches an edge of the raw has had pixels
# cut off, and no amount of padding puts them back, so the raw is refused here
# rather than being fitted and reported as if the fit had decided anything.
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
    sys.exit("prep_weapon_master: CLIPPED, not tight: the subject reaches the %s of a %dx%d raw "
             "(box x %d-%d, y %d-%d). Padding cannot restore pixels that were never drawn; "
             "draw it again with the whole weapon inside the frame."
             % (" and ".join(edges), w, h, xs.min(), xs.max(), ys.min(), ys.max()))

box = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
bw, bh = box[2] - box[0] + 1, box[3] - box[1] + 1
# The scale is set by the margin floor, not by a figure height: the long side of
# the subject takes the long edge of the canvas minus a margin at each end, so
# the delivered frame has MARGIN px of clear canvas on every side at 1:1.
long_subject = max(bw, bh)
s = float(_args.long_edge - 2 * MARGIN) / long_subject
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
            subject_px=[int(oxs.max() - oxs.min() + 1), int(oys.max() - oys.min() + 1)])
json.dump(prov, open(p.replace(".png", ".fit.json"), "w"), indent=2)
print("provenance", p.replace(".png", ".fit.json"))
