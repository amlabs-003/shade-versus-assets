#!/usr/bin/env python3
"""Write one weapon-master prompt per family: the weapon alone on white ground.

Why this exists, and what it is not
-----------------------------------
A showcase frame is a figure holding the weapon, and that is what a showcase frame is for, so those prompts keep
describing a figure. What went wrong until 2026-12-09 is that the showcase prompt was also used to produce the
master, so the master inherited the figure and every measure written against a weapon-alone reference was then
applied to a portrait: four doom_axe draws failed four different ways, all of them where the weapon met the body.

The fix is a split, not a strip. Same block, two renderings:

  prompts/frames/<fam>/       the figure and the weapon together, judged against the master for the weapon
  prompts/weapon_showcase/    the figure holding the weapon, the showcase pose
  prompts/masters/master_<fam>.txt   this file: the weapon by itself, which is what a master is

So a master prompt carries the weapon's own clauses and nothing that puts a body in the frame: no grip sentence,
no hands, no arm, no figure, no portrait, and a canvas clause written for one object rather than for a figure.

Read-back, before the draw rather than after it
-----------------------------------------------
`figure_words(text)` returns every rendering word in the prompt that names a body, and the builder refuses to
write a prompt that has one. It is the check main ordered after four draws were spent learning this. The object's
own description is exempt by construction, not by a loophole: a gauntlet is described as a gauntlet with a closed
knuckled hand in it, and that is the object, while a sentence telling the renderer to put a hand in the frame is
the defect. So the check runs over the clauses this builder composes for rendering, and the block's own text is
passed in with the object paragraph marked exempt.

Run:  python3 NERO/tools/build_master_prompts.py [family ...]
      python3 NERO/tools/build_master_prompts.py --check-only
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import limb_spec
import weapon_model as WM
import prompt_stamp as S

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "NERO", "prompts", "masters")
HERE = os.path.dirname(os.path.abspath(__file__))


def MASTER_SOURCES():
    """The files this text is generated from, hashed as they are now, for the prompt's own header."""
    return [(os.path.splitext(f)[0], "NERO/tools/" + f, S.source_hash(os.path.join(HERE, f)))
            for f in ("limb_spec.py", "weapon_model.py")]

# Rendering words that put a body in the frame. Word-boundary matched, and the weapon's own class words are
# removed first: a "two-handed" axe is a class of weapon, not an instruction to draw two hands.
BODY_WORDS = (r"\b(figure|figures|character|characters|portrait|portraits|hands?|arms?|wearing|wears|"
              r"held|holds?|holding|grips?|gripped|wields?|wielding|body|torso|shoulders?|forearms?|"
              r"fists?|knuckles?)\b")
CLASS_EXEMPT = (r"two-handed", r"handle", r"handful", r"armou?red", r"armed", r"armour")


def _strip_class_words(text):
    out = text
    for pat in CLASS_EXEMPT:
        out = re.sub(pat, " ", out, flags=re.I)
    return out


def figure_words(text):
    """Every rendering word in `text` that names a body, in the order they appear."""
    return sorted({m.group(1).lower() for m in re.finditer(BODY_WORDS, _strip_class_words(text), re.I)})


# A family whose master is not a single upright object states its own pose and canvas. twinblade is the first:
# the user ruled on 2026-12-09 that its master is a dynamic pose with the chain extended, and a chain extended
# sideways makes the canvas wider than it is tall, which prep_weapon_master derives from the object's own box.
POSE = {
    # The chain length is settled on the user's word of 2026-12-09, late: he was offered three lengths in metres on
    # the rig scale and picked the long slack one, about 7 m of chain with the blades about 0.6 m apart, the length
    # the reference itself measures (path floor 11 blade lengths, sag 1.24 of the chord). The sentences below state
    # it as a ratio the model can compose to, because a model has no metre: eleven times the gap is 7 m against
    # 0.62 m of blade width, and the drop is the reference's own sag against that gap. The earlier "chain extended
    # between them" pulled against loops and is gone, as is the numeric clause (gap under half a blade width, arc
    # 0.8 to 1.2) that stood here from 16:39, which described a short chain.
    "twinblade": ("Composition: the weapon alone on a clean pure white studio background, caught in motion: the two "
                  "crescent blades near each other in the air with the chain hanging slack below them in loops. The "
                  "chain is slack and hangs in four overlapping loops that fall below the pair by no more than the "
                  "length of one blade, the way a chain hangs when it is gathered to be thrown and reeled back: the "
                  "blades sit close together with about one blade length of chain between them, the loops stay "
                  "shallow, and the chain never trails away below the weapon. It is a chain hanging in loops, never a "
                  "taut span between the blades. Every loop is closed and the chain is one continuous "
                  "strand joined to both blades, the whole pair and the entire chain inside the frame. The sheet is "
                  "the weapon by itself: one object made of two blades and the chain that joins them, white ground "
                  "on all four sides, and nothing else in the image."),
    # shadow_blade's reference sheet draws the sword point down, and every other master in the library is
    # point up, so this family states its pose rather than inheriting "the way its reference sheet is
    # composed". Main's convention call, 2026-12-09: blade up, hilt down, matching the other four masters.
    "shadow_blade": ("Composition: the weapon alone on a clean pure white studio background, composed upright "
                     "the way the library composes its weapon masters: the point at the top, the blade rising above "
                     "the guard, and the hilt rod below the guard with its finial at the bottom. The whole weapon "
                     "inside the frame. The sheet is the weapon by itself: one object, white ground on all four "
                     "sides, and nothing else in the image."),
}
CANVAS = {
    # A chain hanging in loops makes the object taller than it is wide, where the extended chain made it wider than
    # tall, so the canvas clause no longer predicts a shape: prep derives the canvas from the object's own box and
    # the prompt says so rather than arguing with it.
    "twinblade": ("Canvas: the frame follows the object, whatever shape the object takes, so the sheet may be square, "
                  "wider than it is tall or taller than wide. The whole weapon, from its outermost point on every "
                  "side, is inside the frame with clear margin on all four sides: nothing touches or crosses an "
                  "edge, and every loop of the chain is inside the frame rather than off it, because a draw clipped "
                  "at an edge has lost pixels that no fit can restore. One weapon and nothing else in the image: no "
                  "second weapon, no duplicate blade, no loose blade, no stray piece anywhere off the object, and "
                  "the chain attached to both blades at both ends."),
}


def master_canvas(fam=None):
    """The canvas clause for one object, which is why it is not canvas_clause().

    It ends with the same shape of rule the frame prompts carry, at the numbers this surface is measured at:
    prep_master bottom-anchors a master at 968 and scales it down until every side has PREP_MARGIN_PX of clear
    canvas, so the number here is the one the prep step enforces, and the band is the share of the canvas a
    model that fits content to the frame can actually honour.
    """
    return _master_canvas_body(fam) + " " + _master_margin_sentence()


def _master_margin_sentence():
    return (f"The whole weapon, from its outermost point on every side, sits at least "
            f"{limb_spec.PREP_MARGIN_PX} px of plain white inside every edge of the canvas. "
            + limb_spec.band_clause("object"))


def _master_canvas_body(fam=None):
    if fam in CANVAS:
        return CANVAS[fam]
    if fam in TWO_OBJECT:
        return ("Canvas: 1024x1024, the weapon's two objects and nothing else. Every part of both objects, from "
                "each one's outermost point on every side, is inside the frame with clear margin on all four sides: "
                "nothing touches or crosses an edge, because a draw clipped at an edge has lost pixels that no fit "
                "can restore. Nothing else in the image: each object complete with its own ends and no head shared "
                "between the two, no third blade, no loose blade, no stray piece anywhere off the objects.")
    return ("Canvas: 1024x1024, one object only. The whole weapon, from its outermost point on every side, is "
            "inside the frame with clear margin on all four sides: nothing touches or crosses an edge, because a "
            "draw clipped at an edge has lost pixels that no fit can restore. One weapon and nothing else in the "
            "image: no second weapon, no duplicate head, no loose blade, no stray piece anywhere off the object.")


# Two things the composition sentence used to carry are not true of every family, so neither is in it any more.
#
# "Composed the way its reference sheet is composed" pulls a family whose reference is inverted against the library
# back toward the reference's orientation: shadow_blade's reference draws its three tiers point down, and the library
# is weapon up and hilt or haft down. Orientation is a POSE entry, which is how shadow_blade states it.
#
# "And its flame" asks the frame to hold a part four of the eight families do not have: shadow_blade, soul_reaper,
# war_claws and war_hammer carried the phrase and have no flame. The three that do have one, doom_axe, twin_fangs and
# void_spear, keep it from FLAME below.
#
# Added by the draw lane on 2026-12-09, after the war_hammer draw came back with no flame, and folded into the POSE
# mechanism that the shadow_blade placement had already introduced for orientation.
FLAME = {"doom_axe", "twin_fangs", "void_spear"}


# The third sentence in the family that is true of most and false of one, after FLAME and POSE. "One object" and
# "no second weapon" are true of seven families and false of Twin Fangs, whose sheet is two daggers standing apart.
# Written into the twin_fangs draw 1 sheet: the model answered the two generic sentences by fusing the pair into a
# single symmetrical ornament with one shared beast head, because they sat nearer the end of the prompt than the
# finish text that asks for two daggers. The count comes from weapon_model.SHEET_OBJECTS through sheet_objects(),
# which the prep tool reads too, so the prompt and the fit agree about how many objects the sheet carries.
TWO_OBJECT = {f for f in WM.FAMILIES if WM.sheet_objects(f) > 1}


def master_composition(fam=None):
    """The composition clause: what the sheet is, stated as a place rather than as a size."""
    if fam in POSE:
        return POSE[fam]
    flame = " and its flame" if fam in FLAME else ""
    if fam in TWO_OBJECT:
        flame2 = " and their flame" if fam in FLAME else ""
        return ("Composition: the weapon alone on a clean pure white studio background, both of its objects whole%s "
                "inside the frame, each standing clear of the other rather than joined into one piece, the second "
                "turned half a way round from the first so it points the opposite way, and each object complete in "
                "itself with its own ends and nothing shared between them. The sheet is the weapon by itself: white "
                "ground on all four sides, and nothing else in the image." % flame2)
    return ("Composition: the weapon alone on a clean pure white studio background, upright and centred, with the "
            "whole weapon%s inside the frame. The sheet is the weapon by itself: one object, white ground on all "
            "four sides, and nothing else in the image." % flame)


def master_ground(fam=None):
    """The ground clause. True of every family, so it is not a variant: a weapon-alone sheet is on a clean white
    ground and nothing else. Written after the twin_fangs draw 2 came back with a soft cast shadow under the lower
    dagger that prep reads as ink, bridging the two daggers into one component and running off the last row."""
    if fam in TWO_OBJECT:
        return ("The ground is clean and unshadowed: no cast shadow, no contact shadow where either object meets "
                "the ground, and no drop shadow under either of them.")
    return ("The ground is clean and unshadowed: no cast shadow, no contact shadow where the weapon meets the "
            "ground, and no drop shadow under it.")


def master_prohibition():
    """The negative sentence. Exempt from figure_words by name: it names the words it forbids."""
    return ("Never: a figure, a character, a body, hands, an arm, a portrait, or any part of a wearer.")


# The band's colour, measured against the reference and not against the last draw. The doom_axe draws came out
# with a band whose red channel sat near 220 where the reference's sits near 189, and the gate's white predicate
# then cut the band into pieces: the reference keeps 91% of its band as one component, draw 3 kept 57% as seven
# pieces of 200 px or more. Added by the draw lane on 2026-12-09 with those numbers, in a table so a regenerate
# cannot drop it silently.
BAND_COLOUR = {
    "doom_axe": ("The crescent's outer edge is one continuous cream-white-cyan band: pale cyan cream and never "
                 "white-hot, its red channel well below white, near 189 of 255 as on the reference sheet, so the "
                 "band reads as one unbroken band and never as a fringe of separate scallops."),
}


def master_closing(fam=None):
    """The last line of the prompt, which is the line with the most recency weight on it."""
    if fam in TWO_OBJECT:
        return "One weapon, one rendering, both of its objects in the frame."
    return "One weapon, one rendering, one object in the frame."


def render(fam):
    """The whole master prompt for one family, as (text, clauses the check reads)."""
    fam_obj = WM.FAMILIES.get(fam)
    if not fam_obj:
        raise SystemExit("build_master_prompts: no weapon_model entry for %r" % fam)
    obj = "Weapon: %s. %s" % (WM.identity(fam), WM.finish(fam))
    glow = "Glow and colour: %s." % WM.glow(fam)
    negs = WM.negatives(fam)
    neg = ("Never: %s." % "; ".join(negs)) if negs else ""
    side = WM.handedness_clause(fam)
    # The check reads the positive rendering clauses only. The object's own description and the "Never:" lists
    # are exempt as a class, because a prohibition names the words it forbids and a weapon's own material can be
    # described in body words ("wrapped cord grips", a gauntlet's closed knuckled hand) without asking for a body.
    clauses = [master_composition(fam), master_canvas(fam), side]
    text = "\n\n".join(x for x in [
        "NERO weapon master, one weapon only: %s" % WM.identity(fam),
        obj,
        glow,
        BAND_COLOUR.get(fam, ""),
        master_composition(fam),
        master_ground(fam),
        master_canvas(fam),
        master_prohibition(),
        ("Side: %s" % side) if side else "",
        neg,
        master_closing(fam),
    ] if x)
    return text + "\n", clauses


def main(argv):
    check_only = "--check-only" in argv
    fams = [a for a in argv if not a.startswith("-")] or sorted(WM.FAMILIES)
    if not os.path.isdir(OUT) and not check_only:
        os.makedirs(OUT)
    written = 0
    for fam in fams:
        text, clauses = render(fam)
        bad = figure_words("\n".join(clauses))
        if bad:
            raise SystemExit("MASTER PROMPT REFUSED for %s: the rendering clauses name %s. A master is the weapon "
                             "alone; a prompt that asks for a body is the defect that cost four draws."
                             % (fam, ", ".join(bad)))
        # the object paragraph is the weapon's own description and is exempt by name, so the whole-prompt read-back
        # reports what it finds there instead of failing on it
        obj_only = figure_words(text) and [w for w in figure_words(text) if w in ("hands", "hand", "arm", "arms",
                                                                                  "forearm", "forearms", "fist",
                                                                                  "fists", "knuckle", "knuckles")]
        p = os.path.join(OUT, "master_%s.txt" % fam)
        if not check_only:
            with open(p, "w") as fh:
                fh.write(S.render(text, MASTER_SOURCES()) + "\n")
            S.write_sidecar(p, text, MASTER_SOURCES(), prompt_rel="NERO/prompts/masters/master_%s.txt" % fam)
            written += 1
        print("%-12s %4d chars  object-description body words (exempt): %s"
              % (fam, len(text), ", ".join(obj_only) if obj_only else "none"))
    if not check_only:
        print("wrote %d master prompt(s) to NERO/prompts/masters/" % written)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
