#!/usr/bin/env python3
"""Write the frame prompts for a weapon family, from the brief's own row list.

This is the one writer for a frame prompt. build_prompts.py writes six families and
build_void_spear_prompts.py is now a thin entry point that hands void_spear to this builder; the
weapons lane's builder mirrors what this writes instead of writing its own. It writes only the frames
that are missing, so running it against a family that is already complete changes nothing, and
--rewrite rebuilds every frame to prove the text is in step.

Every number comes from limb_spec.frame_spec for that animation and frame count, stamped with
limb_spec.fingerprint(family), so a prompt says which spec built it and a prompt with an old stamp is
stale rather than wrong. The animation context comes from the family's own choreography record in
nero_data, which is the same text the brief gives for that family, so a scythe is not described with a
spear's verbs.

Run from anywhere:  python3 NERO/tools/build_family_prompts.py soul_reaper void_spear
"""
import hashlib
import json
import os
import re
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import limb_spec
import two_object
import weapon_model as WM
import character_model as CM
import nero_data as D

BRIEF = os.path.join(N, "docs", "NERO_modular_asset_prompts.md")
PROMPTS = os.path.join(N, "prompts", "frames")

STUDIO = """Background: a completely plain pure white studio background (#FFFFFF), no gradient, no
floor, no horizon, no cast shadow, no vignette, no grid, no text, no labels, no watermark, no
border. The subject is lit so its edges stay clean against white, ready for a straight alpha key:
no green screen and no dark backdrop, because green turns the black plate black-on-black and a
dark key eats the shadowed face and the torso."""

IDENTITY = CM.identity_paragraph()
BUILD = CM.build_paragraph()
CHARACTER_LOCK = CM.lock_paragraph()

CANVAS = WM.canvas_clause()

GLOW = "violet and purple"

# One phase word per frame, in order. The body-level rows are the same for every family, because a
# walk and a death do not change because the weapon changed; the weapon rows take the family's own
# choreography record for their context.
PHASES = {
    "IDLE": ["settle", "breathe in", "top of the breath", "breathe out", "settle back",
             "return to the first pose"],
    "WALK": ["contact", "down", "pass", "up", "contact", "down", "pass", "up"],
    "RUN": ["push off", "first stride", "flight", "landing", "second stride", "flight", "landing",
            "recover"],
    "BLOCK": ["settle", "brace", "take the weight", "hold"],
    "HIT": ["struck", "driven back", "recover"],
    "ATTACK_1": ["anticipation", "load", "accelerate", "contact", "follow through", "recover"],
    "ATTACK_2": ["anticipation", "first arc", "turn", "wide arc", "peak", "carry",
                 "follow through", "recover"],
    "SPECIAL_ATTACK": ["gather", "load", "charge peak", "first strike", "turn", "second strike",
                       "accelerate", "contact", "hold", "recover"],
    "JUMP": ["crouch", "launch", "rise", "apex", "fall", "land"],
    "FALL": ["off balance", "airborne", "dropping", "ground contact"],
    "GET_UP": ["down", "push up", "middle of the rise", "rise", "standing"],
    "DEATH": ["struck", "stagger", "the knees give way", "goes down", "ground contact", "settle"],
    "VICTORY": ["settle", "lift", "present", "hold", "hold", "settle"],
}

GENERIC = {
    "JUMP": "a jump: the crouch, the launch, the rise, the apex, the way down and the landing, the "
            "weapon carried so it never crosses the face or the legs",
    "FALL": "a fall: off balance, airborne, dropping and the ground contact, the weapon still held "
            "and never left standing on the ground",
    "GET_UP": "rising from the ground: the push up, then the middle of the rise, the rise and the finish "
              "standing in the family's guard. By the middle step the hips are up off the heel, the front "
              "foot is planted and taking the weight, the back knee is low but no longer bearing, and the "
              "torso is starting to come upright, so the row never holds on one knee for two steps running",
    "DEATH": "going down: struck, the stagger, the knees giving way, the body going to the ground and "
             "staying there, the weapon still in his hands",
}


# Every row that has a direction of travel states it: where the row starts, where it ends, and which
# step of the progression this frame is. Muse was drawing poses that belong to the animation instead of
# a progression through it, and a prompt that describes one pose per frame lets it invent the arc.
# shadow_blade FALL came back as variations on one grounded stance, shadow_blade DEATH dipped to a kneel
# on frame 4 and stood back up on 5 and 6, and soul_reaper DEATH bounced inside its settle.
PROGRESSION = {
    "IDLE": ("settled in the family's guard, weight even, weapon held",
             "the same pose it started in: the row is a loop and one breath goes out and comes back",
             "loop"),
    "WALK": ("the front foot planted at contact, weight arriving over it",
             "the same contact pose one stride later: the row is a loop", "loop"),
    "RUN": ("the push off, weight leaving the back foot",
             "the same push off one stride later: the row is a loop", "loop"),
    "BLOCK": ("settled behind the weapon, not yet loaded",
             "braced under the full weight of the blow, held, with no rebound", None),
    "HIT": ("standing in the guard, untouched",
             "back in the guard after one displacement, settled", None),
    "ATTACK_1": ("standing in the guard, weapon wound back",
                 "recovered to the guard after the contact", None),
    "ATTACK_2": ("standing in the guard, weapon across the body",
                 "recovered to the guard after the second arc", None),
    "SPECIAL_ATTACK": ("standing in the guard, weapon gathered",
                       "finished at full reach, the arc complete, recovering to the guard", None),
    "JUMP": ("standing, knees loading for the launch",
             "landed and standing again: a jump returns to the ground it left", None),
    "FALL": ("upright and off balance, the ground still under the feet",
             "on the ground, down, with the row ending there", "ground"),
    "GET_UP": ("on the ground, down",
               "standing in the family's guard", None),
    "DEATH": ("standing, the blow not yet landed",
              "on the ground, settled, and the row ends there", "ground"),
    "VICTORY": ("standing, weapon lowered and held low at the side, the figure relaxed",
                "the figure standing square to the viewer's right with both feet planted, chest open, "
                "the free hand away from the body, and the weapon raised and held out at shoulder "
                "height with its head or blade turned outward toward the viewer", None),
}

GROUND_RULE = ("The last frame is on the ground and the row does not return to standing: no frame after "
               "the body reaches the ground may be drawn standing, kneeling upright, rising, or back in "
               "the guard.")


# A row whose frames have a direction of travel states that direction, not only its endpoints. A
# progression block that names the start and the end still lets the model put an apex in the middle:
# shadow_blade FALL came back rising into frame 3 before dropping, and shadow_blade VICTORY opened as a
# raised blade and closed in a guard, which is two poses rather than one held. These blocks are keyed by
# animation class so every family gets them and nobody has to remember to add them per family.
DIRECTION = {
    "FALL": ("DIRECTION OF TRAVEL. Frame 1 is the highest and most airborne frame of the row. Every "
             "frame after frame 1 is lower than the frame before it. The figure never rises into an apex "
             "at any point in the row. The last frame is the grounded crouch that absorbs the landing."),
    "VICTORY": ("DIRECTION OF TRAVEL. The row builds to its peak pose by frame 3 or frame 4. That peak "
                "is held through the final frame: the row does not move into a different pose at the "
                "end. The last two frames must read as victory, not as a ready-guard and not as a "
                "defensive stance, with no leaning back. The figure stays facing the camera and the "
                "weapon stays up. STANCE. The feet stay exactly where they are in frame 1 for the whole "
                "row. No frame moves a foot, widens the stance, drops the hips into a lunge or steps in "
                "any direction. Only the arms and the torso move."),
    "GET_UP": ("DIRECTION OF TRAVEL. Frame 1 is on the ground. The last frame is standing upright and "
               "fully extended. The row never settles back down: no frame after the figure starts rising "
               "may end lower than the frame before it, and the row may not finish in a crouch."),
    "BLOCK": ("DIRECTION OF TRAVEL. The feet do not move between frames. The row braces in place: the "
              "weight shifts but the contact points stay where they are, and no frame shows a foot "
              "sliding to a new position. The block is a held stance under load, not a step."),
}


WEAPON_LOCK = """WEAPON IDENTITY LOCK. The weapon is the one named above and it is the same object in every row
of this family. Its material, finish and colour are fixed by the reference: dark metal and dark shaft
with the thin bright edge the reference shows, and nothing else. It does not glow as a whole, it is not
an energy blade, it is not translucent, it is not lit from inside, and its silhouette is never redrawn
as a different object. No frame may render it in a different material, finish or colour from any other
row of this family, and the only light on it is the rim light the identity block names."""

def progression(anim, i, frames):
    start, end, kind = PROGRESSION[anim]
    text = ("PROGRESSION, and the pose above is one step inside it. The row starts %s. It ends %s. This "
            "frame is step %d of %d, the \"%s\" step, and the figure has to read as having moved on from "
            "the step before it and not yet arrived at the step after it. A row is a progression through "
            "these states, not a set of variations on the start pose: a frame that repeats the start pose "
            "with small changes is the defect this row is judged on." % (start, end, i + 1, frames,
                                                                        PHASES[anim][i]))
    if kind == "ground":
        text += " " + GROUND_RULE
    if kind == "loop":
        text += " The row is a loop, so the last step leads back into the first."
    if anim in DIRECTION:
        text += " " + DIRECTION[anim]
    if anim == "VICTORY":
        text += (" The weapon's height and angle change by a visible amount on every step: two adjacent "
                 "frames may not be the same silhouette with small changes, and the last frame is the "
                 "fullest, most open version of the presented pose, not a repeat of the first.")
    return text


def required_rows():
    """(family, animation, frames) for every row the brief requires."""
    out, cur = [], None
    for line in open(BRIEF, encoding="utf-8"):
        m = re.match(r"#\s*PROMPT\s+\d+\s*—\s*(.+)", line.strip())
        if m:
            cur = re.sub(r"[^a-z]+", "_", m.group(1).strip().lower()).strip("_")
            continue
        mm = re.match(r"-\s*`([A-Z_0-9]+)`\s*(\d+)", line.strip())
        if cur and mm:
            out.append((cur, mm.group(1), int(mm.group(2))))
    return out


def context(fam, anim):
    choreo = (fam.get("choreography") or {}).get(anim)
    if choreo:
        return "%s, with the %s (%s) kept in the hands through the whole row" % (
            choreo, fam["name"], fam["grip"])
    return GENERIC.get(anim, "%s with the %s held in both hands" % (anim.lower(), fam["name"]))


def weapon_stamp(family):
    """A hash of the weapon text this family's prompts carry.

    The limb stamp covers the pose numbers only, so a change to the weapon block left every frame
    prompt looking fresh while its weapon sentence was out of date. This hash is what makes a block
    change invalidate the prompts that quote it.
    """
    parts = (WM.finish(family), WM.glow(family), WM.grip_sentence(family),
             WM.stays_clause(family), WM.lock_paragraph(family), WM.framing_clause(family), WM.handedness_clause(family), WM.canvas_clause(),
             CM.identity_paragraph(), CM.build_paragraph(), CM.lock_paragraph())
    return hashlib.sha256("".join(parts).encode()).hexdigest()[:12]


CONFLICTS = os.path.join(N, "manifests", "weapon_conflicts.json")


def open_conflict(family):
    """The construction conflict that stops this family being generated, or None.

    Two states stop a family, and they are different facts, so they are named differently in the refusal.
    OPEN means the user has not settled the construction. DECIDED with a blocking generation_state means he
    has settled it and the text that would be written is still the old reading: twinblade was decided on
    2026-12-09 in favour of the chained pair while `nero_data` still carried the brief's one-object grip, so
    lifting the OPEN refusal alone would have generated 80 prompts for the wrong weapon. A decision that makes
    a family generatable before its text is corrected is the same trap one step later.
    """
    if not os.path.exists(CONFLICTS):
        return None
    for c in json.load(open(CONFLICTS)).get("conflicts", []):
        if c.get("family") != family:
            continue
        if c.get("state") == "OPEN":
            return c
        if str(c.get("generation_state", "")).upper().startswith("BLOCKED"):
            return c
    return None


def write_family(family, rows):
    conflict = open_conflict(family)
    if conflict:
        if conflict.get("state") == "OPEN":
            print("%-12s REFUSED: construction conflict OPEN between %s; nothing written"
                  % (family, " and ".join(r["id"] for r in conflict["readings"])))
        else:
            print("%-12s REFUSED: construction is %s in favour of %s, but generation is blocked: %s"
                  % (family, conflict.get("state"), (conflict.get("decision") or {}).get("reading", "?"),
                     conflict.get("generation_state")))
        return
    fam = next(f for f in D.WEAPONS if f["id"] == family)
    stamp = limb_spec.fingerprint(family)
    wstamp = weapon_stamp(family)
    written = skipped = 0
    for _, anim, frames in rows:
        phases = PHASES[anim]
        assert len(phases) == frames, (anim, len(phases), frames)
        for i in range(frames):
            p = os.path.join(PROMPTS, family, "%s_f%02d.txt" % (anim, i + 1))
            if os.path.exists(p) and "--rewrite" not in sys.argv:
                with open(p) as fh:
                    head = fh.read(600)
                # BOTH stamps, not one. Checking only the weapon block let a limb-spec change rewrite no file at all:
                # the builder reported "wrote 0, kept 80" while every frame still carried the old pose numbers and the
                # old cell. A staleness check that reads one of the two hashes in its own header is a check that passes
                # on a file it should refuse.
                if ("Weapon block " + wstamp) in head and ("Limb spec " + stamp) in head:
                    skipped += 1
                    continue
            if family in two_object.families():
                # Two objects joined by a connector: two grips, two heads and a chain, from the two-object
                # route. The body numbers come from the same limb_spec every other family reads, and they
                # were missing here: the prompt told the reader its pose came from limb spec numbers it did
                # not carry, and the compact set could not be rebuilt from it because there was nothing to
                # parse. Both lines are emitted now, and neither sentence was reworded.
                spec = two_object.spec(anim, frames, family, i)
                limb = (limb_spec.limb_line(limb_spec.frame_spec(anim, frames, family, i), i, frames,
                                            family=family, anim=anim)
                        + "\n" + two_object.line(spec, i, frames, family))
            else:
                spec = limb_spec.frame_spec(anim, frames, family, i)
                limb = limb_spec.limb_line(spec, i, frames, family=family, anim=anim)
            text = f"""NERO gameplay frame, one pose only: {fam['name']} {anim}, frame {i + 1} of {frames}
Limb spec {stamp} (NERO/tools/limb_spec.py). A prompt whose hash is not the current
spec is stale: rebuild it rather than drawing from it.
Weapon block {wstamp} (NERO/tools/weapon_model.py). A prompt whose weapon hash is not the current
block is stale: rebuild it rather than drawing from it.

A single 2D fighting-game sprite frame. One figure, one pose, no sheet layout, no strip, no second
pose anywhere in the image, no border or frame lines.
{limb_spec.camera_paragraph(family)}

Animation context for {anim}: {context(fam, anim)}

{progression(anim, i, frames)}

POSE: {phases[i]}.
{limb}
THE POSE COMES FROM THE LIMB SPEC NUMBERS, NOT FROM A MOOD WORD. If the generated body does not
match the shoulder, elbow, wrist, hip, knee, foot and weapon head values above, the frame is wrong
even if it looks good. Every frame in this row carries different numbers, so a row generated from
these prompts animates instead of repeating one pose.

Weapon: the {fam['name']}, {WM.finish(family)}. Grip: {WM.grip_sentence(family)}
The weapon's own glow is {WM.glow(family)}; it is the family's colour and never the same colour as the
far-side rim light.
{WM.stays_clause(family)}
Reach is {fam['reach_px']} px, mass {fam['mass']}, balance {fam['balance']}; the pose must show that
weight and leverage, not a generic sword swing.

{WM.lock_paragraph(family)}

{IDENTITY}
{BUILD}

{CHARACTER_LOCK}

{limb_spec.size_and_framing(family, anim, frames)}

{STUDIO}

{WM.canvas_clause(cell=limb_spec.row_cell(family, anim, frames))}"""
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as fh:
                fh.write(textwrap.dedent(text).strip() + "\n")
            written += 1
    print("%-12s wrote %3d, kept %3d, stamp %s" % (family, written, skipped, stamp))


def main(argv):
    wanted = argv or sorted({f for f, _, _ in required_rows()})
    allrows = required_rows()
    for family in wanted:
        rows = [(f, a, k) for f, a, k in allrows if f == family]
        if not rows:
            print("%-12s no rows in the brief" % family)
            continue
        if not limb_spec.has_stance(family) and not limb_spec.frame_spec(
                rows[0][1], rows[0][2], family, 0):
            print("%-12s no stance and no inherited stance, skipped" % family)
            continue
        write_family(family, rows)


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("-")])
