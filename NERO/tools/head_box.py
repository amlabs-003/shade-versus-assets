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
from scipy import ndimage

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
# the haft is the thin structure between the head and the hand: a pixel is haft-thin when its
# distance to the background is at most this
# THESE THREE ARE PIXEL LENGTHS OF A DRAWING, NOT OF A FRAME, and they were being used as if every row were at 1:1.
# At 1.415:1 a real haft's half-width is 19 px, so HAFT_HALF_MAX = 16 would have selected everything EXCEPT the haft and
# reported a correct drawing as a defect; and the two pixel-count floors scale with the SQUARE of the scale, so at 1.415
# they sit a factor of two low, which makes the gate looser exactly where the art is bigger. Each is therefore stated in
# MASTER pixels and multiplied by the row's own scale at the point of use. A caller that does not know the scale gets the
# 1:1 value and should pass one: the row's scale is in its provenance.
HAFT_HALF_MAX = 16          # master px: half-width of a haft, so 32 px across at 1:1
HAFT_MIN_PX = 150           # master px^2: below this the thin structure is a fragment, not a haft


def haft_half_max(scale=1.0):
    """The thin-structure half-width threshold for a row at this scale, in row pixels."""
    return HAFT_HALF_MAX * float(scale)


def haft_min_px(scale=1.0):
    """The minimum pixel count for a haft at this scale. An area, so the scale enters squared."""
    return HAFT_MIN_PX * float(scale) ** 2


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


def grip_profile(a, hand, angle_deg, lo=0, hi=160, step=4, half=80, mask=None):
    """Run lengths of the mask across the grip axis, station by station from the hand.

    This is the replacement for measuring a "thin component": nothing is selected by a thickness threshold, nothing is
    labelled, and no distance transform is involved. The axis is the row's own declared blade angle, the origin is the
    row's own hand point, and the reading at each station is the longest unbroken run of ink across the axis there.

    Station 0 is the hand and positive stations run back along the grip, away from the blade, because the hilt is on the
    far side of the hand from the blade. The profile is the instrument: what counts as the haft is then a question about
    which stations belong to it, and that is answered from the weapon's own geometry rather than from a global threshold.

    Proved in NERO/tools/haft_width_test.py on a synthetic bar of known width with a hand blob at station 0, rotated
    through a range of angles.
    """
    mask = _mask(a) if mask is None else mask
    r = np.radians(angle_deg)
    blade = np.array([np.sin(r), np.cos(r)], dtype=float)   # 0 is straight down, positive toward +X
    grip = -blade
    perp = np.array([-grip[1], grip[0]])
    ys, xs = np.where(mask)
    if len(xs) < 20:
        return []
    rel = np.stack([xs, ys], axis=1).astype(float) - np.array(hand, dtype=float)
    along = rel @ grip
    across = rel @ perp
    out = []
    for s in range(lo, hi, step):
        sel = (np.abs(along - s) <= step / 2.0) & (np.abs(across) <= half)
        if int(sel.sum()) < 3:
            out.append((s, None))
            continue
        # Occupancy across the axis, one bin per pixel position, then the longest unbroken run of occupied bins.
        # Counting sorted pixels instead would count every row of the band as its own pixel, so a 40 px wide structure
        # read as 205 on a five-row band - a run length is a span, not a count.
        bins = np.unique(np.round(across[sel]).astype(int))
        best = run = 1
        for i in range(1, len(bins)):
            if bins[i] - bins[i - 1] <= 1:
                run += 1
            else:
                if run > best:
                    best = run
                run = 1
        out.append((s, float(max(best, run))))
    return out


def grip_profile_alpha(a, hand, angle_deg, lo=0, hi=160, step=4, half=80):
    """Width across the grip axis, station by station, as FULL WIDTH AT HALF MAXIMUM of the alpha cross-section.

    A soft edge has no single pixel that is "the edge", so the width of a soft-edged structure is conventionally taken
    at half its plateau. That definition is chosen for a stated reason rather than tuned: the plateau is the median of
    the inked values, which one hot pixel cannot move, and the half-height threshold scales with the plateau, so a
    drawing at 0.9 alpha and the same drawing at 0.6 alpha give the same width. The crossings are interpolated linearly
    between the pixel either side of each one, which is what makes the answer continuous rather than a pixel count.

    The occupancy count has a one-pixel resolution across the axis however finely the stations are spaced, and its
    answer moves with where the structure falls between pixel centres; a peak divisor under-reads whenever the interior
    plateaus below 1.0 or one edge pixel is hotter than the interior. Returns [(station, width or None), ...].
    """
    mask = _mask(a)
    if a.ndim == 3 and a.shape[2] == 4 and int(a[:, :, 3].max()) > 0:
        alpha = a[:, :, 3].astype(float) / 255.0
    else:
        alpha = mask.astype(float)
    alpha = np.where(mask, alpha, 0.0)
    blade = np.array([np.sin(np.radians(float(angle_deg))), np.cos(np.radians(float(angle_deg)))])
    grip = -blade
    perp = np.array([-grip[1], grip[0]])
    p0 = np.array(hand, float)
    H, W = alpha.shape
    ts = np.arange(-half, half + 0.5, 1.0)
    out = []
    for s in range(lo, hi + 1, step):
        c = p0 + grip * s
        xs = np.rint(c[0] + perp[0] * ts).astype(int)
        ys = np.rint(c[1] + perp[1] * ts).astype(int)
        ok = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
        if not ok.any():
            out.append((s, None))
            continue
        v = np.zeros(len(ts))
        v[ok] = alpha[ys[ok], xs[ok]]
        inked = v[v > 0]
        if len(inked) < 3:
            out.append((s, None))
            continue
        # THE HAFT IS THE STRUCTURE THE AXIS PASSES THROUGH, not the brightest thing on the line. The weapon is winged:
        # at a single station the cross-section crosses three separate solid runs - the haft in the middle and a wing on
        # each side, each 12 to 20 px wide and each at 0.9 alpha. Selecting by maximum picks whichever run happens to be
        # brightest, which is how a wing becomes the haft. The run containing the axis (ts = 0) is the one the grip
        # passes through, and it is the only one of the three that is the haft by construction.
        axis_i = int(np.argmin(np.abs(ts)))
        k = axis_i
        if v[k] <= 0:
            nz = np.where(v > 0)[0]
            if not len(nz):
                out.append((s, None))
                continue
            k = int(nz[np.argmin(np.abs(nz - axis_i))])
        lo_i = k
        while lo_i > 0 and v[lo_i - 1] > 0:
            lo_i -= 1
        hi_i = k
        while hi_i < len(v) - 1 and v[hi_i + 1] > 0:
            hi_i += 1
        seg = v[lo_i:hi_i + 1]
        inked = seg[seg > 0]
        if len(inked) < 3:
            out.append((s, None))
            continue
        plateau = float(np.median(inked))
        half_h = 0.5 * plateau
        # walk out from the peak until the profile falls below half the plateau, then interpolate the crossing
        i = k
        while i > 0 and v[i] >= half_h:
            i -= 1
        if v[i] >= half_h:
            left = float(i)                      # the structure runs off the end of the window
        else:
            left = i + (half_h - v[i]) / (v[i + 1] - v[i])
        j = k
        while j < len(v) - 1 and v[j] >= half_h:
            j += 1
        if v[j] >= half_h:
            right = float(j)
        else:
            right = j - (half_h - v[j]) / (v[j - 1] - v[j])
        out.append((s, float(right - left)))
    return out


def _body_centre(mask):
    ys, xs = np.where(mask)
    core = (np.abs(xs - BODY_X) < 90) & (ys > BASELINE - 520) & (ys < BASELINE - 120)
    if core.sum() < 200:
        return float(BODY_X), float(BASELINE - 350)
    return float(xs[core].mean()), float(ys[core].mean())


def find(a, prefer="compact", anim=None, radius=None, weapon_alone=False):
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
    # NAMED LIMITATION, measured: the rest-pose rule looks for a head outboard of the shoulder spikes and above the
    # shoulder line, which assumes a figure standing on the ground line. A weapon-alone sprite has neither, so the rule
    # cannot apply and the finder refuses - correctly, with the reason it saw: 9 of the 67 weapon sprites in this tree
    # refuse that way, all t1 and t2 v01 compact families. A caller that knows it holds a weapon-alone sprite says so and
    # gets the tip method instead. What must not happen is a sprite passing the head check because the finder was handed
    # a rule that cannot apply to it.
    rest = prefer == "compact" and (anim in (None, "IDLE")) and not weapon_alone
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
        method = ("blade-tip" if prefer == "blade" else "head-tip") + ("-weapon-alone" if weapon_alone else "")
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


def haft(a, found=None, mask=None, scale=1.0):
    """The haft, found as the thin structure between the weapon head and the body.

    The head's own principal axis is useless for a crescent: a crescent is close to isotropic, so a
    couple of hundred pixels of difference swing its principal direction by tens of degrees. The haft
    is a thin line, and a thin line has one direction.

    Returns the haft's axis, its angle from vertical, its thickness, and the point where it meets the
    hand side, which is what the angle relative to the frame's own forearm is measured from.
    """
    mask = _mask(a) if mask is None else mask
    found = found or find(a)
    if not found.get("box"):
        return None
    dt = ndimage.distance_transform_edt(mask)
    thin = mask & (dt <= haft_half_max(scale))
    hx, hy = found["head_centre"]
    cx, cy = found["body_centre"]
    u = np.array([cx - hx, cy - hy], dtype=float)
    nu = float(np.hypot(*u))
    if nu < 1.0:
        return None
    u /= nu
    perp = np.array([-u[1], u[0]])
    ys, xs = np.where(thin)
    if len(xs) < haft_min_px(scale):
        return None
    d = np.stack([xs - hx, ys - hy], axis=1).astype(float)
    along = d @ u
    across = d @ perp
    keep = (np.abs(across) <= 60) & (along >= 20) & (along <= 420)
    if int(keep.sum()) < haft_min_px(scale):
        return None
    sub = np.zeros_like(mask)
    sub[ys[keep], xs[keep]] = True
    lab, n = ndimage.label(sub, structure=np.ones((3, 3), dtype=int))
    if n == 0:
        return None
    sizes = ndimage.sum(sub, lab, index=range(1, n + 1))
    keep_i = int(np.argmax(sizes)) + 1
    px = lab == keep_i
    pys, pxs = np.where(px)
    if len(pxs) < haft_min_px(scale):
        return None
    # the axis of a thin line: its own principal direction
    mx, my = pxs.mean(), pys.mean()
    dx, dy = pxs - mx, pys - my
    cov = np.array([[float((dx * dx).mean()), float((dx * dy).mean())],
                    [float((dx * dy).mean()), float((dy * dy).mean())]])
    w, v = np.linalg.eigh(cov)
    axis = v[:, int(np.argmax(w))]
    # point the axis toward the head, which is the direction the weapon points
    if axis @ (np.array([hx, hy]) - np.array([mx, my])) < 0:
        axis = -axis
    ang = float(np.degrees(np.arctan2(axis[0], -axis[1])))  # 0 = straight up, positive = forward
    thick = float(2.0 * np.median(dt[pys, pxs]))
    # The continuous width, and the reason it exists: 2 * median(distance transform) only takes values at the
    # transform's own steps, so one row read 14.5, 15.6, 8.5, 6.0, 10.0, 14.1, 14.0, 10.0 frame by frame - about 14
    # percent per step against a 20 percent band. Area over length along the component's own axis has no steps in it.
    # Proved in NERO/tools/haft_width_test.py: flat to 3.72 percent of a 40 px bar across 36 angles, a constant +7
    # percent rasterisation bias that cancels in a ratio, unmoved by shaving up to 199 px off a 400 px bar, and moved
    # 5 percent by a square blob of 1.5 times the bar's own width at one end.
    tt = (pxs - pxs.mean()) * axis[0] + (pys - pys.mean()) * axis[1]
    span = float(np.percentile(tt, 98) - np.percentile(tt, 2))
    width = float(len(pxs)) / span if span > 0 else None
    along_p = np.stack([pxs - hx, pys - hy], axis=1).astype(float) @ u
    hand_i = int(np.argmax(along_p))
    hand = (float(pxs[hand_i]), float(pys[hand_i]))
    shoulder = np.array([float(BODY_X), float(BASELINE - 740)])
    fore = np.array(hand) - shoulder
    nf = float(np.hypot(*fore))
    fore_ang = float(np.degrees(np.arctan2(fore[0], -fore[1]))) if nf > 1.0 else None
    vs_fore = None if fore_ang is None else float(((ang - fore_ang + 180.0) % 360.0) - 180.0)
    return dict(angle=ang, thickness=thick, width=width, hand=hand, shoulder=tuple(shoulder),
                forearm_angle=fore_ang, vs_forearm=vs_fore, px=int(px.sum()),
                centroid=(float(mx), float(my)), axis=axis)
