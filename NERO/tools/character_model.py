#!/usr/bin/env python3
"""The character, in one place, for the prompt generators.

One authority for the character the way weapon_model.py is one authority for the weapon: the frame
generator and the showcase generator both take the identity paragraph and the identity lock from here,
so a change to the character cannot reach one prompt and miss another.

Everything here is countable or measurable. The paragraph of adjectives that used to live in the
generators produced three different builds across three block tests on 2026-12-09, which is why the
counts and the ratios are here rather than in prose alone.
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
BASELINE = os.path.join(REPO, "NERO", "docs", "character_drift_baseline.json")

CANONICAL_IMAGE = "NERO/reference/character/canonical_base_form.png"

# One authority for the build: the baseline JSON, which is also the file character_drift.py measures
# against. Nothing here restates a ratio and nothing here keeps its own copy of one, because two copies
# of a number always diverge and the copy in the prompt is the one a drawing gets built to. The numbers
# in BUILD and in LOCK are formatted from this dict, so a prompt and the gate cannot disagree.
_BASE = json.load(open(BASELINE))
RATIOS = dict(_BASE["ratios"])
RATIO_TOLERANCE = _BASE["tolerance"]
MEASURED_ON = _BASE["source"]
MEASURED_ON_NAME = os.path.basename(MEASURED_ON).replace("master_", "").replace(".png", "")

IDENTITY = """Character identity, fixed by the canonical reference: a bare head, no hood, no helm, no horn,
no visor and no mask, with the face in deep shadow under the fringe and no readable features, no eyes,
no mouth, no jaw line; spiky black hair with a violet underlayer along the fringe and the outer spikes,
reading as spikes in silhouette and never as a smooth cap; a cap plate with a raised crest and four layered lames
below it on each shoulder, each pauldron carrying four long spikes along its outer edge with the
outermost pointing away from the body, the character's right shoulder carrying the larger pauldron, which is the
left of the image on a front-facing figure, so the larger pauldron sits on the viewer's left; matte black plate carrying thin gold fracture lines in a web across the
chest, the pauldrons and the greaves, each line running gold at the edge of the crack and warmer orange
where it crosses, and the gold belongs to the armour and never to the weapon; a high
dark collar with a red inner lining on the near side and a violet inner lining on the far side; black
plated gauntlets with fingers segmented in plate and no bare skin anywhere; a ragged waist wrap and a
torn skirt whose tears read as tears and not as a hem; red rim light on the near side and violet rim
light on the far side, and no other light on the figure."""

BUILD = f"""Build, as ratios of body height, measured on the approved {MEASURED_ON_NAME} master with the
instrument in character_drift.py: body height 1.000, head width {RATIOS['head_width']:.3f}, head height
{RATIOS['head_height']:.3f}, waist span {RATIOS['waist_span']:.3f}, leg length {RATIOS['leg_length']:.3f}.
Waist span is the narrowest width of the figure between 40 and 52 percent of its height and leg length
runs from that waist row to the lowest point of the figure, so the two are not interchangeable with the
waist's position. The figure keeps those ratios within {int(round(RATIO_TOLERANCE * 100))} percent in every
drawing: a drawing outside them is a different build, not a different pose."""

LOCK = """CHARACTER IDENTITY LOCK. It is the same character in every family and every row: a bare head with
the face in shadow and no readable features, spiky black hair with a violet underlayer, a cap plate with four layered lames and four long spikes on each pauldron, the larger pauldron on the character's right shoulder and so at the left of a front-facing image, matte black plate with thin gold fracture lines running gold to orange, black
plated gauntlets with no bare skin, a torn skirt, red rim light near and violet rim light far. The build
is fixed by the ratios above. Never a helm, a hood, a horn, a visor, a mask, a visible face, a bare hand,
a second character, a different build, or gold on the weapon."""


# A profile view cannot inherit the front view's side wording, and this is the trap the draw lane named: on a
# figure facing the right of the image the viewer's left is the side his back is on, so "red on the near side"
# and "the larger pauldron at the left of the image" both describe a different physical side and a reader who
# re-derives them lands on the opposite. So the side clauses name the two edges a profile actually has, the
# front edge and the back edge, and give each one its side of the image in the same breath.
SIDE_PAULDRON = ("stated by body side and never by side of the image, because this is a profile view and the "
                 "two sides of the image are the front and the back of the body")
SIDE_COLLAR = ("a high dark collar whose red inner lining shows at the back of the collar, which is the left "
               "of the image in this profile, and whose violet inner lining shows at the front of the collar, "
               "which is the right of the image")
SIDE_RIM = ("red rim light down the back edge of the silhouette, which is the left of the image in this "
            "profile, and violet rim light down the front edge, which is the right of the image, and no other "
            "light on the figure. This is a profile view: the left and right of the image are the back and the "
            "front of the body and never its near and far sides, and the rim sentence above is meant to be read "
            "that way only, so the red light stays on the left of the image")
SIDE_RIM_LOCK = "red rim light on the back edge of the silhouette and violet rim light on the front edge"

# A rig sheet is drawn without any rim at all, and this is the strongest answer to the profile rim trap: a
# sheet that carries no rim cannot carry the rim on the wrong edge. The rim is composited in code after the
# cut-out, which is also the only way it stays on the correct edge when a limb rotates, so the production
# sheet states flat light and the presentation copy gets its rim from the composite.
FLAT_LIGHT = ("flat, soft, even light across the whole figure, with no baked rim light on any edge, no glowing "
              "edge highlight, no hard key from one side and no cast shadow from one piece onto another; the red "
              "and violet rim is added over this sheet in code after the cut-out, so that it stays on the correct "
              "edge when a limb turns, and this sheet is drawn without it")


def identity_paragraph(weapon=True, view="front", rim=True):
    """The character identity paragraph, in one place, so the frames and the forms cannot disagree.

    weapon=False drops the one clause in it that is about a weapon rather than the person, because a
    form preview draws NERO alone and a sentence that forbids gold on the weapon is a sentence about
    nothing on a sheet with no weapon on it.
    """
    text = " ".join(IDENTITY.split())
    if view == "side":
        text = text.replace("which is the left of the image on a front-facing figure, so the larger pauldron "
                            "sits on the viewer's left", SIDE_PAULDRON)
        text = text.replace("a high dark collar with a red inner lining on the near side and a violet inner "
                            "lining on the far side", SIDE_COLLAR)
        text = text.replace("red rim light on the near side and violet rim light on the far side, and no other "
                            "light on the figure.", SIDE_RIM)
    if not rim:
        text = text.replace("red rim light on the near side and violet rim light on the far side, and no other "
                            "light on the figure.", FLAT_LIGHT + ".")
        text = text.replace(SIDE_RIM, FLAT_LIGHT + ".")
    if not weapon:
        text = text.replace(", and the gold belongs to the armour and never to the weapon", "")
        # A form sheet is drawn front on, where near and far have no answer and two draws split on
        # them: one put the red rim on the viewer's left, the next put it on the right. So the form
        # wording states the side of the image. The frame prompts keep near and far, because a frame
        # is drawn facing +X and there the side of the image is the wrong axis.
        text = text.replace("red inner lining on the near side and a violet inner lining on the far side",
                            "red inner lining on the viewer's left and a violet inner lining on the viewer's right")
        text = text.replace("red rim light on the near side and violet rim light on the far side",
                            "red rim light on the viewer's left and violet rim light on the viewer's right")
    return text


def build_paragraph():
    """The build ratios as one line, for a prompt."""
    return " ".join(BUILD.split())


def lock_paragraph(weapon=True, view="front", rim=True):
    """The character identity lock, repeated where the rules that matter are repeated.

    weapon=False drops the weapon clause from the never-list for the same reason as identity_paragraph.
    """
    text = " ".join(LOCK.split())
    if view == "side":
        text = text.replace("the larger pauldron on the character's right shoulder and so at the left of a "
                            "front-facing image", "the larger pauldron on the character's right shoulder, stated "
                            "by body side because this is a profile")
    if not rim:
        text = text.replace("red rim light near and violet rim light far", "flat even light with no baked rim")
    if not weapon:
        text = text.replace(", or gold on the weapon", "")
        text = text.replace("red rim light near and violet rim light far",
                            "red rim light on the viewer's left and violet rim light on the viewer's right")
    return text


if __name__ == "__main__":
    print(identity_paragraph())
    print()
    print(build_paragraph())
    print()
    print(lock_paragraph())
