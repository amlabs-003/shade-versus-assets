#!/usr/bin/env python3
"""Entry point for the VOID_SPEAR frame prompts that the library still owed.

VOID_SPEAR had ten of its thirteen animation sheets delivered. The three missing rows were the
attacks, and on 2026-12-09 the drawing lane reported that BLOCK, RUN, DEATH and GET_UP had sheets but
no prompt files either. Those seven rows are the reason this module exists.

It writes no text of its own. The first version did, and it carried private copies of the studio,
identity, canvas and progression prose plus its own phase table and its own copy of the weapon-stays
sentence; every one of those is a second writer for a rule another module owns, and the copies had
already drifted (the stays sentence said "never lies on the ground" where weapon_model.stays_clause
says "never lies on a surface"). The body that wrote them was unreachable - main() has delegated to
build_family_prompts since the progression block landed - but a dead copy is a copy that comes back
the next time someone revives the function. It is deleted rather than left in place.

So the text now has exactly one source: build_family_prompts.py for the frame prompt, weapon_model
for the weapon sentences, limb_spec for the numbers and the stamp. This module records which rows it
owed and hands the family to that builder.

Run from anywhere:  python3 NERO/tools/build_void_spear_prompts.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

FAMILY = "void_spear"

# The rows this builder owed, kept as the record of why the family needed a builder of its own. The
# frame counts are the brief's; build_family_prompts reads them from nero_data, not from here.
OWED = [("ATTACK_1", 6), ("ATTACK_2", 8), ("SPECIAL_ATTACK", 10)]
# Added 2026-12-09: four rows the drawing lane reported as having no prompt files at all, so the
# frames could not be redrawn.
ALSO = [("BLOCK", 4), ("RUN", 8), ("DEATH", 6), ("GET_UP", 5)]


def main():
    import build_family_prompts
    return build_family_prompts.main([FAMILY])


if __name__ == "__main__":
    main()
