#!/usr/bin/env python3
"""Finish and shape gate: is this the family's weapon, or a different weapon in the same costume?

Written because the soul_reaper master drifted on its weapon on four counts and every existing gate
passed it: the frame gate checks that one figure is on the canvas at the right size and share, the
motion gate checks that the row moves, and neither of them ever looks at what the weapon is made of or
what shape it is. A gold-veined blade, a white rim light, a banded haft and a hooked double curve with a
socket notch all pass those gates.

WHAT IS MEASURED, AND WHERE

Everything is measured inside the weapon mask, not on the whole frame. `blade_material.py` measures the
whole frame and says so on its line, because a whole frame carries the costume's gold fracture lines as
well as the blade's, so a gold share over a whole frame cannot tell armour gold from blade gold. The mask
is the one finder every caller uses, `hand_locator.weapon_component`, so the region this gate measures
is the same region the motion gate removes as weapon.

  gold share      percent of lit masked pixels in the gold band (hue 20-55, saturation above 0.35,
                  value above 0.35). Armour gold running across a blade face lands here.
  violet share    percent of lit masked pixels in the violet band (hue 255-315, saturation above 0.20,
                  value above 0.20). The canonical finish is a violet glow along the curved edge.
  white share     percent of lit masked pixels that are near-white (value above 0.85, saturation below
                  0.18). A white rim light instead of the violet glow lands here.
  hue mean        circular mean hue of the saturated masked pixels, in degrees. Circular because the
                  red end wraps and a naive mean across 0/360 reads 180 for a red blade.
  aspect          the mask's own bounding box, width over height.
  filled          mask pixels over the mask's bounding box area. One deep single curve and a hooked
                  double curve differ here: the hook leaves a socket and a gap inside the box.
  area share      mask pixels over figure pixels, so a blade that has become a different object of a
                  different size is visible even when its colour is right.

COORDINATE SPACE: all pixel numbers are on the frame as it arrives on disk, because the finder maps its
mask back to the frame that came in. Ratios and shares are scale-free. Nothing here resamples an image.

THRESHOLDS: the band comes from the reference row, frame by frame, as that row's own measured spread,
widened by half its own range or a stated floor, whichever is larger. There is no invented tolerance: a
metric whose reference frames vary a lot gets a wide band and is reported as wide, and a metric the
reference row holds steady gets a narrow one. Shape is reported as numbers per row whether or not it
passes, because a threshold that cannot be justified should not silently drop a number.

WHAT THIS CANNOT DO YET, MEASURED: the weapon mask the motion gate uses is not a whole-weapon region
on this art. On the soul_reaper canonical row the finder returns 1639 px against a 629202 px figure on
frame 1 (0.5 percent), 2.72, 1.26, 3.6, 0.59 and 0.73 percent on the other five, and on the assembled
row it returns 143 px on cell 1, 36.8 percent on cell 2 and refuses on cells 3 to 6. Shadow blade's
reference frames come back at 0.2 to 1.9 percent. So the tool refuses the weapon region below a 4 percent
share and falls back to the figure, and a figure-region verdict is a SCREEN, not a weapon verdict: the
figure carries the costume's own gold, and the figure box aspect depends on how the drawing fills its
canvas, so a FAIL in the figure region can be a false failure. Read the numbers; do not read the word
FAIL as a verdict on the weapon. The weapon-region gate needs a region that does not come from this
finder, and that is open.

WHAT THIS CANNOT SEE: material as such (two metals can share a hue), specular structure, ornament that
is the same colour as the blade, and any frame whose weapon cannot be masked. Those are reported as
unjudged by name with the reason. Unjudged is never a pass.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blade_material as BM
import build_anim_sheets as B

HUE_GOLD = (20.0, 55.0)
HUE_VIOLET = (255.0, 315.0)
GOLD_SAT, GOLD_VAL = 0.35, 0.35
VIOLET_SAT, VIOLET_VAL = 0.20, 0.20
WHITE_VAL, WHITE_SAT = 0.85, 0.18
LIT_VAL = 0.12
# A PIXEL COUNT IS AN AREA, SO IT SCALES WITH THE SQUARE OF THE ROW'S SCALE. Stated in master px^2 and multiplied by the
# scale squared at the point of use; a caller with no scale gets the 1:1 floor.
MIN_MASK_PX = 200          # master px^2: under this the mask is not a weapon, it is a fragment


def min_mask_px(scale=1.0):
    return MIN_MASK_PX * float(scale) ** 2
# A weapon that is 0.3 to 1.9 percent of the figure is not a whole weapon: on the soul_reaper canonical
# row the finder returns 1639 px against a 629202 px figure on frame 1 and refuses on four of six cells.
# A mask that small is a fragment, and a region built on it measures a fragment. Below this share the
# weapon region is not used, whatever the finder returned.
MIN_WEAPON_SHARE = 4.0


def _load(path):
    """(rgba array, how it was keyed). A raw on a flat backdrop is keyed the way the pipeline keys it.

    A generated raw is fully opaque on a magenta backdrop, and a mask built on that sees one figure
    covering the canvas: the finder refuses with no_weapon, which reads like "this frame has no weapon"
    when the truth is "this frame was never keyed". So the reference frames are keyed on load, by the
    same function the assembler uses, and the report names how each input was keyed.
    """
    return B.load_rgba(path)


def _mask(path, family, scale=1.0):
    """(mask, why) of the weapon on one image. why is None when the mask was built."""
    try:
        import hand_locator as HL
    except Exception as exc:                                  # pragma: no cover
        return None, f"the weapon finder could not be imported ({type(exc).__name__})"
    a, _how = _load(path)
    try:
        geo = HL.weapon_component(a, name=family)
    except Exception as exc:
        return None, f"the weapon finder refused ({type(exc).__name__})"
    W = np.asarray(geo["W"], dtype=bool)
    if W.shape[:2] != a.shape[:2]:
        return None, (f"the finder returned a mask on {W.shape[1]}x{W.shape[0]} for a "
                      f"{a.shape[1]}x{a.shape[0]} frame")
    if int(W.sum()) < min_mask_px(scale):
        return None, f"the mask is {int(W.sum())} px, under the {min_mask_px(scale):.0f} px floor at scale {scale}"
    return W, None


def _numbers(h, sat, val, region, fig, scale=1.0):
    """The finish numbers inside one region, and the shape numbers only where the region is a mask."""
    lit = region & (val > LIT_VAL)
    n = int(lit.sum())
    if n < min_mask_px(scale):
        return None
    gold = lit & (h >= HUE_GOLD[0]) & (h <= HUE_GOLD[1]) & (sat > GOLD_SAT) & (val > GOLD_VAL)
    violet = lit & (h >= HUE_VIOLET[0]) & (h <= HUE_VIOLET[1]) & (sat > VIOLET_SAT) & (val > VIOLET_VAL)
    white = lit & (val > WHITE_VAL) & (sat < WHITE_SAT)
    sat_px = lit & (sat > 0.20)
    out = dict(
        lit_px=n,
        gold_share=100.0 * float(gold.sum()) / n,
        violet_share=100.0 * float(violet.sum()) / n,
        white_share=100.0 * float(white.sum()) / n,
        hue_mean=(BM._circular_hue(h[sat_px]) if int(sat_px.sum()) >= 30 else None),
        sat_share=100.0 * float(sat_px.sum()) / n,
    )
    ys, xs = np.where(region)
    bw, bh = int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)
    out.update(
        area_share=100.0 * float(region.sum()) / max(1, int(fig.sum())),
        aspect=float(bw) / max(1, bh),
        filled=float(region.sum()) / max(1, bw * bh),
        bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
    )
    return out


def metrics(path, family):
    """Finish numbers on the figure and, where the finder can build one, on the weapon mask.

    Two regions, both reported, never mixed. The figure region is always available and is the only
    region every input can be measured in; the weapon region is the one that answers the question
    directly, and it is available only where `hand_locator.weapon_component` returns a mask it can map
    back. On the soul_reaper canonical row it does not: four of six cells refuse and one returns 143 px.
    """
    a, how = _load(path)
    h, sat, val, solid = BM._hsv(Image.fromarray(a))
    fig = solid & (val > LIT_VAL)
    out = dict(path=str(path), keyed=how, unjudged=None, figure=_numbers(h, sat, val, fig, fig))
    W, why = _mask(path, family)
    if W is None:
        out["weapon"] = None
        out["weapon_unjudged"] = why
    else:
        out["weapon"] = _numbers(h, sat, val, W, fig)
        out["weapon_unjudged"] = None if out["weapon"] else "too few lit pixels inside the mask"
    if out["figure"] is None:
        out["unjudged"] = "the figure has too few lit pixels to measure"
    return out


METRICS = ("gold_share", "violet_share", "white_share", "aspect", "filled", "area_share")
FINISH_ONLY = ("gold_share", "violet_share", "white_share")
SHAPE_ONLY = ("aspect", "filled", "area_share")
FLOOR = {"gold_share": 1.0, "violet_share": 1.0, "white_share": 1.0,
         "aspect": 0.12, "filled": 0.08, "area_share": 2.0}


def band(refs, region="figure"):
    """(lo, hi, width) per metric from the reference frames, widened by half the range or the floor."""
    out = {}
    for k in METRICS:
        vals = [r[region][k] for r in refs if r.get(region) and r[region].get(k) is not None]
        if not vals:
            out[k] = None
            continue
        lo, hi = min(vals), max(vals)
        margin = max(FLOOR[k], 0.5 * (hi - lo))
        out[k] = (lo - margin, hi + margin, round(hi - lo, 4), round(margin, 4))
    return out


def judge(family, reference, targets):
    """Compare every target to the band the reference frames set, in the region both can be measured in.

    The region is the weapon mask when every reference frame yields one, and the figure otherwise. It is
    chosen once, from the reference, and named in the report: a target measured on the figure against a
    band built on masks would be two different measurements compared as one.
    """
    ref_paths = sorted(glob.glob(os.path.join(reference, "*_raw.png"))) if os.path.isdir(reference) \
        else [reference]
    if not ref_paths:
        raise SystemExit(f"refusing: no reference frames under {reference}")
    refs = [metrics(p, family) for p in ref_paths]
    fig_refs = [r for r in refs if r["figure"]]
    report = {"family": family, "reference": reference, "reference_frames": refs,
              "reference_measured": len(fig_refs), "reference_total": len(refs),
              "targets": [], "ok": True, "failures": [], "unjudged": []}
    if not fig_refs:
        report["ok"] = False
        report["failures"].append(f"{family}: cannot measure, no reference frame could be keyed and lit")
        return report
    weapon_refs = [r for r in fig_refs
                   if r["weapon"] and r["weapon"]["area_share"] >= MIN_WEAPON_SHARE]
    if len(weapon_refs) == len(fig_refs):
        region, region_note = "weapon", "the weapon mask, on every reference frame"
    else:
        region = "figure"
        small = [round(r["weapon"]["area_share"], 2) for r in fig_refs if r["weapon"]]
        region_note = (f"the figure, because a whole-weapon mask was available on {len(weapon_refs)} of "
                       f"{len(fig_refs)} reference frames (mask shares seen: {small}; floor "
                       f"{MIN_WEAPON_SHARE} percent of the figure, refusals: "
                       f"{fig_refs[0].get('weapon_unjudged')})")
    report["region"] = region
    report["region_note"] = region_note
    b = band(fig_refs, region)
    report["band"] = {k: (None if v is None else {"lo": round(v[0], 3), "hi": round(v[1], 3),
                                                  "ref_range": v[2], "margin": v[3]})
                      for k, v in b.items()}
    ref_hues = [r[region]["hue_mean"] for r in fig_refs
                if r[region] and r[region].get("hue_mean") is not None]
    for p in targets:
        m = metrics(p, family)
        rec = dict(m)
        own = m.get(region)
        if own is None:
            rec["state"] = "unjudged"
            rec["why"] = [f"no {region} region: {m.get('weapon_unjudged') or m.get('unjudged')}"]
            report["unjudged"].append(f"{p}: " + rec["why"][0])
            report["targets"].append(rec)
            continue
        why = []
        for k in METRICS:
            if b[k] is None or own.get(k) is None:
                continue
            lo, hi = b[k][0], b[k][1]
            if not (lo <= own[k] <= hi):
                why.append(f"{k} {own[k]:.2f} is outside {lo:.2f}..{hi:.2f}")
        if own.get("hue_mean") is not None and ref_hues:
            gap = BM._hue_gap(own["hue_mean"], BM._circular_hue(np.array(ref_hues)))
            rec["hue_gap_deg"] = round(gap, 1)
            if gap > 40.0:
                why.append(f"hue mean is {gap:.0f} deg from the reference's")
        rec["state"] = "fail" if why else "pass"
        rec["why"] = why
        report["targets"].append(rec)
        if why:
            report["ok"] = False
            report["failures"].append(f"{p}: " + "; ".join(why))
    if report["unjudged"]:
        report["ok"] = False
    return report


def _fmt(d):
    if not d:
        return "not measurable"
    return (f"gold {d['gold_share']:.1f}% violet {d['violet_share']:.1f}% white {d['white_share']:.1f}% "
            f"hue {'n/a' if d['hue_mean'] is None else round(d['hue_mean'])} aspect {d['aspect']:.2f} "
            f"filled {d['filled']:.2f} area {d['area_share']:.1f}%")


def table(report):
    """One line per target, every number on it, so a reader sees the measure and not only the verdict."""
    lines = [f"finish gate: {report['family']} against {report['reference']} "
             f"({report['reference_measured']} of {report['reference_total']} reference frames measured), "
             f"region: {report['region_note']}"]
    for k in METRICS:
        v = report.get("band", {}).get(k)
        if v:
            lines.append(f"  band {k}: {v['lo']:.2f}..{v['hi']:.2f} "
                         f"(reference range {v['ref_range']:.2f}, margin {v['margin']:.2f})")
    for t in report["targets"]:
        name = os.path.basename(t["path"])
        lines.append(f"  {t['state'].upper():8s} {name}: {report['region']} -> {_fmt(t.get(report['region']))}"
                     + ("" if not t.get("why") else "  <- " + "; ".join(t["why"])))
        other = "weapon" if report["region"] == "figure" else "figure"
        if t.get(other):
            lines.append(f"           {other} -> {_fmt(t[other])}")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--family", required=True)
    ap.add_argument("--reference", required=True,
                    help="a directory of reference frames (*_raw.png) or one reference image")
    ap.add_argument("--targets", nargs="+", required=True, help="images to judge")
    ap.add_argument("--json-out", default=None)
    a = ap.parse_args()
    report = judge(a.family, a.reference, a.targets)
    print(table(report))
    if a.json_out:
        with open(a.json_out, "w") as fh:
            json.dump(report, fh, indent=1)
        print(f"wrote {a.json_out}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
