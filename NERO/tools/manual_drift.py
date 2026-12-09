#!/usr/bin/env python3
"""Body proportions measured from marks a person places on the picture. A measurement report: no verdict.

Why this exists: `character_drift.py` segments the figure automatically and reports what it measured as
body. On a frame where the weapon crosses the body it measures the haft as torso, and on a spiked
pauldron it measures the spikes as head width. It produced a wrong answer twice on 2026-12-09. A mask
cannot be trusted to know what a person means by "the body", so this tool does not guess: the person
marks the body, and the arithmetic is the same arithmetic.

Five landmarks, each a point or a span. Coordinates are in the frame's own pixel space, origin top left,
x right, y down, read off the picture at whatever zoom the operator used.

  head_top      point   the top of the head, hair included, at the highest point of the skull
  head_widest   span    the widest row of the head between head_top and chin, left edge to right edge
  chin          point   the bottom of the jaw, not the bottom of the collar
  shoulder      point   the shoulder line, the row where the arms leave the torso
  waist         span    the narrowest row of the torso between shoulder and hips, left to right
  feet          point   the lowest point of the figure, sole of the lower foot

head_height is the shoulder line minus head_top, not the jaw: the baseline in character_drift_baseline.json
was measured by character_drift.py as the row where the silhouette first widens into the arms, over body
height, so a jaw-to-crown head would not be comparable with it. The chin is still marked, because the jaw
is what tells the operator where the head ends, and the tool reports jaw_to_crown beside the four ratios
as information rather than as a comparison.

The four ratios, each a fraction of body height (feet minus head_top), named as the baseline names them:
head_width, head_height, waist_span, leg_length. leg_length runs from the waist row to the feet.

Run:
  python3 NERO/tools/manual_drift.py --frame PATH --marks marks.json [--overlay out.png] [--json]
  python3 NERO/tools/manual_drift.py --frame PATH --interactive      # needs a display, not available here
  python3 NERO/tools/manual_drift.py --frame PATH --marks marks.json --crop X0,Y0,X1,Y1 --zoom 4

marks.json:
  {"head_top": [x, y], "head_widest": [x_left, y, x_right], "chin": [x, y],
   "shoulder": [x, y], "waist": [x_left, y, x_right], "feet": [x, y],
   "note": "where the points came from, and what was hard to see"}

A span carries three numbers: left x, the row y, right x.

The overlay draws every mark and every measured line on the frame so the marks can be checked against the
picture before the numbers are used. A ratio without its overlay is not a measurement, it is an assertion.
"""
import argparse
import json
import os
import sys

import imgload

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
BASELINE = os.path.join(ROOT, "NERO", "docs", "character_drift_baseline.json")
KEYS = ("waist_span", "leg_length")
# Reported, never compared. The skull is not drawn in any master of this library: the head is hair from
# the crown to the collar, so a mark up there measures a hairstyle. A hairstyle difference between the
# baseline drawing and a new draw is not drift, and putting a number on it made a +21 percent reading look
# like a finding when it was two different haircuts. Main's ruling, 2026-12-09: both head ratios are
# dropped from the test. The hair silhouette is a style measure if it is ever wanted, and never a tolerance.
INFO_KEYS = ("head_width", "head_height")
REQUIRED = ("head_top", "head_widest", "chin", "shoulder", "waist", "feet")


def _pt(v, name):
    if not isinstance(v, (list, tuple)) or len(v) != 2:
        raise SystemExit("mark %r must be [x, y], got %r" % (name, v))
    return float(v[0]), float(v[1])


def _span(v, name):
    if not isinstance(v, (list, tuple)) or len(v) != 3:
        raise SystemExit("span %r must be [x_left, y, x_right], got %r" % (name, v))
    x0, y, x1 = float(v[0]), float(v[1]), float(v[2])
    if x1 <= x0:
        raise SystemExit("span %r has right edge left of the left edge: %r" % (name, v))
    return x0, y, x1


def ratios(marks):
    """The four ratios for one frame, in that frame's own pixel space, from marks a person placed."""
    missing = [k for k in REQUIRED if k not in marks]
    if missing:
        raise SystemExit("missing marks: %s. All five landmarks are needed: %s"
                         % (", ".join(missing), ", ".join(REQUIRED)))
    top_x, top_y = _pt(marks["head_top"], "head_top")
    chin_x, chin_y = _pt(marks["chin"], "chin")
    sh_x, sh_y = _pt(marks["shoulder"], "shoulder")
    foot_x, foot_y = _pt(marks["feet"], "feet")
    hw_l, hw_y, hw_r = _span(marks["head_widest"], "head_widest")
    wa_l, wa_y, wa_r = _span(marks["waist"], "waist")
    # waist_arms is optional: the same row measured across the whole figure, arms included, where the pose
    # puts the arms clear of the torso. The waist mark itself is the torso, per the landmark list above.
    # Both columns are reported so the definition can be compared rather than chosen.
    wt = _span(marks["waist_arms"], "waist_arms") if "waist_arms" in marks else None
    if wt and abs(wt[1] - wa_y) > 1:
        raise SystemExit("waist_arms row y=%.1f must be the same row as waist y=%.1f, or the two columns "
                         "measure different rows and cannot be compared" % (wt[1], wa_y))

    body_h = foot_y - top_y
    if body_h <= 0:
        raise SystemExit("feet must be below the top of the head: top_y %.1f, feet_y %.1f" % (top_y, foot_y))
    order = [("head_top", top_y), ("chin", chin_y), ("shoulder", sh_y), ("waist", wa_y), ("feet", foot_y)]
    for (na, ya), (nb, yb) in zip(order, order[1:]):
        if yb <= ya:
            raise SystemExit("%s (y=%.1f) must be below %s (y=%.1f)" % (nb, yb, na, ya))
    if not (top_y < hw_y < chin_y):
        raise SystemExit("head_widest row y=%.1f must lie between head_top %.1f and chin %.1f"
                         % (hw_y, top_y, chin_y))
    if not (sh_y <= wa_y <= foot_y):
        raise SystemExit("waist row y=%.1f must lie between the shoulder line %.1f and the feet %.1f"
                         % (wa_y, sh_y, foot_y))
    got = dict(
        head_width=round((hw_r - hw_l) / body_h, 3),
        head_height=round((sh_y - top_y) / body_h, 3),
        waist_span=round((wa_r - wa_l) / body_h, 3),
        leg_length=round((foot_y - wa_y) / body_h, 3),
    )
    if wt:
        got["waist_arms_span"] = round((wt[2] - wt[0]) / body_h, 3)
    extra = dict(body_height_px=round(body_h, 1), head_span_px=round(hw_r - hw_l, 1),
                 waist_span_px=round(wa_r - wa_l, 1), jaw_to_crown_px=round(chin_y - top_y, 1),
                 crown_to_shoulder_px=round(sh_y - top_y, 1),
                 legs_px=round(foot_y - wa_y, 1))
    if wt:
        extra["waist_arms_span_px"] = round(wt[2] - wt[0], 1)
    return got, extra


def baseline_description(baseline=None):
    """The baseline's numbers, read out for the record. No comparison, no tolerance, no verdict.

    Retired as a test on 2026-12-09. Three artifacts in one morning all came from comparing a body ratio
    across drawings in different poses: the mask screen read pauldron spikes as body, the head width landed
    on hair, and the waist compared an arms-included run against a torso-only run because the baseline
    drawing crosses its forearms and its torso side edges do not exist in that band. None of the three was a
    drawing that had drifted. A check compares a drawing to the reference image; a ratio carried over from
    another drawing is not a check. The numbers below are description and nothing derives drift from them.
    """
    base = json.load(open(baseline or BASELINE))
    return dict(ratios=base["ratios"], source=base.get("source", ""),
                note="description only; not a comparison and not a tolerance")


def overlay(path, marks, got, extra, out_path, crop=None, zoom=1):
    from PIL import Image, ImageDraw
    im = imgload.open_rgba(path)
    im = Image.fromarray(im[:, :, :3].astype("uint8"), "RGB")
    if crop:
        x0, y0, x1, y1 = crop
        im = im.crop((x0, y0, x1, y1))
        ox, oy = x0, y0
    else:
        ox, oy = 0, 0
    if zoom != 1:
        im = im.resize((int(im.width * zoom), int(im.height * zoom)), Image.LANCZOS)
    d = ImageDraw.Draw(im)

    def P(x, y):
        return ((x - ox) * zoom, (y - oy) * zoom)

    for name, v in marks.items():
        if name == "note":
            continue
        if len(v) == 3:
            x0, y, x1 = v
            d.line([P(x0, y), P(x1, y)], fill=(0, 160, 255), width=2)
            for xx in (x0, x1):
                a = P(xx, y)
                d.line([(a[0], a[1] - 6), (a[0], a[1] + 6)], fill=(0, 160, 255), width=2)
        else:
            x, y = v
            a = P(x, y)
            d.line([(a[0] - 8, a[1]), (a[0] + 8, a[1])], fill=(255, 0, 128), width=2)
            d.line([(a[0], a[1] - 8), (a[0], a[1] + 8)], fill=(255, 0, 128), width=2)
    # the measured rows, as guides across the whole frame
    for name, colour in (("head_top", (255, 210, 0)), ("chin", (255, 210, 0)),
                         ("shoulder", (0, 200, 0)), ("feet", (255, 210, 0))):
        y = marks[name][1]
        d.line([P(ox, y), P(ox + (1024 if not crop else crop[2] - crop[0]), y)], fill=colour, width=1)
    for k in KEYS:
        d.text((6, 6 + 12 * KEYS.index(k)), "%s %.3f" % (k, got[k]), fill=(0, 0, 0))
    d.text((6, 6 + 12 * len(KEYS)), "body %.0f px" % extra["body_height_px"], fill=(0, 0, 0))
    im.save(out_path)
    return out_path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--frame", required=True)
    ap.add_argument("--marks", required=True, help="JSON file of the five marks")
    ap.add_argument("--overlay", help="write an overlay PNG with every mark drawn on the frame")
    ap.add_argument("--crop", help="X0,Y0,X1,Y1 of the overlay crop, in frame pixels")
    ap.add_argument("--zoom", type=float, default=1.0)
    ap.add_argument("--baseline", default=BASELINE)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    marks = json.load(open(a.marks))
    got, extra = ratios(marks)
    desc = baseline_description(a.baseline)
    if a.overlay:
        crop = tuple(float(v) for v in a.crop.split(",")) if a.crop else None
        overlay(a.frame, marks, got, extra, a.overlay, crop=crop, zoom=a.zoom)
    result = dict(frame=a.frame, ratios=got, pixels=extra, verdict="none",
                  definition_note="measurement report only; no ratio here is compared to anything",
                  baseline_description=desc, marks_note=marks.get("note", ""))
    if a.json:
        print(json.dumps(result, indent=2))
        return 0
    print("%s  (%s)" % (os.path.basename(a.frame), marks.get("note", "")))
    print("  MEASUREMENT REPORT, no verdict. waist_span %.3f, leg_length %.3f"
          % (got["waist_span"], got["leg_length"]))
    print("  body height %.1f px, crown to shoulder %.1f px (jaw to crown %.1f px)"
          % (extra["body_height_px"], extra["crown_to_shoulder_px"], extra["jaw_to_crown_px"]))
    print("  hair, reported and NOT compared: head_width %.3f (%s px), head_height %.3f (%s px). "
          "The skull is not drawn in these masters, so these are hairstyle measures and a difference "
          "between two drawings is not drift."
          % (got["head_width"], extra["head_span_px"], got["head_height"], extra["crown_to_shoulder_px"]))
    if "waist_arms_span" in got:
        print("  waist at the same row, both columns: torso only %.3f (%s px), arms included %.3f (%s px)"
              % (got["waist_span"], extra["waist_span_px"], got["waist_arms_span"],
                 extra["waist_arms_span_px"]))
    else:
        print("  waist %.3f (%s px), torso only; no arms-included mark given for this row"
              % (got["waist_span"], extra["waist_span_px"]))
    print("  No master is called drifted or not-drifted from this tool. Checks that catch real defects "
          "measure the drawing against the reference picture, not against a ratio from another drawing.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
