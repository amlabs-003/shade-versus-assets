"""Limb spec derivation for the four NERO families with no art yet.

One convention for the whole project, taken from the weapons lane (commit b2efdfc): every frame
prompt carries a LIMB SPEC line of numbers, and the pose comes from those numbers rather than from a
mood word. Angles are degrees from the neutral joint, lengths are px, the ground line is y=968 and
the body centre line is x=512.

The numbers are not typed per frame. Each animation has an arc profile - a start and an end value per
joint - and a drive curve that says how far through that arc a given frame sits. The curve is what
makes a row animate: a loop swings out and back, a swing holds an anticipation dip and then snaps,
a rise climbs.

Reach, mass and the floor make a row read as its own weapon:

1. Reach. Weapon head x and y scale with the family's `reach_px` against a 600 px reference.
2. Mass. A heavier family dips deeper into its anticipation frame and spends more of the row getting
   there, then settles faster; a light one starts sooner and settles later.
3. A floor. No row ships too still to animate. The floor is a fraction of the family's own reach.

Hands and the haft
------------------
A single wrist height cannot express a two-handed grip, and the old single `wr` channel put both hands
at the same point on the haft. Each frame now carries a lead hand and a rear hand as separate x/y
points, a haft angle in degrees from vertical, and a hand count, all derived from the weapon head
position and the haft angle:

    lead hand = head + (-sin(haft), -cos(haft)) * LEAD_OFFSET
    rear hand = lead + (-sin(haft), -cos(haft)) * REAR_OFFSET

so the lead hand always sits under the head and the rear hand always further down the haft toward the
butt. Hand order therefore cannot invert inside a row, and the validator checks it anyway.

Positive haft angle means the head leans forward of the hands (the combat guard: head above shoulder
height, edge forward, butt low and behind). Negative means the head leans back behind the hands (the
shoulder rest used for idle). The angle is held inside the family's own limit, 45 degrees of vertical by
default, except where a family's own stance puts the head below its hands, as the war hammer's rest does: a hammer whose head
rests low in front has the haft past 90 degrees from vertical, and that is geometry, not drift.
A stance entry may record `haft_limit`, because the limit is a property of the weapon: a
shoulder-carried axe never leaves 45 degrees, and a polearm thrusting near horizontally needs
more, with its delivered RUN carry the honest measure.

The axe families (Doom Axe, War Hammer) override the arcs in `AXE_OVERRIDES`, evaluated in front of
`ARCS`. `ARCS` itself is not edited, because the blade families are delivered from it and their
numbers must not move.

Gates, run by `--check` before a row is generated:

- every frame's weapon head at or above that animation's head-height floor
- lead hand nearer the head than the rear hand, in every frame of every row
- lead hand a plausible distance under the head, not detached from it
- hand count constant across a row
- no two frames of a row sharing a pose, comparing every channel except travel
"""

import hashlib
import math
import json
import os
import sys

import nero_data as D
import textwrap
import weapon_model as WM

# shape: how the drive value travels across the row
# start/end pairs are (frame 1 value, extreme value); the arc is interpolated by the drive curve.
ARCS = {
    "IDLE": dict(shape="loop", sh=(10.0, 26.0), el=(86.0, 112.0), wr=(415, 472),
                 hip=(7.0, 17.0), knee=(9.0, 24.0), head=(3.0, 13.0),
                 ff=(38, 60), fb=(-38, -60), wx=(255, 345), wy=(115, 205)),
    "WALK": dict(shape="loop", sh=(13.0, 32.0), el=(68.0, 102.0), wr=(396, 486),
                 hip=(9.0, 28.0), knee=(13.0, 44.0), head=(1.0, 11.0),
                 ff=(18, 124), fb=(-18, -124), wx=(292, 428), wy=(142, 268)),
    "RUN": dict(shape="loop", sh=(24.0, 58.0), el=(48.0, 98.0), wr=(372, 528),
                hip=(17.0, 45.0), knee=(18.0, 68.0), head=(-1.0, 15.0),
                ff=(36, 168), fb=(-36, -168), wx=(332, 534), wy=(172, 352)),
    "BLOCK": dict(shape="hold", sh=(44.0, 64.0), el=(68.0, 98.0), wr=(466, 524),
                  hip=(11.0, 24.0), knee=(17.0, 37.0), head=(-1.0, 9.0),
                  ff=(54, 72), fb=(-54, -72), wx=(414, 474), wy=(424, 508)),
    "HIT": dict(shape="hit", sh=(28.0, 62.0), el=(58.0, 104.0), wr=(424, 506),
                hip=(5.0, 28.0), knee=(13.0, 41.0), head=(-9.0, 19.0),
                ff=(28, 78), fb=(-28, -88), wx=(314, 436), wy=(232, 338)),
    "ATTACK_1": dict(shape="swing", sh=(34.0, 112.0), el=(98.0, 22.0), wr=(424, 626),
                     hip=(7.0, 36.0), knee=(13.0, 49.0), head=(-1.0, 21.0),
                     ff=(38, 114), fb=(-38, -104), wx=(294, 828), wy=(292, 478)),
    "ATTACK_2": dict(shape="swing2", sh=(18.0, 122.0), el=(104.0, 28.0), wr=(404, 646),
                     hip=(5.0, 42.0), knee=(11.0, 55.0), head=(-7.0, 25.0),
                     ff=(28, 134), fb=(-28, -124), wx=(276, 886), wy=(232, 528)),
    "SPECIAL_ATTACK": dict(shape="special", sh=(8.0, 127.0), el=(108.0, 18.0), wr=(374, 664),
                           hip=(3.0, 46.0), knee=(9.0, 61.0), head=(-11.0, 27.0),
                           ff=(18, 154), fb=(-18, -144), wx=(236, 906), wy=(152, 628)),
    "JUMP": dict(shape="jump", sh=(18.0, 82.0), el=(92.0, 42.0), wr=(414, 566),
                 hip=(19.0, 44.0), knee=(28.0, 62.0), head=(-5.0, 15.0),
                 ff=(38, 92), fb=(-38, -92), wx=(314, 486), wy=(292, 428)),
    "FALL": dict(shape="loop", sh=(34.0, 62.0), el=(58.0, 92.0), wr=(444, 526),
                 hip=(13.0, 32.0), knee=(22.0, 51.0), head=(-1.0, 13.0),
                 ff=(48, 84), fb=(-48, -94), wx=(352, 468), wy=(272, 366)),
    "GET_UP": dict(shape="rise", sh=(14.0, 72.0), el=(96.0, 48.0), wr=(374, 546),
                   hip=(32.0, 9.0), knee=(62.0, 15.0), head=(13.0, -1.0),
                   ff=(62, 44), fb=(-62, -44), wx=(272, 424), wy=(74, 306)),
    "DEATH": dict(shape="death", sh=(22.0, 4.0), el=(66.0, 112.0), wr=(432, 296),
                  hip=(15.0, 40.0), knee=(18.0, 61.0), head=(11.0, -11.0),
                  ff=(38, 72), fb=(-38, -72), wx=(318, 254), wy=(216, 84)),
    "VICTORY": dict(shape="victory", sh=(14.0, 98.0), el=(96.0, 38.0), wr=(424, 606),
                    hip=(7.0, 19.0), knee=(11.0, 26.0), head=(5.0, 17.0),
                    ff=(44, 62), fb=(-44, -62), wx=(296, 528), wy=(252, 486)),
}

# haft angle in degrees from vertical: positive leans the head forward of the hands, negative leans
# it back behind them. Used by the families that do not override it.
HAFT = {
    "IDLE": (-16.0, 10.0),
    "WALK": (12.0, 28.0),
    "RUN": (16.0, 32.0),
    "BLOCK": (22.0, 36.0),
    "HIT": (-4.0, 20.0),
    "ATTACK_1": (-20.0, 40.0),
    "ATTACK_2": (-24.0, 42.0),
    "SPECIAL_ATTACK": (-28.0, 44.0),
    "JUMP": (-8.0, 26.0),
    "FALL": (2.0, 22.0),
    "GET_UP": (-10.0, 20.0),
    "DEATH": (-16.0, 10.0),
    "VICTORY": (12.0, 34.0),
}

# weapon head height floor, px above the ground line, per animation. Hip height is about 440 px and
# shoulder about 720 px on the 900 px figure.
FLOOR = {
    "IDLE": 690, "WALK": 660, "RUN": 660, "BLOCK": 680, "HIT": 600,
    "ATTACK_1": 740, "ATTACK_2": 740, "SPECIAL_ATTACK": 760,
    "JUMP": 620, "FALL": 600, "GET_UP": 500, "DEATH": 440, "VICTORY": 700,
}

# The axe families: a two-handed axe held in a combat guard, not carried at ankle height. IDLE is the
# shoulder rest from the reference the user sent - one hand under the head, head laid back behind the
# shoulder, butt forward and low. Attack rows open in the guard so the arc has somewhere to go.
AXE_OVERRIDES = {
    # the idle is a shoulder rest: the hand is the anchor at chest height in front of the shoulder,
    # and the head hangs above and behind it, clearing the shoulder line
    "IDLE": dict(hands=1, haft=(-34.0, -26.0), wx=(-280.0, -180.0), wy=(745.0, 790.0),
                 floor=740, lead_offset=130.0,
                 lead_anchor=dict(x=(44.0, -6.0), y=(668.0, 646.0))),
    # the approved master carries the axe up and behind the shoulder: its own box on the 1024
    # canvas is (270,126,433,255) against an axis at 512, which is wx -242 to -79, not in front of
    # the body. Eight frames were drawn chasing a carry the reference does not have before this.
    # A rock of 26 px rather than 170: a heavy axe on a shoulder does not swing a hand and a half
    # while walking.
    "WALK": dict(hands=2, haft=(12.0, 26.0), wx=(-164.0, -138.0), wy=(764.0, 778.0), floor=660),
    "RUN": dict(hands=2, haft=(16.0, 30.0), wx=(170.0, 360.0), wy=(680.0, 790.0), floor=660),
    "BLOCK": dict(hands=2, haft=(22.0, 34.0), wx=(190.0, 280.0), wy=(720.0, 810.0), floor=680),
    "HIT": dict(hands=2, haft=(-4.0, 22.0), wx=(120.0, 300.0), wy=(620.0, 750.0), floor=600),
    "ATTACK_1": dict(hands=2, haft=(-18.0, 40.0), wx=(140.0, 660.0), wy=(740.0, 910.0), floor=740),
    "ATTACK_2": dict(hands=2, haft=(-22.0, 42.0), wx=(120.0, 720.0), wy=(740.0, 930.0), floor=740),
    "SPECIAL_ATTACK": dict(hands=2, haft=(-26.0, 44.0), wx=(100.0, 780.0), wy=(760.0, 950.0),
                           floor=760),
    "JUMP": dict(hands=2, haft=(-8.0, 26.0), wx=(140.0, 400.0), wy=(620.0, 810.0), floor=620),
    "FALL": dict(hands=2, haft=(0.0, 22.0), wx=(160.0, 360.0), wx_unused=None, wy=(600.0, 770.0),
                 floor=600),
    "GET_UP": dict(hands=2, haft=(-10.0, 20.0), wx=(120.0, 340.0), wy=(500.0, 730.0), floor=500),
    "DEATH": dict(hands=2, haft=(-16.0, 12.0), wx=(120.0, 320.0), wy=(440.0, 640.0), floor=440),
    "VICTORY": dict(hands=2, haft=(8.0, 34.0), wx=(170.0, 500.0), wy=(700.0, 890.0), floor=700),
}

# kept for callers that only want to know a family has a recorded stance; the stance itself is per
# family in NERO/manifests/stance_manifest.json
AXE_FAMILIES = {"doom_axe", "war_hammer"}

_STANCE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "manifests",
                            "stance_manifest.json")


def _stance_manifest():
    with open(_STANCE_PATH) as fh:
        return json.load(fh)


_STANCE = _stance_manifest()

# The camera a frame is drawn in. One manifest, one paragraph per family, because a prompt that states
# its camera in two places states it twice and the model picks one of them: a frame note naming the
# rear three-quarter and a limb-spec line calling itself a side view three lines under it is how
# void_spear DEATH f01 came out in the wrong camera with every number correct. The limb line now points
# at the paragraph instead of naming a camera of its own.
_CAMERA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "manifests",
                            "camera_manifest.json")


def _camera_manifest():
    with open(_CAMERA_PATH) as fh:
        return json.load(fh)


_CAMERA = _camera_manifest()


def camera(family):
    """The family's camera record, falling back to the default gameplay side view."""
    return _CAMERA["families"].get(family) or _CAMERA["default"]


def camera_paragraph(family):
    """The camera paragraph a frame prompt carries, or the default when the family is unknown."""
    return camera(family)["paragraph"]


def camera_limb_phrase(family):
    """What the LIMB SPEC line says about the camera: a pointer, never a second camera."""
    return camera(family)["limb_phrase"]


def camera_compact(family):
    """The short camera sentence a compact prompt states, from the same record as the paragraph."""
    return camera(family)["compact"]


def stance(family, anim):
    """The family's own recorded stance for this animation, or None when it has not been moved yet.

    Stance and grip belong to the weapon family. The animation supplies motion shape only. This is
    the fix for the shared per-animation stance table, which gave every family one stance and a
    special case for the axes.
    """
    fam = (_STANCE.get("families") or {}).get(family)
    if not fam or fam.get("status") == "shared":
        return None
    if fam.get("inherits"):
        fam = (_STANCE["families"]).get(fam["inherits"]) or {}
    entry = (fam.get("animations") or {}).get(anim)
    if not entry:
        return None
    if entry.get("inherits"):
        # a family can own one animation's stance and still inherit another's, and the manifest
        # records which is which so the debt is per animation and visible
        return stance(entry["inherits"], anim)
    out = {"values": dict(entry.get("values") or {}), "status": fam.get("status")}
    if entry.get("haft_keys"):
        out["haft_keys"] = entry["haft_keys"]
    return out


DEFAULT_HAFT_LIMIT = 45.0


def haft_limit(family):
    """How far from vertical this family's haft may go, in degrees.

    The limit belongs to the weapon, not to the project. A shoulder-carried axe holds inside 45
    degrees; a polearm thrusting near horizontally does not, and the delivered VOID_SPEAR RUN carry
    is about 53 degrees. A family records its own number as `haft_limit` in stance_manifest.json,
    beside the stance that uses it, and a family that records nothing keeps the 45 degree default.
    """
    fam = (_STANCE.get("families") or {}).get(family) or {}
    try:
        return float(fam.get("haft_limit", DEFAULT_HAFT_LIMIT))
    except (TypeError, ValueError):
        return DEFAULT_HAFT_LIMIT


HAFT_LIMIT_MEASURE = "haft_limit"
HEAD_BELOW_HANDS = "head_below_hands"
CARRY_CLASSES = (HAFT_LIMIT_MEASURE, HEAD_BELOW_HANDS)


def carry_class(family, anim):
    """Which measure this row's carry is gated on.

    A shoulder-carried axe holds its haft inside the family's limit, measured from vertical. A heavy
    head rested near the ground in front of the foot cannot: the head hangs below the grip by
    construction, so the haft is past 90 degrees and a distance-from-vertical limit rejects a correct
    pose. The two measures are not two thresholds on one number, they are two different poses, so a
    family declares which one it is in its stance entry - in the animation's values first, then on the
    family block - and a family that declares nothing keeps the haft-limit measure it already passes.
    """
    st = stance(family, anim) or {}
    v = (st.get("values") or {}).get("carry_class")
    if v:
        return v
    fam = (_STANCE.get("families") or {}).get(family) or {}
    return fam.get("carry_class", HAFT_LIMIT_MEASURE)


GAUNTLET_PX = 45.0


def grip_geometry(family, anim):
    """The measured line the hands lie on, when a family declares one: (ux, uy, along_px).

    The line is anchored at the butt end, not at the head. The approved master puts the lower hand
    297 px along the rendered haft from the head centre at 19 degrees below horizontal, which is +281 px
    forward and 96 px below the head, and the haft runs 115 px further to the butt spike. The upper hand
    sits REAR_OFFSET further back up the same line toward the head.

    Anchoring at the head instead put the pair 200 px too far toward the butt: on the walk row the lower
    hand landed at or past the butt spike in five of eight frames, which is not a place a gauntlet can
    go, and the model answered by dropping that hand to the waist in every frame. The separation never
    changed; what changed is which end of it is measured.

    Declared in the animation's values first, then on the family block, so a family or row that
    declares nothing keeps the haft-angle derivation it already has.
    """
    st = stance(family, anim) or {}
    # The family's own grip record beats a line resolved from another family. A row that inherits a
    # whole stance inherits that family's absolute grip distance too, which is a measurement of a
    # different weapon: war_hammer carried doom_axe's 297 px along its own 509 px haft and put its rear
    # hand 5 px past the end. Its own record, derived from its own haft_px, has to win.
    fam_g = ((_STANCE.get("families") or {}).get(family) or {}).get("grip")
    anim_g = (st.get("values") or {}).get("grip")
    g = fam_g or anim_g
    if not g:
        return None
    try:
        along = float(g["along_px"])
        below = float(g["below_horizontal_deg"])
    except (KeyError, TypeError, ValueError):
        return None
    rad = math.radians(below)
    return (math.cos(rad), -math.sin(rad), along)


# A family whose hand does not sit on the weapon at all is exempt by name, with the reason, so the
# containment gate never passes a row by finding nothing to check.
NO_GRIP_EXEMPT = {
    "war_claws": "the claw assemblies mount on the hand and forearm; there is no haft or hilt for a "
                 "hand to sit on, so there is no segment to contain a hand inside",
}


def haft_extent(family, anim=None):
    """Head centre to butt spike in px, when the family records it.

    Recorded per family because the haft is one physical object and keeps its length in every row.
    None means nobody has measured it, and the containment gate says so by name rather than passing.
    """
    fam = (_STANCE.get("families") or {}).get(family) or {}
    v = fam.get("haft_px", fam.get("hilt_px"))
    if v is None and anim:
        vals = (stance(family, anim) or {}).get("values") or {}
        v = vals.get("haft_px", vals.get("hilt_px"))
    try:
        return float(v) if v is not None else None
    except (TypeError, ValueError):
        return None


def grip_segment_name(family):
    """What the segment a hand must sit inside is called for this family: a haft, a hilt, or nothing."""
    fam = (_STANCE.get("families") or {}).get(family) or {}
    if "hilt_px" in fam:
        return "hilt"
    if "haft_px" in fam:
        return "haft"
    return "haft"


def grip_exempt(family):
    """The recorded reason this family has no segment to contain a hand inside, or None."""
    return NO_GRIP_EXEMPT.get(family)


# The sword lane's hilt case. A family whose weapon is held on a hilt has no haft segment between two
# hands, so "inside the weapon extent" is the wrong measure and an empty result is not a pass: the
# hand is tested against the hilt, and the blade head against the blade axis beyond the guard.
HILT_GAUNTLET_PX = 15.0        # one gauntlet's width, the tolerance for a hand on a hilt
HILT_FAMILIES = {
    "shadow_blade": "one-handed sword: one hand on the wrapped grip, blade beyond the crossguard",
    "twin_fangs": "matched dagger pair: one hand on each grip, two independent blades",
}
_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
_MANIFEST_CACHE = {}


def family_manifest(family):
    """The per-family weapon manifest, or {} when there is none."""
    if family in _MANIFEST_CACHE:
        return _MANIFEST_CACHE[family]
    path = os.path.join(_ROOT, "NERO", "weapons", family, f"{family}_manifest.json")
    try:
        with open(path, encoding="utf-8") as fh:
            out = json.load(fh)
    except (OSError, ValueError):
        out = {}
    _MANIFEST_CACHE[family] = out
    return out


def weapon_form(family):
    """(form, where the form came from): 'hilt' or 'haft', and whether the manifest said so."""
    form = (family_manifest(family) or {}).get("weapon_form")
    if form:
        return form, "the family manifest"
    if family in HILT_FAMILIES:
        return "hilt", "the gate's own table, because the family manifest does not declare weapon_form"
    return "haft", "no weapon_form declared; measured against the haft extent"


def hilt_geometry(family):
    """The hilt record a family must declare for its containment to be measurable: sprite pixels.

    {anchor_px, tip_px, guard_px, blade_width_px} for a single blade, or {"near": {...}, "far": {...}}
    for a pair. Sprite pixels, because the gate must not invent a point on art it cannot see.
    """
    h = (family_manifest(family) or {}).get("hilt")
    if not isinstance(h, dict):
        return None
    def rec(d):
        try:
            a = (float(d["anchor_px"][0]), float(d["anchor_px"][1]))
            t = (float(d["tip_px"][0]), float(d["tip_px"][1]))
            return dict(anchor=a, tip=t, guard=float(d["guard_px"]),
                        width=float(d["blade_width_px"]))
        except (KeyError, TypeError, ValueError, IndexError):
            return None
    if "anchor_px" in h:
        one = rec(h)
        return one
    out = {k: rec(v) for k, v in h.items() if isinstance(v, dict)}
    return out or None


def row_drawn_reach(family, anim):
    """The drawn reach this row's own carry record declares, in canvas px, or None."""
    path = os.path.join(_ROOT, "NERO", "manifests", "drafts", f"{family}_{anim}.json")
    try:
        with open(path, encoding="utf-8") as fh:
            carry = (json.load(fh) or {}).get("carry") or {}
        v = carry.get("drawn_reach_px")
        return float(v) if v is not None else None
    except (OSError, ValueError, TypeError):
        return None


def _blade_axis(rec):
    ax, ay = rec["anchor"]
    tx, ty = rec["tip"]
    L = math.hypot(tx - ax, ty - ay)
    if L <= 0:
        return None
    return (tx - ax) / L, (ty - ay) / L, L


def _one_hilt(tag, name, hand, rec, drawn, wx, wy):
    """One hand against one hilt, at the row's drawn scale and angle."""
    out = []
    if not isinstance(rec, dict) or "anchor" not in rec:
        return [f"{tag}: {name} cannot be tested, the hilt record for this grip is unreadable"]
    axis = _blade_axis(rec)
    if axis is None:
        return [f"{tag}: {name} cannot be tested, the hilt record has a zero-length blade"]
    ux, uy, Ls = axis
    k = drawn / Ls
    # where the grip anchor lands when the sprite is drawn at this row's scale with its tip at the
    # row's own blade head, along the row's own hand-to-head direction
    dx, dy = wx - hand[0], wy - hand[1]
    Lr = math.hypot(dx, dy)
    if Lr <= 0:
        return [f"{tag}: {name} and the blade head are the same point"]
    ex, ey = dx / Lr, dy / Lr
    px, py = wx - drawn * ex, wy - drawn * ey
    off = math.hypot(hand[0] - px, hand[1] - py)
    if off > HILT_GAUNTLET_PX:
        out.append(f"{tag}: {name} sits {off:.0f} px off the hilt when the blade is drawn at this "
                   f"row's {drawn:.0f} px reach, more than the {HILT_GAUNTLET_PX:.0f} px one-gauntlet "
                   f"width; the hand is not on the grip")
    if drawn < rec["guard"] * k:
        out.append(f"{tag}: the blade head sits {drawn:.0f} px from the hand, inside the "
                   f"{rec['guard'] * k:.0f} px crossguard, so the hand would be on the blade")
    if drawn > Ls * k:
        out.append(f"{tag}: the blade head sits {drawn:.0f} px from the hand, past the "
                   f"{Ls * k:.0f} px blade")
    # The sprite's own axis is deliberately NOT compared with the row's hand-to-head direction. A sprite
    # is one fixed drawing, and the sword lane's rows run from 34.2 to -24.1 degrees by design, so a static
    # axis can match at most one frame and every other frame would be reported as a hand off the grip while
    # being correctly posed. Rotating the sprite into the row's angle makes that comparison true by
    # construction and tests nothing; leaving it unrotated fails all but one row. The placement above is
    # the test that means something: it is a point in transformed space, and it already assumes the row's
    # own angle. What is left here is the signed distance along the blade, which is a real check.
    return out


def hilt_containment(tag, s, family, anim):
    """The hilt case: the hand on the hilt, the head on the blade axis beyond the guard.

    None means the family's hilt geometry or the row's drawn reach is not recorded, and the caller
    reports that by name rather than finding nothing to check.
    """
    geo = hilt_geometry(family)
    if geo is None:
        return [f"{tag}: hilt geometry unknown for {family}: the family manifest declares no hilt "
                f"record (anchor_px, tip_px, guard_px, blade_width_px), so the hand cannot be tested "
                f"against the hilt"]
    drawn = row_drawn_reach(family, anim)
    if drawn is None:
        return [f"{tag}: no drawn reach recorded for {family} {anim} in NERO/manifests/drafts, so the "
                f"hand cannot be placed against the hilt at this row's scale"]
    lead = (s["lead_x"], s["lead_y"])
    rear = (s["rear_x"], s["rear_y"]) if s.get("rear_x") is not None else None
    if "near" in geo or "far" in geo:
        out = []
        if "near" in geo:
            out += _one_hilt(tag, "lead hand", lead, geo["near"], drawn, s["wx"], s["wy"])
        if rear and "far" in geo:
            out += _one_hilt(tag, "rear hand", rear, geo["far"], drawn, s["wx"], s["wy"])
        # neither hand inside the other blade's extent
        for name, hand, other in (("lead hand", lead, geo.get("far")),
                                  ("rear hand", rear, geo.get("near"))):
            if not hand or not other:
                continue
            axis = _blade_axis(other)
            if axis is None:
                continue
            ux, uy, Ls = axis
            k = drawn / Ls
            ax, ay = other["anchor"]
            vx, vy = hand[0] - ax, hand[1] - ay
            along = vx * ux + vy * uy
            perp = abs(-vx * uy + vy * ux)
            if 0.0 <= along <= Ls * k and perp < other["width"] * k / 2.0:
                out.append(f"{tag}: {name} sits {perp:.0f} px inside the other blade's extent, which "
                           f"for a paired family means one hand is on the wrong weapon")
        return out
    return _one_hilt(tag, "lead hand", lead, geo, drawn, s["wx"], s["wy"])


def containment_failures(tag, s, family, anim):
    """Every derived hand must sit inside the rendered haft, inset by a gauntlet at each end.

    None means the haft extent is not recorded and the check cannot run; the caller reports that by
    name. The number check compares a prompt against the table and never asks whether the number is a
    place on the weapon, which is how a rear hand 57 px past the head end, and then one past the butt
    spike, both passed every check and failed on the pixels.
    """
    if grip_exempt(family):
        return []
    form, _why = weapon_form(family)
    if form == "hilt":
        return hilt_containment(tag, s, family, anim)
    ext = haft_extent(family, anim)
    if ext is None:
        return None
    g = grip_geometry(family, anim)
    if g:
        ux, uy = g[0], g[1]
    else:
        rad = math.radians(float(s["haft"]))
        ux, uy = -math.sin(rad), -math.cos(rad)     # head end toward the butt
    out = []
    for name, x, y in (("lead hand", s["lead_x"], s["lead_y"]),
                       ("rear hand", s["rear_x"], s["rear_y"])):
        if x is None or y is None:
            continue
        t = (x - s["wx"]) * ux + (y - s["wy"]) * uy
        seg = grip_segment_name(family)
        if t < GAUNTLET_PX:
            out.append(f"{tag}: {name} sits {t:.0f} px along the {seg}, inside the {GAUNTLET_PX:.0f} px "
                       f"gauntlet inset at the {seg}'s inner end")
        elif t > ext - GAUNTLET_PX:
            out.append(f"{tag}: {name} sits {t:.0f} px along a {ext:.0f} px {seg}, inside the "
                       f"{GAUNTLET_PX:.0f} px gauntlet inset at the {seg}'s outer end")
    return out


def inherited_grip(family):
    """Rows whose grip line is inherited from another family's measurement: (anim, source, note)."""
    fam = (_STANCE.get("families") or {}).get(family) or {}
    out = []
    for anim, v in (fam.get("animations") or {}).items():
        if not isinstance(v, dict) or not v.get("inherits"):
            continue
        if "grip" in ((stance(family, anim) or {}).get("values") or {}):
            out.append((anim, v["inherits"], v.get("grip_unverified")))
    return out


def inheritance_failures(family):
    """An inherited grip line is a warning until the family measures its own weapon, and a failure after.

    Silent inheritance of a measured line onto an unmeasured weapon is the same fault as a rear hand past
    the butt spike: it passes every number check because the numbers came from a different weapon.
    """
    out = []
    for anim, src, note in inherited_grip(family):
        if haft_extent(family) is None:
            continue
        out.append(f"{family} {anim}: grip line still inherited from {src} while {family} now records its "
                   f"own {haft_extent(family):.0f} px extent; re-derive the pair from this weapon's own "
                   f"measurement instead of carrying the other family's")
    return out


def containment_report(families=None):
    """One line per family: how containment was measured, or why it could not be."""
    out = []
    for fam in (families or sorted(set((_STANCE.get("families") or {})) | set(HILT_FAMILIES))):
        if grip_exempt(fam):
            out.append(f"{fam}: exempt by name - {grip_exempt(fam)}")
            continue
        form, why = weapon_form(fam)
        if form == "hilt":
            geo = hilt_geometry(fam)
            if geo is None:
                out.append(f"{fam}: NOT MEASURED - hilt family, and the family manifest declares no "
                           f"hilt record (anchor_px, tip_px, guard_px, blade_width_px); form from {why}")
            else:
                out.append(f"{fam}: measured on the hilt, {len(geo)} grip anchor(s), one gauntlet "
                           f"{HILT_GAUNTLET_PX:.0f} px; form from {why}")
            continue
        ext = haft_extent(fam)
        if ext is None:
            note = ""
            for anim, src, why in inherited_grip(fam):
                note = (f"; its {anim} row inherits {src}'s measured grip line unverified, because "
                        f"{fam} has no haft length of its own")
            out.append(f"{fam}: NOT MEASURED - no haft_px or hilt_px recorded, so hand containment "
                       f"cannot be evaluated{note}")
        else:
            out.append(f"{fam}: measured on the haft, {ext:.0f} px long, one gauntlet "
                       f"{GAUNTLET_PX:.0f} px inset at each end")
    return out


def containment_unrecorded(families=None):
    """Rows the containment gate cannot evaluate, by name, because no haft extent is recorded."""
    out = []
    for fam in (families or sorted((_STANCE.get("families") or {}))):
        if grip_exempt(fam):
            out.append(f"{fam}: exempt by name - {grip_exempt(fam)}")
            continue
        if haft_extent(fam) is not None:
            continue
        out.append(f"{fam}: no haft_px or hilt_px recorded, so hand containment cannot be evaluated")
    return out


def carry_failures(tag, s, family):
    """The head-below-hands measure: what a rest whose head hangs below the grip has to satisfy.

    Three things, and the haft angle is not one of them: the head is below both hands, the shaft from
    the rear hand to the head is inside the weapon's own recorded reach, and the head is above the
    ground line. The angle follows from those three and is reported, not gated.
    """
    out = []
    if s["hands"] != 2:
        return [f"{tag}: a head-below-hands carry needs two hands on the haft"]
    # y is measured up from the ground line, so a lower head is a smaller y
    if not (s["wy"] < s["lead_y"] and s["wy"] < s["rear_y"]):
        out.append(f"{tag}: head at {s['wy']} px is not below both hands "
                   f"(lead {s['lead_y']}, rear {s['rear_y']})")
    shaft = math.hypot(s["wx"] - s["rear_x"], s["wy"] - s["rear_y"])
    reach = float(_fam(family)["reach_px"])
    if shaft > reach:
        out.append(f"{tag}: rear hand to head is {shaft:.1f} px, past the {reach:.0f} px reach")
    if s["wy"] <= 0:
        out.append(f"{tag}: head at {s['wy']} px is not above the ground line")
    return out


def source_hashes():
    """The two files a prompt's numbers come from, hashed as they are on disk right now."""
    with open(os.path.abspath(__file__), "rb") as fh:
        mod = hashlib.sha1(fh.read()).hexdigest()
    with open(_STANCE_PATH, "rb") as fh:
        stance = hashlib.sha1(fh.read()).hexdigest()
    return {"NERO/tools/limb_spec.py": mod, "NERO/manifests/stance_manifest.json": stance}


def assert_source_committed(allow=False):
    """Refuse to build prompts from a source that is not the committed one.

    A lane's tree held a limb_spec.py 58 lines behind the committed one, from a checkout that had been
    cut off. The builder read the old geometry and wrote 24 prompts that looked freshly built and were
    not; only the stamp caught it, and only because someone read the stamp instead of the diff. So the
    builder now hashes both sources as it loads them, compares them with HEAD, names the file and both
    hashes, and refuses to write. `allow` is for the ordinary edit-build-commit loop, where the source
    is deliberately uncommitted, and it says so in the output rather than passing quietly.
    """
    import subprocess
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    bad = []
    for rel, work in source_hashes().items():
        try:
            proc = subprocess.run(["git", "-C", root, "show", f"HEAD:{rel}"], capture_output=True)
        except FileNotFoundError:
            print("source check: git is not available, so HEAD cannot be compared")
            return
        if proc.returncode != 0:
            print(f"source check: {rel} has no committed version at HEAD")
            continue
        head = hashlib.sha1(proc.stdout).hexdigest()
        if work != head:
            bad.append((rel, work, head))
    if not bad:
        print("source check: limb_spec.py and stance_manifest.json match HEAD")
        return
    for rel, work, head in bad:
        if allow:
            print(f"source check: {rel} differs from HEAD (working {work[:12]}, HEAD {head[:12]}), "
                  f"allowed by --allow-uncommitted-source")
        else:
            print(f"refusing to write prompts: {rel} differs from the committed version at HEAD "
                  f"(working {work[:12]}, HEAD {head[:12]}). Commit the source first, or pass "
                  f"--allow-uncommitted-source when building from an edit you are about to commit.",
                  file=sys.stderr)
    if not allow:
        sys.exit(2)


def has_stance(family):
    """True when the family has a recorded stance at all, its own or inherited."""
    fam = (_STANCE.get("families") or {}).get(family)
    return bool(fam) and fam.get("status") != "shared"

# Attack rows open in the combat guard and wind back through the anticipation frame, so the arc has
# somewhere to go. Keyed on the row position rather than the drive curve, because frame 1 has to be the
# guard whatever the curve does at its dip.
AXE_HAFT_KEYS = {
    "ATTACK_1": [(0.0, 32.0), (0.28, -18.0), (0.6, 42.0), (1.0, 30.0)],
    "ATTACK_2": [(0.0, 34.0), (0.3, -22.0), (0.65, 44.0), (1.0, 32.0)],
    "SPECIAL_ATTACK": [(0.0, 33.0), (0.35, -26.0), (0.75, 44.0), (1.0, 34.0)],
}

# a dual-wield family runs the far arm a quarter phase behind the near arm
DUAL_FAMILIES = {"war_claws"}
PHASE_OFFSET = 0.25

REACH_REF = 600
# The cell every frame is pasted into, and the numbers the paste step already enforces. The paste puts
# the soles on the baseline and allows TOP_MARGIN_PX of plain white above the content box, so a raw whose
# content box is taller than CONTENT_CEILING_PX cannot be pasted without either pushing the soles off the
# baseline or putting the top of the weapon inside that margin. Measured: void_spear HIT came back at 954,
# 969 and 954 px of content against a 949 px ceiling and the row was refused at paste
# (NERO/manifests/raw_boxes_void_spear_VICTORY.json, placement). The prompt therefore states the ceiling as
# a line and the margin as a requirement, instead of asking for "margin" and leaving the number to a lane.
# THE GAMEPLAY CELL. Declared as inputs, not as fractions that produce them: the weapon needs the room, so the figure is
# 900 px with its soles on a ground line at 1360, which leaves 460 px above the crown for a 620 px reach to swing through,
# and 176 px below the soles. The centre line is 758 and it is NOT canvas/2, which is 768 - ten pixels that would have been
# quietly wrong in every frame of the library. Every renderer reads these, and a prompt that states a different cell is a
# stale prompt rather than a variant one.
CANVAS_PX = 1536
GROUND_Y = 1360
FIGURE_PX = 900
CENTRE_X = 758
EDGE_PX = 40
TOP_MARGIN_PX = 20
CONTENT_CEILING_PX = GROUND_Y - TOP_MARGIN_PX      # 1340
# THE TWO TIP DEFINITIONS, stated in one place because a threshold that mixes them measures nothing. The declared reach is
# grip to the tip row: 620 px is the reach the cell was sized to hold, and on the pipeline's own sprite that row is 832 px
# above the grip (grip 511.6,128, tip row 960). The outermost ink sits beyond that row, because the sprite's edge is
# feathered. At ALPHA_MIN 24 the ink reaches 32 sprite px past the declared tip, which is 23.8 px once the sprite is placed
# at a 620 px reach (scale 620/832 = 0.74519). Measured on shadow_blade t3 sprite v09, sha256 02fd4258..., rotated about the
# grip on a 3000 px canvas so nothing clips: 643.40 to 644.12 px grip to outermost ink through 0 to 135 degrees, a 0.72 px
# spread, i.e. 23.4 to 24.1 px beyond the declared 620. The frame lane's independent run reads 642.85 to 645.18 over 13
# angles and all 80 delivered frames against a master of 643.5. So the two numbers are one relation, not two conventions:
#   declared reach 620 = grip to the tip row, the number the manifest keeps and the game reads as reach
#   outermost ink 643 = grip to the last pixel at ALPHA_MIN, which is what a pixel measure can hold to a tight tolerance
ALPHA_FRINGE_PX = 23
# A row whose weapon travel does not fit the default cell gets its own, sized to its own reach, declared in the manifest
# and recorded in the frame's provenance. Attack rows are routinely on their own canvas, larger than the idle rows,
# because a long weapon on a big arc travels further than the body is tall; one oversized cell for the whole library
# would cost disk and load time for seven rows out of a hundred and four.
CELL_STEP_PX = 64
# The shoulder line follows the ground rather than being restated as a y in three files: a 900 px figure carries its
# shoulders 740 px above the ground line, which is a body proportion and not a cell number.
SHOULDER_RISE_PX = 740
# The lane's own wording, verbatim, with the two numbers it states read from the cell so the sentence cannot disagree
# with the constant: it is the sentence that produced WALK 901 to 938, FALL 934 to 938 and JUMP 910 to 942 against the
# old 948 ceiling, so it is carried as text rather than paraphrased.
SIZE_PARAGRAPH = (
    "SIZE, and it overrides any other size wording in this prompt: the figure must not fill the canvas. Draw the "
    "figure {figure} px from crown to soles in a {canvas} px square, which is {pct:.1f} percent of the cell, with the "
    "weapon tip well below the top edge, leaving wide plain white space above the weapon, below the boots and on both "
    "sides. Nothing may touch or come near an edge.")


def size_paragraph(cell=None):
    c = cell or CELL_DEFAULT
    return SIZE_PARAGRAPH.format(figure=c["figure"], canvas=c["canvas"], pct=100.0 * c["figure"] / c["canvas"])


# The showcase cell is declared separately and deliberately kept at the numbers the showcase sprites were drawn and
# approved at, so a showcase prompt is never rendered from the gameplay cell.
import nero_cells as NC
CELL_DEFAULT = NC.CELL_DEFAULT
CELL_SHOWCASE = NC.CELL_SHOWCASE
cell_limits = NC.limits


# The old name for the ground line. One name now, and this is the alias so a caller that says SOLE_Y still means it.
SOLE_Y = GROUND_Y

PREP_MARGIN_PX = 24
OBJECT_CEILING_PX = SOLE_Y - PREP_MARGIN_PX      # 944


def content_top(family, anim, frames):
    """The highest point the row's own numbers put in the frame, weapon included, above the soles."""
    top = FIGURE_PX
    for i in range(frames):
        s = frame_spec(anim, frames, family, i)
        for k in ("wy", "lead_y", "rear_y"):
            v = s.get(k)
            if v is not None:
                top = max(top, float(v))
    return top


def content_rise(family, anim, frames):
    """How far the row's own numbers put the weapon above the crown, in px. Zero for a row whose weapon
    never rises above the head, which is most of them: the drawn overshoot is the model's, not the spec's,
    and the ceiling line in the prompt is what bounds it."""
    return max(0.0, content_top(family, anim, frames) - FIGURE_PX)


def figure_height_px(family, anim, frames):
    """The figure height the prompt asks for: the share of the canvas, lowered by whatever the row's own numbers
    put above the crown, so the content box is under the ceiling by construction."""
    cell = row_cell(family, anim, frames)
    return int(round(min(cell["figure"], cell["ground"] - TOP_MARGIN_PX - content_rise(family, anim, frames))))


# Below half the canvas the figure has stopped being the subject of its own frame, so a row whose weapon rises so
# far above the crown that the share has to be squeezed under this is a row to fix rather than emit.
FIGURE_FLOOR_PX = FIGURE_PX // 2


def assert_fits(family, anim, frames):
    """A construction guard, and it says so rather than pretending to be the gate.

    The cap in figure_height_px already keeps the arithmetic inside the cell, so the canvas check here is an
    assertion about the cap, not a report about a row: if it ever trips, the cap was edited, not the row. What can
    fire on real data is the floor: a row whose weapon rises so far above the crown that the figure would drop under
    FIGURE_FLOOR_PX is refused with its numbers, because that row needs its weapon head lowered rather than a
    smaller figure. The refusal that fires on drawings is build_anim_sheets.assert_content_fits, which measures the
    drawn frame at paste.
    """
    figure = figure_height_px(family, anim, frames)
    rise = int(round(content_rise(family, anim, frames)))
    cell = row_cell(family, anim, frames)
    assert figure + rise + TOP_MARGIN_PX <= cell["ground"], (
        f"{family} {anim}: the figure cap no longer fits the cell "
        f"({figure} + {rise} + {TOP_MARGIN_PX} > {cell['ground']})")
    if figure < FIGURE_FLOOR_PX:
        raise SystemExit(
            f"refusing to write {family} {anim}: the row's weapon rises {rise} px above the crown, so the figure "
            f"would have to be {figure} px, under the {FIGURE_FLOOR_PX} px floor. Lower that row's weapon head; the "
            f"builder does not emit a frame whose figure is no longer the subject.")
    return figure


def band_clause(subject="content", cell=None):
    """The clear white, computed from the cell rather than from a fraction of it.

    It was "about one twentieth of the canvas height, 51 px" - a fraction whose only job was to produce a number, and a
    number that was wrong in the second half of its own sentence: the white above the content and the white below the
    soles are different amounts in any cell where the figure does not fill it. Both are stated, both are derived.
    """
    c = cell or CELL_DEFAULT
    above = c["ground"] - c["figure"]
    below = c["canvas"] - c["ground"]
    return (f"The clear plain white above the {subject} and below the soles is the room the weapon needs: {above} px "
            f"from the crown to the top edge and {below} px below the soles, full width.")


def showcase_framing_paragraph(family):
    """The Framing paragraph for a full-body showcase pose. A showcase is a figure holding the weapon on the same
    1024 cell as a frame, so it carries the same ceiling and the same band."""
    clause = WM.framing_clause(family)
    if clause.startswith("Framing: "):
        clause = clause[len("Framing: "):]
    clause = clause[:1].upper() + clause[1:]
    c = CELL_SHOWCASE
    text = (f"Framing: the highest point of the whole content, weapon included, sits at least {TOP_MARGIN_PX} px "
            f"below the top edge of the {c['canvas']} canvas, the soles of both feet at y={c['ground']} with no line "
            f"drawn at them, centred on x={c['centre']}, the figure {c['figure']} px from crown to soles. "
            f"{band_clause(cell=c)} "
            + clause + " " + WM.handedness_clause(family))
    return textwrap.fill(" ".join(text.split()), width=100)


def framing_paragraph(family, anim, frames):
    """The Framing paragraph for one frame, shared by every builder that writes frame prompts.

    It names the ceiling as a line and the margin as a requirement, because the number a lane had to
    rediscover was the margin, and a prompt that says only "with margin" leaves the content box to the
    model's judgement. The rest of the paragraph is the weapon model's framing clause, unchanged, which
    carries the prevention sentences (no cropped draw, the frame sized around the pair).
    """
    figure = assert_fits(family, anim, frames)
    cell = row_cell(family, anim, frames)
    clause = WM.framing_clause(family)
    if clause.startswith("Framing: "):
        clause = clause[len("Framing: "):]
    clause = clause[:1].upper() + clause[1:]
    text = (f"Framing: the highest point of the whole content, weapon included, sits at least {TOP_MARGIN_PX} "
            f"px below the top edge of the {cell['canvas']} canvas, the soles of both feet at y={cell['ground']} with "
            f"no line drawn at them, centred on x={cell['centre']}, the figure {figure} px from crown to soles. "
            f"{band_clause(cell=cell)} "
            + clause + " " + WM.handedness_clause(family))
    return textwrap.fill(" ".join(text.split()), width=100)


def size_and_showcase_framing(family):
    """SIZE immediately before the showcase Framing paragraph: a showcase is a figure on the showcase cell."""
    return textwrap.fill(size_paragraph(CELL_SHOWCASE), width=100) + "\n\n" + showcase_framing_paragraph(family)


def size_and_framing(family, anim, frames):
    """SIZE immediately before Framing, which is the pair the lane found holds in practice."""
    return (textwrap.fill(size_paragraph(row_cell(family, anim, frames)), width=100) + "\n\n"
            + framing_paragraph(family, anim, frames))


# The canvas every frame has to sit in. A weapon head outside it is not a pose: at x=980 px from the
# body centre line the tip lands on 1492 px of a 1024 canvas, and the only thing a renderer can do
# with that instruction is cut the weapon off at the edge. The limits below are the canvas minus a
# 40 px margin on every side, and every row is fitted inside them rather than clamped per frame.
def _family_stance(family):
    """The stance this module actually resolves for one family, animation by animation.

    Resolved rather than read, so a family that inherits another's entry is hashed on the values it
    will really use: war_hammer's WALK is doom_axe's WALK, so doom_axe's entry moving has to move
    war_hammer's stamp too, and nothing else should.
    """
    anims = set()
    for fam in (_STANCE.get("families") or {}).values():
        anims.update((fam.get("animations") or {}).keys())
    return {anim: stance(family, anim) for anim in sorted(anims)}


SAMPLE_ANIMS = ("IDLE", "WALK", "RUN", "BLOCK", "HIT", "ATTACK_1", "ATTACK_2", "SPECIAL_ATTACK",
                "JUMP", "FALL", "GET_UP", "DEATH", "VICTORY")
SAMPLE_FRAME_COUNTS = (3, 6, 10)


def _text_sample(family):
    """Everything this module emits for one family, over a fixed sample of its rows and frames.

    The stamp is a hash of the text a prompt would carry, not of the module's bytes. Hashing the bytes meant a
    comment, a docstring or an unrelated helper re-stamped 876 prompt files and made every lane rebuild before it
    could draw; hashing the output means the stamp moves exactly when a prompt would change. The sample covers every
    animation at three row lengths and the first and last frame of each, which is what the pose maths, the limb line,
    the camera paragraph and the framing paragraph all run through.
    """
    out = []
    for anim in SAMPLE_ANIMS:
        for frames in SAMPLE_FRAME_COUNTS:
            for i in (0, frames - 1):
                try:
                    spec = frame_spec(anim, frames, family, i)
                    out.append(limb_line(spec, i, frames, family=family, anim=anim))
                    out.append(framing_paragraph(family, anim, frames))
                except Exception as exc:                      # a family without that row: record it, do not skip it
                    out.append("%s/%s/%s: %s: %s" % (anim, frames, i, type(exc).__name__, exc))
    out.append(camera_paragraph(family))
    out.append(band_clause())
    return ("\x00".join(out)).encode()


def fingerprint(family=None):
    """A hash of what this module emits for a family, plus the stance that decides its numbers.

    Two inputs, both live: the text this module produces for the family, and the stance that
    NERO/manifests/stance_manifest.json resolves for it. Hashing the module's bytes was the third fault: a comment
    moved every stamp in the library and cost 876 files of rebuild for nothing. The sample in _text_sample covers
    every animation at three row lengths and the first and last frame of each, so a change that alters a prompt
    moves the stamp and a change that cannot does not.

    The manifest is still hashed per family, resolved through inheritance: war_hammer's WALK is doom_axe's WALK, so
    moving doom_axe's WALK moves war_hammer's stamp too, and moving an unrelated family moves nothing.

    family=None hashes every family's sample plus the whole manifest, which is the library-wide stamp: right for "is
    the library as a whole current", wrong for deciding whether one family's prompts are stale. A builder must pass
    the family it is building.

    A generated file that carries the hash of the spec that produced it can be checked against the spec at any
    commit without re-running the builder: same hash, same numbers. Files without the hash, or with a different
    one, are stale.
    """
    if family is None:
        with open(_STANCE_PATH) as fh:
            fams = sorted(json.load(fh).get("families", {}))
        parts = [_text_sample(f) for f in fams]
        with open(_STANCE_PATH, "rb") as fh:
            parts.append(fh.read())
        return hashlib.sha1(b"\x00".join(parts)).hexdigest()[:12]
    parts = [_text_sample(family)]
    block = json.dumps(_family_stance(family), sort_keys=True, separators=(",", ":"))
    parts.append(block.encode())
    # The cell every row of this family is drawn in. Without it a cell change moved every prompt's framing sentences and
    # moved no stamp, so the builder reported "wrote 0, kept 80" while every frame still said 1024 - the same silent
    # staleness the header instrument exists to catch, one level down.
    cells = json.dumps({a: row_cell(family, a, fr) for a, fr, _, _ in D.ANIMATIONS},
                       sort_keys=True, separators=(",", ":")).encode()
    parts.append(cells)
    return hashlib.sha1(b"\x00".join(parts)).hexdigest()[:12]


# The old duplicate of the cell: CANVAS_W was a second width constant that was not CANVAS_PX, and GROUND_Y was the ground
# line stated a second time as 968. Both are gone; these read the one cell. EDGE_MARGIN stays as the name the fit code
# uses and is the cell's edge.
EDGE_MARGIN = EDGE_PX
CANVAS_W = CANVAS_PX
X_LIMIT = CENTRE_X - EDGE_MARGIN           # px either side of the centre line
Y_LIMIT = GROUND_Y - EDGE_MARGIN           # px up from the ground line
WX_MIN, WX_MAX = -X_LIMIT, X_LIMIT
WY_MIN, WY_MAX = 30, Y_LIMIT

# hand offsets along the haft, px: the lead hand sits just under the head, the rear hand a forearm
# further down
LEAD_OFFSET = 70
REAR_OFFSET = 200
MIN_HAND_GAP = 120
# a 900 px figure with its feet on y=968 carries its shoulders about 740 px above the ground line
SHOULDER_Y = GROUND_Y - SHOULDER_RISE_PX
REST_HAFT_SPAN = 6.0
REST_MIN_TRAVEL = 40

# floor: fraction of the family's reach, with a small absolute minimum
FLOOR_FRAC = 0.20
FLOOR_MIN = 40
MIN_SHOULDER_SPAN = 12.0
BOOST_CEILING = 3.4

MASS_W = {"very heavy": 1.0, "heavy": 0.8, "medium": 0.5, "light": 0.25}


def _fam(family):
    for f in D.WEAPONS:
        if f["id"] == family:
            return f
    raise KeyError(family)


def mass_weight(family):
    return MASS_W.get(_fam(family)["mass"], 0.5)


def reach_ratio(family):
    return _fam(family)["reach_px"] / REACH_REF


def floor_for(family):
    return max(FLOOR_MIN, FLOOR_FRAC * _fam(family)["reach_px"])


def profile(anim, family):
    """The animation's motion, with the family's own recorded stance laid over it.

    Motion shape comes from the animation: which row swings, how far through the arc a frame sits.
    Stance comes from the family and nowhere else, so two families never inherit one pose.
    """
    prof = dict(ARCS[anim])
    prof["haft"] = HAFT[anim]
    prof["floor"] = FLOOR[anim]
    prof["hands"] = 2
    st = stance(family, anim)
    if st:
        for k, v in st["values"].items():
            prof[k] = v
        if st.get("haft_keys"):
            prof["haft_keys"] = st["haft_keys"]
    return prof


def _interp(keys, t):
    """Piecewise linear through (position, value) keys."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            f = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
            return v0 + (v1 - v0) * f
    return keys[-1][1]


def drive(shape, t, dip_scale=1.0):
    """How far through its arc a frame sits, t = frame index / (frames - 1)."""
    if shape == "loop":
        # 0.94 of a cycle, not a full one: a full cosine samples the same value on the two frames that
        # straddle its peak, which renders the same pose twice in the middle of every loop row.
        return 0.5 - 0.5 * math.cos(2.0 * math.pi * t * 0.94)
    if shape in ("swing", "swing2", "special", "jump"):
        dip = {"swing": -0.22, "swing2": -0.28, "special": -0.34, "jump": -0.26}[shape] * dip_scale
        if t < 0.3:
            return dip * (t / 0.3)
        u = (t - 0.3) / 0.7
        return 1.0 - (1.0 - u) ** 1.7
    if shape == "hit":
        # sin(pi t) is 0 at both ends, so the last frame repeats the first; the linear term keeps the
        # recovery frame distinct
        return math.sin(math.pi * t) + 0.06 * t
    if shape == "hold":
        # asymptotic, not clamped: a clamp saturates every frame after the first
        return 1.0 - math.exp(-3.0 * t)
    if shape == "rise":
        return t ** 0.8
    if shape == "death":
        return t
    if shape == "victory":
        return 1.0 - math.exp(-2.5 * t)
    return t


def _norm(shape, d):
    lo = -0.34 if shape in ("swing", "swing2", "special", "jump") else 0.0
    return max(0.0, min(1.0, (d - lo) / (1.0 - lo)))


def _val(arc, u):
    lo, hi = arc
    return lo + (hi - lo) * u


def _row_params(anim, frames, family):
    """Boost (how much to widen a too-still arc) and shift (how far to lift it to clear the floor).

    The boost expands an arc about its own midpoint rather than scaling absolute positions, so
    widening a row does not drag the pose up the canvas. The shift lifts a whole row until its lowest
    frame sits on the floor, which preserves the vertical motion instead of clamping it flat.
    """
    key = (anim, frames, family)
    if key in _ROW_CACHE:
        return _ROW_CACHE[key]
    declared = profile(anim, family).get("boost")
    if declared:
        # a rest row rocks as declared instead of being widened to the locomotion travel floor: the
        # floor exists so a walk or a run cannot be too still to animate, and an idle is not that
        boost = float(declared)
        ys = [g[1] for g in _raw_geometry(anim, frames, family, boost)]
        shift = max(0.0, int(profile(anim, family)["floor"]) - min(ys))
        _ROW_CACHE[key] = (boost, shift)
        return boost, shift
    raw = _raw_geometry(anim, frames, family, 1.0)
    xs = [g[0] for g in raw]
    ys = [g[1] for g in raw]
    travel = (max(xs) - min(xs)) + (max(ys) - min(ys))
    floor = floor_for(family) * 1.05
    boost = 1.0 if travel >= floor else min(BOOST_CEILING, floor / max(1, travel))
    raw2 = _raw_geometry(anim, frames, family, boost)
    ys2 = [g[1] for g in raw2]
    shift = max(0.0, int(profile(anim, family)["floor"]) - min(ys2))
    _ROW_CACHE[key] = (boost, shift)
    return boost, shift


_ROW_CACHE = {}


def _raw_geometry(anim, frames, family, boost):
    """Weapon head (x, y) per frame before clamping, flooring or shifting."""
    prof = profile(anim, family)
    shape = prof["shape"]
    w = mass_weight(family)
    ratio = reach_ratio(family)
    out = []
    for i in range(frames):
        t = i / (frames - 1) if frames > 1 else 0.0
        if shape in ("swing", "swing2", "special", "jump"):
            t = t ** (1.0 + 0.5 * (w - 0.5))
        u = _norm(shape, drive(shape, t, 0.6 + 0.8 * w))
        x_lo, x_hi = prof["wx"]
        y_lo, y_hi = prof["wy"]
        x_mid = (x_lo + x_hi) / 2.0 * ratio
        y_mid = (y_lo + y_hi) / 2.0 * ratio
        x = x_mid + (_val(prof["wx"], u) * ratio - x_mid) * boost
        y = y_mid + (_val(prof["wy"], u) * ratio - y_mid) * boost
        out.append((x, y))
    return out



_FIT_CACHE = {}
_ROW_CELL_CACHE = {}


def row_cell(family, anim, frames):
    """The cell this row is drawn in: the default, or one sized to the row's own reach.

    Measured from the row's own numbers before any fitting, so the cell is sized to what the row asks for rather than the
    row being squeezed into the cell. Seven rows in the library ask for more travel than the default cell holds, and an
    attack row on its own larger canvas is how sprite sheets already work - the alternative, bringing the weapon head in,
    is a row that is wrong rather than a row that is big.
    """
    key = (family, anim, frames)
    if key in _ROW_CELL_CACHE:
        return _ROW_CELL_CACHE[key]
    boost, shift = _row_params(anim, frames, family)
    pts = _raw_geometry(anim, frames, family, boost)
    x_need = max([abs(p[0]) for p in pts] + [0.0]) + EDGE_PX
    y_need = max([p[1] + shift for p in pts] + [0.0]) + EDGE_PX
    cell = dict(CELL_DEFAULT)
    if x_need > CELL_DEFAULT["centre"] - EDGE_PX:
        cell["canvas"] = int(math.ceil((CELL_DEFAULT["centre"] + x_need) / CELL_STEP_PX) * CELL_STEP_PX)
    if y_need > CELL_DEFAULT["ground"] - EDGE_PX:
        cell["ground"] = int(math.ceil(y_need / CELL_STEP_PX) * CELL_STEP_PX)
        cell["canvas"] = max(cell["canvas"],
                             cell["ground"] + (CELL_DEFAULT["canvas"] - CELL_DEFAULT["ground"]))
    _ROW_CELL_CACHE[key] = cell
    return cell


def row_limits(family, anim, frames):
    cell = row_cell(family, anim, frames)
    return cell["canvas"] - cell["centre"] - cell["edge"], cell["ground"] - cell["edge"]

# Every place this module changes a pose number to make it fit is recorded here instead of happening quietly. A value
# pulled back to a limit to keep a check green is the same defect as a threshold tuned after the fact: the row that was
# approved was not the row the spec asked for. build_family_prompts prints this, and clamp_audit.py reads it.
FIT_REPORT = []


def fit_report():
    return list(FIT_REPORT)


def clear_fit_report():
    del FIT_REPORT[:]


def _fitted_geometry(anim, frames, family, boost):
    """The row's weapon head positions, scaled so the whole row fits the canvas with its margin.

    Scaling the row uniformly rather than clamping each frame keeps the motion intact: every frame
    keeps its place in the arc, the row just loses reach. Clamping per frame would park several
    frames on the limit and hand back a row that passes the still check and does not animate, which
    is the failure this module exists to prevent.
    """
    key = (anim, frames, family, round(float(boost), 3))
    if key in _FIT_CACHE:
        return _FIT_CACHE[key]
    pts = _raw_geometry(anim, frames, family, boost)
    x_limit, y_limit = row_limits(family, anim, frames)
    x_max = max(abs(p[0]) for p in pts) or 1.0
    y_max = max(p[1] for p in pts) or 1.0
    sx = min(1.0, x_limit / x_max)
    sy = min(1.0, y_limit / y_max)
    if sx < 1.0 or sy < 1.0:
        FIT_REPORT.append({"family": family, "animation": anim, "frames": frames, "kind": "row scaled to fit",
                           "requested_x_max": round(x_max, 1), "requested_y_max": round(y_max, 1),
                           "x_limit": x_limit, "y_limit": y_limit, "scale_x": round(sx, 4),
                           "scale_y": round(sy, 4)})
    out = [(p[0] * sx, p[1] * sy) for p in pts]
    _FIT_CACHE[key] = out
    return out


def _spec(anim, frames, family, i, boost, shift=0.0):
    prof = profile(anim, family)
    shape = prof["shape"]
    w = mass_weight(family)
    ratio = reach_ratio(family)

    t = i / (frames - 1) if frames > 1 else 0.0
    # a heavier family reaches its extreme later in the row and settles faster after it
    if shape in ("swing", "swing2", "special", "jump"):
        t = t ** (1.0 + 0.5 * (w - 0.5))
    dip_scale = 0.6 + 0.8 * w
    u = _norm(shape, drive(shape, t, dip_scale))

    if family in DUAL_FAMILIES:
        tf = (t + PHASE_OFFSET) % 1.0
        uf = _norm(shape, drive(shape, tf, dip_scale))
    else:
        uf = u

    if "haft_keys" in prof:
        haft = round(_interp(prof["haft_keys"], i / (frames - 1) if frames > 1 else 0.0), 1)
    else:
        haft = round(_val(prof["haft"], u), 1)
    hands = int(prof["hands"])
    rad = math.radians(haft)

    if "lead_anchor" in prof:
        # the hand holds the haft and stays put; the head hangs from it at the haft angle. A rest
        # pose rocks from the anchor instead of travelling an arc, so no boost or shift is applied.
        anchor = prof["lead_anchor"]
        lead_x = int(round(_val(anchor["x"], u)))
        lead_y = int(round(_val(anchor["y"], u)))
        L = float(prof.get("lead_offset", LEAD_OFFSET))
        fit = min(1.0, X_LIMIT / max(1.0, abs(lead_x + math.sin(rad) * L)))
        x_limit, y_limit = row_limits(family, anim, frames)
        want = (lead_x + math.sin(rad) * L) * fit
        wx = int(round(max(-x_limit, min(x_limit, want))))
        if abs(wx - want) > 0.5:
            FIT_REPORT.append({"family": family, "animation": anim, "frame": i, "kind": "weapon x clamped",
                               "requested": round(want, 1), "kept": wx, "limit": [-x_limit, x_limit]})
        # a stance may rest the head lower than the global floor allows, which a hammer whose head
        # sits near the ground in front needs; the number is recorded per family, not loosened here
        wy_min = float(prof.get("wy_min", WY_MIN))
        wy = int(round(max(wy_min, min(WY_MAX, lead_y + math.cos(rad) * L))))
        wy = max(wy, int(prof["floor"]))
    else:
        raw = _fitted_geometry(anim, frames, family, boost)[i]
        x_limit, y_limit = row_limits(family, anim, frames)
        wx = int(round(max(-x_limit, min(x_limit, raw[0]))))
        wy = int(round(max(WY_MIN, min(y_limit, raw[1] + shift))))
        if abs(wx - raw[0]) > 0.5:
            FIT_REPORT.append({"family": family, "animation": anim, "frame": i, "kind": "weapon x clamped",
                               "requested": round(raw[0], 1), "kept": wx, "limit": [-x_limit, x_limit]})
        if abs(wy - (raw[1] + shift)) > 0.5:
            FIT_REPORT.append({"family": family, "animation": anim, "frame": i, "kind": "weapon y clamped",
                               "requested": round(raw[1] + shift, 1), "kept": wy, "limit": [WY_MIN, y_limit]})
        # the head never drops below the animation's floor: a guard is not a carry
        wy = max(wy, int(prof["floor"]))
        lead_x = int(round(wx - math.sin(rad) * LEAD_OFFSET))
        lead_y = int(round(wy - math.cos(rad) * LEAD_OFFSET))
    grip = grip_geometry(family, anim)
    if grip:
        # anchored at the butt end: the lower hand sits at the measured distance along the haft from
        # the head, and the upper hand REAR_OFFSET further back up the same line toward the head
        ux, uy, along = grip
        rear_x = int(round(wx + ux * along))
        rear_y = int(round(wy + uy * along))
        if hands == 2:
            lead_x = int(round(rear_x - ux * REAR_OFFSET))
            lead_y = int(round(rear_y - uy * REAR_OFFSET))
        else:
            lead_x, lead_y = rear_x, rear_y
            rear_x = rear_y = None
    elif hands == 2:
        rear_x = int(round(lead_x - math.sin(rad) * REAR_OFFSET))
        rear_y = int(round(lead_y - math.cos(rad) * REAR_OFFSET))
    else:
        rear_x = rear_y = None

    return dict(
        sh=round(_val(prof["sh"], u), 1),
        el=round(_val(prof["el"], u), 1),
        fsh=round(_val(prof["sh"], uf), 1),
        fel=round(_val(prof["el"], uf), 1),
        hip=round(_val(prof["hip"], u), 1),
        knee=round(_val(prof["knee"], u), 1),
        head=round(_val(prof["head"], u), 1),
        ff=int(round(_val(prof["ff"], u))),
        fb=int(round(_val(prof["fb"], u))),
        wx=wx, wy=wy, haft=haft, hands=hands,
        lead_x=lead_x, lead_y=lead_y, rear_x=rear_x, rear_y=rear_y,
        floor=int(prof["floor"]),
        reach_ratio=round(ratio, 2),
        mass=round(w, 2),
        boost=round(boost, 2),
    ) | {"weight": "front" if int(round(_val(prof["ff"], u))) >= abs(int(round(_val(prof["fb"], u))))
         else "back"}


def frame_spec(anim, frames, family, i):
    """Limb numbers for one frame, plus the travel from the previous frame."""
    boost, shift = _row_params(anim, frames, family)
    spec = _spec(anim, frames, family, i, boost, shift)
    if i == 0:
        spec["travel"] = None
    else:
        prev = _spec(anim, frames, family, i - 1, boost, shift)
        spec["travel"] = (spec["wx"] - prev["wx"], spec["wy"] - prev["wy"])
    return spec


def limb_line(spec, i, frames, compact=False, family=None, anim=None):
    """The LIMB SPEC sentence that goes into the prompt."""
    if i == 0:
        travel = ("the first frame of the row, so it sets the weapon head position the rest of the "
                  "row moves from")
    else:
        dx, dy = spec["travel"]
        travel = (f"travelling {dx:+d} px horizontally and {dy:+d} px vertically from the previous "
                  f"frame")
    # A family with no haft, or a chained pair, does not get haft phrasing: the clause comes from the
    # weapon model, which knows what the object actually is. Defaulting the sentence is how a hand-mounted
    # gauntlet was described as "hands a forearm apart on the haft".
    # a chained pair still has a haft: two of them, one per blade, so the haft angle stays and describes the
    # lead blade. Only a family with no haft at all loses the clause.
    no_haft = not WM.has_haft(family)
    # a family whose hands hold two objects is not a two-handed carry on one haft either, and the shared
    # stance table is exactly that carry: the clause has to come from the weapon, as it does for a gauntlet
    multi_grip = WM.multi_grip(family)
    if no_haft or multi_grip:
        hands = WM.hands_clause(family, spec['lead_x'], spec['lead_y'],
                                spec.get('rear_x'), spec.get('rear_y'))
    elif spec["hands"] == 2:
        hands = (f"lead hand x={spec['lead_x']} y={spec['lead_y']}, rear hand x={spec['rear_x']} "
                 f"y={spec['rear_y']}, hands a forearm apart on the haft")
    elif anim == "IDLE" and (stance(family, "IDLE") or {}).get("values", {}).get("hands") == 1:
        hands = (f"lead hand x={spec['lead_x']} y={spec['lead_y']}, one hand only on the haft, the "
                 f"rear hand free and held as a relaxed closed fist at the side, fingers not splayed")
    else:
        hands = (f"lead hand x={spec['lead_x']} y={spec['lead_y']}, one hand only on the haft, the "
                 f"rear hand free")
    # a weapon with no haft has no haft angle to state: leaving the clause in describes an object the family
    # does not own, which is the same defect as calling a gauntlet two-handed
    if no_haft:
        haft_clause = haft_clause_long = ""
    elif multi_grip:
        # two grips: the angle describes the lead object's own haft, and saying "haft" bare would name the
        # one haft this family does not have
        lead = WM.entry(family)['objects'][0]['name']
        haft_clause = f", the first {lead}'s haft {spec['haft']:+.1f} deg from vertical"
        haft_clause_long = f", the first {lead}'s haft {spec['haft']:+.1f} degrees from vertical"
    else:
        haft_clause = f", haft {spec['haft']:+.1f} deg from vertical"
        haft_clause_long = f", haft {spec['haft']:+.1f} degrees from vertical"
    if compact:
        return (
            f"Limb: {hands}{haft_clause}; "
            f"near shoulder +{spec['sh']:.1f} elbow {spec['el']:.1f}; "
            f"far shoulder +{spec['fsh']:.1f} elbow {spec['fel']:.1f}; "
            f"hip {spec['hip']:.1f} knee {spec['knee']:.1f} head {spec['head']:+.1f}; "
            f"front foot {spec['ff']}px ahead of centre, back foot {spec['fb']}px behind, "
            f"weight on {spec['weight']} foot; "
            f"weapon head x={spec['wx']} y={spec['wy']}, {travel}."
        )
    return (
        f"LIMB SPEC, for this frame only, {camera_limb_phrase(family)}, angles in degrees from the neutral "
        f"joint, every y measured up from the level of the soles of the feet, which is the bottom of the "
        f"figure and not a line to draw: {hands}{haft_clause_long}; near arm: shoulder "
        f"+{spec['sh']:.1f} raised forward, elbow {spec['el']:.1f} flexed; far arm: shoulder "
        f"+{spec['fsh']:.1f}, elbow {spec['fel']:.1f}; hip {spec['hip']:.1f} flexed, knee "
        f"{spec['knee']:.1f} flexed, head pitched {spec['head']:+.1f}; front foot {spec['ff']} px "
        f"ahead of the body centre line, back foot {spec['fb']} px behind it, weight over the "
        f"{spec['weight']} foot; weapon head at x={spec['wx']} px from the body centre line, "
        f"y={spec['wy']} px above that level, {travel}."
    )


POSE_KEYS = ("sh", "el", "fsh", "fel", "hip", "knee", "head", "ff", "fb", "wx", "wy", "haft",
             "lead_x", "lead_y", "rear_x", "rear_y")


def row_span(anim, frames, family):
    specs = [frame_spec(anim, frames, family, i) for i in range(frames)]

    def rng(k):
        vs = [s[k] for s in specs if s[k] is not None]
        return max(vs) - min(vs)

    wx = rng("wx")
    wy = rng("wy")
    return dict(sh=rng("sh"), el=rng("el"), hip=rng("hip"), knee=rng("knee"),
                head=rng("head"), ff=rng("ff"), haft=rng("haft"),
                wx=wx, wy=wy, travel=wx + wy, frames=frames,
                boost=_row_params(anim, frames, family)[0])


def row_pose_duplicates(anim, frames, family):
    """Frames whose pose is identical to another frame in the same row.

    The limb line is not the test: two frames can carry the same joints and still differ in the travel
    clause, which is how a duplicated pose hides inside a row that passes a text-level duplicate check.
    """
    specs = [frame_spec(anim, frames, family, i) for i in range(frames)]
    keys = [tuple(round(float(s[k]), 1) if s[k] is not None else None for k in POSE_KEYS)
            for s in specs]
    return len(keys) - len(set(keys))


EDGE_AWAY = "away"
EDGE_TRAVEL = "travel"


def edge_faces(anim):
    """Which way the blade edge points in this row.

    A rest pose lays the head back behind the shoulder, so its edge cannot face the direction of
    travel and must not: it faces up and away from the body, never toward the neck or the back of
    the head. A guard, a walk, a run and a strike all lead with the edge, so there it faces the
    direction of travel.
    """
    return EDGE_AWAY if anim == "IDLE" else EDGE_TRAVEL


def gates(anim, frames, family):
    """Everything that has to hold before a row is generated. Returns a list of failures."""
    out = inheritance_failures(family)
    specs = [frame_spec(anim, frames, family, i) for i in range(frames)]
    floor = int(profile(anim, family)["floor"])
    hands = int(profile(anim, family)["hands"])
    limit = haft_limit(family)
    carry = carry_class(family, anim)
    rested = carry == HEAD_BELOW_HANDS

    for i, s in enumerate(specs):
        tag = f"{family} {anim} f{i + 1}"
        if s["wy"] < floor:
            out.append(f"{tag}: weapon head {s['wy']} px is below the {floor} px floor")
        if s["hands"] != hands:
            out.append(f"{tag}: hand count changed inside the row")
        cont = containment_failures(tag, s, family, anim)
        if cont:
            out.extend(cont)
        if rested:
            out.extend(carry_failures(tag, s, family))
        else:
            if abs(s["haft"]) > limit:
                out.append(f"{tag}: haft {s['haft']} deg is outside the family's {limit:g} deg limit")
            gap = s["wy"] - s["lead_y"]
            if not (40 <= gap <= 120) and not grip_geometry(family, anim):
                out.append(f"{tag}: lead hand {gap} px under the head, outside 40 to 120 px")
            if s["hands"] == 2:
                if grip_geometry(family, anim):
                    # on a near-horizontal haft the rear hand is behind the lead hand, not below it, so
                    # the measure is how far apart the hands are, not how far one sits under the other
                    apart = math.hypot(s["lead_x"] - s["rear_x"], s["lead_y"] - s["rear_y"])
                    if apart < MIN_HAND_GAP:
                        out.append(f"{tag}: hands only {apart:.0f} px apart on the haft, under "
                                   f"{MIN_HAND_GAP} px")
                elif s["lead_y"] - s["rear_y"] < MIN_HAND_GAP:
                    out.append(f"{tag}: rear hand not below the lead hand on the haft")
    if anim in ("ATTACK_1", "ATTACK_2", "SPECIAL_ATTACK") and family in AXE_FAMILIES:
        if not (25.0 <= specs[0]["haft"] <= 45.0):
            out.append(f"{family} {anim}: opens at haft {specs[0]['haft']} deg, not the 25 to 45 "
                       f"degree guard")
        if specs[0]["wy"] < 740:
            out.append(f"{family} {anim}: opens with the head at {specs[0]['wy']} px, below the "
                       f"shoulder-height guard")
    if family in AXE_FAMILIES and not rested:
        want = edge_faces(anim)
        if want == EDGE_AWAY:
            for i, s in enumerate(specs):
                if s["haft"] > -10.0:
                    out.append(f"{family} {anim} f{i + 1}: haft {s['haft']} deg, head not laid back, "
                               f"so the rest edge rule (edge up and away from the body) cannot hold")
        elif anim in ("WALK", "RUN", "BLOCK", "ATTACK_1", "ATTACK_2", "SPECIAL_ATTACK"):
            if specs[0]["haft"] < 10.0:
                out.append(f"{family} {anim}: opens at haft {specs[0]['haft']} deg, not a leading "
                           f"guard, so the edge cannot face the direction of travel")
    if row_pose_duplicates(anim, frames, family):
        out.append(f"{family} {anim}: two frames share a pose")
    if "lead_anchor" in profile(anim, family) or "boost" in profile(anim, family):
        # a rest pose rocks instead of travelling, so it is gated on the rock, the settle and the
        # head clearing the shoulder line, not on the travel floor
        s = row_span(anim, frames, family)
        if s["haft"] < REST_HAFT_SPAN:
            out.append(f"{family} {anim}: rest row rocks only {s['haft']} deg, under "
                       f"{REST_HAFT_SPAN} deg")
        if s["travel"] < REST_MIN_TRAVEL:
            out.append(f"{family} {anim}: rest row settles only {s['travel']} px, under "
                       f"{REST_MIN_TRAVEL} px")
        if not rested:
            for i, sp in enumerate(specs):
                if sp["wy"] < SHOULDER_Y:
                    out.append(f"{family} {anim} f{i + 1}: weapon head {sp['wy']} px, below the "
                               f"{SHOULDER_Y} px shoulder line")
    elif too_still(anim, frames, family):
        s = row_span(anim, frames, family)
        out.append(f"{family} {anim}: too still, travel {s['travel']} px")
    return out


def too_still(anim, frames, family):
    s = row_span(anim, frames, family)
    if s["travel"] < floor_for(family) or s["sh"] < MIN_SHOULDER_SPAN:
        return s
    return None


if __name__ == "__main__":
    families = ["doom_axe", "war_hammer", "war_claws", "twinblade"]
    failures, rows, raised, spans = [], 0, [], []
    for fam in families:
        for anim, frames, *_ in D.ANIMATIONS:
            rows += 1
            s = row_span(anim, frames, fam)
            s["row"] = f"{fam} {anim}"
            spans.append(s)
            if s["boost"] > 1.0:
                raised.append(s)
            failures += gates(anim, frames, fam)

    print(f"rows checked: {rows}")
    print(f"gate failures: {len(failures)}")
    for line in containment_report():
        print("  containment: " + line)
    for f in failures[:12]:
        print("  " + f)
    spans.sort(key=lambda s: s["travel"])
    print(f"travel range: {spans[0]['travel']} px ({spans[0]['row']}) "
          f"to {spans[-1]['travel']} px ({spans[-1]['row']})")
    print(f"min shoulder span: {round(min(s['sh'] for s in spans), 1)} deg")
    print(f"rows raised to clear the floor: {len(raised)}")

    print("\nordering per family, weapon head travel in px (floor in brackets):")
    for fam in families:
        rs = sorted(((row_span(anim, frames, fam)["travel"], anim, frames)
                     for anim, frames, *_ in D.ANIMATIONS), reverse=True)
        print(f"  {fam} reach {_fam(fam)['reach_px']} floor {floor_for(fam):.0f}: " +
              " > ".join(f"{a} {t}" for t, a, _ in rs))

    print("\naxe guard check, doom_axe:")
    for anim in ("IDLE", "WALK", "RUN", "ATTACK_1", "SPECIAL_ATTACK"):
        specs = [frame_spec(anim, 6 if anim != "SPECIAL_ATTACK" else 10, "doom_axe", i)
                 for i in range(6 if anim != "SPECIAL_ATTACK" else 10)]
        wys = [s["wy"] for s in specs]
        hafts = [s["haft"] for s in specs]
        hands = {s["hands"] for s in specs}
        print(f"  {anim:15s} wy {min(wys)}-{max(wys)} px, haft {min(hafts):+.1f} to {max(hafts):+.1f} "
              f"deg, opens at haft {hafts[0]:+.1f} wy {wys[0]}, hands {hands}")
