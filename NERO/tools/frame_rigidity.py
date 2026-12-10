#!/usr/bin/env python3
"""Which animation rows a whole-sprite transform can carry, and which need a drawn frame.

The question this answers is not "is the row good" - it is "can a transform produce frame 3 from frame 1 honestly".
The sprites are one piece: a transform can translate, rotate and scale the whole figure, and it cannot move one part of
the body relative to another. So the test is arithmetic on the numbers the frame prompts already carry, not an opinion
about the pose:

  a joint that moves more than JOINT_BAR degrees across the row   the row is ARTICULATED. A transform has no joint, so
                                                                  every frame of that row needs a drawn frame or an
                                                                  articulated rig, and the row is named with the joints
                                                                  that decided it.
  a weapon head that moves more than WEAPON_BAR px relative to    the row is ARTICULATED for the same reason: the weapon
  the shoulder                                                  is in the hands, so the hands moved.
  neither                                                         the row is RIGID: a whole-sprite transform carries it
                                                                  and no draw is needed.

The bars are set here, once, and named in the output so a lane can argue with the number rather than with a verdict. They
are not tuned per family: a per-family threshold is an instrument that agrees with whoever holds it.

Known answers, reproduced before any row is reported:
  IDLE       is the least articulated row in the set: a settled stance with the weight down.
  ATTACK_1   is articulated: a swing cannot happen with the shoulder and elbow still.
If either comes out the other way, the instrument is wrong and its list means nothing.

Run:  python3 NERO/tools/frame_rigidity.py [--json]
"""
import json
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import limb_spec as L
import nero_data as D

# A whole-sprite transform has no joint at all, so the bar is "is the change readable", not "is it large": five degrees
# at this sprite scale moves a limb edge by a few pixels, which is the smallest change a player reads as a different pose.
JOINT_BAR = 5.0
WEAPON_BAR = 12.0
JOINTS = ("sh", "el", "fsh", "fel", "hip", "knee", "head")

KNOWN = {"IDLE": "rigid", "ATTACK_1": "articulated"}


def spread(specs, key):
    vs = [s[key] for s in specs if s.get(key) is not None]
    return (max(vs) - min(vs)) if vs else 0.0


def read_row(family, anim, frames):
    specs = [L.frame_spec(anim, frames, family, i) for i in range(frames)]
    joints = {k: round(spread(specs, k), 1) for k in JOINTS}
    # the weapon's travel relative to the shoulder, so a whole-figure rotation does not count as the weapon moving
    rel = [(s["wx"], s["wy"], s["sh"]) for s in specs if s.get("wx") is not None and s.get("wy") is not None]
    weapon = 0.0
    if len(rel) > 1:
        weapon = max(max(abs(a[0] - b[0]), abs(a[1] - b[1])) for a in rel for b in rel)
    moved = [k for k, v in joints.items() if v > JOINT_BAR]
    if weapon > WEAPON_BAR:
        moved.append("weapon")
    return {"family": family, "animation": anim, "frames": frames,
            "joint_spread_deg": joints, "weapon_travel_px": round(weapon, 1),
            "moved": moved, "verdict": "articulated" if moved else "rigid"}


def main(argv):
    rows = []
    for fam in D.WEAPONS:
        for anim, frames, shape, _ in D.ANIMATIONS:
            rows.append(read_row(fam["id"], anim, frames))

    # the known answers first, per family, before any row is reported as a result
    bad = []
    for fam in D.WEAPONS:
        got = {r["animation"]: r["verdict"] for r in rows if r["family"] == fam["id"]}
        for anim, want in KNOWN.items():
            if got.get(anim) != want:
                bad.append("%s: %s came out %s, known answer is %s" % (fam["id"], anim, got.get(anim), want))
    if bad:
        for b in bad:
            print("FAIL " + b)
        print("\nThe instrument does not reproduce its known answers, so its list means nothing.")
        return 1

    if "--json" in argv:
        print(json.dumps(rows, indent=1))
        return 0

    print("known answers reproduced on all %d families: IDLE rigid, ATTACK_1 articulated\n" % len(D.WEAPONS))
    by_anim = {}
    for r in rows:
        by_anim.setdefault(r["animation"], []).append(r)
    print("%-15s %-12s %s" % ("animation", "verdict", "what decides it (worst family, joint spread in degrees)"))
    for anim, frames, shape, _ in D.ANIMATIONS:
        rs = by_anim[anim]
        verdicts = sorted({r["verdict"] for r in rs})
        v = verdicts[0] if len(verdicts) == 1 else "mixed"
        worst = max(rs, key=lambda r: max(r["joint_spread_deg"].values()))
        top = sorted(worst["joint_spread_deg"].items(), key=lambda kv: -kv[1])[:3]
        detail = ", ".join("%s %.1f" % (k, val) for k, val in top)
        if worst["weapon_travel_px"] > WEAPON_BAR:
            detail += ", weapon %.0f px" % worst["weapon_travel_px"]
        print("%-15s %-12s %s (%s)" % (anim, v, detail, worst["family"]))
    rigid = [a for a, _, _, _ in D.ANIMATIONS if all(r["verdict"] == "rigid" for r in by_anim[a])]
    mixed = [a for a, _, _, _ in D.ANIMATIONS
             if len({r["verdict"] for r in by_anim[a]}) > 1]
    drawn = [a for a, _, _, _ in D.ANIMATIONS if all(r["verdict"] == "articulated" for r in by_anim[a])]
    print("\nrigid in every family, a transform carries it: %s" % (", ".join(rigid) or "none"))
    print("mixed, so it is per family and not per animation: %s" % (", ".join(mixed) or "none"))
    print("articulated in every family, every frame needs a drawn frame or a rig: %s" % (", ".join(drawn) or "none"))
    print("\n%d rows read, %d prompts' worth of frames: %d articulated rows, %d rigid rows"
          % (len(rows), sum(r["frames"] for r in rows),
             len([r for r in rows if r["verdict"] == "articulated"]), len([r for r in rows if r["verdict"] == "rigid"])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
