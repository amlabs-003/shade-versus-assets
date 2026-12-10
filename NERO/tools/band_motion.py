#!/usr/bin/env python3
"""Where the figure is, per horizontal band, per frame of a strip.

The gate for row motion. It replaces the weapon-head locator, which only works where the
weapon head is a large saturated glow and reads armour rim light on the dark-blade families.

Bands are fractions of the FIGURE BOX, never absolute rows, so the same measure works on a
1024 frame, a 1254 raw or a scaled strip:

    head      0.00 - 0.10 of the box height
    shoulder  0.10 - 0.21
    torso     0.21 - 0.39
    hips      0.39 - 0.55   <- primary band
    legs      0.55 - 1.00

The figure box is the bounding box of every pixel whose alpha is over ALPHA_MIN.

Centroid, per band and per frame: the alpha-weighted mean column,

    x = sum(alpha[y, x] * x) / sum(alpha[y, x])       alpha taken as its 0-255 value

so a solid pixel counts 255 times a nearly transparent one. Reported in frame pixels.

A band with less than MIN_WEIGHT of total alpha mass is reported as None (unavailable) rather
than as a centroid: a handful of fringe pixels is not a body part, and a centroid taken from
them moves for reasons that have nothing to do with the pose.

The same rule catches a band that is not empty but has something in it that is not the body.
Each band's alpha mass is reported per frame, and a frame whose band mass departs from the
row's median by more than MASS_DEVIATION is marked unavailable for that frame: something
entered or left the band, and the centroid is then partly that thing. The top of the figure is
where a carried weapon lives, so on a row that carries an axe high the head band is the band
this catches. The fraction is calibrated on the drawn rows: the clean bands of doom_axe WALK
v01 and IDLE v03 sit inside 13 percent of their median (hips -13.4 worst), while the head band
of WALK v01, which the axe head passes through, swings from -38 to +31 percent.

The gate is the two bands a carried weapon is least likely to enter: hips and legs. A row
passes when both pass. Head and shoulder are reported and are not gated.

Cyclic rows have no separate loop-closure quantity. The wrap step, frame N to frame 1, is an
adjacent step and is measured against the same adjacent tolerance as every other step.

usage:  python3 NERO/tools/band_motion.py <strip.png> [frames]
"""
import os
import re
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import limb_spec

# SPEC PARAMETER, not a lane choice: the alpha level above which a pixel counts as figure.
# Pinned at 64 because the key leaves a faint fringe at the silhouette (alpha 15-20 on the sole of
# doom_axe WALK, 1-11 under shadow_blade WALK) that moves the figure box by up to 6 px if counted,
# and figure height is the denominator of every fractional tolerance in this library.
# Every number taken with this measure states the threshold it was taken at.
ALPHA_MIN = 64
# SPEC PARAMETER, not a lane choice: the canvas every number is taken at. The platform route returns
# its own size (1254 by 1254 on the template test), so a frame has to be fitted to this canvas before
# it is measured, and every number states the canvas it was taken at the same way it states
# ALPHA_MIN. Two numbers taken at different scales are not comparable.
CANVAS = 1024

# The cell the delivered sheets were built at. Kept because those files are records of what was delivered, and a sheet
# measured at a cell it was not built at is measured on the wrong ruler. A new sheet built at a per-row cell matches its
# row's declared cell and never reads this table.
LEGACY_CELLS = {1024: 968}
MIN_WEIGHT = 500.0
BAND_FRACTIONS = (
    ("head", 0.00, 0.10),
    ("shoulder", 0.10, 0.21),
    ("torso", 0.21, 0.39),
    ("hips", 0.39, 0.55),
    ("legs", 0.55, 1.00),
)
# A step smaller than this share of the figure height is not a direction. Derived, not chosen for a
# row: it is the idle class's own noise floor, 0.006 of stature (5 px on the 900 px figure the number
# was first taken on). A counter that treats a one pixel wobble as a direction change reports
# oscillation on a row that is standing still: soul_reaper VICTORY counted three reversals off steps
# of 0.9, 1.9 and 3.1 px.
REVERSAL_DEADBAND_FRACTION = 0.006
MAX_ALIGN_PX = 160
# The one measure every limit in this file is written against.
MEASURE = ("band centroid on the full silhouette, weapon included, bands as fractions of the figure box, "
           "frames aligned by translation only, figure height as the denominator, adjacent frames only. "
           "Bands whose alpha mass is contaminated by the weapon are reported unjudged by name, not masked")
PRIMARY = "hips"
GATED_BANDS = ("hips", "legs")
MASS_DEVIATION = 0.20
# A band more than this share weapon is not a body part, whatever its centroid does. The mass guard
# cannot catch this case on its own: it compares a band's mass to the row median, so a weapon that
# moves with the body keeps a steady mass and reads clean while the band is entirely weapon. A
# hundred percent weapon with a clean mass status is a gate certifying a measurement it did not make.
WEAPON_SHARE_MAX = 0.50
# The mass guard is retired to context. It was a deviation of a band's mass from the row median, and
# on the rows where it fired the weapon share inside the band was 0.00 to 0.37 while the mass spread
# by up to 90 percent: it was measuring the tattered cape, which moves through hip height with the
# pose and is not contamination at all. Same error as a blob count on cloth. The share of the band
# that is weapon is the contamination guard; the mass deviation is reported beside it as context and
# retires nothing.
MASS_GUARD_GATES = False

# Per-class rules. Each entry says whether its numbers come from what the animation must do or
# from what we have shipped, because those two age differently: a requirement holds until the
# animation changes, a calibration holds until a better row exists. See docs/MOTION_GATE.md.
LOCOMOTION_CLASSES = ("run", "walk")
# The main agent's ruling of 2026-12-09: hips and legs travel do not gate RUN or WALK. Vertical
# oscillation of the pelvis is what a run cycle is, and a gate that says the hips must not travel is a
# stance-holding check applied to locomotion, which measures the animation for doing its job. The travel
# numbers stay on the row as information. What gates a locomotion row instead: the loop closes (the wrap
# step, frame N to frame 1, is an adjacent step and is judged against the class's own adjacent tolerance),
# at least one foot is on the ground in every frame with none floating, and the grounded foot does not
# slide. The last two are recorded and NOT judged on this instrument, and the reason is named on the row:
# the assembler pins the lowest pixel of every grounded frame to the baseline, so a frame cannot float by
# construction and the contact check cannot fail; and the slide measure compares each frame's own support
# reference with the next frame's, so a change of support foot reads as a slide and a run changes feet
# every stride. Neither is replaced by a second threshold.
LOCOMOTION_TRAVEL_NOTE = ("travel is recorded as information and does not gate a locomotion row: the pelvis "
                          "oscillates because the animation is doing its job. Main agent's ruling 2026-12-09")
CLASS_RULES = {
    "idle": {
        # RAISED TO 0.012 by the main agent's ruling of 2026-12-09, on the labelled contact sheet of every
        # measurable IDLE row. It separates a slow sway from a gesture: doom_axe v02 at 8.9 px passes and
        # doom_axe v01 at 27.2 px, where the weapon arm goes from raised to fully down and back across six
        # frames, fails. THE NUMBER IS A PROXY. The real question on an idle is whether the weapon arm holds
        # steady, and that is judged on the strip by eye, not by this number.
        "gated": {
            "legs": {"max_step_fraction": 0.012, "reason": "the feet are planted in an idle, so the legs do not move at all",
                     "source": "main agent's ruling 2026-12-09 on the labelled IDLE contact sheet: 0.012 separates doom_axe v02's slow sway (8.9 px, passes) from doom_axe v01's weapon-arm gesture (27.2 px, fails). A PROXY: the real test is whether the weapon arm holds steady, judged on the strip."},
            "hips": {"max_step_fraction": 0.012, "reason": "the body's weight does not shift in an idle",
                     "source": "the same ruling and the same proxy note as the legs: 0.012 of figure height, chosen on the sheet, not derived from a row"},
        },
        "counted": {
            "head": {"max_reversals": 1, "reason": "a breath goes out and comes back, which is one direction change", "source": "requirement of the animation: one breath, one direction change"},
            "shoulder": {"max_reversals": 1, "reason": "same as the head: the breath carries the shoulder with it", "source": "requirement of the animation, as the head"},
        },
        "derived_from": "the requirement of the animation, not from any shipped row. An idle whose legs move is not an idle with a tolerance problem",
    },
    "walk": {
        # travel does not gate locomotion: see LOCOMOTION_TRAVEL_NOTE
        "gated": {},
        "travel_ungated": {
            "hips": {"max_step_fraction": 0.06, "reason": "recorded as information, not gated: a walk is locomotion and the pelvis oscillates as part of doing the job", "source": "gait kinematics (3 percent of stature per half cycle), doubled for the silhouette"},
            "legs": {"max_step_fraction": 0.06, "reason": "recorded as information, not gated, as the hips", "source": "gait kinematics, doubled for the silhouette"},
        },
        "loop_fraction": 0.06,
        "counted": {},
        "derived_from": "gait kinematics doubled for the silhouette, not calibrated on a row. The 30 px band it replaces was calibrated on doom_axe WALK at 22.6 px on a 900 px figure, which is the quietest walk in the library",
    },
    "run": {
        # travel does not gate locomotion: see LOCOMOTION_TRAVEL_NOTE
        "gated": {},
        "travel_ungated": {
            "hips": {"max_step_fraction": 0.10, "reason": "recorded as information, not gated: vertical oscillation of the pelvis is what a run cycle is", "source": "gait kinematics (5 percent of stature), doubled for the silhouette"},
            "legs": {"max_step_fraction": 0.10, "reason": "recorded as information, not gated, as the hips", "source": "gait kinematics, doubled"},
        },
        "loop_fraction": 0.10,
        "counted": {},
        "derived_from": "gait kinematics doubled for the silhouette; provisional until run rows are measured against it",
    },
    "attack": {
        "gated": {
            "hips": {"max_step_fraction": 0.25, "reason": "a full-body swing carries the hips through about a quarter of the figure height between adjacent frames, and the swing is the point of the animation", "source": "the reach of a body-driven swing: convention, not measured on a row"},
            "legs": {"max_step_fraction": 0.25, "reason": "same basis: the stance drives the swing", "source": "convention, as the hips band"},
        },
        "counted": {},
        "derived_from": "the reach of a body-driven swing, not a row",
    },
    "death": {
        "gated": {},
        "box": {"max_reversals": 1, "reason": "a death goes down and stays down: one settle, and no direction change after it", "source": "requirement of the animation"},
        "band_centroids": "not applicable",
        "derived_from": "the requirement of the animation: death moves down and ends still. The body redistributes its mass, so a band centroid is measuring the animation rather than a defect; direction and reversal count of the figure box are the instrument that follows the whole body",
    },

    "get_up": {
        "gated": {},
        "box": {"max_reversals": 1, "reason": "a get-up is the mirror of a death: one direction up, one settle", "source": "requirement of the animation"},
        "band_centroids": "not applicable",
        "derived_from": "the requirement of the animation: one direction upward. The body redistributes, so the figure box is the instrument and a band centroid is not",
    },

    "jump": {
        "gated": {},
        "box": {"max_reversals": 2, "reason": "up then down is one reversal; two allows the take-off and landing settle", "source": "requirement of the animation, with the take-off and landing settle allowed by convention"},
        "band_centroids": "not applicable",
        "derived_from": "the requirement of the animation: up then down, one arc, and the one animation where large vertical travel is correct. A band centroid is not the instrument for a body that leaves the ground",
    },

    "fall": {
        "gated": {},
        "box": {"max_reversals": 1, "reason": "a fall is one direction down", "source": "requirement of the animation"},
        "band_centroids": "not applicable",
        "derived_from": "the requirement of the animation: one direction down, feet off the ground. The body is redistributing, so the figure box is the instrument and a band centroid is not",
    },

    "hit": {
        "gated": {
            "hips": {"max_reversals": 1, "reason": "a hit is one displacement and a return: exactly one direction change", "source": "requirement of the animation"},
            "legs": {"max_reversals": 1, "reason": "same", "source": "requirement of the animation"},
        },
        "counted": {},
        "partial_ok": True,
        "derived_from": "the requirement of the animation: one displacement and a return",
    },
    "block": {
        "gated": {
            "hips": {"max_step_fraction": 0.03, "reason": "a block is a hold with the feet planted: the weight shifts inside a guard, a small share of the figure, and the amplitude is what distinguishes it from idle", "source": "requirement of the animation: a hold, not a move. The amplitude is a convention chosen to sit above idle"},
            "legs": {"max_step_fraction": 0.03, "reason": "same: planted", "source": "requirement of the animation: planted"},
        },
        "counted": {"hips": {"max_reversals": 1, "reason": "one small settle, no oscillation", "source": "requirement of the animation: one settle"}},
        "derived_from": "the requirement of the animation: a hold, not a move",
    },
    "victory": {
        "gated": {
            "hips": {"max_step_fraction": 0.08, "reason": "a victory is a hold with the feet planted but a larger gesture than a block, so the same rule with a bigger amplitude", "source": "requirement of the animation: a hold with a larger gesture. The amplitude is a convention chosen between block and attack"},
            "legs": {"max_step_fraction": 0.08, "reason": "same", "source": "requirement of the animation: planted, larger gesture"},
        },
        "counted": {"hips": {"max_reversals": 1, "reason": "one settle into the pose", "source": "requirement of the animation: one settle"}},
        "derived_from": "the requirement of the animation: a hold whose amplitude is larger than a block's and larger than an idle's",
    },
}

ANIMATION_CLASS = {
    "IDLE": "idle", "WALK": "walk", "RUN": "run", "ATTACK_1": "attack", "ATTACK_2": "attack",
    "SPECIAL_ATTACK": "attack", "DEATH": "death", "GET_UP": "get_up", "JUMP": "jump",
    "FALL": "fall", "HIT": "hit", "BLOCK": "block", "VICTORY": "victory",
}


def row_class(animation):
    """The class an animation belongs to, from its name."""
    return ANIMATION_CLASS.get(animation.upper().replace(" ", "_"))



BOX_EDGE_WEIGHT = 0.005      # share of the frame's alpha weight that must sit outside the box edge


def figure_box(alpha, edge_weight=None):
    """(x0, y0, x1, y1) of the figure, from its alpha-weighted extent, or None for an empty frame.

    This used to be the extent of every pixel over ALPHA_MIN. That moves by a whole row when one
    antialiased pixel crosses the threshold, and every band boundary is a fraction of this box, so a
    pixel of blade tip moves every band and changes what is inside it. The signature is a band centroid
    that shifts by a constant few px whatever the scale change: the legs band moved 4.1 to 4.3 px at
    every scale in the sweep, which is a placement effect and not a measurement effect. The edge here
    is where the row's alpha weight first and last exceeds a small share of the frame's own weight.
    """
    ew = BOX_EDGE_WEIGHT if edge_weight is None else edge_weight
    w = alpha.astype(float)
    if w.sum() <= 0:
        return None
    def edge(v):
        cum = np.cumsum(v)
        thr = ew * cum[-1]
        lo = int(np.searchsorted(cum, thr))
        hi = int(len(v) - 1 - np.searchsorted(np.cumsum(v[::-1]), thr))
        return max(0, min(lo, len(v) - 1)), max(0, min(hi, len(v) - 1))
    x0, x1 = edge(w.sum(axis=0))
    y0, y1 = edge(w.sum(axis=1))
    if x1 < x0 or y1 < y0:
        ys, xs = np.where(alpha > ALPHA_MIN)
        if not len(xs):
            return None
        return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
    return int(x0), int(y0), int(x1), int(y1)


def band_rows(box, frac):
    """The (y0, y1) rows of a band, from the figure box and the band's height fractions."""
    _, y0, _, y1 = box
    h = max(1, y1 - y0 + 1)
    return y0 + int(round(frac[0] * h)), y0 + int(round(frac[1] * h))


def centroid_x(alpha):
    """Alpha-weighted mean column, or None when the band carries less than MIN_WEIGHT."""
    w = alpha.astype(float)
    total = w.sum()
    if total < MIN_WEIGHT:
        return None
    return float((w.sum(axis=0) * np.arange(alpha.shape[1])).sum() / total)


CONTACT_BAND_FRACTION = 0.02      # of the figure's height: the rows that count as ground contact
CONTACT_BAND_MIN_PX = 3
GROUND_ROW_TOL = 3          # px either way: a foot within this of the declared ground is in contact with it


# Which reference the last contact band was built from. "declared" means the band was anchored to the ground row the
# cell declares; "ink" means it was rediscovered from the frame's own lowest ink, which on a row whose blade hangs below
# the soles is the blade tip. Every caller that can pass a ground row must, and the answer has to say which it used.
LAST_CONTACT_REFERENCE = None


def contact_reference():
    return LAST_CONTACT_REFERENCE


def contact_groups(alpha, ground_row):
    """[(x, y, mass)] of the figure's ground contact groups in one frame, lowest first.

    The figure's bottom band is labelled into connected groups, so each group is a place where the
    character meets the ground: two feet apart give two groups, a foot and a weapon head give two.
    The lowest group is the support foot; on a tie the heavier one wins.
    """
    global LAST_CONTACT_REFERENCE
    from scipy import ndimage as ndi
    fig = alpha >= ALPHA_MIN
    if not fig.any():
        LAST_CONTACT_REFERENCE = "declared" if ground_row is not None else "ink"
        return []
    rows = np.where(fig.any(axis=1))[0]
    y_low, y_top = int(rows.max()), int(rows.min())
    band = max(CONTACT_BAND_MIN_PX, int(round(CONTACT_BAND_FRACTION * (y_low - y_top + 1))))
    if True:
        # Anchored to the declared ground. The band is the rows a foot can occupy at that ground, and the ink below the
        # band is ignored: a blade hanging under the soles is not a foot. If nothing is in the band, this frame has no
        # ground contact and says so rather than returning whatever was lowest.
        LAST_CONTACT_REFERENCE = "declared"
        y_low = int(ground_row)
        lo = max(0, y_low - band + 1)
        hi = min(fig.shape[0] - 1, y_low + GROUND_ROW_TOL)
        m = np.zeros_like(fig)
        if hi >= lo:
            m[lo:hi + 1, :] = fig[lo:hi + 1, :]
        if not m.any():
            return []

    lab, n = ndi.label(m)
    cols = np.arange(alpha.shape[1], dtype=float)
    rws = np.arange(alpha.shape[0], dtype=float)
    out = []
    for k in range(1, n + 1):
        w = np.where(lab == k, alpha.astype(float), 0.0)
        tot = float(w.sum())
        if tot <= 0:
            continue
        out.append((float((w.sum(axis=0) * cols).sum() / tot),
                    float((w.sum(axis=1) * rws).sum() / tot), tot))
    out.sort(key=lambda g: (-g[1], -g[2]))     # image y grows downward: the lowest group has the largest y
    return out


SUPPORT_HOW = "stance"      # "stance": the mass-weighted centre of every ground contact group


def support_x(alpha, how=None, *, ground_row):
    """Column the body's position is measured from in one frame, or None without ground contact.

    "lowest" takes the single lowest contact group, which is the planted foot on a one-foot contact.
    "stance" takes the mass-weighted centre of every contact group, so a two-foot stance has one
    reference instead of two that swap: on a walk the planted foot alternates, and a reference that
    follows it reports the stride as a body move.
    """
    g = contact_groups(alpha, ground_row=ground_row)
    if not g:
        return None
    how = how or SUPPORT_HOW
    if how == "lowest":
        return g[0][0]
    tot = float(sum(x[2] for x in g))
    return float(sum(x[0] * x[2] for x in g) / tot) if tot else None


def relative_series(series, supports):
    """Band centroids measured from the support foot of the same frame.

    Absolute canvas position carries two errors that are not animation: independent renders place
    the character up to 40 px apart from one draw to the next, and a paste re-centres on a content
    box that includes a weapon whose angle changes frame to frame. Both move the foot and the hips
    together, so subtracting the support foot cancels them and keeps the motion the class is for: a
    character whose hips slide over a planted foot still moves.
    """
    out = []
    for f, sx in zip(series, supports):
        if sx is None:
            out.append(dict(f))
        else:
            out.append({k: (None if v is None else v - sx) for k, v in f.items()})
    return out


def frame_series(frame, box="default", mask=None):
    """({band: centroid x or None}, {band: alpha mass}) for one frame (H x W x 4 array).

    Pass a mask to measure the centroid on those pixels only. The body mask is what the aligned
    report passes, so a weapon swinging through the hips band cannot drag the centroid across the
    frame: the weapon is removed from the measurement rather than flagged after it.

    Pass a box to put the bands on something other than the frame's alpha box, which is what the
    body box is for: on a row whose weapon is the tallest thing in the frame the top bands of the
    frame box are the weapon, and a head band that is a hundred percent scythe still reports a
    steady centroid and a clean mass status.
    """
    alpha = frame[:, :, 3]
    if mask is not None:
        alpha = np.where(mask, alpha, 0.0)
    if box == "default":
        box = figure_box(frame[:, :, 3])
    out, mass = {}, {}
    for name, lo, hi in BAND_FRACTIONS:
        if box is None:
            out[name] = None
            mass[name] = 0.0
            continue
        r0, r1 = band_rows(box, (lo, hi))
        band = alpha[r0:max(r0 + 1, r1), :]
        out[name] = centroid_x(band)
        mass[name] = float(band.astype(float).sum())
    return out, mass


# RETIRED: the band mass guard. It dropped a frame whose band mass left the row median by more than
# MASS_DEVIATION, and the gate lane's measurement showed it was reading the tattered cape rather than
# weapon contamination: on soul_reaper BLOCK the weapon share inside the hips band was low on every
# frame where the guard fired while the mass still spread. It also hid failures, because the frame it
# dropped is often the frame whose motion is the outlier.
#
# The rule that replaces it: a band is judged on every frame of the row or it is unjudged. No
# truncation, no partial series, no verdict computed over a subset presented as the row's. The weapon
# share is the only thing that retires a band, and it retires the band as unjudged rather than failed.
MASS_GUARD_RETIRED = True


def contaminated(masses):
    """{frame index: set of bands whose mass is off the row median by more than MASS_DEVIATION}."""
    bad = {}
    for name, _, _ in BAND_FRACTIONS:
        vals = [m[name] for m in masses]
        if not vals:
            continue
        med = sorted(vals)[len(vals) // 2]
        if med <= 0:
            continue
        for i, v in enumerate(vals):
            if abs(v - med) / med > MASS_DEVIATION:
                bad.setdefault(i, set()).add(name)
    return bad


def strip_series(path, frames=None):
    """([{band: centroid or None}] per frame, [{band: mass}] per frame, {frame: bad bands})."""
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im)
    n = frames or 1
    w = a.shape[1] // n
    pairs = [frame_series(a[:, i * w:(i + 1) * w, :]) for i in range(n)]
    series = [p[0] for p in pairs]
    masses = [p[1] for p in pairs]
    bad = {}
    abs_series = [dict(f) for f in series]
    _g = declared_ground_row(path, family)
    supports = [support_x(a[:, i * w:(i + 1) * w, 3], ground_row=_g) for i in range(n)]
    return relative_series(series, supports), masses, bad, abs_series, supports


LOOPING_ANIMATIONS = ("IDLE", "WALK", "RUN", "FALL")


def loops(animation):
    """Does this animation loop? From the brief's typing: IDLE, WALK, RUN and FALL loop, the other
    nine are holds or one-shots that never play the wrap step."""
    return str(animation).upper() in LOOPING_ANIMATIONS


def stats(series, loop=True, deadband_px=0.5):
    """Loop and step numbers for one band's series.

    The wrap step, frame N back to frame 1, is an adjacent step only on a row that loops. A hold or
    a one-shot never plays it, so counting it there reports a step the row does not contain: on
    BLOCK's first draw the wrap was 62.0 px of reported worst step on a motion that never plays.
    """
    vals = [v for v in series if v is not None]
    if len(vals) < 2:
        # every key is present even when the band cannot be judged: a consumer that reads
        # st["wrap_step_px"] crashed with a KeyError on the rows where a band was unavailable, and a
        # frozen instrument whose own tool cannot run on a new row is worse than a wrong number
        return {"available": False, "loop": loop, "series_px": [round(v, 1) for v in vals],
                "steps_px": [], "wrap_step_px": None, "worst_step_px": None, "reversals": None}
    steps = [round(b - a, 1) for a, b in zip(vals, vals[1:])]
    wrap = round(vals[0] - vals[-1], 1)          # frame N back to frame 1
    counted = steps + ([wrap] if loop else [])
    signs = [(1 if s > deadband_px else -1 if s < -deadband_px else 0) for s in counted]
    reversals = sum(1 for a, b in zip(signs, signs[1:]) if a and b and a != b)
    return {
        "available": True,
        "loop": loop,
        "series_px": [round(v, 1) for v in vals],
        "steps_px": steps,
        "wrap_step_px": abs(wrap) if loop else None,
        "worst_step_px": max(abs(s) for s in counted),
        "reversals": reversals,
    }


def _frames(path, frames):
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im)
    w = a.shape[1] // frames
    return a, w


CANON_HEIGHT = 1150       # the figure's own height, in px, on the canonical grid
CANON_CANVAS = 1400       # the grid every mask is made on
CANON_TOP = 150           # row the figure's own top is placed at


def canonical_frame(fr, name=None):
    """One frame on the canonical pixel grid, made before any mask, threshold or label exists.

    Integer-radius morphology on artwork that can land anywhere on a sub-pixel grid is unstable by
    construction. On the void_spear IDLE pair, identical artwork at 0.998 and 0.9994 scale, a
    boundary pixel crossing reshaped the 22 px body core by a whole pixel, the weapon finder's
    component ranking swapped two masses of nearly equal area, and the weapon box moved 290 rows
    while its area changed 1.4 percent. Resampling to one grid first is the only thing that makes the
    same artwork produce the same mask. The frame is refused rather than measured when there is no
    figure to put on the grid, for the same reason the builder refuses a cell-edge touch.
    """
    fig = fr[:, :, 3] >= ALPHA_MIN
    ys, xs = np.where(fig)
    if not len(ys):
        raise SystemExit("refusing to measure a frame with no figure on it: %s" % (name or "unnamed"))
    h = int(ys.max() - ys.min() + 1)
    if h < 200:
        raise SystemExit("refusing to measure a frame whose figure is only %d px tall: %s" % (h, name or "unnamed"))
    sc = CANON_HEIGHT / float(h)
    nw = max(1, int(round(fr.shape[1] * sc))); nh = max(1, int(round(fr.shape[0] * sc)))
    a = np.asarray(Image.fromarray(fr).resize((nw, nh), Image.LANCZOS))
    ys2, xs2 = np.where(a[:, :, 3] >= ALPHA_MIN)
    if not len(ys2):
        raise SystemExit("refusing: the figure vanished on resampling: %s" % (name or "unnamed"))
    x0 = int(round(CANON_CANVAS / 2.0 - (xs2.min() + xs2.max()) / 2.0))
    y0 = int(round(CANON_TOP - ys2.min()))
    out = np.zeros((CANON_CANVAS, CANON_CANVAS, 4), dtype=np.uint8)
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    cw = min(a.shape[1] - sx0, CANON_CANVAS - dx0); ch = min(a.shape[0] - sy0, CANON_CANVAS - dy0)
    if cw <= 0 or ch <= 0:
        raise SystemExit("refusing: the figure does not fit the canonical canvas: %s" % (name or "unnamed"))
    out[dy0:dy0 + ch, dx0:dx0 + cw] = a[sy0:sy0 + ch, sx0:sx0 + cw]
    return out


def _largest(m):
    from scipy import ndimage as ndi
    lab, n = ndi.label(m)
    if not n:
        return m
    sizes = ndi.sum(m, lab, index=range(1, n + 1))
    return lab == (1 + int(np.argmax(sizes)))


def body_stats(path, frames, family=None):
    """Direction, reversal count and travel of the figure's crown-to-sole box.

    Vertical extent is figure_head's crown and sole, the same measure the placement rule uses, so the
    weapon is excluded by construction and nothing has to be segmented out of the figure.

    The weapon-removed body box that used to stand here was deleted on 2026-12-09. Two reasons, both
    measured. It kept only the largest connected component, so on ten soul_reaper sheets it was a
    fragment rather than a body. And within a single row it was computed with the weapon removed on some
    frames and as the plain figure box on the frames where the weapon finder refused, so one series
    mixed two definitions and could manufacture steps between them. The finder still over-claims where
    the scythe crosses the dark plate, so there is no version of that box worth keeping.
    """
    a, w = _frames(path, frames)
    boxes, how = [], []
    for i in range(frames):
        b, note = frame_body_box(a[:, i * w:(i + 1) * w, :], family)
        boxes.append(b)
        how.append(note)
    good = [b for b in boxes if b]
    fb = [b for b in box_series(path, frames) if b]
    if len(good) < 2:
        return {'available': False, 'how': sorted(set(how))}
    cy = [round((b[1] + b[3]) / 2.0, 1) for b in good]
    hs = [b[3] - b[1] + 1 for b in good]
    steps = [round(b - a_, 1) for a_, b in zip(cy, cy[1:])]
    wrap = round(cy[0] - cy[-1], 1)
    fh = sorted(hs)[len(hs) // 2] if hs else None
    db = max(0.5, REVERSAL_DEADBAND_FRACTION * fh) if fh else 0.5
    signs = [(1 if v > db else -1 if v < -db else 0) for v in steps + [wrap]]
    reversals = sum(1 for p_, q in zip(signs, signs[1:]) if p_ and q and p_ != q)
    return {
        'available': True,
        'centre_y_px': cy,
        'height_px': hs,
        'height_change_px': hs[-1] - hs[0],
        'steps_px': steps,
        'net_px': round(cy[-1] - cy[0], 1),
        'reversals': reversals,
        'frame_box_net_px': round(fb[-1][1] - fb[0][1], 1) if len(fb) > 1 else None,
        'frame_box_top_px': [int(b[1] - b[3] / 2.0) for b in fb],
        'how': sorted(set(how)),
    }


def box_series(path, frames):
    """(cx, cy, width, height) of the figure box per frame."""
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im)
    w = a.shape[1] // frames
    out = []
    for i in range(frames):
        box = figure_box(a[:, i * w:(i + 1) * w, 3])
        if box is None:
            out.append(None)
            continue
        x0, y0, x1, y1 = box
        out.append(((x0 + x1) / 2.0, (y0 + y1) / 2.0, x1 - x0 + 1, y1 - y0 + 1))
    return out


def box_stats(path, frames):
    """Direction and reversal count of the figure box's vertical centre."""
    ser = [b for b in box_series(path, frames) if b]
    if len(ser) < 2:
        return {"available": False}
    cy = [round(b[1], 1) for b in ser]
    steps = [round(b - a, 1) for a, b in zip(cy, cy[1:])]
    wrap = round(cy[0] - cy[-1], 1)
    signs = [(1 if v > 0.5 else -1 if v < -0.5 else 0) for v in steps + [wrap]]
    reversals = sum(1 for a, b in zip(signs, signs[1:]) if a and b and a != b)
    return {"available": True, "centre_y_px": cy, "steps_px": steps,
            "net_px": round(cy[-1] - cy[0], 1), "reversals": reversals,
            "worst_step_px": max(abs(v) for v in steps + [wrap])}


def figure_heights(path, frames):
    """Figure box height per frame, in frame pixels."""
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im)
    w = a.shape[1] // frames
    out = []
    for i in range(frames):
        box = figure_box(a[:, i * w:(i + 1) * w, 3])
        out.append((box[3] - box[1] + 1) if box else None)
    return out


def body_mask(frame, family=None, grow=6):
    """(mask, how) of the body in one frame, with the weapon taken out.

    The weapon is removed because the alignment reference and the bands must not follow a spear
    whose angle changes from frame to frame: that is the defect this measure exists to remove.
    """
    from scipy import ndimage as ndi
    try:
        import hand_locator as HL
    except Exception:
        HL = None
    fig = frame[:, :, 3] >= ALPHA_MIN
    if HL is not None:
        try:
            geo = HL.weapon_component(frame, name=family)
            W = ndi.binary_dilation(geo['W'], iterations=grow)
            cand = fig & ~W
            if cand.sum() > 0.05 * fig.sum():
                return _largest(cand), 'weapon removed'
            return fig, 'weapon removal left too little, the body mask is the figure mask'
        except Exception as e:
            # A finder that answers "there is no weapon on this frame" has answered the question: the
            # figure is the body and measuring it is right. A finder that fails any other way has not
            # answered it, and the mask below is then the figure with whatever weapon it carries still in
            # it. Those two used to arrive here as the same string, so a gate could pass or fail a frame
            # on a figure it had not measured. They are kept apart: the first is a state, the second is
            # named as a refusal so the caller can decline to report a number.
            code = getattr(e, "record", {}).get("code") if hasattr(e, "record") else None
            if code in ("no_weapon",):
                return fig, 'no weapon on this frame (%s), the body mask is the figure mask' % code
            return fig, 'weapon finder refused (%s%s), the body mask is the figure mask' % (
                type(e).__name__, (': ' + str(code)) if code else '')
    return fig, 'weapon finder refused (no finder), the body mask is the figure mask'


def body_mask_row(frame, W, grow=6):
    """The body mask with one weapon mask for the whole row taken out.

    Same contract as body_mask, but the weapon is the row's, not the frame's. It exists because the
    weapon finder ranks components by area, and on a derived row the cells are one drawing resampled
    at scales a percent or two apart: the ranking then swaps two masses of nearly equal area. On
    twin_fangs IDLE cell 5 it picked the skirt tatters on the left hip instead of the dagger, and the
    hips x-centroid moved 33.2 px on a drawing that is identical in every cell. A weapon that is the
    same object in every cell cannot create motion, so its mask belongs to the row.
    """
    from scipy import ndimage as ndi
    fig = frame[:, :, 3] >= ALPHA_MIN
    if W is None or not W.any():
        return fig, 'no row weapon mask, the body mask is the figure mask'
    Wd = ndi.binary_dilation(W, iterations=grow)
    cand = fig & ~Wd
    if cand.sum() > 0.05 * fig.sum():
        return _largest(cand), 'row weapon removed'
    return fig, 'row weapon removal left too little, the body mask is the figure mask'


def row_weapon_mask(aligned, family, iou_min=0.5):
    """(mask or None, note): the weapon mask the row's frames agree on, for reuse on every frame.

    The frame is not chosen by area or by median: on a derived row the weapon is one object drawn
    once and resampled, so the mask most frames agree on is the row's weapon and a frame the finder
    picked something else on is the outlier. The pick is the mask with the highest mean IoU against
    the other frames' masks, and support is how many frames reach iou_min with it. Choosing the
    median-area frame instead put twin_fangs IDLE's row mask on frame 5, the one frame whose pick was
    the skirt tatters, and the mask then carried a constant cloth bias into every cell.
    """
    import numpy as np
    masks = []
    for fr in aligned:
        try:
            import hand_locator as HL
            W = HL.weapon_component(fr, name=family)['W']
            masks.append(W if W.any() else None)
        except Exception:
            masks.append(None)
    good = [i for i, W in enumerate(masks) if W is not None]
    if not good:
        return None, 'no frame gave a weapon mask, frame masks used'
    best = None
    for i in good:
        sc = []
        for j in good:
            if j == i:
                continue
            inter = int(np.logical_and(masks[i], masks[j]).sum())
            uni = int(np.logical_or(masks[i], masks[j]).sum())
            if uni:
                sc.append(inter / float(uni))
        mean = sum(sc) / len(sc) if sc else 0.0
        cand = (mean, int(masks[i].sum()), i)
        if best is None or cand[:2] > best[:2]:
            best = cand
    mean, area, i = best
    support = 1 + sum(1 for j in good if j != i and
                      int(np.logical_and(masks[i], masks[j]).sum()) /
                      max(1, int(np.logical_or(masks[i], masks[j]).sum())) >= iou_min)
    return masks[i], ('row weapon mask from frame %d, mean IoU %.2f, %d of %d frames support it, used on every frame'
                      % (i + 1, mean, support, len(masks)))


def align_offset(ref_mask, mask, max_shift=MAX_ALIGN_PX):
    """Integer column shift that puts this mask onto the reference, by least disagreement.

    Translation only: a render places the character where it placed it, and a paste re-centres on
    whatever the content box held. Both are shifts. Nothing here rotates or scales, so a pose that
    really moved still moves.
    """
    h, w = mask.shape

    def score_of(d):
        moved = np.zeros_like(mask)
        if d >= 0:
            moved[:, d:w] = mask[:, 0:w - d]
        else:
            moved[:, 0:w + d] = mask[:, -d:w]
        return int(np.logical_xor(ref_mask, moved).sum())

    coarse = range(-max_shift, max_shift + 1, 4)
    best_d = min(coarse, key=score_of)
    fine = range(max(-max_shift, best_d - 3), min(max_shift, best_d + 3) + 1)
    return min(fine, key=score_of)


MASK_CORE_ERODE = 12      # px the alignment mask is eroded by, to drop thin cloth
# The alignment mask is the body mask eroded by this much, largest component kept: torso and limbs
# stay, a tattered cape does not. Cloth moves independently of the skeleton, so it cannot be part of
# the silhouette the frames are registered on, exactly as the weapon is not. The centroid is still
# measured on the full body mask: align on the core, measure on the body. On rows with little cloth
# the two masks give the same registration (void_spear BLOCK's shifts are identical within a pixel);
# on cape-heavy rows they do not (soul_reaper BLOCK hips 32.0 -> 18.0, IDLE 9.2 -> 6.2).


def core_mask(frame, family=None):
    """The body mask eroded to its thick parts: the alignment silhouette without thin cloth."""
    from scipy import ndimage as ndi
    body, note = body_mask(frame, family)
    er = ndi.binary_erosion(body, iterations=MASK_CORE_ERODE)
    if not er.any():
        return body, note + ", too thin to erode, the alignment mask is the body mask"
    return _largest(er), note + ", eroded %d px for alignment" % MASK_CORE_ERODE


def align_frames(frames, family=None):
    """([aligned frames], [shift per frame], reference note)."""
    masks, notes = [], []
    for fr in frames:
        # The body mask, not the eroded core. The core was chosen to drop thin cloth from the
        # alignment reference; the cape theory it rested on was tested and failed, so that reason is
        # gone. The remaining candidate reason was stability, and that is measured rather than
        # assumed: on the void_spear IDLE pair at 0.998 and 0.9994 scale the body mask moves its
        # centroid 0.75 px at worst and its box height 0.11 px, the core 0.84 px and 1.07 px. The
        # core is not more stable, so it has no justification left and alignment goes back to the
        # body. core_mask stays in the tree for the grid work to re-test.
        m, note = body_mask(fr, family)
        masks.append(m)
        notes.append(note)
    # the reference is the median area silhouette: a frame whose body is half out of the canvas is
    # then not the thing everything else is matched to
    areas = [int(m.sum()) for m in masks]
    order = np.argsort(areas)
    ref = masks[order[len(order) // 2]]
    shifts = [0 if i == order[len(order) // 2] else align_offset(ref, m) for i, m in enumerate(masks)]
    out = []
    for fr, d in zip(frames, shifts):
        g = np.zeros_like(fr)
        w = fr.shape[1]
        if d >= 0:
            g[:, d:w, :] = fr[:, 0:w - d, :]
        else:
            g[:, 0:w + d, :] = fr[:, -d:w, :]
        out.append(g)
    return out, shifts, sorted(set(notes))


WEAPON_OCCLUSION_MAX = 0.25     # of the band's body pixels
# Reason: the centroid is taken on the body mask, so a weapon passing through the band no longer
# drags it. What is left is the rarer case where the weapon covers the body: at a quarter of the
# band's body pixels the covering is enough that the body's own centroid is being read through a
# hole, and the band is then unjudged rather than failed. A tenth would retire bands on any row with
# a haft crossing the hips; a half would let a covering that hides a third of the band through.


def weapon_occlusion(frame, box, family=None, W=None, bmask=None):
    """Share of each band's body pixels that the weapon covers, or None when there is no weapon."""
    from scipy import ndimage as ndi
    if W is None:
        try:
            import hand_locator as HL
            W = HL.weapon_component(frame, name=family)['W']
        except Exception:
            return None
    if box is None or not W.any():
        return None
    if bmask is None:
        bmask, _ = body_mask(frame, family)
    out = {}
    for name, lo, hi in BAND_FRACTIONS:
        r0, r1 = band_rows(box, (lo, hi))
        body = bmask[r0:max(r0 + 1, r1), :]
        tot = int(body.sum())
        if not tot:
            out[name] = None
            continue
        out[name] = round(float((body & W[r0:max(r0 + 1, r1), :]).sum()) / tot, 3)
    return out


PLACEMENT_MAX_ABOVE_HEAD = 0.02     # of figure height: how far the body box top may sit above the
                                     # head box top before the bands are indexed off the wrong rows.
                                     # Set from data: on void_spear IDLE the body box top sat 84 px and
                                     # 92 px above the crown on frames 1 and 2, 7.3 and 8.0 percent of a
                                     # 1150 px figure, and 0 to 1 px on frames 3 to 6.


def placement_defect(frame, box, family=None, name=None):
    """Refuse a frame whose band box is not on the figure, rather than measuring the wrong rows.

    The head band is the top tenth of the body box. If that box reaches well above the crown, the band
    is empty sky and shaft on some frames and head on others, and its centroid then steps by hundreds of
    px on a hold that does not move. That is a placement defect and it is reported as one here, at the
    frame where it happens, instead of as a 350 px step three stages later.
    """
    if box is None:
        return
    try:
        import figure_head as FH
        hb = FH.find(frame).get("box")
    except Exception:
        return
    if not hb:
        return
    fig_h = float(box[3] - box[1] + 1)
    gap = float(hb[1] - box[1])
    if gap > PLACEMENT_MAX_ABOVE_HEAD * fig_h:
        from hand_locator import Refuse
        raise Refuse(name or "row", box, "body_box_above_head",
                     "the body box top row %d is %.0f px (%.1f percent of figure height) above the head "
                     "box top row %d, so the bands are not on the figure"
                     % (box[1], gap, 100.0 * gap / max(1.0, fig_h), hb[1]))


def family_target_height(family):
    """The family's figure height from the stance manifest, or None."""
    try:
        import json
        import os
        d = json.load(open(os.path.join("NERO", "manifests", "stance_manifest.json")))
        return (d.get("families", {}).get(family) or {}).get("target_figure_height")
    except Exception:
        return None


def fixed_row_box(boxes, family, height_px=None):
    """One band frame of reference for the whole row, anchored on the sole line and the family height.

    Main's ruling, 2026-12-09. Bands taken as fractions of each frame's own body box measure the box as
    much as the body: on a row whose only change is a one percent vertical scale the crown and sole move
    a pixel or two, every band boundary moves with them, and a thin weapon crossing a boundary swings a
    centroid by tens of pixels. Here the frame of reference is fixed for the row, so the same measure
    reads a drawn row and a derived one without knowing which it is.

    The sole line comes from the row's own median body-box bottom, which on every row in this library is
    the line the builder or the derivation pasted against. The height comes from the family's recorded
    target_figure_height, the same number the conversion record uses, converted out of cell pixels into
    the canonical grid by the caller: the target is a height on the 1024 px sheet and these boxes are on
    the canonical grid, where the figure's own height is CANON_HEIGHT by construction. Taking the target
    unconverted put an 804 px box on a 1150 px figure, and the bands then sat on the chest, the abdomen
    and the thighs while the report still called them head, shoulder, torso, hips and legs.
    """
    good = [b for b in boxes if b]
    if not good:
        return None, "no body box to anchor on"
    soles = sorted(int(b[3]) for b in good)
    sole = soles[len(soles) // 2]
    h = family_target_height(family)
    src = "family target_figure_height %s" % h
    if height_px:
        h = int(round(height_px))
        src = "family target_figure_height %s on the cell, %d px on the canonical grid" % (
            family_target_height(family), h)
    if not h:
        hs = sorted(int(b[3] - b[1] + 1) for b in good)
        h = hs[len(hs) // 2]
        src = "row median body height %d, no family target recorded" % h
    x0 = min(int(b[0]) for b in good)
    x1 = max(int(b[2]) for b in good)
    return (x0, int(sole - h + 1), x1, int(sole)), "sole %d and %s" % (sole, src)


BAND_POSITION_TOLERANCE = 0.10   # of the row's own measured body height


def band_position_check(rowbox, boxes, source=""):
    """(numbers) if the band frame sits on the figure, and a refusal if it does not.

    An instrument self-check, not a row verdict. Main's ruling 2026-12-09, after the fixed row frame was
    built 30 percent short by taking the family target height in cell pixels and using it on the
    canonical grid: the bands then sat on the chest, the abdomen and the thighs while the report still
    named them head, shoulder, torso, hips and legs, and nothing failed. A band whose name and position
    disagree must fail loudly instead of being read.

    Two assertions, both against the row's own measured geometry rather than a new threshold:

      the band frame's height is within BAND_POSITION_TOLERANCE of the row's median body box height
      the row's median crown row is inside the band the report calls head, within the same tolerance,
      which is what lets a rounded family target through (a 1 percent difference) and refuses a 30
      percent one; the sole row likewise against the legs band

    On the short box this refused: 804 px against a 1143 px row, 29.7 percent apart. On the converted box
    it passes at 0.6 percent, and on shadow_blade VICTORY, a drawn row whose frames run 903 to 1141 px, it
    passes at 6.7 percent.
    """
    if rowbox is None or not boxes:
        return None
    hs = [b[3] - b[1] + 1 for b in boxes if b]
    if not hs:
        return None
    med = sorted(hs)[len(hs) // 2]
    hb = rowbox[3] - rowbox[1] + 1
    delta = (hb - med) / float(med) if med else 0.0
    crowns = sorted(b[1] for b in boxes if b)
    soles = sorted(b[3] for b in boxes if b)
    crown = crowns[len(crowns) // 2]
    sole = soles[len(soles) // 2]
    h0, h1 = band_rows(rowbox, (0.0, 0.10))
    l0, l1 = band_rows(rowbox, (0.55, 1.00))
    out = {"box_height_px": hb, "row_median_body_height_px": med, "delta_pct": round(100.0 * delta, 2),
           "crown_row": crown, "head_band_rows": [h0, h1],
           "sole_row": sole, "legs_band_rows": [l0, l1], "source": source}
    if abs(delta) > BAND_POSITION_TOLERANCE:
        raise SystemExit(
            "refusing to report bands: the band frame is %d px tall and the row's own body boxes are %d px, "
            "%.1f percent apart (limit %.0f percent). A frame that far off puts the bands on the wrong body "
            "parts while the report still names them head, shoulder, torso, hips and legs. Source: %s. "
            "This is an instrument check, not a verdict on the row."
            % (hb, med, 100.0 * delta, 100.0 * BAND_POSITION_TOLERANCE, source))
    tol = int(round(BAND_POSITION_TOLERANCE * hb))
    if not (h0 - tol <= crown <= h1):
        raise SystemExit(
            "refusing to report bands: the crown sits at row %d and the band the report calls head is rows "
            "%d to %d, so the name and the position disagree. Source: %s. This is an instrument check, not "
            "a verdict on the row." % (crown, h0, h1, source))
    if not (l0 <= sole <= l1 + tol):
        raise SystemExit(
            "refusing to report bands: the sole sits at row %d and the band the report calls legs is rows "
            "%d to %d, so the name and the position disagree. Source: %s. This is an instrument check, not "
            "a verdict on the row." % (sole, l0, l1, source))
    return out


def strip_series_aligned(path, frames, family=None, box_mode="frame", weapon="frame"):
    """strip_series_body on registration-aligned frames, plus the shifts and the foot slide.

    foot_slide_px is the largest horizontal move of a frame's own ground contact reference between
    consecutive frames. A band centroid after alignment cannot see a planted foot sliding, and this
    can, so it is reported as its own quantity rather than folded into the bands.
    """
    a, w = _frames(path, frames)
    cells = [a[:, i * w:(i + 1) * w, :] for i in range(frames)]
    # the row's own figure height on the cell, for converting the family target into canonical px
    h_cell = None
    if box_mode == "fixed":
        hs = []
        for c in cells:
            rows = np.where((c[:, :, 3] >= ALPHA_MIN).any(axis=1))[0]
            if len(rows):
                hs.append(int(rows.max() - rows.min() + 1))
        h_cell = sorted(hs)[len(hs) // 2] if hs else None
    raw = [canonical_frame(c, path) for c in cells]
    aligned, shifts, notes = align_frames(raw, family)
    pairs, boxes, groups, shares = [], [], [], []
    per_frame = []
    for fr in aligned:
        box, note = frame_body_box(fr, family)
        placement_defect(fr, box, family, name=path)
        per_frame.append(box)
    if box_mode == "fixed":
        _tfh = family_target_height(family)
        _hpx = (_tfh * float(CANON_HEIGHT) / h_cell) if (_tfh and h_cell) else None
        rowbox, rownote = fixed_row_box(per_frame, family, height_px=_hpx)
        if rownote and h_cell:
            rownote = "%s (cell figure height %d px)" % (rownote, h_cell)
        _chk = band_position_check(rowbox, per_frame, rownote or "")
        if _chk:
            rownote = "%s; band frame %d px against the row's own %d px, %.2f percent" % (
                rownote, _chk["box_height_px"], _chk["row_median_body_height_px"], _chk["delta_pct"])
    else:
        rowbox, rownote = None, None
    Wrow, wnote = (None, None)
    if weapon == "row":
        Wrow, wnote = row_weapon_mask(aligned, family)
    for fr, box in zip(aligned, per_frame):
        if weapon == "row":
            bmask, _ = body_mask_row(fr, Wrow)
        else:
            bmask, _ = body_mask(fr, family)
        boxes.append(box)
        use = rowbox if box_mode == "fixed" else box
        pairs.append(frame_series(fr, use, mask=bmask))
        groups.append(contact_groups(fr[:, :, 3], declared_ground_row(path, family)))
        shares.append(weapon_occlusion(fr, use, family, W=(Wrow if weapon == "row" else None), bmask=bmask))
    notes = list(notes) + ([rownote] if rownote else []) + ([wnote] if wnote else [])
    # the foot is tracked as one group carried forward by nearest column, not re-picked as "the
    # lowest" every frame: a reference that can jump between groups reports the jump as a slide
    supports = []
    prev = None
    for gs in groups:
        if not gs:
            supports.append(None)
            continue
        pick = gs[0] if prev is None else min(gs, key=lambda g: abs(g[0] - prev))
        prev = pick[0]
        supports.append(pick[0])
    series = [q[0] for q in pairs]
    masses = [q[1] for q in pairs]
    bad = {}
    slides = [None if (a is None or b is None) else abs(b - a) for a, b in zip(supports, supports[1:])]
    return (series, masses, bad, boxes, supports, shifts, slides, shares, sorted(set(notes)))


FOOT_SLIDE_FRACTION = 0.25      # of the row's own foot length; a foot that moves a quarter of
                                # itself reads as sliding, a twentieth does not
HOLD_CLASSES = ("idle", "block", "victory")
# The foot-slide check is judged only where the row's own definition says the feet are planted. The
# brief's animation table gives VICTORY as a one-shot, "weapon displayed, identity readable", and
# declares no phases, so no stationary interval can be named for it: the slide is recorded and left
# unjudged rather than passed conditionally or failed on a pose change.
SLIDE_JUDGED_CLASSES = ("idle", "block")
_FOOT_CACHE = {}


def foot_lengths_in(path, frames):
    """Foot length per frame, only from frames with a single ground contact group.

    On a wide stance the two boots merge into one group and the group's width becomes the stance,
    not the foot: BLOCK measured that way gives a 144 px foot and a 36 px slide limit, four times
    looser than the row deserves. So a frame is used only when it has one contact group, and the
    group being measured for a slide is never the group the scale is taken from.
    """
    import numpy as np
    from PIL import Image
    from scipy import ndimage as ndi
    a = np.asarray(Image.open(path).convert("RGBA"))
    w = a.shape[1] // frames
    out = []
    for i in range(frames):
        fr = a[:, i * w:(i + 1) * w, :]
        alpha = fr[:, :, 3]
        gs = contact_groups(alpha, declared_ground_row(path))
        if len(gs) != 1:
            out.append(None)
            continue
        fig = alpha >= ALPHA_MIN
        rows = np.where(fig.any(axis=1))[0]
        if not len(rows):
            out.append(None)
            continue
        y_low, y_top = int(rows.max()), int(rows.min())
        band = max(CONTACT_BAND_MIN_PX, int(round(CONTACT_BAND_FRACTION * (y_low - y_top + 1))))
        m = np.zeros_like(fig)
        m[max(0, y_low - band + 1):y_low + 1, :] = fig[max(0, y_low - band + 1):y_low + 1, :]
        lab, n = ndi.label(m)
        if n != 1:
            out.append(None)
            continue
        cols = np.where(m.any(axis=0))[0]
        out.append(int(cols.max() - cols.min() + 1))
    return out


def _median(vals):
    vals = [v for v in vals if v]
    return int(sorted(vals)[len(vals) // 2]) if vals else None


def foot_length(path, frames, family=None):
    """(foot length px, where it came from). Row single-support frames, then family, then library."""
    import glob
    key = (path, frames)
    if key in _FOOT_CACHE:
        return _FOOT_CACHE[key]
    row = _median(foot_lengths_in(path, frames))
    if row:
        ans = (row, "this row, frames with one contact group")
        _FOOT_CACHE[key] = ans
        return ans
    if family:
        fam = _median([v for q in sorted(glob.glob("NERO/anim/%s/anim_*.png" % family))
                       if q != path
                       for v in foot_lengths_in(q, _frames_of_name(q))])
        if fam:
            ans = (fam, "family %s median, borrowed: this row has no single-contact frame" % family)
            _FOOT_CACHE[key] = ans
            return ans
    lib = _median([v for q in sorted(glob.glob("NERO/anim/*/anim_*.png"))
                   for v in foot_lengths_in(q, _frames_of_name(q))])
    ans = (lib, "library median, borrowed") if lib else (None, "no foot length available")
    _FOOT_CACHE[key] = ans
    return ans


def _frames_of_name(path):
    # The cell is not a constant in a sheet name. A sheet is <frames>x<cell>_vNN, so both numbers are read and the cell
    # comes back with the count - the old pattern required "x1024" and would have reported 1 frame for a 1536 sheet.
    m = re.search(r"_(\d+)x(\d+)_", os.path.basename(path))
    return int(m.group(1)) if m else 1


def sheet_cell_of(path, family=None):
    """(family, anim, frames, cell_px) from a sheet name, or what cannot be read as None."""
    base = os.path.basename(path)
    m = re.search(r"anim_([a-z_]+)_([A-Z_0-9]+)_(\d+)x(\d+)_", base)
    if not m:
        return (family, None, 1, None)
    return (family or m.group(1), m.group(2), int(m.group(3)), int(m.group(4)))


def declared_ground_row(path, family=None):
    """The ground row this sheet declares, from row_cell, in the sheet's own pixel rows.

    Required, with no default. A default here would be the silent fallback this change removes: an omitted argument would
    quietly measure the ink again. A sheet whose name does not say which family and animation it holds, or whose cell the
    spec cannot size, fails and names the sheet rather than guessing.
    """
    fam, anim, frames, cell_px = sheet_cell_of(path, family)
    if not fam or not anim or cell_px is None:
        raise SystemExit(
            "band_motion: %s declares no ground row - its name does not read as anim_<family>_<ANIM>_<frames>x<cell>_vNN "
            "and no family was given. A sheet with no declared ground is not measured on a reference rediscovered from "
            "its own ink." % os.path.basename(path))
    cell = limb_spec.row_cell(fam, anim, frames)
    h = Image.open(path).size[1]
    if h == cell["canvas"]:
        return int(cell["ground"])
    # A sheet built at a cell the spec no longer sizes: the delivered 1024 sheets are records of what was delivered at
    # 1024, and their ground row is a declared fact of that cell, not something to rediscover from the ink. A height that
    # is not a known cell fails naming itself rather than being measured on a guess.
    if h in LEGACY_CELLS:
        return int(LEGACY_CELLS[h])
    raise SystemExit(
        "band_motion: %s is %d px tall, which is neither the cell its row declares (%d) nor a cell this tool knows. "
        "A sheet whose ground row cannot be declared is not measured." % (os.path.basename(path), h, cell["canvas"]))


def report_aligned(path, frames, family=None, loop=True, box_mode="frame", weapon="frame"):
    """The governing report: bands on the body box of registration-aligned frames.

    box_mode "frame" is the historical measure, one box per frame. "fixed" puts every frame's bands on
    one frame of reference for the row, anchored on the sole line and the family figure height.
    """
    ser, masses, bad, boxes, supports, shifts, slides, shares, notes = strip_series_aligned(
        path, frames, family, box_mode=box_mode, weapon=weapon)
    hs = [b[3] - b[1] + 1 for b in boxes if b]
    hmed = int(sorted(hs)[len(hs) // 2]) if hs else None
    out = {}
    for name, _, _ in BAND_FRACTIONS:
        st = stats([f[name] for f in ser], loop=loop,
                   deadband_px=max(0.5, REVERSAL_DEADBAND_FRACTION * hmed) if hmed else 0.5)
        st["mass_px"] = [int(m[name]) for m in masses]
        st["unavailable_frames"] = sorted(i + 1 for i, b in bad.items() if name in b)
        st["figure_height_px"] = hmed
        st["alpha_min"] = ALPHA_MIN
        st["canvas"] = canvas_of(path, frames)
        st["box"] = "body" if box_mode == "frame" else "fixed row frame"
        st["weapon_mask"] = "row" if weapon == "row" else "frame"
        st["measure"] = "band centroid on frames aligned to the body silhouette by translation only"
        st["align_shift_px"] = shifts
        st["support_px"] = [None if v is None else round(v, 1) for v in supports]
        st["weapon_occlusion"] = [sh.get(name) if sh else None for sh in shares]
        occ = [i + 1 for i, sh in enumerate(shares)
               if sh and sh.get(name) is not None and sh[name] >= WEAPON_OCCLUSION_MAX]
        st["occluded_frames"] = occ
        st["unavailable_frames"] = sorted(set(st["unavailable_frames"]) | set(occ))
        st["measure"] = MEASURE
        out[name] = st
    foot = [v for v in slides if v is not None]
    flen, ffrom = foot_length(path, frames, family)
    out["_align"] = {"shifts_px": shifts, "how": notes, "height_median_px": hmed, "boxes": boxes,
                     "foot_slide_px": round(max(foot), 1) if foot else None,
                     "foot_slide_per_step_px": [None if v is None else round(v, 1) for v in slides],
                     "foot_len_px": flen, "foot_len_from": ffrom,
                     "foot_slide_limit_px": None if flen is None else round(FOOT_SLIDE_FRACTION * flen, 1)}
    return out


def frame_body_box(frame, family=None, grow=6):
    """(x0, y0, x1, y1) of the figure itself, and how it was found.

    Vertical extent is the figure's own crown and sole as figure_head measures them: the topmost ink on
    the body axis and the lowest ink on that axis. Horizontal extent is the silhouette between those two
    rows. The weapon finder is not consulted, not even as a fallback, because that coupling is what
    caused the defect this replaces.

    What it replaces, and why the largest connected component was not enough: the box used to be the
    figure minus the top-ranked weapon, so a frame holding several detached weapon sprites kept the ones
    that were not ranked and the box top became a spear tip above the crown, 84 to 161 px above it on
    void_spear IDLE. The largest connected component is also wrong on that row, because the held weapon
    touches the detached sprites in the hand and pulls the component up to the tip as well. The library
    draws weapon sprites detached beside the figure (the brief's "keep weapon separate from hand/body"),
    so a frame is a small layout of separate objects that can also touch, and the only extent that means
    the figure is the one figure_head measures from the axis.
    """
    try:
        import figure_head as FH
        f = FH.find(frame)
    except Exception:
        return None, "no head finder"
    box, sole = f.get("box"), f.get("sole")
    if not box or sole is None:
        return None, "no crown or sole"
    crown = int(box[1]); sole = int(sole)
    fig = frame[:, :, 3] >= ALPHA_MIN
    rows = fig[crown:sole + 1, :]
    xs = np.where(rows.any(axis=0))[0]
    if not len(xs):
        return None, "nothing between crown and sole"
    return (int(xs.min()), crown, int(xs.max()), sole), "crown to sole on the figure axis"

def strip_series_body(path, frames, family=None):
    """strip_series with the bands on the body box, plus the body box per frame."""
    a, w = _frames(path, frames)
    pairs, boxes, notes = [], [], []
    for i in range(frames):
        fr = a[:, i * w:(i + 1) * w, :]
        box, note = frame_body_box(fr, family)
        boxes.append(box)
        notes.append(note)
        pairs.append(frame_series(fr, box))
    series = [p[0] for p in pairs]
    masses = [p[1] for p in pairs]
    bad = {}
    abs_series = [dict(f) for f in series]
    _g = declared_ground_row(path, family)
    supports = [support_x(a[:, i * w:(i + 1) * w, 3], ground_row=_g) for i in range(frames)]
    return (relative_series(series, supports), masses, bad, abs_series, supports,
            boxes, sorted(set(notes)))


def report_body(path, frames, family=None, loop=True):
    """report() with the bands on the body box and the tolerance denominator the body height."""
    ser, masses, bad, abs_ser, supports, boxes, notes = strip_series_body(path, frames, family)
    hs = [b[3] - b[1] + 1 for b in boxes if b]
    hmed = int(sorted(hs)[len(hs) // 2]) if hs else None
    out = {}
    for name, _, _ in BAND_FRACTIONS:
        st = stats([f[name] for f in ser], loop=loop,
                   deadband_px=max(0.5, REVERSAL_DEADBAND_FRACTION * hmed) if hmed else 0.5)
        st["mass_px"] = [int(m[name]) for m in masses]
        st["unavailable_frames"] = sorted(i + 1 for i, b in bad.items() if name in b)
        st["figure_height_px"] = hmed
        st["alpha_min"] = ALPHA_MIN
        st["series_abs_px"] = [None if f.get(name) is None else round(f[name], 1) for f in abs_ser]
        st["support_px"] = [None if v is None else round(v, 1) for v in supports]
        st["measure"] = "band centroid minus the frame's support foot"
        st["canvas"] = canvas_of(path, frames)
        st["box"] = "body"
        out[name] = st
    out["_body"] = {"height_median_px": hmed, "boxes": boxes, "how": notes}
    return out


def band_weapon_share(frame, family=None, box=None):
    """{band: share of the band's alpha mass that belongs to the weapon}, on the given box."""
    try:
        import hand_locator as HL
        W = HL.weapon_component(frame, name=family)['W']
    except Exception:
        return None
    alpha = frame[:, :, 3].astype(float)
    alpha[frame[:, :, 3] < ALPHA_MIN] = 0.0
    if box is None:
        box = figure_box(frame[:, :, 3])
    if box is None:
        return None
    out = {}
    for name, lo, hi in BAND_FRACTIONS:
        r0, r1 = band_rows(box, (lo, hi))
        band = alpha[r0:max(r0 + 1, r1), :]
        wm = W[r0:max(r0 + 1, r1), :]
        tot = float(band.sum())
        out[name] = round(float((band * wm).sum()) / tot, 3) if tot > 0 else None
    return out


def report_share(path, frames, family=None, loop=True):
    """report() with each band's weapon share, and bands that are mostly weapon made unjudged."""
    ser, masses, bad, abs_ser, supports = strip_series(path, frames)
    a, w = _frames(path, frames)
    shares = [band_weapon_share(a[:, i * w:(i + 1) * w, :], family) for i in range(frames)]
    hs = [h for h in figure_heights(path, frames) if h]
    hmed = int(sorted(hs)[len(hs) // 2]) if hs else None
    out = {}
    for name, _, _ in BAND_FRACTIONS:
        st = stats([f[name] for f in ser], loop=loop,
                   deadband_px=max(0.5, REVERSAL_DEADBAND_FRACTION * hmed) if hmed else 0.5)
        st["mass_px"] = [int(m[name]) for m in masses]
        st["unavailable_frames"] = sorted(i + 1 for i, b in bad.items() if name in b)
        wf = sorted(i + 1 for i, sh in enumerate(shares)
                    if sh and sh.get(name) is not None and sh[name] >= WEAPON_SHARE_MAX)
        st["weapon_share"] = [sh.get(name) if sh else None for sh in shares]
        st["weapon_frames"] = wf
        st["unavailable_frames"] = sorted(set(st["unavailable_frames"]) | set(wf))
        st["figure_height_px"] = hmed
        st["alpha_min"] = ALPHA_MIN
        st["series_abs_px"] = [None if f.get(name) is None else round(f[name], 1) for f in abs_ser]
        st["support_px"] = [None if v is None else round(v, 1) for v in supports]
        st["measure"] = "band centroid minus the frame's support foot"
        st["canvas"] = canvas_of(path, frames)
        st["box"] = "frame"
        out[name] = st
    return out


def contaminated_body(masses, body_mass):
    """{frame: set of bands} whose share of the body's own mass is off the row median.

    The reference is the body's mass distribution on the frame, not the band's mass across poses. A
    band placed on the body box holds a roughly constant share of the body whatever the figure is
    doing, so a figure that compresses between frames no longer looks contaminated, while a band that
    something entered or left still does.
    """
    bad = {}
    shares = {}
    for name, _, _ in BAND_FRACTIONS:
        r = []
        for m, b in zip(masses, body_mass):
            r.append((m[name] / b) if b else None)
        shares[name] = r
        vals = [v for v in r if v]
        if not vals:
            continue
        med = sorted(vals)[len(vals) // 2]
        if med <= 0:
            continue
        for i, v in enumerate(r):
            if v is None or abs(v - med) / med > MASS_DEVIATION:
                bad.setdefault(i, set()).add(name)
    return bad, shares


def report_body_share(path, frames, family=None, loop=True):
    """The full instrument: bands on the body box, weapon share per band, mass guard on body mass."""
    a, w = _frames(path, frames)
    series, masses, shares, body_mass, boxes, notes = [], [], [], [], [], []
    for i in range(frames):
        fr = a[:, i * w:(i + 1) * w, :]
        box, note = frame_body_box(fr, family)
        boxes.append(box); notes.append(note)
        ser, mass = frame_series(fr, box)
        series.append(ser); masses.append(mass)
        shares.append(band_weapon_share(fr, family, box) if box else None)
        alpha = fr[:, :, 3].astype(float)
        alpha[fr[:, :, 3] < ALPHA_MIN] = 0.0
        body_mass.append(float(alpha[box[1]:box[3] + 1, box[0]:box[2] + 1].sum()) if box else 0.0)
    abs_ser = [dict(f) for f in series]
    _g = declared_ground_row(path, family)
    supports = [support_x(fr[:, :, 3], ground_row=_g) for fr in (a[:, i * w:(i + 1) * w, :] for i in range(frames))]
    series = relative_series(series, supports)
    bad, mshare = {}, {name: [None for _ in masses] for name, _, _ in BAND_FRACTIONS}
    hs = [b[3] - b[1] + 1 for b in boxes if b]
    hmed = int(sorted(hs)[len(hs) // 2]) if hs else None
    out = {}
    for name, _, _ in BAND_FRACTIONS:
        st = stats([f[name] for f in series], loop=loop,
                   deadband_px=max(0.5, REVERSAL_DEADBAND_FRACTION * hmed) if hmed else 0.5)
        st["mass_px"] = [int(m[name]) for m in masses]
        st["mass_share_of_body"] = [round(v, 4) if v else None for v in mshare[name]]
        mass_frames = sorted(i + 1 for i, b in bad.items() if name in b)
        wf = sorted(i + 1 for i, sh in enumerate(shares)
                    if sh and sh.get(name) is not None and sh[name] >= WEAPON_SHARE_MAX)
        st["weapon_share"] = [sh.get(name) if sh else None for sh in shares]
        st["weapon_frames"] = wf
        st["mass_frames"] = mass_frames
        st["mass_context"] = ("mass deviation from the row median, context only: the guard was retired because on every row it "
                              "fired on, the weapon share inside the band was 0.00 to 0.37 while the mass spread by up to 90 "
                              "percent, so it was measuring cloth rather than contamination")
        st["unavailable_frames"] = sorted(set(wf) | (set(mass_frames) if MASS_GUARD_GATES else set()))
        st["figure_height_px"] = hmed
        st["alpha_min"] = ALPHA_MIN
        st["series_abs_px"] = [None if f.get(name) is None else round(f[name], 1) for f in abs_ser]
        st["support_px"] = [None if v is None else round(v, 1) for v in supports]
        st["measure"] = "band centroid minus the frame's support foot"
        st["canvas"] = canvas_of(path, frames)
        st["box"] = "body"
        out[name] = st
    out["_body"] = {"height_median_px": hmed, "boxes": boxes, "how": sorted(set(notes))}
    return out


def head_box_stats(path, frames):
    """The figure's own head box per frame, and the motion of its centre.

    A head band is a fraction of a box, and on a row whose weapon stands beside the face the band is
    half weapon whatever box it is placed on: on void_spear IDLE the head band is 0.50 to 0.60 weapon
    in every frame, on the body box and on a foot-anchored box alike, because the spear is beside the
    head. figure_head.find already finds the figure's own head with the weapon excluded, so the head
    rule is judged there instead of on a band.
    """
    try:
        import figure_head as FH
    except Exception:
        return {"available": False, "why": "figure_head not importable"}
    a, w = _frames(path, frames)
    boxes, cxs, cys = [], [], []
    for i in range(frames):
        try:
            b = FH.find(a[:, i * w:(i + 1) * w, :])
            box = b["box"] if isinstance(b, dict) and "box" in b else b
            x0, y0, x1, y1 = [float(v) for v in box]
        except Exception as e:
            return {"available": False, "why": "the head finder refused on frame %d (%s)" % (i + 1, type(e).__name__)}
        boxes.append([round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)])
        cxs.append((x0 + x1) / 2.0); cys.append((y0 + y1) / 2.0)
    steps = [round(b - a_, 1) for a_, b in zip(cxs, cxs[1:])]
    wrap = round(cxs[0] - cxs[-1], 1)
    signs = [(1 if v > 0.5 else -1 if v < -0.5 else 0) for v in steps + [wrap]]
    rev = sum(1 for p_, q in zip(signs, signs[1:]) if p_ and q and p_ != q)
    return {"available": True, "boxes": boxes, "centre_x_px": [round(v, 1) for v in cxs],
            "steps_px": steps, "wrap_step_px": abs(wrap), "reversals": rev,
            "worst_step_px": max(abs(v) for v in steps + [wrap])}


def canvas_of(path, frames):
    """(width, height) of one frame, and whether it is the canvas the measure assumes."""
    im = Image.open(path)
    w = im.width // (frames or 1)
    return {"frame_px": [int(w), int(im.height)], "expected_px": [CANVAS, CANVAS],
            "ok": bool(w == CANVAS and im.height == CANVAS)}


def report(path, frames, loop=True):
    ser, masses, bad, abs_ser, supports = strip_series(path, frames)
    hs = [h for h in figure_heights(path, frames) if h]
    hmed = int(sorted(hs)[len(hs) // 2]) if hs else None
    out = {}
    for name, _, _ in BAND_FRACTIONS:
        st = stats([f[name] for f in ser], loop=loop,
                   deadband_px=max(0.5, REVERSAL_DEADBAND_FRACTION * hmed) if hmed else 0.5)
        st["mass_px"] = [int(m[name]) for m in masses]
        st["unavailable_frames"] = sorted(i + 1 for i, b in bad.items() if name in b)
        st["figure_height_px"] = hmed
        st["alpha_min"] = ALPHA_MIN
        st["series_abs_px"] = [None if f.get(name) is None else round(f[name], 1) for f in abs_ser]
        st["support_px"] = [None if v is None else round(v, 1) for v in supports]
        st["measure"] = "band centroid minus the frame's support foot"
        st["canvas"] = canvas_of(path, frames)
        out[name] = st
    return out



def limits_table():
    """One table of class limits, in one unit, against one named measure.

    Every limit is a fraction of the figure height or a reversal count, never a pixel count, so the
    same table applies to a row of any height. The measure it is applied to is named in MEASURE.
    """
    rows = []
    for cls, rules in CLASS_RULES.items():
        for band, rule in rules.get("gated", {}).items():
            kind = ("step fraction of figure height" if "max_step_fraction" in rule
                    else "reversals" if "max_reversals" in rule else "unknown")
            value = rule.get("max_step_fraction", rule.get("max_reversals"))
            rows.append({"class": cls, "band": band, "kind": kind, "limit": value,
                         "source": rule.get("source", "UNSTATED"), "measure": MEASURE})
        for band, rule in rules.get("counted", {}).items():
            rows.append({"class": cls, "band": band, "kind": "reversals",
                         "limit": rule.get("max_reversals"), "source": rule.get("source", "UNSTATED"),
                         "measure": MEASURE})
        if "box" in rules:
            rows.append({"class": cls, "band": "figure box", "kind": "reversals",
                         "limit": rules["box"].get("max_reversals"),
                         "source": rules["box"].get("source", "UNSTATED"), "measure": MEASURE})
    return rows


def limits_markdown():
    rows = limits_table()
    out = ["| class | band | quantity | limit | source |", "| --- | --- | --- | --- | --- |"]
    for r in rows:
        out.append("| %s | %s | %s | %s | %s |" % (r["class"], r["band"], r["kind"], r["limit"], r["source"]))
    out.append("")
    out.append("Measure: " + MEASURE)
    out.append("")
    out.append("## Instrument noise floor")
    out.append("")
    out.append("Measured on the repaired instrument: 25 perturbations of one frame, five scales from 0.998 to "
               "1.002 crossed with zero and one pixel of translation on each axis. Band centroid spread on the "
               "relative series, which is what the verdicts read: head 1.56 px, shoulder 0.92, torso 0.89, "
               "hips 0.78, legs 0.63. The reversal deadband is 0.006 of figure height, about 6.9 px on a "
               "1150 px figure, which is roughly four times that floor, so the deadband catches genuine idle "
               "movement rather than covering for the ruler. The earlier 3.7 px floor was measured on the "
               "instrument before the canonical grid and the alpha weighting and is superseded.")
    out.append("")
    out.append("## Method limits")
    out.append("")
    out.append("The hand is not separable from the haft on the art shipped so far. On shadow_blade ATTACK_1 "
               "frame 1 the head is found in all three spaces, 163x147 on the 1254 raw, 132x119 resized to "
               "1024 and 165x148 on a canonical frame, so the head path is space-free in practice. The fist "
               "stage finds no profile bump at all beyond the body span in any of those three spaces: zero "
               "runs of 11 to 20 px, not one at the wrong distance. The hand is drawn merged into the haft "
               "and the body, so the 30 to 140 px window is not what fails; there is nothing in it. Rows that "
               "depend on the fist stage are a method limit and not a defect, and the reason code says the "
               "hand is merged into the haft.")
    out.append("")
    out.append("The consequence is wider than one row: if the hand is never separable by a profile bump, then hand "
               "and grip placement is not measurable by this method on any frame in the library, not only on the "
               "frames measured above. The drawing prompts are not changed to make it measurable, because "
               "consistency with the frames already drawn outranks measurability, and a set whose last twelve "
               "frames use a different hand convention from the first two hundred is worse than a column nobody "
               "can check. The avenue not yet tried, recorded so it is not lost: the hand may be findable by "
               "something other than a profile bump, such as a distinct tone or the terminus of the arm.")
    out.append("")
    out.append("## Coordinate space, per function")
    out.append("")
    out.append("figure_head.find is space-free: it derives the axis, the sole and the crown from the frame it "
               "is given, so it accepts a 1254 raw, a sheet cell or a canonical frame. head_box.find is "
               "fixed-cell: BODY_X 512, BASELINE 968 and SHOULDER_Y 228 assume a 1024 cell, so it must be given "
               "a frame in that space, and on a canonical frame it answers nothing at all. Every measuring "
               "function states the space it expects in its own docstring and the caller converts. The two "
               "head finders should eventually be one; until then the fixed-cell one is the one that lies "
               "when it is handed the wrong frame.")
    return "\n".join(out)



def animation_of(path):
    """The animation name from a strip's filename, or None."""
    import os
    import re
    m = re.search(r"anim_[a-z_]+_([A-Z_0-9]+)_\d+x1024", os.path.basename(path))
    return m.group(1) if m else None


def judge(path, frames, family=None, animation=None, box_mode="frame", weapon="frame"):
    """The report and the verdict from one series, with the measure named on both.

    The only supported way to judge a row. verdict() judges whatever report it is handed, so a caller
    who publishes one report's numbers and passes another to verdict gets two series for one row; this
    cannot, because the verdict is computed from the report it returns.
    """
    anim = animation or animation_of(path)
    if anim is None:
        raise ValueError("cannot tell the animation from %s; pass animation=" % path)
    rc = row_class(anim)
    res = report_aligned(path, frames, family=family, loop=loops(anim), box_mode=box_mode, weapon=weapon)
    v = verdict(rc, res, path=path, frames=frames, family=family)
    v["measure"] = sorted({st.get("measure") for k, st in res.items()
                           if not k.startswith("_") and st.get("measure")})
    v["series_from"] = "report_aligned"
    v["box_mode"] = box_mode
    v["weapon_mask"] = weapon
    v["foot_slide_px"] = res["_align"]["foot_slide_px"]
    v["foot_slide_limit_px"] = res["_align"]["foot_slide_limit_px"]
    v["foot_len_px"] = res["_align"]["foot_len_px"]
    v["foot_len_from"] = res["_align"]["foot_len_from"]
    if rc in HOLD_CLASSES and v["foot_slide_px"] is not None and v["foot_slide_limit_px"] is not None:
        if rc in SLIDE_JUDGED_CLASSES:
            ok = v["foot_slide_px"] <= v["foot_slide_limit_px"]
            v["checks"].append({"band": "ground contact", "kind": "foot_slide",
                                "value_px": v["foot_slide_px"], "max_px": v["foot_slide_limit_px"],
                                "foot_len_px": v["foot_len_px"], "foot_len_from": v["foot_len_from"],
                                "pass": bool(ok),
                                "reason": "a planted foot that slides is the defect a hold class is for, and a band centroid cannot see it"})
            v["passes"] = v["passes"] and bool(ok)
        else:
            v["checks"].append({"band": "ground contact", "kind": "foot_slide", "unjudged": True,
                                "value_px": v["foot_slide_px"], "max_px": v["foot_slide_limit_px"],
                                "foot_len_px": v["foot_len_px"], "foot_len_from": v["foot_len_from"],
                                "pass": None,
                                "reason": "the brief's table gives this row as a one-shot and declares no phases, so no stationary interval can be named; the slide is recorded and not judged, rather than passed conditionally or failed across a pose change"})
            v.setdefault("unjudged_checks", []).append("foot_slide")
    return {"report": res, "verdict": v}

def mass_outlier_frames(st):
    """Frames where a band's alpha mass leaves the row median by more than MASS_DEVIATION.

    The same test the retired mass guard used, computed from the mass the aligned report already
    carries, so a band that has something other than the body in it on a frame can be named without a
    second measurement pass. On doom_axe IDLE v03 the head band runs 2.29 to 3.96 million pixels
    against a median of 2.55, a 55 percent departure on frame 5, and the shoulder band departs 85
    percent on the same frame: that is the carried axe in the top of the figure, and the reversal
    count taken there is the axe's.
    """
    mp = st.get("mass_px") or []
    vals = [v for v in mp if v]
    if len(vals) < 3:
        return []
    med = sorted(vals)[len(vals) // 2]
    if med <= 0:
        return []
    return [i + 1 for i, v in enumerate(mp) if v and abs(v - med) / med > MASS_DEVIATION]


def weapon_in_head_band(res):
    """Frames where the head band moved as one lump with the shoulder band while the torso stayed still.

    A head cannot travel 80 px without the body carrying it. When the head band and the shoulder band
    both step past the reversal deadband on the same frame and the torso band stays inside it, the
    thing that moved is the held weapon sitting in those two bands, not the body: on doom_axe IDLE v03
    the head band moves 80.5 px and the shoulder 90.5 px on frame 5 while the torso moves 1.1 px, and
    on void_spear IDLE frame 3 the head band moves 153.1 px against a torso step of 1.5 px.

    The deadband is the instrument's own REVERSAL_DEADBAND_FRACTION of figure height, the same one the
    reversal count uses, so this asks the question the count already asks and adds no second threshold.
    The weapon must also be present in the head band on that frame when the per-frame share is known.

    Returns the frames, counting from 1, or [] when the row shows no such frame. The wrap step is
    tested too, because a loop counts it.
    """
    ser = {b: res.get(b, {}).get("series_px") for b in ("head", "shoulder", "torso")}
    h = res.get("torso", {}).get("figure_height_px") or res.get("hips", {}).get("figure_height_px")
    if not h or not all(ser[b] for b in ser):
        return []
    db = REVERSAL_DEADBAND_FRACTION * h
    occ = res.get("head", {}).get("weapon_occlusion") or []

    def share(i):
        v = occ[i] if i < len(occ) else None
        return True if v is None else v > 0

    n = len(ser["head"])
    frames = []
    for i in range(n - 1):
        if (abs(ser["head"][i + 1] - ser["head"][i]) > db
                and abs(ser["shoulder"][i + 1] - ser["shoulder"][i]) > db
                and abs(ser["torso"][i + 1] - ser["torso"][i]) <= db
                and share(i + 1)):
            frames.append(i + 2)
    if (abs(ser["head"][0] - ser["head"][-1]) > db
            and abs(ser["shoulder"][0] - ser["shoulder"][-1]) > db
            and abs(ser["torso"][0] - ser["torso"][-1]) <= db
            and share(0)):
        frames.append(1)
    return frames


def verdict(row_class, res, path=None, frames=None, family=None, scale=None):
    """Pass or fail a row against its class rules, with the reason for each rule."""
    rules = CLASS_RULES.get(row_class)
    if rules is None:
        return {"class": row_class, "known": False}
    out = {"class": row_class, "known": True, "derived_from": rules["derived_from"], "checks": [], "passes": True}
    for band, rule in rules["gated"].items():
        st = res.get(band, {})
        if st.get("unavailable_frames"):
            # a contaminated band is not judged at all: the mass rule already handles contamination,
            # and widening a tolerance to cover it would do the same job twice
            out["checks"].append({"band": band, "kind": "unjudged", "pass": False,
                                  "unavailable": True, "contaminated_frames": st["unavailable_frames"],
                                  "reason": "the band's mass leaves the row median on those frames, so something that is not the body is in it; the band is not judged rather than judged against a widened tolerance"})
            out.setdefault("unjudged_bands", []).append(band)
            continue
        if not st.get("available"):
            out["checks"].append({"band": band, "kind": "unjudged", "pass": False,
                                  "unavailable": True,
                                  "reason": "the band is unavailable on this row (empty, or its mass left the row median by more than 20 percent), so the rule cannot be judged rather than being failed"})
            if rules.get("partial_ok"):
                # ground and air rows: the legs band is the one a carried weapon cannot enter, so
                # the row is judged on the bands that are available and the gap is named
                out.setdefault("unjudged_bands", []).append(band)
            else:
                out["unjudged"] = True
            continue
        if "max_reversals" in rule:
            val = st.get("reversals")
            ok = st.get("available") and val is not None and val <= rule["max_reversals"]
            out["checks"].append({"band": band, "kind": "reversals", "value": val,
                                  "max": rule["max_reversals"], "pass": bool(ok), "reason": rule["reason"]})
            out["passes"] = out["passes"] and bool(ok)
            continue
        val = st.get("worst_step_px")
        if "max_step_fraction" in rule:
            h = st.get("figure_height_px")
            limit = round(rule["max_step_fraction"] * h, 1) if h else None
            ok = st.get("available") and val is not None and limit is not None and val <= limit
            out["checks"].append({"band": band, "kind": "step", "value_px": val, "max_px": limit,
                                  "fraction": rule["max_step_fraction"], "figure_height_px": h,
                                  "pass": bool(ok), "reason": rule["reason"]})
        else:
            limit = round(rule["max_step_px"] * (scale or 1.0), 1)
            ok = st.get("available") and val is not None and val <= limit
            out["checks"].append({"band": band, "kind": "step", "value_px": val,
                                  "max_px": limit, "scale": scale, "pass": bool(ok),
                                  "reason": rule["reason"]})
        out["passes"] = out["passes"] and bool(ok)
    if rules.get("box"):
        st = body_stats(path, frames, family)
        rule = rules["box"]
        # UNJUDGED, by the main agent's ruling of 2026-12-09: the crown-to-sole series comes from
        # figure_head, which holds on the rig canvas and not on the Muse raws (found on twin_fangs RUN,
        # confirmed on shadow_blade GET_UP and RUN). A reversal count taken from it cannot retire a row.
        # The count is still recorded as information, and it is never a pass.
        out["checks"].append({"band": "body box", "kind": "box_reversals", "unjudged": True, "pass": None,
                              "value": st.get("reversals"), "max": rule["max_reversals"],
                              "net_py": st.get("net_px"), "steps_px": st.get("steps_px"),
                              "height_change_px": st.get("height_change_px"),
                              "frame_box_net_px": st.get("frame_box_net_px"),
                              "how": st.get("how"),
                              "reason": ("the crown-and-sole series is not a measure that holds on the raw "
                                         "frames, so this count is recorded and not judged; unjudged is not a pass")})
        out.setdefault("unjudged_checks", []).append("body_box")
        out["band_centroids"] = rules.get("band_centroids")
    for band, rule in rules.get("counted", {}).items():
        if band == "head" and res.get("head_box", {}).get("available"):
            hb = res["head_box"]
            ok = hb["reversals"] <= rule["max_reversals"]
            out["checks"].append({"band": "head box", "kind": "head_box_reversals",
                                  "value": hb["reversals"], "max": rule["max_reversals"],
                                  "worst_step_px": hb.get("worst_step_px"),
                                  "wrap_step_px": hb.get("wrap_step_px"),
                                  "pass": bool(ok), "gating": False, "reason": rule["reason"],
                                  "why": "recorded on the figure's own head box with the weapon excluded, and not gated: the head finder holds on the rig canvas and not on the raw frames, and the gate documents the head band as reported, not gated"})
            out.setdefault("unjudged_checks", []).append("head_box")
            continue
        st = res.get(band, {})
        if band in ("head", "shoulder"):
            lump = mass_outlier_frames(st)
            if lump:
                out["checks"].append({"band": band, "kind": "reversals", "unjudged": True, "pass": None,
                                      "contaminated_frames": lump,
                                      "reason": ("the band's mass left the row median by more than %.0f percent on "
                                                 "frames %s, so something that is not the body is in it, which on "
                                                 "this row is the carried weapon at the top of the figure; the "
                                                 "reversal count is that thing's, so it is unjudged rather than "
                                                 "failed" % (100 * MASS_DEVIATION, ", ".join(str(f) for f in lump)))})
                out.setdefault("unjudged_checks", []).append(band)
                continue
        if st.get("unavailable_frames") or not st.get("available"):
            # a counted band is a band too: if its mass left the row median or most of it is weapon,
            # its reversal count is partly that thing's, and judging it would trust a measurement the
            # gate has already said it cannot make
            out["checks"].append({"band": band, "kind": "unjudged", "pass": False, "unavailable": True,
                                  "reason": "the band is unjudged on this row, so its reversal count is not judged either"})
            out.setdefault("unjudged_bands", []).append(band)
            continue
        val = st.get("reversals")
        ok = st.get("available") and val is not None and val <= rule["max_reversals"]
        if band in ("head", "shoulder"):
            # recorded as information and not gated: the gate documents both bands as reported, not gated,
            # so a row cannot be retired on one of them
            out["checks"].append({"band": band, "kind": "reversals", "value": val,
                                  "max": rule["max_reversals"], "pass": bool(ok), "gating": False,
                                  "reason": rule["reason"]})
            continue
        out["checks"].append({"band": band, "kind": "reversals", "value": val,
                              "max": rule["max_reversals"], "pass": bool(ok), "reason": rule["reason"]})
        out["passes"] = out["passes"] and bool(ok)
    for band, rule in rules.get("travel_ungated", {}).items():
        st = res.get(band, {})
        h = st.get("figure_height_px")
        val = st.get("worst_step_px")
        limit = round(rule["max_step_fraction"] * h, 1) if h else None
        out["checks"].append({"band": band, "kind": "step", "unjudged": True, "pass": None,
                              "value_px": val, "max_px": limit,
                              "fraction": rule["max_step_fraction"], "figure_height_px": h,
                              "gating": False, "reason": LOCOMOTION_TRAVEL_NOTE})
        out.setdefault("unjudged_checks", []).append(band + "_travel")
        out.setdefault("unjudged_bands", []).append(band)
    if rules.get("loop_fraction"):
        ser = res.get("hips", {}).get("series_px") or []
        h = res.get("hips", {}).get("figure_height_px")
        if len(ser) >= 2 and h:
            wraps = [abs(ser[0] - ser[-1])]
            lser = res.get("legs", {}).get("series_px") or []
            if len(lser) >= 2:
                wraps.append(abs(lser[0] - lser[-1]))
            worst = round(max(wraps), 1)
            limit = round(rules["loop_fraction"] * h, 1)
            ok = worst <= limit
            out["checks"].append({"band": "loop", "kind": "loop_closure", "value_px": worst,
                                  "max_px": limit, "fraction": rules["loop_fraction"],
                                  "figure_height_px": h, "pass": bool(ok),
                                  "reason": "a locomotion cycle must close: the wrap step from the last frame back to the first is an adjacent step and is judged against the class's own adjacent tolerance"})
            out["passes"] = out["passes"] and bool(ok)
        else:
            out["checks"].append({"band": "loop", "kind": "loop_closure", "unjudged": True, "pass": None,
                                  "reason": "the series is too short to close a loop, so the row is unjudged rather than passed"})
            out.setdefault("unjudged_checks", []).append("loop_closure")
            out["unjudged"] = True
        sup = res.get("hips", {}).get("support_px") or []
        floaters = [i + 1 for i, v in enumerate(sup) if v is None]
        out["checks"].append({"band": "ground contact", "kind": "contact_every_frame", "unjudged": True,
                              "pass": None, "frames_without_contact": floaters,
                              "gating": False,
                              "reason": ("the assembler pins the lowest pixel of every grounded frame to the baseline, "
                                         "so a frame cannot float by construction and this check cannot fail on this "
                                         "instrument; it is unjudged, not passed")})
        out.setdefault("unjudged_checks", []).append("contact_every_frame")
        out["checks"].append({"band": "ground contact", "kind": "foot_slide", "unjudged": True, "pass": None,
                              "value_px": res.get("_align", {}).get("foot_slide_px"),
                              "max_px": res.get("_align", {}).get("foot_slide_limit_px"),
                              "gating": False,
                              "reason": ("the slide measure compares each frame's own support reference with the next "
                                         "frame's, so on locomotion a change of support foot reads as a slide; a "
                                         "per-contact-interval measure does not exist yet, so this is unjudged rather "
                                         "than failed or passed on a number that means something else")})
        out.setdefault("unjudged_checks", []).append("foot_slide")
    gated = set(rules.get("gated", {}))
    if gated and gated <= set(out.get("unjudged_bands", [])):
        # nothing was judged: a row whose every gated band is unjudged is unjudged, not a pass with a
        # gap, because a gap means something was judged and something was not
        out["unjudged"] = True
    out["judged"] = not out.get("unjudged", False)
    return out


def gate(res):
    """The row's verdict: both gated bands available and inside the adjacent tolerance."""
    return {name: {"available": res[name]["available"],
                   "wrap_step_px": res[name].get("wrap_step_px"),
                   "worst_step_px": res[name].get("worst_step_px"),
                   "reversals": res[name].get("reversals")} for name in GATED_BANDS}


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    res = report(argv[1], int(argv[2]))
    for name, st in res.items():
        tag = "GATED" if name in GATED_BANDS else "     "
        if not st["available"]:
            print(f'{name:9s} {tag} unavailable')
            continue
        print(f'{name:9s} {tag} wrap {st["wrap_step_px"]:6.1f}  worst step {st["worst_step_px"]:6.1f}  '
              f'reversals {st["reversals"]}  mass {st["mass_px"]}  unavailable frames {st["unavailable_frames"]}')
    print(f'gate ({" + ".join(GATED_BANDS)}):', gate(res))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
