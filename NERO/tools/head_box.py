#!/usr/bin/env python3
"""Find the weapon head in a NERO frame, as a box that holds the head and nothing of the body.

Used by the composite reference template (the bottom half is this box) and by the weapon gate (the
head is compared inside it). The box is found from the frame itself, never from a fixed crop, because
every row puts the head somewhere else.

Method: locate the weapon's glow, the brightest saturated region, on the weapon side of the body,
then expand that seed to the whole head silhouette inside it. Refuse when the result reaches the
shoulder or the pauldron, because a reference that shows shoulder spikes beside the head invites
spikes on the head.
"""
import numpy as np

ALPHA_MIN = 24
BODY_X = 512
BASELINE = 968
SHOULDER_Y = BASELINE - 740
CELL = 16
TORSO_HALF = 105
SPIKE_X0 = BODY_X - 100
BLADE_R = 0.35
COMPACT_R = 0.28
OUTBOARD_X = 130


def _mask(a):
    """The figure. Alpha when the frame carries real transparency, otherwise everything that is not
    the white ground, because generated frames come back opaque on white."""
    alpha = a[:, :, 3]
    if (alpha < ALPHA_MIN).mean() > 0.02:
        return alpha >= ALPHA_MIN
    rgb = a[:, :, :3].astype(int)
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    return (mx < 242) | ((mx - mn) > 26)


def _body_centre(mask):
    ys, xs = np.where(mask)
    core = (np.abs(xs - BODY_X) < 90) & (ys > BASELINE - 520) & (ys < BASELINE - 120)
    if core.sum() < 200:
        return float(BODY_X), float(BASELINE - 350)
    return float(xs[core].mean()), float(ys[core].mean())


def find(a, prefer="compact", anim=None, radius=None):
    """Return the head box for one RGBA frame, and refuse when the head is not where it belongs.

    compact, rest pose (anim IDLE): the head is the mass outboard of the shoulder spikes and above
    the shoulder line. That region is defined by the body's own geometry, not by colour: the plate
    carries red rim light and gold fracture lines that look exactly like a weapon's glow, so colour
    cannot separate head from body.

    compact, other animations, and long blades: the head is found from the weapon's own far end.
    The tip is the silhouette point farthest from the body core, above the hip line, and the head is
    what surrounds it. A long blade or a spear held at the side has nothing in a fixed quadrant, and
    in an attack the head legitimately travels low, so a fixed shoulder rule would fail real frames.

    Refusals, each naming what it saw:
      - no silhouette in the region
      - in a rest pose, the head's centroid sits inside the torso column, so the weapon is drawn
        over the body
      - in a rest pose, the head's centroid sits below the shoulder line, so the head is carried,
        not rested
      - too little silhouette in the region to be a head at all
      - the box is wider than 45 percent of the canvas, which no head is
    """
    mask = _mask(a)
    if mask.sum() < 500:
        return dict(box=None, method="none", reasons=["frame is nearly empty"], touches_body=True)
    cx, cy = _body_centre(mask)
    ys_all, xs_all = np.where(mask)
    rest = prefer == "compact" and (anim in (None, "IDLE"))
    tip = None

    if rest:
        keep = (xs_all < SPIKE_X0) & (ys_all < SHOULDER_Y + 60)
        xs, ys = xs_all[keep], ys_all[keep]
        method = "outboard-quadrant"
        if len(xs) < 200:
            return dict(box=None, method=method,
                        reasons=["no silhouette outboard of the shoulder spikes and above the "
                                 "shoulder line"], touches_body=True)
    else:
        fig_h = max(1, int(ys_all.max()) - int(ys_all.min()))
        dist = ((xs_all - cx) ** 2 + (ys_all - cy) ** 2) ** 0.5
        # above the hip line first: a torn skirt or a shin spike can stick out farther than a blade
        # and would drag the box onto the body
        cand = ys_all < BASELINE - 460
        # and outboard of the character's own head: a hair spike is farther from the body core than
        # a blade held close, and picking it would put the box on the hair
        outboard = cand & (np.abs(xs_all - BODY_X) > OUTBOARD_X)
        if int(outboard.sum()) >= 200:
            cand = outboard
        if int(cand.sum()) < 200:
            cand = np.ones(len(xs_all), dtype=bool)
        far = int(np.argmax(np.where(cand, dist, -1.0)))
        tip = (float(xs_all[far]), float(ys_all[far]))
        # a radius given by the caller is a row constant taken from the master, so every frame is
        # measured through a window of the same physical size and the areas are comparable
        R = float(radius) if radius else (BLADE_R if prefer == "blade" else COMPACT_R) * fig_h
        keep = ((xs_all - tip[0]) ** 2 + (ys_all - tip[1]) ** 2) <= R * R
        xs, ys = xs_all[keep], ys_all[keep]
        method = "blade-tip" if prefer == "blade" else "head-tip"
        if len(xs) < 200:
            return dict(box=None, method=method, tip=tuple(int(v) for v in tip),
                        reasons=[f"no silhouette within {R:.0f} px of the farthest point "
                                 f"{tuple(int(v) for v in tip)}"], touches_body=True)

    bx0, bx1 = int(xs.min()), int(xs.max())
    by0, by1 = int(ys.min()), int(ys.max())
    hx, hy = float(xs.mean()), float(ys.mean())
    reasons = []
    if rest:
        if abs(hx - BODY_X) < TORSO_HALF:
            reasons.append(f"head centroid x={hx:.0f} is inside the torso column "
                           f"{BODY_X - TORSO_HALF}..{BODY_X + TORSO_HALF}, so the weapon is drawn "
                           f"over the body")
        if hy > SHOULDER_Y:
            reasons.append(f"head centroid y={hy:.0f} is below the shoulder line y={SHOULDER_Y}, "
                           f"so the head is carried, not rested")
    if len(xs) < 1500:
        reasons.append(f"only {len(xs)} px in the head region, too little to be a head")
    if (bx1 - bx0 + 1) > 0.45 * mask.shape[1]:
        reasons.append(f"box is {bx1 - bx0 + 1} px wide, over 45 percent of the canvas")
    return dict(box=(bx0, by0, bx1, by1), method=method, head_centre=(hx, hy),
                body_centre=(cx, cy), tip=None if tip is None else tuple(int(v) for v in tip),
                area=int(mask[by0:by1 + 1, bx0:bx1 + 1].sum()),
                radius=(float(radius) if (radius and not rest) else None),
                touches_body=bool(reasons), reasons=reasons)
