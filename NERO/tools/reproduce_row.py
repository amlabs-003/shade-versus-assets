#!/usr/bin/env python3
"""Does a delivered row equal what its own declaration says it should be?

This is the measure that can fail on a composed row. Blade length and haft width compare a rigid transform with itself; this
compares the delivered pixels with a rebuild that was made from the sidecar and the sprite alone, with no composer code in
the path. A wrong grip, a wrong angle, a wrong scale, a wrong carry or the other hand's carry all make the rebuild miss the
row, and every one of those is a defect that would ship a broken frame.

THE RENDER IS INDEPENDENT ON PURPOSE. If this called the composer, a bug in the composer would appear on both sides of the
comparison and the measure would go green on exactly the defect it exists to catch. The forward map is written out here:

    p_out = hand + scale * R * (p_in - grip),   R = [[cos, sin], [-sin, cos]],  th = declared angle + carry

with rotation_sign read from the sidecar when it carries one. The inverse is used to sample the sprite bilinearly.

    python3 NERO/tools/reproduce_row.py --family twin_fangs --anim IDLE --hand right
    python3 NERO/tools/reproduce_row.py --sweep --out /tmp/repro
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ALPHA_INK = 24          # the composer's own component threshold: component_at() grows the seed at alpha >= 24
# THE BAND COMES FROM THE INSTRUMENT, NOT FROM THE ROWS. reproduction_ceiling.py renders a row the way the composer does
# and reads it back with this measure's own inverse map, both from the same declaration, so the only difference is the two
# resamplers. Across the five family scales and seven angles the ceiling is 0.9647 (twin_fangs' 0.39062 at -30 degrees) to
# 0.9940.
# THE BAND IS PER ROW, AGAINST THAT ROW'S OWN CEILING. A single tree-wide band was wrong: the per-row ceiling runs from
# 0.9162 (soul_reaper) to 0.9859 (shadow_blade) because the resampling fringe costs more on a long thin blade in a big
# cell. A row passes when it is within MARGIN of its own ceiling, where the ceiling is the same row rebuilt the way the
# composer builds one - same declaration, same cell, same angles - so the only difference between the two numbers is the
# two resamplers. MARGIN comes from the spread of that gap across all 78 rows: -0.0010 to +0.0004. 0.005 is five times the
# worst of them, so the worst good row uses a fifth of the allowance; before ink was read at ALPHA_INK on all three sides
# of the comparison, shadow_blade sat 0.0282 under its ceiling, nearly six times outside it.
# WHAT THE MEASURE CAN SEE, measured on this tree on shadow_blade DEATH, whose correct row reads 0.9544: the wrong hand's
# carry 0.0420, carry 90 0.0321, angle off by 2 degrees 0.6134 or by 5 0.3423, grip off by 3 px 0.7953 (0.8844 on
# doom_axe IDLE), scale off by 1 percent 0.9432 (0.9101 there). Its floor is half a percent of scale: 0.9579 on that row,
# which clears the ceiling by 0.0030 and passes. That is the resolution of a pixel-overlap measure on a soft edge, and it
# is written down rather than smoothed: this measure does not catch a 0.5 percent scale error on shadow_blade.
MARGIN = 0.005          # five thousandths of IoU off a row's own ceiling, five times the worst good row's gap


def component_at(sp, grip, thr=ALPHA_INK):
    """The connected component of the master's ink that contains the declared grip, 8-connected."""
    A = sp[:, :, 3]
    ink = A >= thr
    gx, gy = int(round(grip[0])), int(round(grip[1]))
    if not (0 <= gy < ink.shape[0] and 0 <= gx < ink.shape[1]):
        raise SystemExit("declared grip %s is outside the master" % (grip,))
    if not ink[gy, gx]:
        raise SystemExit("declared grip %s is not on ink at alpha >= %d, so there is no component to take"
                         % (grip, thr))
    seed = np.zeros_like(ink)
    seed[gy, gx] = True
    while True:
        g = seed.copy()
        g[1:, :] |= seed[:-1, :]; g[:-1, :] |= seed[1:, :]
        g[:, 1:] |= seed[:, :-1]; g[:, :-1] |= seed[:, 1:]
        g[1:, 1:] |= seed[:-1, :-1]; g[:-1, :-1] |= seed[1:, 1:]
        g[1:, :-1] |= seed[:-1, 1:]; g[:-1, 1:] |= seed[1:, -1:]
        g &= ink
        if (g == seed).all():
            return seed
        seed = g


def rebuild(srcA, grip, scale, angle_deg, hand, CW, CH, map_variant="fixed"):
    """The row as its declaration says it should be. No composer code: this is the forward map inverted."""
    th = np.radians(angle_deg)
    c, s = np.cos(th), np.sin(th)
    H, W = srcA.shape
    ys, xs = np.mgrid[0:CH, 0:CW]
    dx, dy = xs - hand[0], ys - hand[1]
    if map_variant == "fixed":
        px = grip[0] + (c * dx - s * dy) / scale
        py = grip[1] + (s * dx + c * dy) / scale
    else:
        # the transpose: the map an earlier version of place() used, which the source says "put every grip somewhere
        # other than the hand it was given"
        px = grip[0] + (c * dx + s * dy) / scale
        py = grip[1] + (-s * dx + c * dy) / scale
    ok = (px >= 0) & (px < W - 1) & (py >= 0) & (py < H - 1)
    x0 = np.clip(px.astype(int), 0, W - 2); y0 = np.clip(py.astype(int), 0, H - 2)
    fx = np.clip(px - x0, 0, 1); fy = np.clip(py - y0, 0, 1)
    out = (srcA[y0, x0] * (1 - fx) * (1 - fy) + srcA[y0, x0 + 1] * fx * (1 - fy) +
           srcA[y0 + 1, x0] * (1 - fx) * fy + srcA[y0 + 1, x0 + 1] * fx * fy) * ok
    # THE REBUILD'S INK IS READ AT THE SAME THRESHOLD AS THE ROW AND THE CEILING. It used to be returned at alpha > 0,
    # which made it the one side of both comparisons still read at a looser threshold than the others: the row's mask and
    # the composer's render were both read at ALPHA_INK. Ink means alpha >= ALPHA_INK on every side of every comparison,
    # which is also the composer's own component threshold, and the rule is worth nothing if the code disagrees with it.
    # This is a threshold on the mask, not a change to the method: the forward map above is untouched, and the ceiling is
    # re-derived from it rather than carried over, because the ceiling is built from this rebuild.
    return out >= ALPHA_INK


def check_row(png, side_path, perturb=None, map_variant="fixed"):
    side = json.load(open(side_path))
    im = Image.open(png).convert("RGBA")
    CW, CH, NF = int(side["cell_w"]), int(side["cell_h"]), int(side["frames"])
    # THE CELL RULE: read the geometry, assert it, print it. Two frames read as one cell is how a reader invented a
    # composition defect that did not exist.
    if im.size[0] % CW or im.size[1] % CH:
        return dict(row=os.path.basename(png), error="cell %dx%d does not divide sheet %dx%d"
                    % (CW, CH, im.size[0], im.size[1]))
    if im.size[0] // CW != NF:
        return dict(row=os.path.basename(png), error="sheet holds %d cells of %d px, sidecar declares %d frames"
                    % (im.size[0] // CW, CW, NF))
    sp = np.asarray(Image.open(os.path.join(ROOT, side["sprite"]["path"])).convert("RGBA"))
    # A family that declares no hands keeps its single declared point and its own carry, so the same measure runs on it.
    hrec = side.get("hand") or side.get("grip_declaration") or {}
    grip = tuple(float(v) for v in hrec["declared_point_px"])
    carry = float(hrec.get("sprite_carry_deg", (side.get("transform") or {}).get("sprite_carry_deg", 0)) or 0)
    scale = float(side["transform"]["scale"])
    sign = float(side["transform"].get("rotation_sign", 1))
    comp = component_at(sp, grip)
    srcA = np.where(comp, sp[:, :, 3], 0).astype(np.float64)
    deliv = np.asarray(im)
    from reproduction_ceiling import composer_render
    ious, ratios, offs, ceils = [], [], [], []
    for i in range(NF):
        pf = side["per_frame"][i]
        ca = carry + (180.0 if perturb == "carry180" else 0.0)
        ang = sign * (float(pf["blade_angle_deg"]) + ca)
        h = pf["hand"]
        if perturb == "grip3":
            h = (h[0] + 3.0, h[1])
        if perturb == "scale1":
            sc = scale * 1.01
        else:
            sc = scale
        r = rebuild(srcA, grip, sc, ang, h, CW, CH, map_variant)
        # THE ROW'S INK IS READ AT THE SAME THRESHOLD AS THE REBUILD AND THE CEILING. It used to be read at alpha > 0
        # while both of those were read at ALPHA_INK, so the row's anti-aliased edge counted as ink that the rebuild was
        # accused of missing. On shadow_blade, 97.3 percent of the pixels the row had and the rebuild lacked were below
        # 24 (median 5, p90 16), a soft edge of 1,762 px on a long thin blade, and the asymmetry cost it 2.8 points: DEATH
        # read 0.9188 against a ceiling of 0.9470. At a common threshold it reads 0.9478 against the same ceiling. The
        # threshold is not the measure's to choose per side: ink means alpha >= ALPHA_INK everywhere, which is also the
        # composer's own component threshold.
        d = deliv[:, i * CW:(i + 1) * CW, 3] >= ALPHA_INK
        u = (r | d).sum()
        ious.append(float((r & d).sum() / u) if u else 0.0)
        # the same frame, rebuilt the way the composer builds one, read back by this measure: the row's own ceiling
        truth = composer_render(srcA, grip, ang, sc, h, CW, CH) >= ALPHA_INK
        u2 = (truth | r).sum()
        ceils.append(float((truth & r).sum() / u2) if u2 else 0.0)
        if r.sum() and d.sum():
            ratios.append(float(r.sum()) / float(d.sum()))
            ys_r, xs_r = np.nonzero(r); ys_d, xs_d = np.nonzero(d)
            offs.append(float(np.hypot(xs_r.mean() - xs_d.mean(), ys_r.mean() - ys_d.mean())))
    return dict(row=os.path.basename(png), family=side["family"],
                anim=side.get("anim") or side.get("animation"),
                hand=(side.get("hand") or {}).get("hand"),
                sheet=[im.size[0], im.size[1]], cell=[CW, CH], frames=NF,
                iou_mean=round(float(np.mean(ious)), 4), iou_min=round(float(np.min(ious)), 4),
                ink_ratio_mean=round(float(np.mean(ratios)), 4) if ratios else None,
                centroid_offset_px_max=round(max(offs), 2) if offs else None,
                ceiling_min=round(float(np.min(ceils)), 4) if ceils else None,
                gap=round(float(np.min(ious)) - float(np.min(ceils)), 4) if ceils else None,
                margin=MARGIN,
                verdict=("pass" if ceils and float(np.min(ious)) >= float(np.min(ceils)) - MARGIN else "fail"),
                perturb=perturb)


def rows():
    out = []
    # EVERY LAYOUT, WALKED RATHER THAN GUESSED. A glob that named one layout found 39 of 78 rows earlier tonight and
    # would have reported a clean sweep over half the tree.
    for sp in glob.glob(os.path.join(ROOT, "NERO/weapons/**/*.provenance.json"), recursive=True):
        png = sp.replace(".provenance.json", ".png")
        if os.path.exists(png):
            out.append((png, sp))
    return sorted(set(out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family"); ap.add_argument("--anim"); ap.add_argument("--hand")
    ap.add_argument("--sweep", action="store_true")
    ap.add_argument("--perturb", default=None, choices=[None, "carry180", "grip3", "scale1"])
    ap.add_argument("--out", default="/tmp/repro")
    ap.add_argument("--map", dest="map_variant", default="fixed", choices=["fixed", "transposed"])
    a = ap.parse_args()
    if a.sweep:
        os.makedirs(a.out, exist_ok=True)
        todo = rows()
        print("%d rows found by both layouts" % len(todo))
        for png, sp in todo:
            # THE DESTINATION CARRIES THE PATH, NOT THE BASENAME. Five families all have a row_IDLE.png, so a basename
            # key silently collapsed 78 rows into 39 and would have reported a clean sweep over half the tree.
            rel = os.path.relpath(png, os.path.join(ROOT, "NERO/weapons")).replace(os.sep, "__").replace(".png", ".json")
            dest = os.path.join(a.out, rel)
            if os.path.exists(dest):
                continue
            r = check_row(png, sp, a.perturb, a.map_variant)
            json.dump(r, open(dest, "w"), indent=1)
        done = glob.glob(os.path.join(a.out, "*.json"))
        print("%d rows measured in %s" % (len(done), a.out))
        return 0
    if not (a.family and a.anim):
        raise SystemExit("give --family and --anim, or --sweep")
    name = "row_%s%s.png" % (a.anim, ("_" + a.hand) if a.hand else "")
    cands = [c for c in rows() if os.path.basename(c[0]) == name and ("/%s/" % a.family) in c[0]]
    if not cands:
        raise SystemExit("no row %s in %s" % (name, a.family))
    r = check_row(cands[0][0], cands[0][1], a.perturb, a.map_variant)
    print(json.dumps(r, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
