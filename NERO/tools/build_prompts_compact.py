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

LIMIT = 900

FAMILIES = ["doom_axe", "war_hammer", "war_claws", "twinblade"]

# fixed header: identity and surface rules in as few words as will hold
HEADER = ("NERO, side view facing right, one full figure, feet y=968, centre x=512, plain white #FFFFFF "
          "background, flat painted, no cel lines. Identity per the approved reference: black plate with "
          "thin gold cracks, red near rim, violet far rim, spiked pauldron and shins, torn skirt, face in "
          "shadow.")

# two to four words of intent per animation, so the numbers land in the right shape
INTENT = {
    "IDLE": "balanced idle, weapon head low outside the leg",
    "WALK": "grounded stride",
    "RUN": "committed sprint, torso pitched forward",
    "BLOCK": "guard held, absorbing",
    "HIT": "impact and recoil",
    "ATTACK_1": "diagonal chop",
    "ATTACK_2": "second arc, hips rotated",
    "SPECIAL_ATTACK": "charged strike, full body",
    "JUMP": "crouch, launch, rise",
    "FALL": "airborne descent",
    "GET_UP": "from the ground to standing",
    "DEATH": "stagger and collapse",
    "VICTORY": "weapon displayed",
}

# family colour for the weapon glow, and a short weapon phrase
GLOW = {
    "doom_axe": "red and ember orange",
    "war_hammer": "red and ember orange",
    "war_claws": "red and ember orange",
    "twinblade": "red and ember orange",
}
SHORT_WEAPON = {
    "doom_axe": "two-handed battle axe, broad crescent head, dark haft, butt spike",
    "war_hammer": "two-handed war hammer, block head, long haft",
    "war_claws": "paired claws, wrist-mounted, close range",
    "twinblade": "double-bladed staff, held two-handed at the centre",
}


def compact_prompt(fam_id, anim, frames, i):
    spec = limb_spec.frame_spec(anim, frames, fam_id, i)
    if spec["travel"] is None:
        travel = "first frame, sets the weapon head the row moves from"
    else:
        dx, dy = spec["travel"]
        travel = f"travel {dx:+d} x {dy:+d} y from previous"

    hands = "both hands on the haft, one weapon" if fam_id != "war_claws" else "a claw on each hand"

    return (
        f"{HEADER}\n"
        f"{fam_id} {anim} f{i + 1}/{frames}: {INTENT.get(anim, '')}.\n"
        f"Limb: near shoulder +{spec['sh']:.1f} elbow {spec['el']:.1f} wrist {spec['wr']}px; "
        f"far shoulder +{spec['fsh']:.1f} elbow {spec['fel']:.1f} wrist {spec['fwr']}px; "
        f"hip {spec['hip']:.1f} knee {spec['knee']:.1f} head {spec['head']:+.1f}; "
        f"front foot {spec['ff']}px ahead of centre, back foot {spec['fb']}px behind, "
        f"weight on {spec['weight']} foot; "
        f"weapon head x={spec['wx']} y={spec['wy']}, {travel}.\n"
        f"Weapon: {SHORT_WEAPON[fam_id]}, {hands}; glow {GLOW[fam_id]}."
    )


def _numbers(text):
    """Every number in the limb sentence, so two prompts can be compared frame for frame."""
    return [float(x) for x in re.findall(r"[-+]?\d+\.?\d*", text)]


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
            for channel in ("shoulder +", "elbow ", "wrist ", "hip ", "knee ", "head ", "front foot ",
                            "back foot ", "weight on", "weapon head x="):
                if channel not in p:
                    problems.append(f"{fam} {anim} f{i + 1}: missing {channel.strip()}")
    lengths.sort()
    print(f"prompts: {len(lengths)}")
    print(f"characters: min {lengths[0]}, median {lengths[len(lengths) // 2]}, max {lengths[-1]}, "
          f"limit {LIMIT}")
    print(f"over the limit: {sum(1 for n in lengths if n > LIMIT)}")
    print(f"missing channels: {len([p for p in problems if 'missing' in p])}")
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
            full_nums = _numbers(re.sub(r"\d+ px (ahead|behind)", "", full_line))
            comp = compact_prompt(fam, anim, frames, i)
            comp_line = re.search(r"Limb: .*", comp).group(0)
            comp_nums = _numbers(re.sub(r"\d+px (ahead|behind)", "", comp_line))
            if full_nums != comp_nums:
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
