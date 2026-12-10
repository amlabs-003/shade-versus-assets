#!/usr/bin/env python3
"""Known answers for the negative reader.

This is not a fixture for a drawing and it does not measure a weapon. It checks the reader itself: given a tier line
and a family's negatives, does build_tier_prompts.negative_conflicts return a hit when a decision already recorded in
the tree says it must, and stay quiet when one says it must not. Every case below comes from a real sentence in this
tree or from a decision recorded in NERO/manifests/tier_disagreements_2026-12-10.json, so the answer is not one this
file invented.

Why it exists. The reader's misses have cost more than any other fault tonight: with the gold exemption closed the
build still passed, because the reader could not see the word it was looking for and every family's gold read as legal.
A reader with no known answers cannot tell "nothing to report" from "cannot see". Run it after any change to the
reader, the vocabulary tables, or a family's negatives.

    python3 NERO/tools/negative_reader_check.py        # exit 1 if any case disagrees with its recorded answer
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_tier_prompts as B
import nero_data as D
import weapon_model as W

# (family, tier, sentence put in place of that tier's summary, must_be_caught, why)
CASES = [
    ("war_claws", 2, "gold fracture lines on the braces", True,
     "the template phrase that sat in seven families' tier lines; caught once the reader read a material banned "
     "anywhere on the weapon"),
    ("war_claws", 2, "gold-etched bases", True,
     "the same phrase as a hyphenated compound; it hid both the material and the form until the parts were split"),
    ("war_claws", 2, "gold band on the braces", False,
     "solid gold metal is not a vein or an etching, which is the distinction twin_fangs' block argues at length"),
    ("war_claws", 2, "cyan fracture lines across the braces", False,
     "the replacement the family took; a reader that flagged it would flag the fix"),
    ("shadow_blade", 3, "violet light at the collar", True,
     "shadow_blade forbids violet, purple and teal light, and this is the wording the violet conflicts were found in"),
    ("twin_fangs", 2, "violet thread grips", False,
     "violet on a finish is not violet light; the reader scopes a colour to a lit surface"),
    ("twin_fangs", 2, "gold fracture lines along both blades", True,
     "this family's own gold negative still bans the armour's gold veins, narrowed only to allow filigree metal"),
    ("twin_fangs", 2, "a regular row of identical blue enamel panels", True,
     "a plainness negative: the family forbids a regular row, and the sentence asks for one"),
    ("soul_reaper", 2, "red veining across the black blade face", False,
     "red is this family's own light and its tier 3 names the veining; a reader that caught it would delete the ladder"),
]


def main():
    bad = 0
    for fam_id, tier, sentence, must, why in CASES:
        fam = [w for w in D.WEAPONS if w["id"] == fam_id][0]
        key = [k for k in fam["tiers"] if str(k) == str(tier)][0]
        old = fam["tiers"][key]["summary"]
        fam["tiers"][key]["summary"] = sentence
        try:
            hit = bool(B.negative_conflicts(fam, key))
        finally:
            fam["tiers"][key]["summary"] = old
        ok = hit == must
        bad += 0 if ok else 1
        print("%-4s %-12s t%s %-46s %s" % ("ok" if ok else "FAIL", fam_id, tier, sentence[:46],
                                           "caught" if hit else "quiet"))
        if not ok:
            print("       expected %s: %s" % ("caught" if must else "quiet", why))
    print("\n%d of %d cases disagree with their recorded answer" % (bad, len(CASES)))
    print("A check of the reader, not a measure of any drawing.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
