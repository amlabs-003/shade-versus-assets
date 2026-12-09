#!/usr/bin/env python3
"""The character, in one place, for the prompt generators.

One authority for the character the way weapon_model.py is one authority for the weapon: the frame
generator and the showcase generator both take the identity paragraph and the identity lock from here,
so a change to the character cannot reach one prompt and miss another.

Everything here is countable or measurable. The paragraph of adjectives that used to live in the
generators produced three different builds across three block tests on 2026-12-09, which is why the
counts and the ratios are here rather than in prose alone.
"""

CANONICAL_IMAGE = "NERO/reference/character/canonical_base_form.png"

# body-height ratios measured on the canonical image; the drift gate holds drawings to these
RATIOS = dict(head_width=0.134, head_height=0.175, waist_span=0.422, leg_length=0.811)
RATIO_TOLERANCE = 0.12

IDENTITY = """Character identity, fixed by the canonical reference: a bare head, no hood, no helm, no horn,
no visor and no mask, with the face in deep shadow under the fringe and no readable features, no eyes,
no mouth, no jaw line; spiky black hair with a violet underlayer along the fringe and the outer spikes,
reading as spikes in silhouette and never as a smooth cap; three layered plates on each shoulder, each
pauldron carrying three long spikes with the outermost pointing away from the body, the right shoulder
carrying the larger pauldron; matte black plate carrying thin gold fracture lines in a web across the
chest, the pauldrons and the greaves, and the gold belongs to the armour and never to the weapon; a high
dark collar with a red inner lining on the near side and a violet inner lining on the far side; black
plated gauntlets with fingers segmented in plate and no bare skin anywhere; a ragged waist wrap and a
torn skirt whose tears read as tears and not as a hem; red rim light on the near side and violet rim
light on the far side, and no other light on the figure."""

BUILD = """Build, as ratios of body height, measured on the canonical image: body height 1.000, head width
0.134, head height 0.175, waist span 0.422, leg length 0.811. The figure keeps those ratios within 12
percent in every drawing: a drawing outside them is a different build, not a different pose."""

LOCK = """CHARACTER IDENTITY LOCK. It is the same character in every family and every row: a bare head with
the face in shadow and no readable features, spiky black hair with a violet underlayer, three layered
plates and three long spikes on each pauldron, matte black plate with thin gold fracture lines, black
plated gauntlets with no bare skin, a torn skirt, red rim light near and violet rim light far. The build
is fixed by the ratios above. Never a helm, a hood, a horn, a visor, a mask, a visible face, a bare hand,
a second character, a different build, or gold on the weapon."""


def identity_paragraph():
    """The identity paragraph as one line, for a prompt."""
    return " ".join(IDENTITY.split())


def build_paragraph():
    """The build ratios as one line, for a prompt."""
    return " ".join(BUILD.split())


def lock_paragraph():
    """The character identity lock, repeated where the rules that matter are repeated."""
    return " ".join(LOCK.split())


if __name__ == "__main__":
    print(identity_paragraph())
    print()
    print(build_paragraph())
    print()
    print(lock_paragraph())
