#!/usr/bin/env python3
"""Proof for a continuous haft width: area over length along the haft's own axis.

The measure it replaces was 2 * median(distance transform), which only returns values at the transform's own steps: one
row read 14.5, 15.6, 8.5, 6.0, 10.0, 14.1, 14.0, 10.0 frame by frame, so near a 14.5 px master one step is about 14
percent against a 20 percent band. A gate with one and a half steps of resolution cannot tell a defect from an artefact.

Two proofs, because a continuous number is only useful if you know what moves it:

  1. ROTATION. A bar of known width rotated through 0 to 175 degrees must read its own width at every angle. The old
     measure was invariant too, but its invariance was bought with quantisation; this one has to be flat and continuous.
  2. CONTAMINATION. Area over length is sensitive to what the locator hands it: a sliver of guard at one end inflates the
     area without lengthening the bar, and a shaved end shortens the length. So the reading's tolerance is measured here
     rather than discovered on a row.

    python3 NERO/tools/haft_width_test.py
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw


def width_of(mask):
    """Area over length along the mask's own principal axis.

    The length is a 2nd-to-98th percentile span rather than min to max, so a few stray pixels at an end cannot stretch it
    and a rounded end cannot shorten it much. The area is the count, so the quotient is a mean width over that span.
    """
    ys, xs = np.where(mask)
    if len(xs) < 20:
        return None
    pts = np.stack([xs - xs.mean(), ys - ys.mean()], axis=1).astype(float)
    w, v = np.linalg.eigh(pts.T @ pts / len(pts))
    axis = v[:, int(np.argmax(w))]
    t = pts @ axis
    length = float(np.percentile(t, 98) - np.percentile(t, 2))
    if length <= 0:
        return None
    return float(len(xs)) / length


def bar(w=40, h=400, angle=0.0, canvas=700):
    """A bar of width w and length h, its long axis rotated by angle from the x axis."""
    im = Image.new("L", (canvas, canvas), 0)
    d = ImageDraw.Draw(im)
    cx = cy = canvas // 2
    a = np.radians(angle)
    ux, uy = np.cos(a), np.sin(a)
    px, py = -uy, ux
    hl, hw = h / 2.0, w / 2.0
    corners = [(cx + ux * sx * hl + px * sy * hw, cy + uy * sx * hl + py * sy * hw)
               for sx, sy in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
    d.polygon(corners, fill=255)
    return np.array(im) > 127


def width_mid(mask, frac=0.5):
    """The width over the middle span of the component's own axis, discarding the ends.

    Contamination enters at the ends - a guard at one, a pommel at the other - and the shave test above shows an end can be
    discarded without biasing a mean width, because area and length fall together. So this measures the middle and ignores
    what the locator may have attached there.
    """
    ys, xs = np.where(mask)
    if len(xs) < 40:
        return None
    pts = np.stack([xs - xs.mean(), ys - ys.mean()], axis=1).astype(float)
    w, v = np.linalg.eigh(pts.T @ pts / len(pts))
    axis = v[:, int(np.argmax(w))]
    t = pts @ axis
    lo, hi = np.percentile(t, 2), np.percentile(t, 98)
    a = lo + (hi - lo) * (0.5 - frac / 2.0)
    b = lo + (hi - lo) * (0.5 + frac / 2.0)
    sel = (t >= a) & (t <= b)
    if sel.sum() < 20 or b <= a:
        return None
    return float(sel.sum()) / (b - a)


def bar_with_ends(w=40, h=400, angle=0.0, guard=80, pommel=60, canvas=900):
    """A bar with a guard blob at one end and a pommel blob at the other: the case that broke the whole-component
    measure on a delivered row."""
    m = bar(w, h, angle, canvas)
    im = Image.fromarray((m * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    a = np.radians(angle)
    ux, uy = np.cos(a), np.sin(a)
    px, py = -uy, ux
    c = canvas // 2.0
    for s, sgn in ((guard, 1), (pommel, -1)):
        bx = c + ux * sgn * h / 2.0
        by = c + uy * sgn * h / 2.0
        corners = [(bx + ux * sx * s / 2 + px * sy * s / 2, by + uy * sx * s / 2 + py * sy * s / 2)
                   for sx, sy in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        d.polygon(corners, fill=255)
    return np.array(im) > 127


def bar_with_hand(w=40, h=300, angle=0.0, hand_r=34, canvas=900):
    """A bar of known width with a hand blob at its near end, laid along the grip axis for a given blade angle.

    The bar represents the hilt: station 0 is the hand, and the bar runs back along the grip. The hand blob is there
    because the profile has to be shown to separate the hand from the hilt, which is the whole reason the old selector
    could not: a fist is a big round thing and it won every largest-component contest against a thin grip.
    """
    im = Image.new("L", (canvas, canvas), 0)
    d = ImageDraw.Draw(im)
    c = canvas / 2.0
    r = np.radians(angle)
    blade = np.array([np.sin(r), np.cos(r)])
    grip = -blade
    perp = np.array([-grip[1], grip[0]])
    p0 = np.array([c, c])
    corners = [p0 + grip * sx * h + perp * sy * w / 2.0 for sx, sy in ((0, -1), (0, 1), (1, 1), (1, -1))]
    d.polygon([tuple(q) for q in corners], fill=255)
    d.ellipse([p0[0] - hand_r, p0[1] - hand_r, p0[0] + hand_r, p0[1] + hand_r], fill=255)
    return np.array(im) > 127, tuple(p0)


def profile_of(mask, hand, angle_deg, hi=160, step=4):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import head_box as HB
    a = np.zeros((mask.shape[0], mask.shape[1], 4), dtype=np.uint8)
    a[:, :, 3] = np.where(mask, 255, 0)
    return HB.grip_profile(a, hand, angle_deg, hi=hi, step=step)


def main():
    print("1. rotation: a 40 px bar must read 40 at every angle")
    vals = []
    for ang in range(0, 180, 5):
        m = bar(40, 400, ang)
        v = width_of(m)
        vals.append(v)
        if ang % 30 == 0:
            print("   %3d deg  %6.2f px" % (ang, v))
    vals = np.array(vals)
    print("   spread %.2f to %.2f px, %.2f percent of 40, across 36 angles"
          % (vals.min(), vals.max(), 100 * (vals.max() - vals.min()) / 40.0))

    print("\n2. a known width is read as itself")
    for w in (8, 12, 20, 40, 64):
        print("   %3d px bar reads %6.2f px" % (w, width_of(bar(w, 400, 23))))

    # the bar is long along +x: its ends are the left and right edges, so a blob at an end widens it there and a shave
    # at the other end shortens the span the width is averaged over
    def with_blob(s):
        m = bar(40, 400, 0)
        im = Image.fromarray((m * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        ys, xs = np.where(m)
        right = xs.max()
        y0 = int(np.median(ys)) - s // 2
        d.rectangle([right, y0, right + s, y0 + s], fill=255)
        return np.array(im) > 127

    def shaved(cut):
        m = bar(40, 400, 0)
        ys, xs = np.where(m)
        left = xs.min()
        m2 = m.copy()
        m2[:, left:left + cut] = False
        return m2

    print("\n3. contamination: a guard blob at one end, growing")
    base = width_of(bar(40, 400, 0))
    for s in (5, 10, 20, 30, 40, 60, 80, 120):
        v = width_of(with_blob(s))
        print("   blob %3d px  reads %6.2f px  (%+5.1f percent)" % (s, v, 100 * (v - base) / base))

    print("\n4. contamination: the far end shaved back")
    for cut in (5, 10, 20, 40, 80, 160):
        v = width_of(shaved(cut))
        print("   %3d px shaved reads %6.2f px  (%+5.1f percent)" % (cut, v, 100 * (v - base) / base))

    print("\n5. the tolerance, stated: how much contamination moves the reading five percent")
    for s in range(1, 120):
        v = width_of(with_blob(s))
        if v is not None and abs(v - base) / base >= 0.05:
            print("   a square blob of %d px at one end moves it 5 percent (%.1f percent of the bar's length)"
                  % (s, 100.0 * s / 400.0))
            break
    reached = False
    for cut in range(1, 200):
        v = width_of(shaved(cut))
        if v is not None and abs(v - base) / base >= 0.05:
            print("   shaving %d px off the far end moves it 5 percent (%.1f percent of the bar's length)"
                  % (cut, 100.0 * cut / 400.0))
            reached = True
            break
    if not reached:
        print("   shaving an end never moves it 5 percent, up to 199 px of a 400 px bar: area and length fall "
              "together, so trimming an end does not bias a mean width")
    print("\n6. a haft with a guard blob and a pommel blob at its ends, rotated")
    print("   the whole-component measure should swing; the middle span should not")
    whole, mid = [], []
    for ang in range(0, 180, 15):
        m = bar_with_ends(40, 400, ang, 80, 60)
        whole.append(width_of(m))
        mid.append(width_mid(m))
        print("   %3d deg   whole %6.2f   middle span %6.2f" % (ang, whole[-1], mid[-1]))
    whole = np.array(whole); mid = np.array(mid)
    print("   whole-component spread %.2f to %.2f px (%.1f percent of 40)"
          % (whole.min(), whole.max(), 100 * (whole.max() - whole.min()) / 40.0))
    print("   middle-span spread    %.2f to %.2f px (%.1f percent of 40)"
          % (mid.min(), mid.max(), 100 * (mid.max() - mid.min()) / 40.0))
    print("\n7. the grip profile on a synthetic hilt: a 40 px bar with a 34 px hand blob at station 0")
    for ang in (0, 45, 90, 135):
        m, hand = bar_with_hand(40, 300, ang)
        pr = profile_of(m, hand, ang)
        beyond = [w for st, w in pr if st >= 80 and w is not None]
        near = [w for st, w in pr if st <= 20 and w is not None]
        print("   %3d deg  near the hand %s  beyond 80 px %s"
              % (ang, "%.0f" % np.median(near) if near else "-", "%.0f to %.0f" % (min(beyond), max(beyond)) if beyond else "-"))
    print("   the hand reads wide near station 0 and the hilt reads its own 40 px from about station 80 out")

    print("\n8. the profile across angles, taken beyond the hand: it must be the bar's width at every angle")
    vals = []
    for ang in range(0, 180, 15):
        m, hand = bar_with_hand(40, 300, ang)
        pr = profile_of(m, hand, ang)
        beyond = [w for st, w in pr if 80 <= st <= 160 and w is not None]
        if beyond:
            vals.append(float(np.median(beyond)))
            print("   %3d deg  %.2f px" % (ang, vals[-1]))
    vals = np.array(vals)
    print("   spread %.2f to %.2f px, %.1f percent of 40" % (vals.min(), vals.max(), 100 * (vals.max() - vals.min()) / 40.0))
    section9()
    return 0


# ---------------------------------------------------------------- 9. alpha-weighted width on sub-pixel bars
SS = 8


def aa_bar(w, h, angle_deg=0.0, off=(0.0, 0.0), N=400, plateau=1.0, hot=False):
    """A bar of true width w, drawn at eight times resolution and box-filtered, so its edges carry real alpha."""
    big = np.zeros((N * SS, N * SS), float)
    r = np.radians(angle_deg)
    grip = np.array([-np.sin(r), -np.cos(r)])
    perp = np.array([-grip[1], grip[0]])
    c0 = np.array([N * SS / 2.0, N * SS / 2.0]) + np.array(off) * SS
    ys, xs = np.mgrid[0:N * SS, 0:N * SS]
    rel = np.stack([xs - c0[0], ys - c0[1]], -1)
    big[(np.abs(rel @ grip) <= h * SS / 2.0) & (np.abs(rel @ perp) <= w * SS / 2.0)] = 1.0
    small = big.reshape(N, SS, N, SS).mean((1, 3)) * plateau
    if hot:
        small[N // 2, int(round(N / 2.0 + w / 2.0 - 0.5))] = 1.0
    a = np.zeros((N, N, 4), np.uint8)
    a[:, :, 3] = np.clip(small * 255, 0, 255).astype(np.uint8)
    return a, np.array([N / 2.0, N / 2.0])


def section9():
    """The alpha-weighted width as full width at half maximum, and the three invariances that define it."""
    import head_box as HB
    print("9. the alpha-weighted width as full width at half maximum")
    worst = 0.0
    for w in (40.0, 40.4, 40.8, 41.2):
        for off in ((0.0, 0.0), (0.5, 0.0), (0.25, 0.25), (0.0, 0.5)):
            a, hand = aa_bar(w, 300, 0.0, off)
            pr = [v for s, v in HB.grip_profile_alpha(a, hand, 0.0, lo=60, hi=140, step=4) if v is not None]
            m = float(np.median(pr))
            worst = max(worst, abs(m - w))
            print("   width %4.1f offset (%3.1f,%3.1f) -> %8.3f  error %+6.3f" % (w, off[0], off[1], m, m - w))
    print("   worst error %.3f px on a 40 px bar, %.2f percent" % (worst, 100 * worst / 40.0))

    print("   the three invariances: the same bar at a different brightness, and with one hot pixel at an edge")
    base = None
    for pl, hot, label in ((1.0, False, "plateau 1.00, no hot pixel"),
                           (0.7, False, "plateau 0.70, no hot pixel"),
                           (0.7, True, "plateau 0.70, one pixel at 1.00"),
                           (1.0, True, "plateau 1.00, one pixel at 1.00")):
        a, hand = aa_bar(40.4, 300, 0.0, (0.5, 0.0), plateau=pl, hot=hot)
        pr = [v for s, v in HB.grip_profile_alpha(a, hand, 0.0, lo=60, hi=140, step=4) if v is not None]
        m = float(np.median(pr))
        if base is None:
            base = m
        print("   %-34s -> %8.3f  drift from the first %+6.3f" % (label, m, m - base))
        assert abs(m - base) < 0.05, "the width moved with the drawing's brightness or a hot pixel"
    print("   the width does not depend on the plateau or on a single hot pixel, because the threshold scales with")
    print("   the median and the median ignores the hot pixel")
    return worst


if __name__ == "__main__":
    raise SystemExit(main())
