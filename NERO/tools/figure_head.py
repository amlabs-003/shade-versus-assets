#!/usr/bin/env python3
"""The figure's own head box, and how much of it is ink.

The identity check needs one number that means the same thing on every frame of every row: how much
of the figure's head is covered, compared with the row's master. The first version of this anchored
the box on the ink bounding box, which works only while the weapon is tucked in behind the shoulder.
The moment a frame carries the axe forward, the bounding box widens by four hundred pixels, the box
lands on empty canvas, and the number collapses to near zero. That is a broken measurement, not a bad
head, and it would have read as a defect on every attack row in the library.

This anchors on the figure instead:

  sole     the lowest figure pixel near the body axis, because the feet stand on the axis and a
           dropped blade or a butt spike does not
  axis     the horizontal centre of the legs, taken above the sole
  crown    the topmost figure pixel in a narrow column on that axis, with the weapon excluded, so a
           hair spike counts and an axe head held beside the face does not
  box      head width and height as fractions of sole-to-crown, which is the figure's own scale, so
           the same number means the same thing on a walk frame and on a special attack with the axe
           a metre out

The weapon is found with head_box.find, the same finder the reference template and the weapon gate
use, and it is cut out of the mask before the crown is read and before the ink is counted.

Run:  python3 NERO/tools/figure_head.py <frame.png> [<reference.png>]
"""
import json
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import head_box

# fractions of the figure's own sole-to-crown height, measured off the IDLE master: its head box is
# 171 px wide and 154 px tall on a 901 px figure
HEAD_W = 0.190
HEAD_H = 0.171
AXIS_HALF = 0.13      # column half-width used to find the crown, in figure heights
CROWN_BAND = 0.03     # rows at the crown used to centre the box horizontally
SOLE_BAND = 0.25      # share of the ink height used to find the axis, above the sole
SOLE_HALF = 0.15


def _weapon(a):
    """The weapon head box, or None when the finder refuses."""
    try:
        r = head_box.find(a)
    except Exception:
        return None
    box = r.get("box")
    return None if not box else tuple(int(v) for v in box)


def _cut(mask, box):
    if box is None:
        return mask
    out = mask.copy()
    x0, y0, x1, y1 = box
    out[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = False
    return out


def overlap(b1, b2):
    """Intersection of two (x0, y0, x1, y1) boxes: (area, box or None)."""
    if not b1 or not b2:
        return 0, None
    x0 = max(b1[0], b2[0])
    y0 = max(b1[1], b2[1])
    x1 = min(b1[2], b2[2])
    y1 = min(b1[3], b2[3])
    if x1 < x0 or y1 < y0:
        return 0, None
    return int((x1 - x0 + 1) * (y1 - y0 + 1)), (x0, y0, x1, y1)


def weapon_boxes(a, family=None, passes=2):
    """Every weapon box on the frame, by re-running the one finder on what it did not take.

    head_box.find returns one box, which is right for a figure carrying one weapon. A paired family
    carries two, and cutting only the first leaves the second in whatever is measured next: on
    twin_fangs RUN the crown then landed on a raised dagger in six of eight frames. This asks the same
    finder again on the frame with the first weapon removed, so the second blade is found by the same
    rules on the same canonical grid. It stops as soon as the finder refuses, and it never invents a
    box the finder did not return.
    """
    import numpy as np
    boxes = []
    cur = a
    for _ in range(max(1, int(passes))):
        b = _weapon(cur)
        if not b:
            break
        boxes.append(tuple(int(v) for v in b))
        cur = cur.copy()
        cur[max(0, b[1]):b[3] + 1, max(0, b[0]):b[2] + 1] = 0
    return boxes


def find(a, weapon="auto"):
    """The figure's head box for one frame, its ink fraction, and the scale it was measured at.

    Returns dict(box, frac, fig_h, sole, crown, axis, weapon_box, excluded_px). `frac` is the share
    of the box that is figure ink, with the weapon cut out, so a head with the axe drawn over it reads
    as low rather than as covered.
    """
    mask = head_box._mask(a)
    if mask.sum() < 500:
        return dict(box=None, frac=None, reasons=["frame is nearly empty"])
    # weapon: "auto" keeps today's behaviour exactly (the one box head_box.find returns), None cuts
    # nothing, a box cuts that box, and a list of boxes cuts every one of them. A caller with a paired
    # family passes the whole set, because one box is not the weapon set on a figure carrying two.
    if weapon == "auto":
        wboxes = [_weapon(a)]
    elif weapon is None:
        wboxes = []
    elif isinstance(weapon, (list, tuple)) and len(weapon) and isinstance(weapon[0], (list, tuple)):
        wboxes = list(weapon)
    else:
        wboxes = [weapon]
    wboxes = [tuple(int(v) for v in b) for b in wboxes if b]
    wbox = None if not wboxes else (wboxes[0] if len(wboxes) == 1 else [list(b) for b in wboxes])
    body = mask
    for b in wboxes:
        body = _cut(body, b)
    if body.sum() < 500:
        return dict(box=None, frac=None, weapon_box=wbox, reasons=["nothing left after the weapon"])

    ys, xs = np.where(body)
    ink_top, ink_bottom = int(ys.min()), int(ys.max())
    # axis from the legs: the lowest quarter of the figure, away from any blade
    band_top = int(ink_bottom - SOLE_BAND * (ink_bottom - ink_top))
    bys, bxs = np.where(body[band_top:ink_bottom + 1])
    axis = float(bxs.mean()) if len(bxs) else float(xs.mean())

    # sole: the lowest ink within a column on the axis
    half = SOLE_HALF * (ink_bottom - ink_top)
    lo, hi = int(max(0, axis - half)), int(min(body.shape[1], axis + half + 1))
    col = body[:, lo:hi]
    rows = np.where(col.any(1))[0]
    if not len(rows):
        return dict(box=None, frac=None, weapon_box=wbox, reasons=["no figure on the body axis"])
    sole = int(rows.max())

    # crown: topmost ink in a narrow column, refined once the height is known
    fig_h = float(sole - ink_top)
    for _ in range(3):
        half = AXIS_HALF * fig_h
        lo, hi = int(max(0, axis - half)), int(min(body.shape[1], axis + half + 1))
        crows = np.where(body[:, lo:hi].any(1))[0]
        if not len(crows):
            break
        crown = int(crows.min())
        fig_h = float(sole - crown)

    band = body[crown:crown + max(2, int(CROWN_BAND * fig_h)), lo:hi]
    cys, cxs = np.where(band)
    cx = float(lo + cxs.mean()) if len(cxs) else axis

    # centre the box on the head mass, not on everything that reaches the crown row: a haft or an axe
    # head held beside the face puts ink in the crown band too, and a plain centroid slides the box off
    # the head. The head is a dense column mass, the haft is thin, so keep the columns that carry at
    # least a third of the densest column and take the run nearest the body axis.
    head_band = body[crown:crown + max(2, int(HEAD_H * fig_h))]
    col_px = head_band.sum(0)
    densest = int(col_px.max()) if col_px.size else 0
    cx = axis
    head_w = 0
    if densest >= 8:
        thr = 0.35 * densest
        on = col_px >= thr
        runs, start = [], None
        for i, v in enumerate(on):
            if v and start is None:
                start = i
            elif not v and start is not None:
                runs.append((start, i - 1))
                start = None
        if start is not None:
            runs.append((start, len(on) - 1))
        if runs:
            runs.sort(key=lambda r: 0 if r[0] <= axis <= r[1] else min(abs(r[0] - axis), abs(r[1] - axis)))
            r0, r1 = runs[0]
            cx = (r0 + r1) / 2.0
            head_w = r1 - r0 + 1

    bw = HEAD_W * fig_h
    bh = HEAD_H * fig_h
    box = (int(round(cx - bw / 2)), int(crown), int(round(cx + bw / 2)), int(round(crown + bh)))
    box = (max(0, box[0]), max(0, box[1]),
           min(body.shape[1] - 1, box[2]), min(body.shape[0] - 1, box[3]))
    frac = float(body[box[1]:box[3] + 1, box[0]:box[2] + 1].mean())
    return dict(box=box, frac=round(frac, 4), fig_h=int(round(fig_h)), sole=sole, crown=crown,
                axis=round(axis, 1), head_w=int(head_w),
                head_w_over_h=round(head_w / fig_h, 3) if fig_h else None,
                weapon_box=wbox,
                excluded_px=int((mask & ~body).sum()))


def measure(path, ref_path=None):
    """One frame against an optional reference frame, as the numbers the identity check reports."""
    from PIL import Image
    a = np.array(Image.open(path).convert("RGBA"))
    out = dict(frame=path)
    out.update({k: v for k, v in find(a).items() if k != "weapon_box"})
    if ref_path:
        b = np.array(Image.open(ref_path).convert("RGBA"))
        r = find(b)
        out["reference"] = ref_path
        out["reference_frac"] = r.get("frac")
        if out.get("frac") and r.get("frac"):
            out["ratio"] = round(out["frac"] / r["frac"], 3)
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    print(json.dumps(measure(argv[1], argv[2] if len(argv) > 2 else None), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
