"""Compact frame prompts for image surfaces with a small composer.

The full frame prompts are 2,000 to 3,600 characters, which is fine for the platform image tool and
impossible for a composer in the few-hundred to one-thousand character range. This generator emits the
same frame, same pose, same numbers, under the 1,550-character limit, by pushing everything repeated
into a fixed header and spending the budget on the numbers that decide the pose.

Every pose number is read out of the full prompt file for that frame, never recomputed here. The full
prompt's LIMB SPEC line is the source: `read_full_values` parses it and `compact_prompt` renders the
compact line from what it parsed, so the compact set is a build artefact of `prompts/frames` and the
two cannot disagree. A compact file that disagrees is a file that was not rebuilt, which is exactly
what `check_prompt_numbers.py` fails on.

What is kept, frame by frame, exactly as the full prompt states it:

  near and far shoulder raise, elbow flexion, wrist height above the ground line, hip flexion, knee
  flexion, head pitch, front and back foot px either side of the body centre line, the weight foot, and
  weapon head x, y and travel from the previous frame.

What is dropped: the prose weapon construction, the full identity paragraph, the negative lists, the
studio and canvas boilerplate, and the per-frame animation commentary. The identity block collapses to
one fixed header line that every prompt repeats, so a surface that forgets everything between calls
still gets it.

Nothing here replaces the full prompts. If the platform tool or another long-prompt surface is
available, that is the route; this exists so a small-composer surface is usable instead of rejected.

    python3 NERO/tools/build_prompts_compact.py            # write the compact families
    python3 NERO/tools/build_prompts_compact.py --check     # character stats + four-row proof
"""

import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import limb_spec
import nero_data as D
import weapon_model as WM

OUT_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "prompts", "compact", "frames")
FULL_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "prompts", "frames")

# 1812 is measured, not chosen: the meta.ai composer accepted a 1812-character prompt on
# 2026-12-08 and nothing longer has been tried. Both clauses together put the doom_axe idle row over
# that, so the idle sentence was trimmed instead of the limit being raised: "haft running forward"
# became "haft forward", "the" left "at or above shoulder line", and "gripping" left the hand, which
# the Grip clause already states.
#
# That trimming is what dropped the second hand from the doom_axe IDLE row on 2026-12-09: the compact
# sentence said "hand in front of the shoulder" while the full prompt and the Grip clause both said
# both hands, and the lane drew the sentence. The limit is a property of the meta.ai composer, not of
# the frame, so it is now a route limit that is reported rather than a reason to drop a property: the
# compact prompt carries every property the full prompt states (enforced by compact_audit at build
# time), and a route whose composer is shorter than the prompt says so out loud. The platform image
# route took a 2265-character prompt on the same night, so it is not the binding route.
META_LIMIT = 1812
LIMIT = META_LIMIT

# The carry is stated in body units because a pixel coordinate is a number the lane ignores: the weapon
# head's x in the prompt failed to hold the row's horizontal twice on 2026-12-08 while a landmark fixed
# the same kind of error for height first try. One hand-width is 160 px at the master's scale, measured
# off the gauntlet on m_f01: the row's first frame puts the head 150 px out, which the parent reads as
# one hand-width, and the peak at 318 px as about two.
HAND_PX = 160
CARRY_FAMILIES = ("doom_axe", "war_hammer")

# Main's ruling, 2026-12-09: the compact channel carries only the families whose derived weapon text fits it
# without losing a count, a colour or a part name. On the measured arithmetic that is twinblade alone; the
# other three go to the longer route. Their compact files were hand-written text beside the model, they are
# removed rather than left to look produced, and the provenance ledger records which route each family takes.
def _open_conflict_families():
    """Families whose construction the user has not settled, read from the conflicts manifest.

    The compact channel is the twinblade's alone, and the twinblade is the family with an open conflict, so
    this guard currently empties the channel. That is the honest state: the compact prompts on disk were
    written under one of two readings, they are marked void, and rebuilding them would either repeat the
    guess or pick the other one. Nothing is compressed and nothing is split; the channel simply carries
    nothing current until the user answers.
    """
    import json
    here = os.path.dirname(os.path.abspath(__file__))
    q = os.path.join(here, "..", "manifests", "weapon_conflicts.json")
    if not os.path.exists(q):
        return set()
    return {c["family"] for c in json.load(open(q)).get("conflicts", []) if c.get("state") == "OPEN"}


FAMILIES = ["twinblade"]
_OPEN = _open_conflict_families()
for _f in sorted(set(FAMILIES) & _OPEN):
    print("compact: %s REFUSED, construction conflict OPEN; its compact prompts on disk are void" % _f)
FAMILIES = [f for f in FAMILIES if f not in _OPEN]
LONG_ROUTE = ["doom_axe", "war_hammer", "war_claws"]

# fixed header: identity and surface rules in as few words as will hold. The grip and blade clauses
# are the family's own, because a haft grip is wrong for the claws and for the staff.
HEAD_TAIL = (" full figure, feet y=968, plain white #FFFFFF, "
            "flat painted, no cel lines. Canvas 1024x1024, sole y=968, crown y=68, one frame per "
            "call. Head: bare head, spiky black hair with a violet edge, face in "
            "shadow under the fringe, no readable features, no hood, no helm, no horn, no visor, "
            "no mask. "
            "Hands: black plated gauntlets, gold fracture lines, fingers segmented, no bare skin. ")

# The two-handed grip names a place for each hand. "hands a forearm apart" names none, and a lane with
# no place for the rear hand put it at the waist on all eight doom_axe WALK frames: one gauntlet on the
# haft and the other a closed fist at the hip, which no number in the sheet can see. The rear hand's
# place comes from the table, in the same body units the carry clause uses.
AXE_GRIP_TWO_HEAD = ("Grip: both hands closed on the haft, the lower hand in front of the chest and "
                     "the upper hand ")
AXE_GRIP_TWO_TAIL = (" px up the haft toward the head, head up, never across the face, thumbs on the near "
                    "side, no open hand, haft never crossing a palm. ")
AXE_GRIP_TWO = AXE_GRIP_TWO_HEAD + "hands a forearm apart, " + AXE_GRIP_TWO_TAIL
AXE_GRIP_ONE = ("Grip: one hand closed on the haft under the head, in front of the shoulder at "
                "chest height, head up, never across the face, "
                "haft in front of the palm, thumb on the near side, the other hand empty and off "
                "the weapon. ")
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


def rear_hand_clause(lead, rear):
    """The rear hand's place, from the table, in the words the carry clause uses.

    y is height above the ground line and x runs from the body centre, so a larger y is a higher hand
    and a larger x is a hand further forward, because the figure faces right.
    """
    lx, ly = lead
    rx, ry = rear
    sep = int(round(math.hypot(rx - lx, ry - ly)))
    return f"{sep}"


def grip_for(fam_id, hands, lead=None, rear=None):
    if fam_id == "war_claws":
        return CLAW_GRIP
    if fam_id == "twinblade":
        return STAFF_GRIP
    if hands == 2 and lead and rear:
        return AXE_GRIP_TWO_HEAD + rear_hand_clause(lead, rear) + AXE_GRIP_TWO_TAIL
    return AXE_GRIP_TWO if hands == 2 else AXE_GRIP_ONE


def blade_for(fam_id, anim):
    if fam_id == "war_claws":
        return BLADE_CLAW
    return BLADE_AWAY if limb_spec.edge_faces(anim) == limb_spec.EDGE_AWAY else BLADE_TRAVEL


# The idle pose in plain words. The lane cannot read coordinates, so the pose is stated as a
# sentence and the numbers only confirm it.
# The idle sentence named one hand, and the row came back with one hand while the brief asks for two
# on every frame of a heavy axe (his line 334, "Both hands grip the handle for leverage"). The full
# prompt for the same frame has said both hands all along; the compaction dropped the second one, so
# the compact prompt argued with its own Grip clause and the lane drew the single hand.
IDLE_REST_WORDS = ("shoulder rest: head behind the shoulder at or above shoulder line, "
                   "both hands on the haft, the lower hand in front of the shoulder at chest "
                   "height and the upper hand above it toward the head, haft forward "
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
# GLOW removed: it held "red and ember orange" for doom_axe, which glows teal-cyan, and nothing read it;
# the prompt takes the glow from weapon_model.glow(fam_id), the one authority.
ANGLE_LABEL = {"war_claws": "hand angle"}
HEAD_LABEL = {"war_claws": "claw tip"}


def hand_widths(px):
    """A distance in body units, for a sentence that has to read as a place."""
    hw = abs(px) / HAND_PX
    if hw < 0.12:
        return "less than a tenth of a hand-width"
    if abs(hw - 1.0) < 0.05:
        return "one hand-width"
    if abs(hw - 0.5) < 0.03:
        return "half a hand-width"
    return f"{hw:.1f} hand-widths"


def carry_for(fam_id, anim, i, wx_row):
    """The row's horizontal in body units, for this frame.

    The sign decides the sentence, not just the number: a carry behind the axis is the master's shoulder
    carry, and a row whose head sits behind the chest must never be told it sits in front of it. The
    approved wording for the shoulder carry is one hand-width behind the chest line, above the shoulder,
    rocking by no more than a quarter of a hand-width, never in front of the chest.

    Two things in that sentence have to come from the table rather than from a fixed phrase. The rock is
    the row's own travel in body units: a fixed quarter hand-width is 40 px, and doom_axe WALK asks for
    82, so the sentence capped the motion at half of what the numbers asked and the render came back at
    32 px, near-static. And the phase words follow the direction of travel by frame index: comparing
    abs(wx) cannot tell the two directions apart on a behind-axis row, because every frame before the
    peak is further from the axis than the peak itself, which is how f02 to f04 were told they were on
    the way back while the table had them going forward.
    """
    if fam_id not in CARRY_FAMILIES or anim == "IDLE" or len(wx_row) < 2 \
            or any(w is None for w in wx_row):
        return ""     # the idle pose is a rest, and its head sits behind the shoulder by its own words
    behind = sum(wx_row) < 0
    # on a shoulder carry the frame that matters is the one that rocks furthest forward, which is the
    # smallest distance behind the axis; on a forward carry it is the furthest out
    peak = (min if behind else max)(range(len(wx_row)), key=lambda k: abs(wx_row[k]))
    hw = abs(wx_row[i]) / HAND_PX
    width = "one hand-width" if abs(hw - 1.0) < 0.05 else f"{hw:.1f} hand-widths"
    if i == peak:
        where = "the row's peak"
    elif i == 0:
        where = "the row's start"
    elif i == len(wx_row) - 1:
        where = "back to the row's start"
    elif i < peak:
        where = "on the way forward" if behind else "on the way out"
    else:
        where = "on the way back"
    noun = "axe head" if fam_id == "doom_axe" else "hammer head"
    rock = hand_widths(max(wx_row) - min(wx_row))
    if behind:
        return (f"Carry: the {noun} rides up on the shoulder, its centre {width} behind the chest line "
                f"and above the shoulder, {where}; it rocks by about {rock}, never in front of the chest. ")
    return (f"Carry: the {noun}'s centre {width} in front of the chest, {where}; it rocks by about "
            f"{rock}, peaking at {abs(wx_row[peak]) / HAND_PX:.1f} at f{peak + 1:02d}, "
            f"never behind the shoulder. ")


def _full_path(fam_id, anim, i):
    return os.path.join(FULL_ROOT, fam_id, f"{anim}_f{i + 1:02d}.txt")


def _compact_path(fam_id, anim, i):
    return os.path.join(OUT_ROOT, fam_id, f"{anim}_f{i + 1:02d}.txt")


REQUIRED = ("lead", "haft", "sh", "el", "fsh", "fel", "hip", "knee", "head", "ff", "fb",
            "weight", "wx", "wy")


def read_full_values(fam_id, anim, i):
    """The pose numbers as written in the full prompt for this frame.

    The full prompt is the source of the numbers; this module only compacts it. A missing file or a
    missing value raises instead of falling back to `limb_spec`, because a fallback would put a second
    opinion back into the pipeline and that second opinion is the defect this file exists to avoid.
    """
    path = _full_path(fam_id, anim, i)
    rel = os.path.relpath(path)
    try:
        with open(path) as fh:
            for line in fh:
                # The heading is the consumer's problem, not the writer's. Two builders spell it "Limb spec"
                # and "LIMB SPEC", and a reader that demands one of them refuses prompts it did not write:
                # the twinblade set was unreadable here for a capital letter. So the match is on the words,
                # any case, any spacing, and "spec"/"specification" both read.
                # ...and the heading is not the values. Two builders put a "Limb spec <hash>" stamp near the
                # top and the numbers further down, so the line that is read is the one that carries numbers.
                if (re.match(r"^\s*limb\s+spec(ification)?\b", line, re.I)
                        and "lead hand" in line):
                    v = _parse_full(line)
                    # a hand-mounted weapon has no haft angle in the full prompt, so it is not a missing
                    # value there; requiring it would force the generator to state a haft it does not own
                    req = REQUIRED if WM.has_haft(fam_id) else [k for k in REQUIRED if k != "haft"]
                    missing = [k for k in req if v[k] is None]
                    if missing:
                        raise SystemExit(f"{rel}: LIMB SPEC line has no {', '.join(missing)}")
                    return v
    except FileNotFoundError:
        raise SystemExit(f"no full prompt to compact: {rel}")
    raise SystemExit(f"no LIMB SPEC line in {rel}")


def read_full_prose(fam_id, anim, i):
    """The prose facts the full prompt states outside its LIMB SPEC line: pose phase and reach.

    The pose phase (POSE: contact) is the frame's place in the row and the reach is the weapon's
    length in pixels; both were dropped by the compaction and neither is derivable from the numbers
    the compact prompt prints, so both are read from the full prompt and carried.
    """
    path = _full_path(fam_id, anim, i)
    pose, reach, mass = None, None, None
    with open(path) as fh:
        for line in fh:
            m = re.match(r"POSE: (.+)$", line.strip())
            if m:
                pose = m.group(1).strip()
            m = re.search(r"Reach is (\d+) px, mass ([a-z \-]+)", line)
            if m:
                reach, mass = m.group(1), m.group(2).strip()
    if pose is None:
        raise SystemExit(f"{os.path.relpath(path)}: no POSE line")
    if reach is None:
        raise SystemExit(f"{os.path.relpath(path)}: no Reach line")
    return {"pose": pose, "reach": reach, "mass": mass}


def compact_prompt(fam_id, anim, frames, i, v, wx_row=None, prose=None):
    """Render one compact prompt from `v`, the parsed LIMB SPEC line of the full prompt.

    Prose that is not a pose number still comes from the family and animation data: the fixed header,
    the grip clause, the blade edge rule and the two-word intent are the same in every frame of a row,
    so the full prompt states them once and the compact file repeats them from here.
    """
    prose = prose or read_full_prose(fam_id, anim, i)
    two_hands = v["rear"] is not None
    head = ("NERO, " + limb_spec.camera_compact(fam_id) + "," + HEAD_TAIL
            + grip_for(fam_id, 2 if two_hands else 1, v["lead"], v["rear"])
            + blade_for(fam_id, anim) + IDENTITY)
    if v["travel"] is None:
        travel = "first frame, sets the row head"
    else:
        dx, dy = v["travel"]
        travel = f"travel {dx:+d} x {dy:+d} y"
    lx, ly = v["lead"]
    if two_hands:
        hands = f"lead hand {lx},{ly} rear hand {v['rear'][0]},{v['rear'][1]}"
    elif fam_id in limb_spec.AXE_FAMILIES and anim == "IDLE":
        hands = (f"lead hand {lx},{ly}, one hand only, rear hand free as a "
                 f"relaxed closed fist at the side, fingers not splayed")
    else:
        hands = f"lead hand {lx},{ly}, one hand only, rear hand free"

    # a family with no haft states no haft angle; leaving the label in with a None would either raise or
    # print one, and both are the template talking about an object the family does not own
    haft_clause = (f"{ANGLE_LABEL.get(fam_id, 'haft')} {v['haft']:+.1f}deg; "
                   if v.get("haft") is not None
                   else "no haft: the weapon mounts to the hand and forearm; ")
    body = (
        f"{head}\n"
        f"{fam_id} {anim} f{i + 1}/{frames} ({prose['pose']}): {intent_for(fam_id, anim)}. "
        f"{carry_for(fam_id, anim, i, wx_row or [])}\n"
        f"Limb (y is height above the ground line, x from the body centre): {hands}, "
        f"{haft_clause}shoulders "
        f"+{v['sh']:.1f}/+{v['fsh']:.1f} elbows {v['el']:.1f}/{v['fel']:.1f}; "
        f"hip {v['hip']:.1f} knee {v['knee']:.1f} head {v['head']:+.1f}; "
        f"front foot {v['ff']}px back foot {v['fb']}px weight {v['weight']}; "
        f"{HEAD_LABEL.get(fam_id, 'weapon head')} x={v['wx']} y={v['wy']}, {travel}.\n"
    )
    # The weapon sentence is derived from weapon_model.finish(), trimmed to whatever room this frame has
    # left, and the trimming never drops a count, a colour or a part name. Nothing about the weapon is
    # written here: this file used to hold a hand-written phrase and a hand-written match sentence per
    # family, and both had drifted from the reference.
    tail = (f"; reach {prose['reach']} px, mass {prose['mass']}; glow {WM.glow(fam_id)}. "
            f"{WM.compact_match_clause(fam_id)}")
    budget = LIMIT - len(body) - len("Weapon: ") - len(tail)
    return body + "Weapon: " + WM.compact_finish(fam_id, budget) + tail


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


def _haft_or_refuse(line):
    """The haft angle in degrees, or a refusal that names the disagreement.

    A family with no haft has no haft angle on its limb line. Reaching here with no angle means the
    compact builder and this parser disagree about what a limb line carries, and the honest result is
    a refusal that says so, not a traceback and not a default.
    """
    if "no haft" in line:
        return None
    m = re.search(r"(?:haft|hand angle) ([+-]?[\d.]+)deg", line)
    if m is None:
        raise SystemExit(
            "compact parse refused: the limb line carries no haft or hand angle. Either the builder "
            "wrote a line for a family with no haft, or the line shape changed. Frames are unjudged "
            "until the builder and this parser agree.\n  line: " + line)
    return float(m.group(1))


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
        haft=_haft_or_refuse(line),
        sh=float(sh.group(1)), el=float(el.group(1)),
        fsh=float(sh.group(2)), fel=float(el.group(2)),
        hip=float(body.group(1)), knee=float(body.group(2)), head=float(body.group(3)),
        ff=int(feet.group(1)), fb=int(feet.group(2)), weight=feet.group(3),
        wx=int(head.group(1)), wy=int(head.group(2)),
        travel=(int(travel.group(1)), int(travel.group(2))) if travel else None,
    )


def _edge_phrase(fam_id, anim):
    """The edge rule this animation needs, in the words the compact prompt must carry."""
    if fam_id == "war_claws":
        return None
    return ("away from the body" if limb_spec.edge_faces(anim) == limb_spec.EDGE_AWAY
            else "direction the figure faces")


def _audit_all():
    """Render every compact frame prompt and check it against its full prompt.

    Returns the texts and the frames whose compact prompt lost a property or contradicts its own
    Limb line. build() refuses to write when that list is not empty, which is the gate that stops a
    shortened sentence from quietly disagreeing with its Grip clause ever again.
    """
    import compact_audit
    texts, findings = {}, []
    for fam in FAMILIES:
        for anim, frames, *_ in D.ANIMATIONS:
            wx_row = [read_full_values(fam, anim, k)["wx"] for k in range(frames)]
            for i in range(frames):
                v = read_full_values(fam, anim, i)
                text = compact_prompt(fam, anim, frames, i, v, wx_row)
                texts[(fam, anim, i)] = text
                f = compact_audit.check_frame(
                    fam=fam, anim=anim, i=i, frames=frames, v=v, compact=text,
                    full=open(_full_path(fam, anim, i)).read(),
                    angle_label=ANGLE_LABEL, head_label=HEAD_LABEL,
                    edge_phrase=_edge_phrase(fam, anim))
                if f["lost"] or f["contradicted"]:
                    findings.append((fam, anim, i + 1, f))
    return texts, findings


def fit_table():
    """Per family: the room the tightest frame leaves for the weapon, what the model needs, and the total.

    The weapon text is derived and cannot be shortened past its counts, colours and part names, so this is
    the arithmetic that decides whether the channel can carry the family at all. It is printed before a
    write and it is the reason a build refuses, rather than a shortened text being written quietly.
    """
    rows = []
    for fam in FAMILIES:
        worst = None
        for anim, frames, *_ in D.ANIMATIONS:
            wx_row = [read_full_values(fam, anim, k)["wx"] for k in range(frames)]
            for i in range(frames):
                v = read_full_values(fam, anim, i)
                got = {}
                orig = WM.compact_finish
                WM.compact_finish = lambda fid, b, **k: (got.__setitem__("b", b), "X")[1]
                try:
                    compact_prompt(fam, anim, frames, i, v, wx_row)
                finally:
                    WM.compact_finish = orig
                if worst is None or got["b"] < worst[1]:
                    worst = (f"{anim} f{i + 1}", got["b"])
        need = len(WM.finish(fam))
        rows.append(dict(family=fam, frame=worst[0], room=worst[1], need=need,
                         total=LIMIT - worst[1] + need, fits=need <= worst[1]))
    return rows


def print_fit_table(rows):
    print(f"{'family':12} {'tightest frame':16} {'room':>5} {'weapon needs':>13} {'prompt would be':>16}")
    for r in rows:
        print(f"{r['family']:12} {r['frame']:16} {r['room']:5} {r['need']:13} {r['total']:16}"
              + ("" if r["fits"] else "  OVER THE LIMIT"))


def check():
    """Report character stats and whether every compact file matches the full prompt it came from."""
    if not FAMILIES:
        print("compact: no family is eligible, so there is nothing to check. "
              "The prompts on disk are void (NERO/manifests/void_rows_2026-12-09.json).")
        return 0
    fit = fit_table()
    if not all(r["fits"] for r in fit):
        print_fit_table(fit)
        print("cannot check the written files against a derived text: the derived text does not fit. "
              "The files on disk are the old hand-written ones until this is settled.")
        return 1
    rows = [(f, a, n) for f in FAMILIES for a, n, *_ in D.ANIMATIONS]
    lengths = []
    problems = []
    stale = []
    for fam, anim, frames in rows:
        wx_row = [read_full_values(fam, anim, k)["wx"] for k in range(frames)]
        for i in range(frames):
            p = compact_prompt(fam, anim, frames, i, read_full_values(fam, anim, i), wx_row)
            lengths.append(len(p))
            if len(p) > LIMIT:
                problems.append(f"{fam} {anim} f{i + 1}: {len(p)} chars")
            # a family with no haft has no angle to print; the mount sentence is its channel instead
            angle_channel = (f"{ANGLE_LABEL.get(fam, 'haft')} " if WM.has_haft(fam)
                             else "no haft")
            channels = ("lead hand ", angle_channel, "shoulders ", "elbows ",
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
            path = _compact_path(fam, anim, i)
            try:
                on_disk = open(path).read().strip()
            except FileNotFoundError:
                stale.append(f"{fam} {anim} f{i + 1}: no compact file")
                continue
            if on_disk != p:
                stale.append(f"{fam} {anim} f{i + 1}: compact file is not what the full prompt gives")
    lengths.sort()
    print(f"prompts: {len(lengths)}")
    print(f"characters: min {lengths[0]}, median {lengths[len(lengths) // 2]}, max {lengths[-1]}, "
          f"limit {LIMIT}")
    print(f"over the limit: {sum(1 for n in lengths if n > LIMIT)}")
    print(f"missing channels: {len([p for p in problems if 'missing' in p])}")
    print(f"other prompt problems: {len([p for p in problems if 'missing' not in p])}")
    for p in problems[:10]:
        print("  " + p)

    print(f"compact files out of step with the full prompts: {len(stale)}")
    for s in stale[:10]:
        print("  " + s)

    fam0 = FAMILIES[0]
    anim0, frames0, *_ = D.ANIMATIONS[0]
    print(f"\nexample, {fam0} {anim0} f1:")
    example = compact_prompt(fam0, anim0, frames0, 0, read_full_values(fam0, anim0, 0))
    print(example)
    print(f"[{len(example)} chars]")
    return 1 if stale else 0


def build():
    texts, findings = _audit_all()
    if findings:
        print("refusing to write: the compact prompt loses a property the full prompt states, "
              "or contradicts its own Limb line")
        for fam, anim, frame, f in findings[:20]:
            for l in f["lost"]:
                print(f"  {fam} {anim} f{frame}: lost {l['channel']} (expected {l['expected']!r})")
            for c in f["contradicted"]:
                print(f"  {fam} {anim} f{frame}: {c['detail']}")
        if len(findings) > 20:
            print(f"  ... and {len(findings) - 20} more frames")
        raise SystemExit(1)

    rows = fit_table()
    if not all(r["fits"] for r in rows):
        print_fit_table(rows)
        raise SystemExit(
            "refusing to write the compact channel: the derived weapon text does not fit the limit for the "
            "families marked above. Shortening it would drop a count, a colour or a part name, and a "
            "hand-written short line beside the model is the defect this replaced. Widen the limit, split "
            "the channel, or route those families to a longer one.")
    n = 0
    for (fam, anim, i), text in sorted(texts.items()):
        d = os.path.join(OUT_ROOT, fam)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, f"{anim}_f{i + 1:02d}.txt"), "w") as fh:
            fh.write(text + "\n")
        n += 1
    over = sorted(((len(t), f"{fam} {anim} f{i + 1}") for (fam, anim, i), t in texts.items()
                   if len(t) > META_LIMIT), reverse=True)
    print(f"compact frame prompts written: {n}, every property the full prompt states, "
          f"checked frame by frame against prompts/frames")
    print(f"longer than the meta.ai composer's {META_LIMIT} characters: {len(over)} frames"
          + (f", longest {over[0][0]} ({over[0][1]})" if over else "")
          + ("; the platform image route took 2265 characters on 2026-12-09, so those frames are "
             "drawn there rather than shortened here" if over else ""))


if __name__ == "__main__":
    limb_spec.assert_source_committed("--allow-uncommitted-source" in sys.argv)
    if "--check" in sys.argv:
        sys.exit(check())
    else:
        build()
        sys.exit(check())
