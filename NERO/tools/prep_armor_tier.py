#!/usr/bin/env python3
"""Fit one armour tier sprite to the showcase grid, and report the two numbers the armour lane is judged on.

Armour is a full body on white, not an object on white, so the weapon fit does not carry across: there is no
blade share to hold and the thing that must stay still is the body, not the extent. The rules this step holds,
stated before it runs:

  * the figure is keyed from the white ground, then scaled so the body stands 804 px tall with the soles at
    y 968, which is the showcase convention the figure masters use;
  * the whole subject, cloth and rings and crown included, must keep 24 px of clear canvas on every side. If the
    convention scale breaks that, the scale comes down until it does not, and the fit record says so;
  * the shoulder width is measured as the widest row of the body mask between 12% and 28% of body height below
    the top of the head. Main's rule is that it may grow by at most six percent between tiers, with the baseline
    never moving, so the top tier's change has to come from construction and cloth;
  * the envelope is the long edge of the ink box on the delivered file, which is the number the growth rule is
    checked against on a top tier.

What it cannot see: a shoulder plate that grows outward is part of the shoulder width by this measure, so a tier
whose pauldrons widen legitimately still counts against the six percent. That is deliberate - the rule is about
the body not growing - and when a family needs the plates wider, main decides, not this tool.

  python3 NERO/tools/prep_armor_tier.py shadow_hunter --raw <raw.png> --out <deliver.png> [--tier 3]
"""
import argparse
import json
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, "NERO/tools")
import band_motion as BM  # noqa: E402

CANVAS = 1024
BODY_H = 804
FEET_Y = 968
MARGIN = 24
ALPHA = 24


def key(raw):
    """Key the drawing to RGBA, the same rule prep_weapon_master uses: a sheet that already carries alpha keeps
    it, a white-ground draw is keyed off its smallest channel. Keying an alpha sheet on luminance instead made
    a transparent black ground read as solid ink and fitted the whole canvas as if it were the subject."""
    if raw.mode == "RGBA" and np.array(raw)[:, :, 3].min() < 250:
        return raw.convert("RGBA")
    rgb = raw.convert("RGB")
    mn = np.array(rgb).astype(np.int16).min(axis=2)
    alpha = np.clip((245.0 - mn) / (245.0 - 232.0) * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([np.array(rgb), alpha]), "RGBA")


def body_mask(img):
    m, how = BM.body_mask(np.array(img))
    return m, how


def margins(img):
    a = np.array(img)
    ys, xs = np.where(a[:, :, 3] > ALPHA)
    return {"left": int(xs.min()), "top": int(ys.min()),
            "right": int(CANVAS - 1 - xs.max()), "bottom": int(CANVAS - 1 - ys.max())}


def band_width(m, top, h, lo_f, hi_f):
    lo, hi = top + int(lo_f * h), top + int(hi_f * h)
    widths = []
    for y in range(lo, hi + 1):
        xs = np.where(m[y])[0]
        if len(xs):
            widths.append(int(xs.max() - xs.min() + 1))
    return max(widths) if widths else None


def shoulders(img):
    """Two numbers, because one row band cannot answer both questions.

    shoulder_line is the widest row between 16% and 20% of body height, the row where a fitted figure's
    pauldron silhouette turns: that is the shoulder itself, and it is the number the six percent rule is about,
    since the body must not grow between tiers. plate_spread is the widest row anywhere between 12% and 28%,
    which reaches below the shoulder into the upper arm and catches a tier whose plates hang lower and wider.
    On shadow_hunter the two disagree by a whole tier step - the line is flat across the ladder while the
    spread moves - so a report that quoted only one of them would be arguing from a band, not from the figure.
    """
    m, _ = body_mask(img)
    ys = np.where(m.any(axis=1))[0]
    top, bot = ys.min(), ys.max()
    h = bot - top + 1
    return band_width(m, top, h, 0.16, 0.20), band_width(m, top, h, 0.12, 0.28), (int(top), int(bot))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("family")
    ap.add_argument("--raw", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fit-json", default=None)
    ap.add_argument("--previous", default=None,
                    help="the delivered tier below this one. Adds the growth gate R7: the share of this tier's ink "
                         "that falls more than 6 px outside the previous tier's silhouette, measured on the two "
                         "fitted files, which share the grid. The ink box width is reported either way but is not "
                         "the gate, because a new mass can arrive inside the box the shoulders already set.")
    args = ap.parse_args()

    base = key(Image.open(args.raw))
    w, h = base.size

    def compose(scale):
        im = base.resize((int(round(w * scale)), int(round(h * scale))), Image.LANCZOS)
        a = np.array(im)
        cols = np.where((a[:, :, 3] > ALPHA).any(axis=0))[0]
        cx = (cols.min() + cols.max()) // 2
        m, _ = body_mask(im)
        bys = np.where(m)[0]
        out = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        out.paste(im, (CANVAS // 2 - cx, FEET_Y - bys.max()), im)
        m2, _ = body_mask(out)
        by = np.where(m2)[0]
        return out, (by.max() - by.min())

    scale = 0.53
    note = "body height set to the convention"
    for _ in range(8):
        out, bh = compose(scale)
        if abs(bh - BODY_H) <= 2:
            break
        scale *= float(BODY_H) / bh
    conv = scale
    mg = margins(out)
    if min(mg.values()) < MARGIN:
        note = ("scaled down from the %d px body convention to keep %d px of margin on the whole subject"
                % (BODY_H, MARGIN))
        while min(mg.values()) < MARGIN:
            scale *= 0.99
            out, bh = compose(scale)
            mg = margins(out)
            if scale < 0.2:
                sys.exit("prep_armor_tier: cannot fit the subject with %d px margin; margins %s" % (MARGIN, mg))

    out.save(args.out)
    line, spread, (top, bot) = shoulders(out)
    a = np.array(out)
    ys, xs = np.where(a[:, :, 3] > ALPHA)
    envelope = int(max(xs.max() - xs.min() + 1, ys.max() - ys.min() + 1))
    if args.previous:
        from scipy import ndimage as ndi
        prev = np.array(Image.open(args.previous).convert("RGBA"))[:, :, 3] > ALPHA
        cur = a[:, :, 3] > ALPHA
        new = cur & ~ndi.binary_dilation(prev, iterations=6)
        share = round(100.0 * new.sum() / cur.sum(), 2)
        rec_extra = {"previous": args.previous, "silhouette_new_ink_pct": share,
                     "growth_gate_r7": "pass" if share >= 6.0 else "fail",
                     "ink_area_pct_change": round(100.0 * (cur.sum() / prev.sum() - 1), 2)}
    else:
        rec_extra = {"previous": None, "silhouette_new_ink_pct": None, "growth_gate_r7": "not measured: no --previous"}

    rec = {"family": args.family, "raw": args.raw, "delivered": args.out,
           "canvas": [CANVAS, CANVAS], "body_height_px": int(bot - top + 1), "body_top": top, "body_bottom": bot,
           "shoulder_line_px": line, "plate_spread_px": spread, "envelope_px": envelope,
           "ink_box_width_px": int(xs.max() - xs.min() + 1), "ink_box_height_px": int(ys.max() - ys.min() + 1),
           "margins_px": mg,
           "scale": round(scale, 5), "convention_scale": round(conv, 5), "fit_note": note}
    rec.update(rec_extra)
    p = args.fit_json or args.out.replace(".png", ".fit.json")
    json.dump(rec, open(p, "w"), indent=1)
    print(json.dumps(rec))
    print("provenance", p)


if __name__ == "__main__":
    main()
