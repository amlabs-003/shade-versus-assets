#!/usr/bin/env python3
"""Measure whether a tier's silhouette moved, and whether any of its light is outside the weapon.

Why this exists: twin_fangs tier 2 and tier 3 were delivered with every light measure stepping upward
(mean luminance 148.4 to 158.5, red-hot 0.7188 to 0.7313) and the user said the two tiers looked the
same. He was right. The change was inside the guard and the hilt, which is a small part of the picture,
so the fractions rose and the outline did not move. A measure that only reads brightness cannot see that,
because the brightness it reads is real.

The rule, stated before it is run, because a measure the reference cannot state is not a measure:

  * each tier is read at its own alpha on its own canvas;
  * the upper tier is registered onto the lower by its ink box (scaled and translated so the two ink
    boxes coincide), because the two are separate generations fitted separately and an unregistered
    comparison measures the fit, not the drawing;
  * the differing ink is the ink that disagrees after registration, as a share of the union, and it is
    the number that answers the question a person asks at arm's length: is a large part of the picture
    different, or only a patch. The bar is 0.20, and a step under it fails even when the luminance rises.
    Its reach is how many dilation steps of the lower tier's ink it takes to cover the added part;
  * the envelope is the ink box measured before any registration, and the question asked of it is
    whether the outline grew along the weapon's own long axis - the direction a tier reaches when it is
    sent past the tips. Read it on files fitted the same way, because the fit sets the long edge and a
    tier fitted smaller reads a smaller envelope for that reason alone. It is reported, not judged: a middle tier that only lights the fissures inside
    the blade is supposed to leave the envelope where it is, and a top tier is not, because the
    silhouette is the thing that has to change there. The caller states which kind of tier it is
    before reading the number;
  * the light outside is the bright ink of the upper tier that lies more than K px outside the lower
    tier's ink, as a share of the upper tier's bright ink. A tier whose whole light is inside the
    weapon reads zero here however bright it is. It is one way of changing a silhouette, not the
    requirement: a hammer's cap growing teeth changes the outline with no light leaving the object.

What it cannot see, said here so a reader does not take more from the number than it holds:

  * a bounding-box registration absorbs any shape change that is symmetric at the extremes, so the
    residual is the secondary number and the unregistered envelope is the headline. The residual is
    also noisy across two separate generations: twin_fangs t2 to t3 reads 0.19 there and the user still
    called the pair identical, because the difference is spread over every flame tongue rather than
    changing where the weapon ends;
  * the fit normalizes scale before delivery, so a real growth of a few percent can be eaten between
    the raw draw and the delivered file. That is not a false negative: the delivered file is what the
    user sees, and if the fit ate the growth he will not see it either. The number is read on the
    delivered file for that reason;
  * a soft glow under the alpha threshold is not ink and a dim glow under the lit threshold is not
    light. Lower --alpha or --lit to include one, and say so when reporting, because either one
    counted at the wrong threshold is a silhouette that grew or a light that is not there;
  * it does not know what a small part is. A tier that legitimately changes only a buckle reads a
    small residual and a zero reach, and that is a true statement about its shape, not a verdict.
"""
import argparse
import json
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import imgload  # noqa: E402

ALPHA = 24
LIT = 0.55
MAX_REACH = 160


def read(path, alpha):
    a = imgload.open_rgba(path)
    ink = a[:, :, 3] >= alpha
    lum = a[:, :, :3].astype(float) @ np.array([0.2126, 0.7152, 0.0722]) / 255.0
    return ink, lum


def box(mask):
    ys, xs = np.where(mask)
    if not len(ys):
        return None
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


def dilate(mask):
    out = mask.copy()
    out[1:, :] |= mask[:-1, :]
    out[:-1, :] |= mask[1:, :]
    out[:, 1:] |= mask[:, :-1]
    out[:, :-1] |= mask[:, 1:]
    return out


def reach(base, target, limit=MAX_REACH):
    """Dilation steps of base needed to cover every target pixel."""
    if not target.any():
        return 0
    grown = base.copy()
    for step in range(1, limit + 1):
        grown = dilate(grown)
        if not (target & ~grown).any():
            return step
    return limit


def register(mask, src_box, dst_box, canvas):
    """Scale and translate mask so src_box lands on dst_box."""
    sx0, sy0, sx1, sy1 = src_box
    dx0, dy0, dx1, dy1 = dst_box
    sw, sh = sx1 - sx0 + 1, sy1 - sy0 + 1
    dw, dh = dx1 - dx0 + 1, dy1 - dy0 + 1
    img = Image.fromarray((mask.astype(np.uint8) * 255))
    crop = img.crop((sx0, sy0, sx1 + 1, sy1 + 1)).resize((dw, dh), Image.BILINEAR)
    out = Image.new("L", (canvas[1], canvas[0]), 0)
    out.paste(crop, (dx0, dy0))
    return np.array(out) >= 128


def measure(lower_path, upper_path, alpha=ALPHA, lit=LIT):
    low, low_lum = read(lower_path, alpha)
    up, up_lum = read(upper_path, alpha)
    if low.shape != up.shape:
        raise SystemExit(
            "silhouette_step: %s is %s and %s is %s. Both tiers must be measured on the same canvas; "
            "a resized one is a different canvas, not a different drawing."
            % (lower_path, low.shape, upper_path, up.shape))
    canvas = low.shape
    lb, ub = box(low), box(up)
    up_reg = register(up, ub, lb, canvas)
    added = up_reg & ~low
    lost = low & ~up_reg
    union = (low | up_reg).sum()

    # light outside: bright upper ink further than K px from the lower tier's own ink
    k = 3
    near = low.copy()
    for _ in range(k):
        near = dilate(near)
    bright = (up_lum >= lit) & up
    outside = bright & ~near
    bright_area = int(bright.sum())

    lbw, lbh = lb[2] - lb[0] + 1, lb[3] - lb[1] + 1
    ubw, ubh = ub[2] - ub[0] + 1, ub[3] - ub[1] + 1
    long_axis = "x" if lbw >= lbh else "y"
    long_lower, long_upper = (lbw, ubw) if long_axis == "x" else (lbh, ubh)
    short_lower, short_upper = (lbh, ubh) if long_axis == "x" else (lbw, ubw)
    return {
        "lower": lower_path,
        "upper": upper_path,
        "canvas": [int(canvas[1]), int(canvas[0])],
        "alpha_threshold": alpha,
        "lit_threshold": lit,
        "ink_box_lower": lb,
        "ink_box_upper": ub,
        "ink_area_lower": int(low.sum()),
        "ink_area_upper": int(up.sum()),
        "long_axis": long_axis,
        "envelope_long_lower": int(long_lower),
        "envelope_long_upper": int(long_upper),
        "envelope_long_delta_px": int(long_upper - long_lower),
        "envelope_long_delta_share": round(float(long_upper - long_lower) / long_lower, 6) if long_lower else None,
        "envelope_short_delta_px": int(short_upper - short_lower),
        "registered_added_px": int(added.sum()),
        "registered_lost_px": int(lost.sum()),
        "shape_residual_share": round(float(added.sum() + lost.sum()) / union, 6) if union else None,
        "added_box": box(added),
        "reach_px": reach(low, added),
        "bright_area_upper": bright_area,
        "light_outside_px": int(outside.sum()),
        "light_outside_share": round(float(outside.sum()) / bright_area, 6) if bright_area else None,
        "light_outside_box": box(outside),
        "outside_clearance_px": k,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lower")
    ap.add_argument("upper")
    ap.add_argument("--alpha", type=int, default=ALPHA)
    ap.add_argument("--lit", type=float, default=LIT)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    r = measure(args.lower, args.upper, args.alpha, args.lit)
    if args.json:
        print(json.dumps(r, indent=1))
        return
    print("lower  %s  ink %d  box %s" % (r["lower"].rsplit("/", 1)[-1], r["ink_area_lower"], r["ink_box_lower"]))
    print("upper  %s  ink %d  box %s" % (r["upper"].rsplit("/", 1)[-1], r["ink_area_upper"], r["ink_box_upper"]))
    print("envelope %s axis %d -> %d px (%+d, %+.2f%%), short axis %+d px"
          % (r["long_axis"], r["envelope_long_lower"], r["envelope_long_upper"],
             r["envelope_long_delta_px"], 100 * (r["envelope_long_delta_share"] or 0),
             r["envelope_short_delta_px"]))
    print("differing ink %.4f of the union after registration (%d px added, reach %d px) - bar 0.20"
          % (r["shape_residual_share"] or 0, r["registered_added_px"], r["reach_px"]))
    print("light  %.4f of the upper tier's bright ink lies more than %d px outside the lower silhouette (%d px), box %s"
          % (r["light_outside_share"] or 0, r["outside_clearance_px"], r["light_outside_px"], r["light_outside_box"]))
    diff = r["shape_residual_share"] or 0
    print("large part %s" % (
        "YES, %.1f%% of the picture differs" % (100 * diff) if diff >= 0.20 else
        "NO, only %.1f%% differs against a 20%% bar - a change confined to a small patch fails however the "
        "luminance steps" % (100 * diff)))
    grew = r["envelope_long_delta_share"] is not None and r["envelope_long_delta_share"] >= 0.02
    print("outline %s" % (
        "GREW %.2f%% along the long axis" % (100 * r["envelope_long_delta_share"]) if grew else
        "DID NOT GROW along the long axis (%+d px)" % r["envelope_long_delta_px"]))
    print("note   a middle tier may leave the envelope where it is; a top tier may not, because the silhouette "
          "is what changes at the top and light leaving the weapon is only one way to change it")
    print("light off the weapon %s" % (
        "present, %.2f%% of the bright ink" % (100 * (r["light_outside_share"] or 0))
        if (r["light_outside_share"] or 0) >= 0.02 else
        "none beyond %d px - not a failure by itself, but then the silhouette change has to come from somewhere else"
        % r["outside_clearance_px"]))


if __name__ == "__main__":
    main()
