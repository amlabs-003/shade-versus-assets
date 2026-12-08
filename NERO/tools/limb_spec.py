"""Limb spec derivation for the four NERO families with no art yet.

One convention for the whole project, taken from the weapons lane (commit b2efdfc): every frame
prompt carries a LIMB SPEC line of numbers, and the pose comes from those numbers rather than from a
mood word. Angles are degrees from the neutral joint, lengths are px, the ground line is y=968 and
the body centre line is x=512.

The numbers are not typed per frame. Each animation has an arc profile - a start and an end value per
joint - and a drive curve that says how far through that arc a given frame sits. The curve is what
makes a row animate: a loop swings out and back, a swing holds an anticipation dip and then snaps,
a rise climbs.

Three things then make a row read as its own weapon rather than as the same character with a
different prop:

1. Reach. Weapon head x and y scale with the family's `reach_px` against a 600 px reference, so a
   700 px twinblade sweeps wider than a 560 px war hammer.
2. Mass. A heavier family dips deeper into its anticipation frame and spends more of the row getting
   there, then settles faster; a light one starts moving sooner and settles later. That asymmetry is
   what reads as weight.
3. A floor. No row ships too still to animate. Any row whose weapon head travel falls under
   MIN_WEAPON_TRAVEL after scaling is boosted until it clears the floor, and the boost is reported by
   `--check` rather than applied silently.

Run `python3 NERO/tools/limb_spec.py --check` for the row report.
"""

import math

import nero_data as D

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

# a dual-wield family runs the far arm a quarter phase behind the near arm
DUAL_FAMILIES = {"war_claws"}
PHASE_OFFSET = 0.25

REACH_REF = 600          # the reach a row's numbers are written against
WX_MIN, WX_MAX = 180, 950
WY_MIN, WY_MAX = 55, 700

# Floor: how far a row's weapon head has to travel to read as motion. It is a fraction of the
# family's own reach, not an absolute number, because an absolute floor punishes a short-reach family
# for being short: a 220 px claw judged against a 700 px twinblade is a units error, not a quality bar.
# The fraction comes from the delivered Soul Reaper sheets, which are the rows known to read
# correctly. Measuring the rightmost silhouette point per frame against its 780 px reach, the quietest
# delivered rows travel 0.24 (WALK, 190 px), 0.26 (HIT) and 0.38 (BLOCK) of reach, and the loud ones
# run 0.58 to 1.45. A floor at 0.20 of reach therefore passes every delivered row with room.
FLOOR_FRAC = 0.20
FLOOR_MIN = 40           # so no row can be literally static
MIN_SHOULDER_SPAN = 12.0
BOOST_CEILING = 3.4


def floor_for(family):
    return max(FLOOR_MIN, FLOOR_FRAC * _fam(family)["reach_px"])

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
        # sin(pi t) is 0 at both ends, so the last frame repeats the first; the small linear term keeps
        # the recovery frame distinct from the frame before the impact
        return math.sin(math.pi * t) + 0.06 * t
    if shape == "hold":
        # asymptotic, not clamped: a clamp saturates every frame after the first and they come out
        # identical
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


def _boost(anim, frames, family):
    """How much a row's weapon arc has to be widened to clear the floor. 1.0 when it already does."""
    raw = _raw_specs(anim, frames, family)
    xs = [s["wx"] for s in raw]
    ys = [s["wy"] for s in raw]
    travel = (max(xs) - min(xs)) + (max(ys) - min(ys))
    floor = floor_for(family) * 1.05
    if travel >= floor:
        return 1.0
    return min(BOOST_CEILING, floor / max(1, travel))


_BOOST_CACHE = {}


def _boost_for(anim, frames, family):
    key = (anim, frames, family)
    if key not in _BOOST_CACHE:
        _BOOST_CACHE[key] = _boost(anim, frames, family)
    return _BOOST_CACHE[key]


def _spec(anim, frames, family, i, boost):
    prof = ARCS[anim]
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

    wx = _val(prof["wx"], u) * ratio * boost
    wy = _val(prof["wy"], u) * ratio * boost
    spec = dict(
        sh=round(_val(prof["sh"], u), 1),
        el=round(_val(prof["el"], u), 1),
        wr=int(round(_val(prof["wr"], u))),
        fsh=round(_val(prof["sh"], uf), 1),
        fel=round(_val(prof["el"], uf), 1),
        fwr=int(round(_val(prof["wr"], uf))),
        hip=round(_val(prof["hip"], u), 1),
        knee=round(_val(prof["knee"], u), 1),
        head=round(_val(prof["head"], u), 1),
        ff=int(round(_val(prof["ff"], u))),
        fb=int(round(_val(prof["fb"], u))),
        wx=int(round(max(WX_MIN, min(WX_MAX, wx)))),
        wy=int(round(max(WY_MIN, min(WY_MAX, wy)))),
        reach_ratio=round(ratio, 2),
        mass=round(w, 2),
        boost=round(boost, 2),
    )
    spec["weight"] = "front" if spec["ff"] >= abs(spec["fb"]) else "back"
    return spec


def _raw_specs(anim, frames, family):
    return [_spec(anim, frames, family, i, 1.0) for i in range(frames)]


def frame_spec(anim, frames, family, i):
    """Limb numbers for one frame, plus the travel from the previous frame."""
    boost = _boost_for(anim, frames, family)
    spec = _spec(anim, frames, family, i, boost)
    if i == 0:
        spec["travel"] = None
    else:
        prev = _spec(anim, frames, family, i - 1, boost)
        spec["travel"] = (spec["wx"] - prev["wx"], spec["wy"] - prev["wy"])
    return spec


def limb_line(spec, i, frames):
    """The LIMB SPEC sentence that goes into the prompt."""
    if i == 0:
        travel = ("the first frame of the row, so it sets the weapon head position the rest of the "
                  "row moves from")
    else:
        dx, dy = spec["travel"]
        travel = (f"travelling {dx:+d} px horizontally and {dy:+d} px vertically from the previous "
                  f"frame")
    return (
        "LIMB SPEC, for this frame only, side view facing right, angles in degrees from the neutral "
        f"joint: near arm: shoulder +{spec['sh']:.1f} raised forward, elbow {spec['el']:.1f} flexed, "
        f"wrist {spec['wr']} px above the ground line; far arm: shoulder +{spec['fsh']:.1f}, elbow "
        f"{spec['fel']:.1f}, wrist {spec['fwr']} px above the ground line; hip {spec['hip']:.1f} "
        f"flexed, knee {spec['knee']:.1f} flexed, head pitched {spec['head']:+.1f}; front foot "
        f"{spec['ff']} px ahead of the body centre line, back foot {spec['fb']} px behind it, weight "
        f"over the {spec['weight']} foot; weapon head at x={spec['wx']} px from the body centre line, "
        f"y={spec['wy']} px above the ground line, {travel}."
    )


def row_span(anim, frames, family):
    """Motion span of a row: shoulder swing, weapon head travel and per-joint ranges."""
    specs = [frame_spec(anim, frames, family, i) for i in range(frames)]

    def rng(k):
        vs = [s[k] for s in specs]
        return max(vs) - min(vs)

    wx = rng("wx")
    wy = rng("wy")
    return dict(sh=rng("sh"), el=rng("el"), wr=rng("wr"), hip=rng("hip"), knee=rng("knee"),
                head=rng("head"), ff=rng("ff"), wx=wx, wy=wy,
                travel=wx + wy, frames=frames, boost=_boost_for(anim, frames, family))


POSE_KEYS = ("sh", "el", "wr", "fsh", "fel", "fwr", "hip", "knee", "head", "ff", "fb", "wx", "wy")


def row_pose_duplicates(anim, frames, family):
    """Frames whose pose is identical to another frame in the same row.

    The limb line is not the test: two frames can carry the same joints and still differ in the travel
    clause, which is how a duplicated pose hides inside a row that passes a text-level duplicate check.
    """
    specs = [frame_spec(anim, frames, family, i) for i in range(frames)]
    keys = [tuple(round(float(s[k]), 1) for k in POSE_KEYS) for s in specs]
    return len(keys) - len(set(keys))


def too_still(anim, frames, family):
    s = row_span(anim, frames, family)
    if s["travel"] < floor_for(family) or s["sh"] < MIN_SHOULDER_SPAN:
        return s
    return None


if __name__ == "__main__":
    families = ["doom_axe", "war_hammer", "war_claws", "twinblade"]
    still, rows, raised = [], 0, []
    spans = []
    for fam in families:
        for anim, frames, *_ in D.ANIMATIONS:
            rows += 1
            s = row_span(anim, frames, fam)
            s["row"] = f"{fam} {anim}"
            spans.append(s)
            if s["boost"] > 1.0:
                raised.append(s)
            bad = too_still(anim, frames, fam)
            if bad:
                still.append((fam, anim, bad))

    print(f"rows checked: {rows}")
    print(f"rows too still to animate: {len(still)}")
    for fam, anim, s in still:
        print(f"  {fam} {anim}: weapon travel {s['travel']} px, shoulder span {s['sh']} deg")
    spans.sort(key=lambda s: s["travel"])
    print(f"travel range: {spans[0]['travel']} px ({spans[0]['row']}) "
          f"to {spans[-1]['travel']} px ({spans[-1]['row']})")
    print(f"min shoulder span: {min(s['sh'] for s in spans)} deg")
    dup_rows = [(fam, anim) for fam in families for anim, frames, *_ in D.ANIMATIONS
                if row_pose_duplicates(anim, frames, fam)]
    print(f"rows with a duplicated pose frame: {len(dup_rows)}")
    for fam, anim in dup_rows:
        print(f"  {fam} {anim}")
    print(f"rows raised to clear the floor: {len(raised)}")
    for s in sorted(raised, key=lambda s: -s["boost"]):
        print(f"  {s['row']}: travel {s['travel']} px, boost x{s['boost']}")

    print("\nordering per family, weapon head travel in px (floor in brackets):")
    for fam in families:
        rs = sorted(((row_span(anim, frames, fam)["travel"], anim, frames)
                     for anim, frames, *_ in D.ANIMATIONS), reverse=True)
        print(f"  {fam} reach {_fam(fam)['reach_px']} floor {floor_for(fam):.0f}: " +
              " > ".join(f"{a} {t}" for t, a, _ in rs))
    for fam in families:
        d = {a: row_span(a, f, fam)["travel"] for a, f, *_ in D.ANIMATIONS}
        wide_ok = min(d["ATTACK_1"], d["ATTACK_2"], d["SPECIAL_ATTACK"]) > max(d["IDLE"], d["WALK"], d["BLOCK"])
        print(f"  {fam}: attacks above idle/walk/block -> {wide_ok}")

    print("\nweapon head travel by family, ATTACK_1 (6 frames):")
    for fam in families:
        s = row_span("ATTACK_1", 6, fam)
        print(f"  {fam:11s} reach x{reach_ratio(fam):.2f} mass {mass_weight(fam):.2f} "
              f"travel {s['travel']:4d} px  shoulder span {s['sh']:5.1f} deg")

    print("\ndoom_axe ATTACK_1 row:")
    for i in range(6):
        sp = frame_spec("ATTACK_1", 6, "doom_axe", i)
        print(f"  f{i + 1}: sh {sp['sh']:5.1f} el {sp['el']:5.1f} wr {sp['wr']:4d} "
              f"hip {sp['hip']:4.1f} knee {sp['knee']:4.1f} head {sp['head']:+5.1f} "
              f"wx {sp['wx']:3d} wy {sp['wy']:3d} travel {sp['travel']}")
