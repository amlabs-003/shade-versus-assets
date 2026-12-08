"""Limb spec derivation for the four NERO families with no art yet.

One convention for the whole project, taken from the weapons lane (commit b2efdfc): every frame
prompt carries a LIMB SPEC line of numbers, and the pose comes from those numbers rather than from a
mood word. Angles are degrees from the neutral joint, lengths are px, the ground line is y=968 and
the body centre line is x=512.

The numbers are not typed per frame. Each animation has an arc profile - a start and an end value per
joint - and a drive curve that says how far through that arc a given frame sits. The curve is what
makes a row animate: a loop swings out and back, a swing holds an anticipation dip and then snaps,
a rise climbs. Twin-handed families run both arms on the same phase because both hands are on the
haft; a dual-wield family runs the far arm a quarter phase behind.

Run `python3 NERO/tools/limb_spec.py --check` to list rows whose numbers barely move. That is the bug
this module exists to prevent: a row of frames that pass every static check and do not animate.
"""

import math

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

# minimum travel for a row to read as motion: total weapon head travel in px, and shoulder swing
MIN_WEAPON_TRAVEL = 140
MIN_SHOULDER_SPAN = 12.0


def drive(shape, t):
    """How far through its arc a frame sits, t = frame index / (frames - 1)."""
    if shape == "loop":
        return 0.5 - 0.5 * math.cos(2.0 * math.pi * t)
    if shape in ("swing", "swing2", "special", "jump"):
        dip = {"swing": -0.22, "swing2": -0.28, "special": -0.34, "jump": -0.26}[shape]
        if t < 0.3:
            return dip * (t / 0.3)
        u = (t - 0.3) / 0.7
        return 1.0 - (1.0 - u) ** 1.7
    if shape == "hit":
        return math.sin(math.pi * t)
    if shape == "hold":
        return min(1.0, t / 0.34)
    if shape == "rise":
        return t ** 0.8
    if shape == "death":
        return t
    if shape == "victory":
        return min(1.0, t * 1.25)
    return t


def _norm(shape, d):
    lo = -0.34 if shape in ("swing", "swing2", "special", "jump") else 0.0
    return max(0.0, min(1.0, (d - lo) / (1.0 - lo)))


def _val(arc, u):
    lo, hi = arc
    return lo + (hi - lo) * u


def frame_spec(anim, frames, family, i):
    """Limb numbers for one frame, plus the travel from the previous frame."""
    prof = ARCS[anim]
    shape = prof["shape"]
    t = i / (frames - 1) if frames > 1 else 0.0
    u = _norm(shape, drive(shape, t))

    if family in DUAL_FAMILIES:
        tf = (t + PHASE_OFFSET) % 1.0
        uf = _norm(shape, drive(shape, tf))
    else:
        uf = u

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
        wx=int(round(_val(prof["wx"], u))),
        wy=int(round(_val(prof["wy"], u))),
    )
    spec["weight"] = "front" if spec["ff"] >= abs(spec["fb"]) else "back"
    if i == 0:
        spec["travel"] = None
    else:
        prev = frame_spec(anim, frames, family, i - 1)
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
                travel=wx + wy, frames=frames)


def too_still(anim, frames, family):
    s = row_span(anim, frames, family)
    if s["travel"] < MIN_WEAPON_TRAVEL or s["sh"] < MIN_SHOULDER_SPAN:
        return s
    return None


if __name__ == "__main__":
    import sys
    sys.path.insert(0, __file__.rsplit("/", 1)[0])
    import nero_data as D

    families = ["doom_axe", "war_hammer", "war_claws", "twinblade"]
    still = []
    rows = 0
    for fam in families:
        for anim, frames, *_ in D.ANIMATIONS:
            rows += 1
            bad = too_still(anim, frames, fam)
            if bad:
                still.append((fam, anim, bad))
    print(f"rows checked: {rows}")
    print(f"rows too still to animate: {len(still)}")
    for fam, anim, s in still:
        print(f"  {fam} {anim}: weapon travel {s['travel']} px, shoulder span {s['sh']} deg")
    # a worked row, so the numbers can be eyeballed
    print("\ndoom_axe ATTACK_1 row:")
    for i in range(6):
        sp = frame_spec("ATTACK_1", 6, "doom_axe", i)
        print(f"  f{i + 1}: sh {sp['sh']:5.1f} el {sp['el']:5.1f} wr {sp['wr']:4d} "
              f"hip {sp['hip']:4.1f} knee {sp['knee']:4.1f} head {sp['head']:+5.1f} "
              f"wx {sp['wx']:3d} wy {sp['wy']:3d} travel {sp['travel']}")
