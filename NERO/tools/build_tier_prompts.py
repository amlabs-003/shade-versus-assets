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


def _carried(noun, text, fam_id=None, tier=None):
    """Is this part carried by the identity set? One-way: the tier line's word, then its alias target."""
    if _literal(noun, text):
        return True
    target = ALIASES.get(noun)
    if target and target != noun and _literal(target, text):
        return True
    # a ladder part that has appeared by this tier is carried too, or the tier line that names it reads as a
    # part the family lacks
    if fam_id is not None:
        for t, ps in (W.tier_parts(fam_id) or {}).items():
            if tier is not None and t > tier:
                continue
            if any(_literal(noun, p) for p in ps):
                return True
    return False



MASTER_EXTENT = "NERO/manifests/master_extent_2026-12-10.json"
FIGURE_HEIGHT_NOTE = ("917 to 940 px of body height in the 1024 cell, measured 2026-12-10 across the eight "
                      "upright void_spear rows")


def _master_extent():
    try:
        return json.load(open(MASTER_EXTENT))["families"]
    except (IOError, ValueError, KeyError):
        return {}


def _size_facts(fid):
    m = _master_extent().get(fid)
    if not m:
        return ("The master's own extent is not measured yet, so this prompt carries no size comparison. "
                "That is a gap, not a target.")
    return ("The master measures %d px tall by %d px wide on its %d canvas, %d px of ink, bounding box rows "
            "%d-%d and columns %d-%d, alpha at or above 24 on %s. That is a comparison, not a target: extent "
            "is a report, a weapon seen at an angle is legitimately shorter, and nothing gates on it. This "
            "sprite carries no figure; when the weapon is composited into a gameplay frame, its size reads "
            "against the figure, which holds %s."
            % (m["height_px"], m["width_px"], m["canvas"][0], m["ink_px"], m["rows"][0], m["rows"][1],
               m["cols"][0], m["cols"][1], m["master"], FIGURE_HEIGHT_NOTE))



# The materials a family's own "not in the drawing" list forbids. A tier line that asks for one of them is
# asking for something the prompt also forbids, and the negative wins in practice: on the void_spear
# comparison, T2 came back with no gold fracture lines and T3 with no gold-etched bands because the family's
# negatives forbid gold outright, and two of three tier deltas were destroyed before anything was drawn.
# Colours are deliberately not in this list: a family can forbid "red-orange flame" and still carry a red edge.
NEGATIVE_MATERIALS = ("gold", "silver", "bronze", "copper", "brass", "iron", "steel", "chrome", "obsidian",
                      "bone", "ivory", "gilding", "gilded")


def negative_conflicts(fam, tier):
    """Materials this tier line asks for that the family's own negatives forbid."""
    summary = fam["tiers"][tier]["summary"].lower()
    try:
        negs = [str(n).lower() for n in W.negatives(fam["id"])]
    except Exception:
        return []
    out = []
    for word in NEGATIVE_MATERIALS:
        if not _literal(word, summary):
            continue
        for n in negs:
            if word not in n:
                continue
            # A negative forbids what it is about, and what it is about is at its front: "an unadorned gold
            # handle" forbids an unadorned handle, not gold, and the narrowed gold sentence states its own
            # permission. So the word has to sit in the opening of the negative, and a negative that carries a
            # permission clause is not a ban on that material at all. This check is deliberately conservative:
            # it is meant to catch "the family forbids this metal" and not to argue about a phrase.
            if "not forbidden" in n:
                continue
            # A negative led by a shape or absence qualifier is not a ban on the material it mentions:
            # "an unadorned gold handle" forbids an unadorned handle, and "a plain flat butt cap" forbids
            # a plain cap. Those are shape rules and they are judged on the drawing, not here.
            if any(q in n for q in ("unadorned", "plain ", "even ", "row of", "regular ", "identical ",
                                    "no ", "a second ", "a third ")):
                continue
            head = " ".join(n.replace(",", " ").split()[:5])
            if word in head:
                out.append((word, n))
                break
    return out



def fit_record(fid):
    return "NERO/weapons/%s/master_%s.fit.json" % (fid, fid)



def tier_part_conflicts(fam, tier):
    """Ladder parts this tier line names below the tier they first appear at."""
    summary = fam["tiers"][tier]["summary"].lower()
    out = []
    for t, ps in (W.tier_parts(fam["id"]) or {}).items():
        if t <= tier:
            continue
        ident = " ".join(W.identity_parts(fam["id"])).lower()
        for p in ps:
            # only the ladder part's own nouns: a raven part that says "on the collar" must not make "collar"
            # a ladder part, because the collar is the family's at every tier
            nouns = [n for n in PART_NOUNS if _literal(n, p) and not _literal(n, ident)]
            for n in nouns:
                if _literal(n, summary):
                    out.append((n, t))
    return out


def tier_verdict(fid, tier):
    """The recorded verdict for one tier, read from the built manifest. Never invented, never defaulted."""
    try:
        man = json.load(open(os.path.join(ROOT, "NERO", "manifests", "weapon_manifest.json")))
    except (IOError, ValueError):
        return "no manifest built"
    for fam in man.get("families", []):
        if fam.get("id") == fid:
            for t in fam.get("tiers", []):
                if t.get("tier") == tier:
                    return str((t.get("identity_check") or {}).get("verdict") or "no recorded verdict")
    return "no recorded verdict"


# A clause in a tier line is a delta only when it changes a material, a finish, a colour or a glow. A clause
# that names a part and changes none of those is describing the family, not the tier: "hooked tips" and
# "four blades per hand" were both that, and both read as deltas until someone looked. Geometry is an
# identity part, so a shape word is not a delta either.
MATERIAL_WORDS = (
    "gold", "silver", "iron", "steel", "black", "white", "violet", "purple", "red", "crimson", "cyan", "blue",
    "green", "orange", "amber", "bronze", "copper", "brass", "bone", "ivory", "obsidian", "chrome", "rust",
    "verdigris", "glow", "glowing", "glows", "lit", "ember", "embers", "heat", "hot", "dull", "bright", "pale",
    "dark", "matte", "polished", "etched", "etching", "fracture", "crack", "cracks", "fissure", "banded",
    "segmented", "reinforced", "gilded", "inlaid", "enamel", "scaled", "scales", "pearlescent", "iridescent",
    "translucent", "smoked", "burnished", "tempered", "plated", "stained", "venom", "motes", "slit", "light",
    "ornate", "ornamented", "carved", "filigreed", "inset", "studded", "bound",
)

# A clause that changes a part's size, number or shape is a delta too: the tier rule lets a tier change a part
# its own line names, so "longer crossguard with a ward spike" is a change and "four claws per hand" is not.
SHAPE_CHANGE_WORDS = ("longer", "shorter", "wider", "narrower", "taller", "thicker", "thinner", "larger",
                      "smaller", "extra", "second", "third", "doubled", "split", "hooked", "curved", "tapered",
                      "flared", "notched", "segmented", "barbed", "spiked", "ward", "serrated", "coiled",
                      "twisted", "braided", "layered", "stacked", "pointed", "swept", "widened", "lengthened",
                      "groove", "channel", "fluted", "fluting", "added", "varying", "hung", "replaced",
                      "doubled", "thickened", "extended", "raised", "wrapping", "wrapped", "coiling")


def delta_flags(fam, tier):
    """Clauses in this tier's line that name a part and change no material, finish, colour or glow."""
    if tier <= 1:
        return []
    summary = fam["tiers"][tier]["summary"].lower()
    ident = " ".join(fam["identity_parts"]).lower()
    construction = fam["construction"].lower()
    out = []
    for clause in [c.strip() for c in summary.split(",") if c.strip()]:
        nouns = [n for n in PART_NOUNS if _literal(n, clause)]
        if not nouns:
            continue
        if any(w in clause for w in MATERIAL_WORDS) or any(w in clause for w in SHAPE_CHANGE_WORDS):
            continue
        if any(_carried(n, "", fam["id"], tier) for n in nouns):
            continue          # a ladder part appearing at this tier is a delta by construction
        if not any(_carried(n, ident) or _carried(n, construction) for n in nouns):
            continue          # names a part the family lacks: the other check's job
        out.append(clause)
    return out


def stamp_of(text):
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def body_for(fam, tier):
    name = fam["name"]
    parts = W.identity_parts_for_tier(fam["id"], tier)
    summary = fam["tiers"][tier]["summary"]
    master = "NERO/weapons/%s/master_%s.png" % (fam["id"], fam["id"])
    L = []
    a = L.append
    verdict = tier_verdict(fam["id"], tier)
    parts = W.identity_parts_for_tier(fam["id"], tier)
    appears = {p: t for t, ps in W.tier_parts(fam["id"]).items() for p in ps}
    a("ACCEPTANCE IS NOT IN THIS FILE. A generated prompt means the tier is ready to draw, never that the")
    a("tier is accepted. The verdict lives in NERO/manifests/weapon_manifest.json and its record in")
    a("NERO/manifests/tier_identity_*.json; this family's tier %d reads %s there today. Draw from this prompt;"
      % (tier, verdict))
    a("do not read it as a pass.")
    a("")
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
        mark = ""
        if p in appears:
            mark = ("   [appears at tier %d: not present below it, and this tier's delta is that it is here]"
                    % appears[p])
        a("%2d. %s%s" % (i, p, mark))
    a("")
    a("CONSTRUCTION, verbatim from the brief for this family. The identity list says what the parts are; this")
    a("says where each one sits on the object, which part grows out of which, and what is on the left and the")
    a("right. Both hold, and a part drawn in the wrong place is as much a failure as a part that is missing.")
    a("")
    a(fam["construction"])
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
    a("SIZE. %s" % _size_facts(fam["id"]))
    a("")
    a("FRAMING IS NOT STATED HERE. The whole weapon inside the canvas, the clear margin and the long edge are")
    a("set by the family's fit record, %s, and applied by the fit step; this" % fit_record(fam["id"]))
    a("prompt states no framing number, because a sentence the model can ignore is not a fit.")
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
            if not _carried(noun, ident, fam["id"], tier) and not _carried(noun, construction):
                out.append(noun)
    return sorted(set(out))


def main():
    rewrite = "--rewrite" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    open_list = {}
    if os.path.exists(DISAGREE):
        open_list = {k: set(v) for k, v in json.load(open(DISAGREE)).get("open", {}).items()}
    written = kept = 0
    disagreements, new_disagreements, negative_hits, delta_hits, tier_conflicts = {}, [], [], [], []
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
            for clause in delta_flags(fam, tier):
                delta_hits.append("%s tier %d: %r names a part the family already has and changes no "
                                  "material, finish, colour or shape" % (fam["id"], tier, clause))
            for noun, t in tier_part_conflicts(fam, tier):
                tier_conflicts.append("%s tier %d names %s, which first appears at tier %d"
                                      % (fam["id"], tier, noun, t))
            n = negative_conflicts(fam, tier)
            if n:
                negative_hits.append("%s tier %d asks for %s, which its own negatives forbid: %s"
                                     % (fam["id"], tier, ", ".join(w for w, _ in n), n[0][1]))
            d = disagreement_for(fam, tier)
            if d:
                disagreements.setdefault(fam["id"], {})[str(tier)] = d
                allowed = open_list.get(fam["id"], set())
                if not set(d) <= allowed:
                    new_disagreements.append("%s tier %d: %s" % (fam["id"], tier, ", ".join(sorted(set(d) - allowed))))
            print("%-14s t%d  stamp %s  %s" % (fam["id"], tier, st,
                                               ("names parts the identity set lacks: " + ", ".join(d)) if d else "agrees"))
    print("\ntier prompts: wrote %d, kept %d" % (written, kept))
    if tier_conflicts:
        print("\nA TIER LINE NAMES A LADDER PART BELOW ITS TIER:")
        for line in tier_conflicts:
            print("  " + line)
        print("\nA part declared to appear at a tier is not in the tiers below it, and a tier line naming it"
              "\nthere asks for a part that is not in that drawing. Record the decision in %s."
              % os.path.relpath(DISAGREE, ROOT))
        return 1
    if delta_hits:
        print("\nA CLAUSE NAMES A PART AND CHANGES NOTHING, so it is not a tier delta:")
        for line in delta_hits:
            print("  " + line)
        print("\nThis is the class that produced 'hooked tips' and 'four blades per hand': a clause that"
              "\nrestates the family reads as a delta until someone looks. Drop the clause or say what"
              "\nchanges, and record it in %s." % os.path.relpath(DISAGREE, ROOT))
        return 1
    if negative_hits:
        print("\nA TIER LINE ASKS FOR WHAT ITS OWN NEGATIVES FORBID, and the negative wins in practice:")
        for line in negative_hits:
            print("  " + line)
        print("\nEither the tier line changes to a material the family carries, or the negative is narrowed to")
        print("the part it was written for. Record the decision in %s." % os.path.relpath(DISAGREE, ROOT))
        return 1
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
