#!/usr/bin/env python3
"""Does every frame of a row turn the same rigid weapon about the same point?

The question, in the words it was asked in: if the pivot is right the shaft stays a straight line in every frame and
only its angle changes; if it is wrong the shaft translates. A translated shaft is invisible to a length measure and
obvious in a strip, so it needs a number that reports what the eye sees.

WHAT THIS MEASURES. Take the alpha-weighted centroid of one frame, express it relative to that frame's hand point,
turn it back by that frame's own angle, and divide by that frame's own scale. The result is where the sprite's mass
sits in the WEAPON's frame of reference. If every frame is the same sprite turned rigidly about the hand, that point
is identical in every frame, whatever the angle. A frame composed about a different pivot moves it, by exactly the
pivot error. `spread_px` is the worst departure from the row's median, in master pixels.

WHAT IT CANNOT DO. This cannot tell whether the DECLARED grip sits on the shaft's axis: a rigid transform about a
point 5 px beside the axis still moves the sprite rigidly, so every frame agrees with every other and the spread is
zero. That question is measured on the master instead, where the axis is visible (see the family's grip declaration
and `axis_measurement`), and this measure's job is the other half: that the composition really did use the declared
point and nothing else.

PROVED BOTH WAYS before use (`--prove`): one synthetic sprite placed about its declared grip at four angles must read
zero spread, and the same row with one frame placed about a pivot 6 px off the grip must read 6.
"""
import json
import math
import os
import sys

import numpy as np

ALPHA_MIN = 24


def _rot(th):
    c, s = math.cos(th), math.sin(th)
    return lambda dx, dy: (c * dx - s * dy, s * dx + c * dy)


def centroid_in_weapon_frame(rgba, hand, angle_deg, scale):
    """Where the sprite's alpha-weighted centroid sits in the WEAPON's own frame: relative to the hand, turned back by
    the frame's own angle, and divided by the frame's own scale. If every frame of a row is the same sprite turned
    rigidly about the hand, this point is identical in every frame; a frame placed about a different pivot moves it."""
    a = rgba[:, :, 3].astype(float)
    m = a >= ALPHA_MIN
    if not m.any():
        return None
    w = a[m]
    ys, xs = np.nonzero(m)
    cx = float((xs * w).sum() / w.sum())
    cy = float((ys * w).sum() / w.sum())
    R = _rot(math.radians(angle_deg))
    u, v = R(cx - hand[0], cy - hand[1])
    return (u / scale, v / scale)


def row_rigidity(frames, prov, scale):
    """The row as one rigid object: each frame's centroid in the weapon's frame, and the worst departure from the
    row's median. `spread_px` is the translation the eye would see as the shaft sliding across the row."""
    pts = []
    for f, pf in zip(frames, prov):
        p = centroid_in_weapon_frame(f, pf["hand"], pf["blade_angle_deg"], scale)
        pts.append(None if p is None else (pf["i"], p[0], p[1]))
    good = [p for p in pts if p]
    if len(good) < 2:
        return dict(ok=False, why="%d usable frames" % len(good))
    mu = np.median([[p[1], p[2]] for p in good], axis=0)
    dev = [math.hypot(p[1] - mu[0], p[2] - mu[1]) for p in good]
    k = int(np.argmax(dev))
    return dict(ok=True, frames=len(good), spread_px=round(float(max(dev)), 2),
                worst_frame=good[k][0], median_uv=[round(float(mu[0]), 2), round(float(mu[1]), 2)],
                per_frame=[dict(i=p[0], u=round(p[1], 2), v=round(p[2], 2),
                                dev_px=round(d, 2)) for p, d in zip(good, dev)])


def _scatter(sprite_mask, hand, angle_deg, grip, n=400):
    """Place the sprite by the module's own forward map, written out here in numpy so the proof does not depend on any
    image library's rotation convention: p_out = hand + R(-angle) * (p_in - grip)."""
    ys, xs = np.nonzero(sprite_mask)
    th = math.radians(angle_deg)
    c, s = math.cos(th), math.sin(th)
    px, py = xs - grip[0], ys - grip[1]
    ox = hand[0] + (c * px + s * py)          # R(-th) = [[c, s], [-s, c]]
    oy = hand[1] + (-s * px + c * py)
    out = np.zeros((n, n), np.uint8)
    oy = np.round(oy).astype(int)
    ox = np.round(ox).astype(int)
    ok = (ox >= 0) & (ox < n) & (oy >= 0) & (oy < n)
    out[oy[ok], ox[ok]] = 255
    return out


def synthetic():
    """The proof, both ways. One sprite, four angles. Placed about its declared grip, every frame's centroid in the
    weapon's frame must agree. With one frame placed about a point 6 px off that grip, that frame must move by 6."""
    spr = np.zeros((400, 400), bool)
    spr[60:340, 185:215] = True
    spr[60:100, 100:300] = True                    # a crossbar, so the centroid is not on the bar's axis
    grip = (200.0, 200.0)
    out = []
    for off in (0.0, 6.0):
        frames, prov = [], []
        for i, ang in enumerate((0.0, 11.0, -17.0, 23.0)):
            g = (grip[0] + (off if i == 2 else 0.0), grip[1])   # only frame 3 is placed about the wrong pivot
            rgba = np.zeros((400, 400, 4), np.uint8)
            rgba[:, :, 3] = _scatter(spr, grip, ang, g)
            frames.append(rgba)
            prov.append(dict(i=i + 1, hand=[grip[0], grip[1]], blade_angle_deg=ang))
        r = row_rigidity(frames, prov, 1.0)
        out.append(dict(offset_px=off, **r))
    return out


def main():
    if "--prove" in sys.argv:
        rows = synthetic()
        bad = 0
        for r in rows:
            print("one frame placed about a pivot %4.1f px off the grip: spread %.2f px at frame %d"
                  % (r["offset_px"], r["spread_px"], r["worst_frame"]))
            if r["offset_px"] == 0.0 and r["spread_px"] > 0.6:
                bad += 1
            if r["offset_px"] == 6.0 and not (4.5 <= r["spread_px"] <= 7.5):
                bad += 1
        print("both ways: %s" % ("PASS" if not bad else "FAIL"))
        return 0 if not bad else 3
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    root = sys.argv[1]
    fam = sys.argv[2] if len(sys.argv) > 2 else "void_spear"
    d = os.path.join(root, "NERO/weapons", fam, "rows")
    from PIL import Image
    allrows, worst = {}, 0.0
    for name in sorted(os.listdir(d)):
        if not name.endswith(".png"):
            continue
        anim = name[len("row_"):-4]
        prov = json.load(open(os.path.join(d, name[:-4] + ".provenance.json")))
        scale = prov["transform"]["scale"]
        cw, ch = prov["cell_w"], prov["cell_h"]
        im = Image.open(os.path.join(d, name))
        n = im.width // cw
        frames = [np.array(im.crop((i * cw, 0, (i + 1) * cw, ch))) for i in range(n)]
        r = row_rigidity(frames, prov["per_frame"], scale)
        allrows[anim] = r
        worst = max(worst, r.get("spread_px", 0))
        print("%-15s %2d frames  centroid spread %5.2f px (frame %s)" % (anim, r["frames"], r["spread_px"],
                                                                         r["worst_frame"]))
    json.dump(allrows, open(os.path.join(d, "row_rigidity.json"), "w"), indent=1)
    print("worst spread across the family: %.2f px" % worst)
    print("wrote", os.path.join(d, "row_rigidity.json"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
