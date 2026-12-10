#!/usr/bin/env python3
"""The tier prompt builder: one prompt per weapon family per tier, and the check that guards it.

Why this exists. The 24 tier sprites in the tree were drawn in one commit on 2026-12-08, a day before the
masters and `weapon_model.py`, and nothing in the tree ever asked whether a tier sprite was the family's
weapon. There was no tier prompt, no gate and no record, so the only thing that decided what a tier looked
like was the family name plus a materials ladder, and all 24 came back as tiers of the wrong weapon. This
builder is the missing three, in the order they are needed:

  1. the prompt, generated from `identity_parts(family)` and that family's tier line, so a tier cannot be
     drawn without its identity set in front of the model;
  2. the acceptance rule, which is that a tier sprite carries a recorded part-by-part verdict and has none
     until one is written (`manifests/tier_identity_*.json`, read by `build_manifests.py`);
  3. the disagreement check, which fails the build when a tier line names a part the family's identity set
     does not carry, because that is the brief contradicting itself and it has to be decided rather than
     drawn.

Run from the repo root: python3 NERO/tools/build_tier_prompts.py [--rewrite]
"""
import hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import nero_data as D
import weapon_model as W

OUT = os.path.join(ROOT, "NERO", "prompts", "tier_sprites")
DISAGREE = os.path.join(ROOT, "NERO", "manifests", "tier_disagreements_2026-12-10.json")

# The nouns a tier line can use to name a part. A tier line is allowed to name a part only when the
# family's identity set already carries it; naming a new one is the brief contradicting itself.
PART_NOUNS = ("point", "taper", "tip", "finial", "spike", "barb", "tongue", "notch", "hook", "diamond",
              "gem", "cabochon", "cord", "ribbon", "chain", "cluster", "pendant", "fuller", "window",
              "collar", "ferrule", "pommel", "grip", "guard", "blade", "haft", "hilt", "claw", "skull",
              "wing", "horn", "crest", "raven", "lotus", "flange", "plate", "cap", "band", "sleeve",
              "vine", "flame", "tassel", "weight", "engraving", "lattice", "panel", "scythe", "crescent",
              "chain", "socket", "crossguard", "thumbs", "beard", "quillon", "ricasso", "langet",
              "knuckle bow", "backspike", "langets")


# A tier line may name a part under a different word for the same part. These are the aliases that are
# the same part and not a new one; anything not listed here and not carried by the identity set is the
# brief contradicting itself and stops the build.
#
# DIRECTION: each entry reads TIER-LINE WORD -> PART WORD THE IDENTITY SET USES, and the map runs that way
# only. It lets a tier line say "haft" where the identity set says "shaft"; it does not let a tier line
# say "shaft" where the identity set says "haft", and it never lets an alias introduce a part the family
# does not have. Where a construction really does carry both words as two different parts, neither word
# is aliased to the other and each is judged on its own; a tier line cannot borrow one part's presence
# to cover a different part's absence.
ALIASES = {
    "crossguard": "guard",     # the guard is the shield-shaped openwork guard
    "haft": "shaft",           # a haft is the shaft
    "blade": "claw",           # on a hand-mounted family the claw is the blade
}

# Pairs that are one word to a dictionary and two parts in some constructions. An alias between them holds
# only in the direction above, and only while the identity set uses one of the two words and not both.
DISTINCT_PARTS = (("haft", "shaft"), ("blade", "claw"), ("guard", "crossguard"))


def _literal(form, text):
    """The word, as a word. A part is not carried because its name sits inside another part's name:
    "guard" is not carried by "crossguard", and "haft" is not carried by "shaft"."""
    stem = form[:-1] if form.endswith("s") else form
    return re.search(r"\b%s(e?s|ed)?\b" % re.escape(stem), text) is not None


def _carried(noun, text):
    """Is this part carried by the identity set? One-way: the tier line's word, then its alias target."""
    if _literal(noun, text):
        return True
    target = ALIASES.get(noun)
    return bool(target) and target != noun and _literal(target, text)


def stamp_of(text):
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def body_for(fam, tier):
    name = fam["name"]
    parts = fam["identity_parts"]
    summary = fam["tiers"][tier]["summary"]
    master = "NERO/weapons/%s/master_%s.png" % (fam["id"], fam["id"])
    L = []
    a = L.append
    a("NERO weapon tier sprite: %s, tier %d." % (name, tier))
    a("")
    a("The weapon alone, no figure and no hands: the %s at tier %d, drawn as one object on a plain pure white"
      % (name, tier))
    a("studio background, whole and upright, centred, nothing touching or crossing an edge, 1024x1024, one")
    a("weapon only, no text, no border, no floor and no cast shadow.")
    a("")
    a("IDENTITY, and it overrides any other construction wording in this prompt: every part below is required")
    a("in the drawing. A part that is missing, replaced or substituted is a failure of the drawing, not a")
    a("variation of the tier.")
    for i, p in enumerate(parts, start=1):
        a("%2d. %s" % (i, p))
    a("")
    a("THE REFERENCE is this family's master, %s. Draw this tier from that weapon: its" % master)
    a("construction is fixed by the identity list above, and the tier changes only what the tier line names.")
    a("")
    a("TIER, and it overrides any other material wording: T%d %s." % (tier, summary))
    a("Materials, finish, glow and colour change between tiers freely. A part changes only where this line")
    a("names that part, and no tier may drop or replace an identity part.")
    a("")
    a("The weapon's own light is %s." % W.glow(fam["id"]))
    a("")
    a("Not in the drawing: %s." % "; ".join(W.negatives(fam["id"])))
    a("")
    a("Framing: the whole weapon inside the 1024 canvas with at least 40 px of clear white on every side,")
    a("measured to its outermost point. The longest axis of the weapon runs corner to corner rather than")
    a("along the frame's own edge, so the head and the butt both sit clear of the border.")
    return "\n".join(L)


def prompt_for(fam, tier):
    body = body_for(fam, tier)
    st = stamp_of(body)
    return body + ("\n\nTier prompt %s (NERO/tools/build_tier_prompts.py). A prompt whose hash is not the"
                   "\ncurrent one is stale: rebuild it rather than drawing from it.\n" % st), st


def disagreement_for(fam, tier):
    """Parts the tier line names that the family's identity set does not carry."""
    summary = fam["tiers"][tier]["summary"].lower()
    ident = " ".join(fam["identity_parts"]).lower()
    construction = fam["construction"].lower()
    out = []
    for noun in PART_NOUNS:
        if re.search(r"\b%s\b" % re.escape(noun), summary):
            if not _carried(noun, ident) and not _carried(noun, construction):
                out.append(noun)
    return sorted(set(out))


def main():
    rewrite = "--rewrite" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    open_list = {}
    if os.path.exists(DISAGREE):
        open_list = {k: set(v) for k, v in json.load(open(DISAGREE)).get("open", {}).items()}
    written = kept = 0
    disagreements, new_disagreements = {}, []
    for fam in D.WEAPONS:
        if not fam.get("identity_parts"):
            raise SystemExit("refusing: %s has no identity set, so no tier of it can be drawn" % fam["id"])
        for tier in (1, 2, 3):
            if not fam["tiers"][tier]["summary"].strip():
                raise SystemExit("refusing: %s tier %d has no tier line" % (fam["id"], tier))
            text, st = prompt_for(fam, tier)
            path = os.path.join(OUT, "%s_t%d.txt" % (fam["id"], tier))
            old = open(path).read() if os.path.exists(path) else None
            if rewrite or old != text:
                open(path, "w").write(text)
                written += 1
            else:
                kept += 1
            d = disagreement_for(fam, tier)
            if d:
                disagreements.setdefault(fam["id"], {})[str(tier)] = d
                allowed = open_list.get(fam["id"], set())
                if not set(d) <= allowed:
                    new_disagreements.append("%s tier %d: %s" % (fam["id"], tier, ", ".join(sorted(set(d) - allowed))))
            print("%-14s t%d  stamp %s  %s" % (fam["id"], tier, st,
                                               ("names parts the identity set lacks: " + ", ".join(d)) if d else "agrees"))
    print("\ntier prompts: wrote %d, kept %d" % (written, kept))
    if new_disagreements:
        print("\nTHE BRIEF CONTRADICTS ITSELF, and it is not recorded as open:")
        for line in new_disagreements:
            print("  " + line)
        print("\nA tier line may name a part only where the family's identity set carries it. Decide the"
              "\ncontradiction (amend the tier line, or amend the identity set) and record the decision in"
              "\n%s rather than drawing around it." % os.path.relpath(DISAGREE, ROOT))
        return 1
    print("\ndisagreements: %d family/tier pairs name a part the identity set lacks, all recorded as open"
          % sum(len(v) for v in disagreements.values()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
