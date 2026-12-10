#!/usr/bin/env python3
"""Run the weapon negatives against the armour progression, and say what they do to it.

Why this exists. The gold bug was an armour rule pasted into five weapon families, and the fix was to keep each
category's negatives inside its own category. Main's ruling of 2026-12-10: when the armour progression is
rewritten, re-run the weapon negative check against it. This is that re-run.

What it answers, in the order the answer matters:

1. Does any armour family's own text contain something a weapon negative forbids? If yes, that is either a real
   conflict or a category error, and the two are told apart by whether the object the negative is about exists on
   the armour at all. A negative about a weapon's glow is a claim about that weapon, not about armour light.
2. Which armour families would lose something if the weapon negatives were applied set-wide? That is the list of
   sets whose language the weapon negatives must never be pointed at.
3. Does the armour text contain a shape that a weapon negative names with the same noun but a different object?
   "plate" and "guard" are a chest plate and a shoulder guard on armour and a striking plate and a crossguard on
   a weapon, so a shared noun is not a shared object.

Run from the repo root: python3 NERO/tools/armour_negative_check.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import nero_data as D
import weapon_model as W
import build_tier_prompts as B

OUT = os.path.join(ROOT, "NERO", "manifests", "armour_vs_weapon_negatives_2026-12-10.json")

# Nouns that name different objects on armour and on a weapon. A weapon negative that matches one of these on
# armour text is a vocabulary collision, not a conflict.
CATEGORY_NOUNS = {"plate": "a striking plate on a weapon, a chest or skirt plate on armour",
                  "guard": "a crossguard on a weapon, a shoulder or thigh guard on armour",
                  "edge": "a cutting edge on a weapon, a plate edge on armour",
                  "face": "a striking face on a weapon, the chest face on armour",
                  "collar": "a blade collar on a weapon, a neck collar on armour"}


def armour_text(fam):
    t = [fam["design"]]
    for k in sorted(fam["tiers"]):
        ti = fam["tiers"][k]
        t += [ti["summary"], ti["fracture"], ti["energy"]]
    return " ".join(t)


def main():
    neg_fams = {}
    for w in D.WEAPONS:
        for n in W.negatives(w["id"]):
            if "not forbidden" in n.lower():
                continue
            neg_fams.setdefault(n, []).append(w["id"])

    report = {"_what": "The weapon negatives run against the armour progression. Main's ruling: re-run it when the armour "
                       "progression is rewritten.",
              "_instrument": "NERO/tools/armour_negative_check.py, the same reader the tier prompt builder uses: every negative "
                             "read whole, matched on the objects and kinds it names, not on how it opens.",
              "weapon_negatives": len(neg_fams), "armour_families": len(D.ARMOR), "families": {}}
    for fam in D.ARMOR:
        text = armour_text(fam)
        tw = B._neg_words(text)
        nouns, (kinds, mats) = B._neg_nouns(tw), B._neg_kinds(tw)
        groups = {B.NEG_KIND_OF[w] for w in tw if w in B.NEG_KIND_OF}
        lit = B._lit_colours(tw)
        real, collision = [], []
        for neg, owners in neg_fams.items():
            nw = B._neg_words(neg.lower())
            nn, (nk, nm) = B._neg_nouns(nw), B._neg_kinds(nw)
            ng = {B.NEG_KIND_OF[w] for w in nw if w in B.NEG_KIND_OF}
            shared = nn & nouns
            if not shared:
                continue
            if nk:
                if not (nk & kinds) and not (ng & groups):
                    continue
            elif nm:
                cmp = lit if "light" in nn else mats
                if not (nm & cmp):
                    continue
            entry = {"negative": neg, "objects": sorted(shared), "carried_by": owners}
            if shared & set(CATEGORY_NOUNS):
                entry["why_not_a_conflict"] = {o: CATEGORY_NOUNS[o] for o in sorted(shared & set(CATEGORY_NOUNS))}
                collision.append(entry)
            else:
                real.append(entry)
        report["families"][fam["id"]] = {
            "would_lose_if_weapon_negatives_were_applied": real,
            "vocabulary_collisions": collision,
            "verdict": ("no weapon negative reaches this set's own text" if not real and not collision else
                        ("%d would reach it if the weapon negatives were applied set-wide, %d are the same noun on a "
                         "different object" % (len(real), len(collision))))}
    json.dump(report, open(OUT, "w"), indent=1)
    open(OUT, "a").write("\n")
    for fid, r in report["families"].items():
        print("%-15s %s" % (fid, r["verdict"]))
        for e in r["would_lose_if_weapon_negatives_were_applied"]:
            print("    would lose: %s  <- %s" % (",".join(e["objects"]), e["negative"][:70]))
        for e in r["vocabulary_collisions"]:
            print("    collision : %s  <- %s" % (",".join(e["objects"]), e["negative"][:60]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
