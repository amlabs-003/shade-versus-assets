"""Compact frame prompts for image surfaces with a small composer.

The full frame prompts are 2,000 to 3,600 characters, which is fine for the platform image tool and
impossible for a composer in the few-hundred to one-thousand character range. This generator emits the
same frame, same pose, same numbers, under 900 characters, by pushing everything repeated into a fixed
header and spending the budget on the numbers that decide the pose.

What is kept, frame by frame, exactly as `limb_spec.py` derives it:

  near and far shoulder raise, elbow flexion, wrist height above the ground line, hip flexion, knee
  flexion, head pitch, front and back foot px either side of the body centre line, the weight foot, and
  weapon head x, y and travel from the previous frame.

What is dropped: the prose weapon construction, the full identity paragraph, the negative lists, the
studio and canvas boilerplate, and the per-frame animation commentary. The identity block collapses to
one fixed header line that every prompt repeats, so a surface that forgets everything between calls
still gets it.

Nothing here replaces the full prompts. If the platform tool or another long-prompt surface is
available, that is the route; this exists so a small-composer surface is usable instead of rejected.

    python3 NERO/tools/build_prompts_compact.py            # write all 320 files
    python3 NERO/tools/build_prompts_compact.py --check     # character stats + four-row proof
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import limb_spec
import nero_data as D

OUT_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "prompts", "compact", "frames")

# 1550 carries the grip-and-carry clause on top of the blade and pommel wording.
# The composers in use take far more than this (meta.ai accepted 1812 characters on 2026-12-08).
LIMIT = 1550

FAMILIES = ["doom_axe", "war_hammer", "war_claws", "twinblade"]

# fixed header: identity and surface rules in as few words as will hold. The grip and blade clauses
# are the family's own, because a haft grip is wrong for the claws and for the staff.
HEAD_PRE = ("NERO, side view facing right, full figure, feet y=968, plain white #FFFFFF, "
            "flat painted, no cel lines. Canvas 1024x1024, sole y=968, crown y=68, one frame per "
            "call. Head: bare head, spiky black hair with a violet edge, face in "
            "shadow under the fringe, no readable features, no hood, no helm, no horn, no visor, "
            "no mask. "
            "Hands: black plated gauntlets, gold fracture lines, fingers segmented, no bare skin. ")

AXE_GRIP_TWO = ("Grip: both hands closed on the haft, the upper hand in front of the shoulder at "
                "chest height, weapon across the shoulder, head up and behind, haft in front of "
                "the palms, thumbs on the near side, hands a forearm apart, no open hand, haft "
                "never crossing a palm. ")
AXE_GRIP_ONE = ("Grip: one hand closed on the haft under the head, in front of the shoulder at "
                "chest height, weapon across the shoulder, head up and behind, haft in front of "
                "the palm, thumb on the near side, the other hand empty and off the weapon. ")
CLAW_GRIP = ("Grip: both hands open and forward at chest height, each claw assembly strapped to its "
             "own hand and forearm, three blades past the fingers, nothing gripped in a fist. ")
STAFF_GRIP = ("Grip: both hands closed around the central grip, the staff carried across the body at "
              "chest height, one end forward and one behind, neither hand off the weapon, the haft "
              "never crossing a palm. ")

BLADE_TRAVEL = ("Blade: edge faces the direction the figure faces, right of frame, spine "
                "toward the body. ")
# a resting blade cannot lead the direction of travel: it faces up and away from the body
BLADE_AWAY = ("Blade: edge up and away from the body, never toward the neck or the back of "
              "the head. ")
BLADE_CLAW = ("Blade: the blades point the way the hand faces, never through the palm. ")
IDENTITY = ("Identity: black plate, gold cracks, red near rim, violet far rim, spiked "
            "pauldron, shins, torn skirt.")


def grip_for(fam_id, hands):
    if fam_id == "war_claws":
        return CLAW_GRIP
    if fam_id == "twinblade":
        return STAFF_GRIP
    return AXE_GRIP_TWO if hands == 2 else AXE_GRIP_ONE


def blade_for(fam_id, anim):
    if fam_id == "war_claws":
        return BLADE_CLAW
    return BLADE_AWAY if limb_spec.edge_faces(anim) == limb_spec.EDGE_AWAY else BLADE_TRAVEL


# The idle pose in plain words. The lane cannot read coordinates, so the pose is stated as a
# sentence and the numbers only confirm it.
IDLE_REST_WORDS = ("shoulder rest: head behind the shoulder at or above the shoulder line, "
                   "gripping hand in front of the shoulder at chest height, haft running forward "
                   "and down to a butt in front of the hip, one haft, one head, one butt")

# two to four words of intent per animation, so the numbers land in the right shape
INTENT = {
    "IDLE": "settled stance",
    "WALK": "grounded stride",
    "RUN": "committed sprint, torso pitched forward",
    "BLOCK": "guard held, absorbing",
    "HIT": "impact and recoil",
    "ATTACK_1": "first strike",
    "ATTACK_2": "second arc, hips rotated",
    "SPECIAL_ATTACK": "charged strike, full body",
    "JUMP": "crouch, launch, rise",
    "FALL": "airborne descent",
    "GET_UP": "from the ground to standing",
    "DEATH": "stagger and collapse",
    "VICTORY": "weapon displayed",
}

# the axe idles on the shoulder and the hammer rests its head low in front, so a family's idle words
# are its own; the claws and the staff idle otherwise again
INTENT_FAM = {
    "doom_axe": {"IDLE": IDLE_REST_WORDS,
                 "WALK": "guard lower, head up", "RUN": "guard lower, head forward",
                 "ATTACK_1": "diagonal chop", "SPECIAL_ATTACK": "charged cleave, full body"},
    "war_hammer": {"IDLE": ("head resting low in front: both hands on the haft at waist height, haft "
                            "running down and forward, block head near the ground in front of the lead "
                            "foot, head level, one haft, one head"),
                   "WALK": "guard lower, head up", "RUN": "guard lower, head forward",
                   "ATTACK_1": "overhead slam", "ATTACK_2": "horizontal swing, hips rotated",
                   "SPECIAL_ATTACK": "charged slam, full body"},
    "war_claws": {"IDLE": "guarded, both claws visible", "ATTACK_1": "rapid rake",
                  "ATTACK_2": "crossing slash", "SPECIAL_ATTACK": "alternating claw flurry"},
    "twinblade": {"IDLE": "ready, one end forward and low", "ATTACK_1": "controlled rotation",
                  "ATTACK_2": "alternating ends", "SPECIAL_ATTACK": "spin sequence, accelerating"},
}


def intent_for(fam_id, anim):
    return INTENT_FAM.get(fam_id, {}).get(anim, INTENT.get(anim, ""))


# family colour for the weapon glow, and a short weapon phrase
GLOW = {
    "doom_axe": "red and ember orange",
    "war_hammer": "red and ember orange",
    "war_claws": "red and ember orange",
    "twinblade": "red and ember orange",
}
SHORT_WEAPON = {
    "doom_axe": "one battle axe: single haft, crescent head one end, spike butt the far end of the same haft",
    "war_hammer": "two-handed war hammer, block head",
    "war_claws": "paired wrist-mounted claws",
    "twinblade": "double-bladed staff, two-handed at the centre",
}
ANGLE_LABEL = {"war_claws": "hand angle"}
HEAD_LABEL = {"war_claws": "claw tip"}


def compact_prompt(fam_id, anim, frames, i):
    spec = limb_spec.frame_spec(anim, frames, fam_id, i)
    head = HEAD_PRE + grip_for(fam_id, spec["hands"]) + blade_for(fam_id, anim) + IDENTITY
    if spec["travel"] is None:
        travel = "first frame, sets the row head"
    else:
        dx, dy = spec["travel"]
        travel = f"travel {dx:+d} x {dy:+d} y"
    if spec["hands"] == 2:
        hands = (f"lead hand {spec['lead_x']},{spec['lead_y']} rear hand "
                 f"{spec['rear_x']},{spec['rear_y']}")
    elif fam_id in limb_spec.AXE_FAMILIES and anim == "IDLE":
        hands = (f"lead hand {spec['lead_x']},{spec['lead_y']}, one hand only, rear hand free as a "
                 f"relaxed closed fist at the side, fingers not splayed")
    else:
        hands = f"lead hand {spec['lead_x']},{spec['lead_y']}, one hand only, rear hand free"

    return (
        f"{head}\n"
        f"{fam_id} {anim} f{i + 1}/{frames}: {intent_for(fam_id, anim)}.\n"
        f"Limb (y is height above the ground line, x from the body centre): {hands}, "
        f"{ANGLE_LABEL.get(fam_id, 'haft')} {spec['haft']:+.1f}deg; shoulders "
        f"+{spec['sh']:.1f}/+{spec['fsh']:.1f} elbows {spec['el']:.1f}/{spec['fel']:.1f}; "
        f"hip {spec['hip']:.1f} knee {spec['knee']:.1f} head {spec['head']:+.1f}; "
        f"front foot {spec['ff']}px back foot {spec['fb']}px weight {spec['weight']}; "
        f"{HEAD_LABEL.get(fam_id, 'weapon head')} x={spec['wx']} y={spec['wy']}, {travel}.\n"
        f"Weapon: {SHORT_WEAPON[fam_id]}; glow {GLOW[fam_id]}."
    )


def _parse_full(line):
    """Named values out of a full LIMB SPEC line."""
    def g(pat, cast=float, default=None):
        m = re.search(pat, line)
        return cast(m.group(1)) if m else default
    hands = re.search(r"lead hand x=(-?\d+) y=(-?\d+)", line)
    rear = re.search(r"rear hand x=(-?\d+) y=(-?\d+)", line)
    near = re.search(r"shoulder ([+-]?[\d.]+) raised forward, elbow ([\d.]+) flexed", line)
    far = re.search(r"far arm: shoulder ([+-]?[\d.]+), elbow ([\d.]+)", line)
    travel = re.search(r"travelling ([+-]\d+) px horizontally and ([+-]\d+) px vertically", line)
    return dict(
        lead=(int(hands.group(1)), int(hands.group(2))) if hands else None,
        rear=(int(rear.group(1)), int(rear.group(2))) if rear else None,
        haft=g(r"haft ([+-]?[\d.]+) degrees"),
        sh=float(near.group(1)) if near else None,
        el=float(near.group(2)) if near else None,
        fsh=float(far.group(1)) if far else None,
        fel=float(far.group(2)) if far else None,
        hip=g(r"hip ([\d.]+) flexed"), knee=g(r"knee ([\d.]+) flexed"),
        head=g(r"head pitched ([+-]?[\d.]+)"),
        ff=g(r"front foot (-?\d+) px", int), fb=g(r"back foot (-?\d+) px", int),
        weight=(re.search(r"weight over the (\w+) foot", line).group(1)
                if re.search(r"weight over the (\w+) foot", line) else None),
        wx=g(r"weapon head at x=(-?\d+)", int), wy=g(r"y=(-?\d+) px above", int),
        travel=(int(travel.group(1)), int(travel.group(2))) if travel else None,
    )


def _parse_compact(line):
    """Named values out of a compact Limb line."""
    hands = re.search(r"lead hand (-?\d+),(-?\d+)", line)
    rear = re.search(r"rear hand (-?\d+),(-?\d+)", line)
    sh = re.search(r"shoulders \+([\d.]+)/\+([\d.]+)", line)
    el = re.search(r"elbows ([\d.]+)/([\d.]+)", line)
    body = re.search(r"hip ([\d.]+) knee ([\d.]+) head ([+-][\d.]+)", line)
    feet = re.search(r"front foot (-?\d+)px back foot (-?\d+)px weight (\w+)", line)
    head = re.search(r"(?:weapon head|claw tip) x=(-?\d+) y=(-?\d+)", line)
    travel = re.search(r"travel ([+-]\d+) x ([+-]\d+) y", line)
    return dict(
        lead=(int(hands.group(1)), int(hands.group(2))) if hands else None,
        rear=(int(rear.group(1)), int(rear.group(2))) if rear else None,
        haft=float(re.search(r"(?:haft|hand angle) ([+-]?[\d.]+)deg", line).group(1)),
        sh=float(sh.group(1)), el=float(el.group(1)),
        fsh=float(sh.group(2)), fel=float(el.group(2)),
        hip=float(body.group(1)), knee=float(body.group(2)), head=float(body.group(3)),
        ff=int(feet.group(1)), fb=int(feet.group(2)), weight=feet.group(3),
        wx=int(head.group(1)), wy=int(head.group(2)),
        travel=(int(travel.group(1)), int(travel.group(2))) if travel else None,
    )


def check():
    rows = [(f, a, n) for f in FAMILIES for a, n, *_ in D.ANIMATIONS]
    lengths = []
    problems = []
    for fam, anim, frames in rows:
        for i in range(frames):
            p = compact_prompt(fam, anim, frames, i)
            lengths.append(len(p))
            if len(p) > LIMIT:
                problems.append(f"{fam} {anim} f{i + 1}: {len(p)} chars")
            channels = ("lead hand ", f"{ANGLE_LABEL.get(fam, 'haft')} ", "shoulders ", "elbows ",
                        "hip ", "knee ", "head ", "front foot ", "back foot ", "weight ",
                        f"{HEAD_LABEL.get(fam, 'weapon head')} x=", "Grip:", "Blade:")
            for channel in channels:
                if channel not in p:
                    problems.append(f"{fam} {anim} f{i + 1}: missing {channel.strip()}")
            if "gauntlets" not in p:
                problems.append(f"{fam} {anim} f{i + 1}: missing gauntlet clause")
            # the edge rule is per animation: a rest edge faces away from the body, a guard leads
            want = ("away from the body" if limb_spec.edge_faces(anim) == limb_spec.EDGE_AWAY
                    else "direction the figure faces")
            if fam != "war_claws" and want not in p:
                problems.append(f"{fam} {anim} f{i + 1}: edge rule missing ({want})")
    lengths.sort()
    print(f"prompts: {len(lengths)}")
    print(f"characters: min {lengths[0]}, median {lengths[len(lengths) // 2]}, max {lengths[-1]}, "
          f"limit {LIMIT}")
    print(f"over the limit: {sum(1 for n in lengths if n > LIMIT)}")
    print(f"missing channels: {len([p for p in problems if 'missing' in p])}")
    print(f"other prompt problems: {len([p for p in problems if 'missing' not in p])}")
    for p in problems[:10]:
        print("  " + p)

    # four rows across two families, numbers compared against the full prompts on disk
    proof = [("doom_axe", "IDLE", 6), ("doom_axe", "ATTACK_1", 6),
             ("war_claws", "WALK", 8), ("war_claws", "SPECIAL_ATTACK", 10)]
    full_root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "prompts", "frames")
    print("\nfour-row proof, compact numbers against the full prompt on disk:")
    for fam, anim, frames in proof:
        worst = 0
        for i in range(frames):
            full_path = os.path.join(full_root, fam, f"{anim}_f{i + 1:02d}.txt")
            full = open(full_path).read()
            full_line = re.search(r"LIMB SPEC.*", full).group(0)
            a = _parse_full(full_line)
            comp = compact_prompt(fam, anim, frames, i)
            b = _parse_compact(re.search(r"Limb[ (:].*", comp).group(0))
            if a != b:
                worst += 1
        lens = [len(compact_prompt(fam, anim, frames, i)) for i in range(frames)]
        print(f"  {fam} {anim} {frames}f: chars {min(lens)}-{max(lens)}, "
              f"frames whose numbers differ from the full prompt: {worst}")

    print("\nexample, doom_axe IDLE f1:")
    print(compact_prompt("doom_axe", "IDLE", 6, 0))
    print(f"[{len(compact_prompt('doom_axe', 'IDLE', 6, 0))} chars]")


def build():
    n = 0
    for fam in FAMILIES:
        for anim, frames, *_ in D.ANIMATIONS:
            d = os.path.join(OUT_ROOT, fam)
            os.makedirs(d, exist_ok=True)
            for i in range(frames):
                text = compact_prompt(fam, anim, frames, i)
                with open(os.path.join(d, f"{anim}_f{i + 1:02d}.txt"), "w") as fh:
                    fh.write(text + "\n")
                n += 1
    print(f"compact frame prompts written: {n}")


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    else:
        build()
        check()
