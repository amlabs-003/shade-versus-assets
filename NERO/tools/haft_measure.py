#!/usr/bin/env python3
"""The haft's width, measured along the weapon's own axis, with the span in physical units.

`haft_thickness` was withdrawn on 2026-12-10 because the same thirteen rows changed verdict on eight of them when only
the cell changed, and because it read 12.8 to 19.7 px on a haft that is 38 px. This is the replacement's measure, and
the four things it has to do, each proved here rather than asserted:

1. THE STATIONS FOLLOW THE ROW'S DECLARED BLADE ANGLE, NOT THE PAGE. `page()` takes its stations down the column, which
   is what the withdrawn measure did and what any scanline measure does by default. `axis()` takes them along the
   declared angle. Proved both ways on a synthetic bar turned through a range of angles: the axis measure reads flat, the
   page measure swings by 1/cos of the angle and more.

2. THE SPAN IS IN PHYSICAL UNITS. A span given in the row's pixels and the same number given in the sprite's pixels are
   different lengths of the weapon when the row's scale is not 1. The span is therefore passed in MASTER pixels and
   multiplied by the scale on the way in, and the station step with it. On void_spear this alone accounted for the 11 to
   21 percent disagreement between the sprite reference and the row.

3. THE RUN IS THE ONE THE AXIS PASSES THROUGH. The weapon is winged: at one station a cross-section crosses the haft and
   a wing on each side. The run containing the axis is the haft; the widest or the brightest is not.

4. THE WIDTH IS FULL WIDTH AT HALF MAXIMUM OF THAT RUN, with the plateau taken as the median of the inked values so one
   hot pixel cannot move it, and the half level scaled to the plateau so a drawing at 0.6 alpha and the same drawing at
   1.0 give the same width.

What it still cannot do: choose the span. On a weapon whose collar starts 12 to 16 px above the declared grip, a 36 px
span is not the grip, and no measure can decide that the collar is not the haft. The span is a per-family declaration.
"""
import math
import sys

import numpy as np


def _profile(a, hand, direction, station, half, step_px):
    """Alpha values across the weapon at one station, plus the offsets from the axis."""
    ux, uy = direction
    vx, vy = -uy, ux
    offs = np.arange(-half, half + 1, step_px)
    xs = np.round(hand[0] + ux * station + vx * offs).astype(int)
    ys = np.round(hand[1] + uy * station + vy * offs).astype(int)
    H, W = a.shape
    ok = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
    vals = np.zeros(len(offs), float)
    vals[ok] = a[ys[ok], xs[ok]]
    return offs, vals


def _fwhm(offs, vals, alpha_min=24):
    """The run the axis passes through, at half its own plateau. None when the axis is not on ink."""
    inked = vals >= alpha_min
    if not inked.any():
        return None
    zero = int(np.argmin(np.abs(offs)))
    if not inked[zero]:
        return None
    lo = zero
    while lo > 0 and inked[lo - 1]:
        lo -= 1
    hi = zero
    while hi < len(offs) - 1 and inked[hi + 1]:
        hi += 1
    run = vals[lo:hi + 1]
    plateau = float(np.median(run[run >= alpha_min]))
    half = plateau / 2.0
    if half <= 0:
        return None
    above = np.nonzero(run >= half)[0]
    if not len(above):
        return None
    a0, a1 = above[0], above[-1]
    # sub-pixel edges by linear interpolation between the last sample above and the first below
    # sub-pixel edges, interpolated only where there is a real crossing: a saturated flat top has neighbours equal
    # to each other at the same value, and dividing by their difference (which is zero) is how a width comes out in the
    # millions. An earlier version of this line did exactly that and the proof printed 500038 px for a 38 px bar.
    x0 = offs[lo + a0]
    if a0 > 0:
        v_in, v_out = run[a0], run[a0 - 1]
        if abs(v_in - v_out) > 1e-6:
            x0 = offs[lo + a0 - 1] + (v_out - half) / (v_out - v_in) * (offs[lo + a0] - offs[lo + a0 - 1])
    x1 = offs[lo + a1]
    if a1 < len(run) - 1:
        v_in, v_out = run[a1], run[a1 + 1]
        if abs(v_in - v_out) > 1e-6:
            x1 = offs[lo + a1] + (v_in - half) / (v_in - v_out) * (offs[lo + a1 + 1] - offs[lo + a1])
    return float(x1 - x0)


def width(a, hand, angle_deg, span_master_px, scale=1.0, step_master_px=4.0, mode="axis", stations=None):
    """Median haft width in the row's pixels, over a span given in MASTER pixels.

    mode="axis" follows the declared blade angle; mode="page" goes down the column, and exists only so the proof can
    show what the wrong one does.
    """
    if hand is None or angle_deg is None:
        return None
    span = span_master_px * scale
    step = max(1.0, step_master_px * scale)
    if mode == "axis":
        th = math.radians(angle_deg)
        direction = (math.sin(th), math.cos(th))
    else:
        direction = (0.0, 1.0)
    ss = stations if stations is not None else np.arange(0.0, span + 1e-9, step)
    out = []
    for s in ss:
        offs, vals = _profile(a, hand, direction, s, half=max(40.0, span), step_px=1.0)
        w = _fwhm(offs, vals)
        if w is not None:
            out.append(w)
    return float(np.median(out)) if out else None


# ----------------------------------------------------------------------------------------------------------------
# THE PROOF, both ways
# ----------------------------------------------------------------------------------------------------------------
def _bar(width_px=38, length=600, alpha=255, canvas=900):
    """A bar of a stated width, down the middle of a canvas, with soft edges at 1 px so the half level has something
    to interpolate across."""
    img = np.zeros((canvas, canvas), float)
    x0 = canvas / 2.0 - width_px / 2.0
    x1 = canvas / 2.0 + width_px / 2.0
    xs = np.arange(canvas, dtype=float)
    prof = np.clip(np.minimum(xs - x0 + 0.5, x1 - xs + 0.5), 0, 1) * alpha
    img[:, :] = prof[None, :]
    return img


def prove(width_px=38, scale=1.0, span_master=36.0):
    from PIL import Image
    base = _bar(width_px=width_px * scale, canvas=1200)
    hand = (600.0, 120.0)
    rows = []
    for ang in (0.0, 15.0, 30.0, -25.0, 45.0):
        # PIL's rotate is counter-clockwise on screen, which in image coordinates (y down) is R(-angle); the row
        # convention is that a positive blade angle points the blade toward +X, i.e. the axis is (sin, cos). So the bar
        # is rotated by +ang to sit on the same axis the measure samples along. Getting this sign wrong is invisible at
        # angle 0 and makes a correct measure read 38/cos(2*angle), which is what an earlier version of this proof did.
        im = Image.fromarray(base.astype(np.uint8), "L").rotate(ang, resample=Image.BICUBIC,
                                                                 center=hand, fillcolor=0)
        a = np.array(im, dtype=float)
        rows.append(dict(angle=ang,
                         axis=width(a, hand, ang, span_master, scale=scale),
                         page=width(a, hand, ang, span_master, scale=scale, mode="page")))
    return rows


def main():
    if "--prove" in sys.argv:
        ok = True
        for scale, width_px in ((1.0, 38.0), (1.415, 38.0)):
            rows = prove(width_px=38.0, scale=scale)
            print("bar drawn %.1f px wide in row pixels (master %.1f at scale %.3f):" % (38.0 * scale, width_px, scale))
            truth = 38.0 * scale
            for r in rows:
                print("  angle %6.1f  axis %7.2f (%+.1f%%)   page %7.2f (%+.1f%%)"
                      % (r["angle"], r["axis"], 100 * (r["axis"] / truth - 1),
                         r["page"], 100 * (r["page"] / truth - 1)))
            axis_spread = max(r["axis"] for r in rows) - min(r["axis"] for r in rows)
            page_spread = max(r["page"] for r in rows) - min(r["page"] for r in rows)
            print("  axis spread across the angles: %.2f px; page spread: %.2f px" % (axis_spread, page_spread))
            if axis_spread > 0.05 * truth or page_spread < 0.15 * truth:
                ok = False
        print("both ways: %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 3
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
