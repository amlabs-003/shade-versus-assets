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
import prompt_stamp as S

OUT = os.path.join(ROOT, "NERO", "prompts", "tier_sprites")


def TIER_SOURCES():
    """The files this text is generated from, hashed as they are now, for the prompt's own header."""
    return [(os.path.splitext(f)[0], "NERO/tools/" + f, S.source_hash(os.path.join(HERE, f)))
            for f in ("nero_data.py", "weapon_model.py")]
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


def _size_facts(fid, tier=None):
    m = _master_extent().get(fid)
    growth = ""
    if tier is not None and W.light_outside_tier(fid) == tier:
        # Main's ruling, 02:51: the top tier is free to grow past the object's own extent in the delivered file, and the
        # fit sits slightly under the blade share rather than normalizing that growth away. Without this sentence the
        # only size fact the prompt carries is the master's extent, and the honest reading of it is that the top tier
        # should come out the same size as every tier below - which would shrink the light back inside the outline and
        # undo the one change that makes the top tier separable at arm's length.
        growth = (" At this tier the light stands outside the weapon's own outline, so the drawn extent will be "
                  "larger than the master's and that is expected: the top tier is free to grow past the master's "
                  "extent, and the fit sits slightly under the blade share rather than shrinking the light back "
                  "inside the outline.")
    if not m:
        return ("The master's own extent is not measured yet, so this prompt carries no size comparison. "
                "That is a gap, not a target." + growth)
    return ("The master measures %d px tall by %d px wide on its %d canvas, %d px of ink, bounding box rows "
            "%d-%d and columns %d-%d, alpha at or above 24 on %s. That is a comparison, not a target: extent "
            "is a report, a weapon seen at an angle is legitimately shorter, and nothing gates on it. This "
            "sprite carries no figure; when the weapon is composited into a gameplay frame, its size reads "
            "against the figure, which holds %s."
            % (m["height_px"], m["width_px"], m["canvas"][0], m["ink_px"], m["rows"][0], m["rows"][1],
               m["cols"][0], m["cols"][1], m["master"], FIGURE_HEIGHT_NOTE) + growth)



# A negative forbids an object, and it usually forbids only one kind of it: "an unadorned gold handle"
# forbids a handle that is unadorned, and "wrapped cord grips" forbids grips that are wrapped. So the check
# reads every negative whole, takes the object nouns it names and the words it puts on them, and asks whether
# a tier line asks for the same object carrying one of the same words. How the negative opens is not part of
# the question.
#
# This replaces a check that read a negative only when its first five words carried a material from a fixed
# list, and then skipped any negative opening with a shape or absence word. twin_fangs' tier 1 asks for
# "plain grips" against its own negative "an unadorned gold handle" and the old check never read the negative
# at all: the pair passed because the check was looking at the first five words of a sentence it had already
# decided was a shape rule. Conservative meant silent, and a negative that begins with a shape word is still
# a negative.
#
# What this check is not: it is a reader, not a judge. Two sentences naming the same object with the same word
# on it may still be compatible on the drawing, and a real weapon may carry violet in one place and forbid it
# in another. So a conflict is reported and has to be decided and recorded; it is not a verdict on the sprite.
NEG_OBJECT_NOUNS = set(PART_NOUNS) | {
    "handle", "shaft", "grip", "hilt", "butt", "face", "edge", "tooth", "teeth", "hub", "rim", "crown",
    "light", "glow", "flame", "mist", "embers", "motes", "haze", "smoke", "radiance", "sheen", "sparks",
    "wrapping", "cord", "wire", "filigree", "inlay", "plating", "engraving", "head",
}

# The same object under two words, for the purpose of asking whether two sentences are about one thing.
# "handle" and "grip" are the same object; so are every word for a light source, because "violet mist" and
# "violet light" are one question and not two. Words that name genuinely different parts are not merged:
# a haft and a shaft stay apart here even where a construction carries only one of them, because a negative
# about how a haft leaves a head is not a statement about a shaft.
NEG_SYNONYMS = {"handles": "handle", "grips": "grip", "hilt": "grip", "butt": "cap", "crossguard": "guard",
                "teeth": "tooth", "blades": "blade", "claws": "claw", "spikes": "spike", "panels": "panel",
                "bands": "band", "chains": "chain", "skulls": "skull", "horns": "horn", "hubs": "hub",
                "faces": "face", "edges": "edge", "heads": "head", "handle": "grip",
                "glow": "light", "mist": "light", "embers": "light", "motes": "light", "haze": "light",
                "smoke": "light", "radiance": "light", "sheen": "light", "sparks": "light"}

# A tier line can light a surface instead of naming a light source: "glowing red edge" is a red light and
# "violet mist" is one too, and neither of them contains the word light. The list below is read off the 24
# tier lines in this tree rather than guessed: the surfaces they actually name are band, bands, blade, claws,
# collar, cracks, edge, edges, face, ferrule, fuller, groove, slit, spine and spines, and the words they use
# for a lit surface are glow, glowing, heat and cracks. rim, seam and tip are added because they are the same
# kind of thing and the next tier line will use one. When a tier line lights a surface, "light" becomes one of
# the objects it asks for, which is how "glowing red edge" meets a negative forbidding red glow.
LIGHT_SURFACES = ("edge", "rim", "seam", "tip", "slit", "spine", "face", "fuller", "groove", "crack", "band",
                  "plate", "window", "collar", "ferrule", "blade", "claw")
GLOW_WORDS = ("glow", "glowing", "glows", "lit", "luminous", "heat")


def _lit_colours(words):
    """The colours this sentence puts on a lit surface, as opposed to on a part.

    The distinction matters: twin_fangs tier 3 has violet thread grips and bright red edges, and a reader that
    took every colour in the sentence would report the violet grips against a negative about violet light. A
    colour is lit only when the word beside it is a surface or a light: "red edges" is a red light, and
    "violet thread grips" is violet on a grip, which is a finish and not a light.
    """
    surfaces = {x.rstrip("s") for x in LIGHT_SURFACES}
    lit = set()
    for i, w in enumerate(words):
        if w not in NEG_MATERIALS:
            continue
        # the colour has to come first and touch the surface: "red edges" and "glowing teal-cyan edge" are
        # lit, and "spines, violet thread grips" is not, because the word after violet is the thread. A surface
        # named before its colour ("edges in red") reads as unlit here, which is the one thing this misses and
        # no tier line in the tree does it.
        nxt = words[i + 1] if i + 1 < len(words) else ""
        if nxt.rstrip("s") in surfaces or nxt in ("light", "glow", "heat", "mist", "embers", "flame", "sheen"):
            lit.add(w)
    return lit


# Words that put a kind on the object. A tier line conflicts with the negative only when it asks for the same
# object AND carries one of the same kinds, or the negative carries no kind at all and so bans the object
# outright. The groups are the words that mean the same kind, so "plain grips" meets "an unadorned handle".
NEG_KIND_GROUPS = {
    "plain": ("unadorned", "plain", "bare", "simple", "undecorated", "undetailed", "unworked", "featureless"),
    "regular": ("even", "evenly", "regular", "regularly", "identical", "uniform", "matching", "similar",
                "repeated", "equally"),
    "additional": ("second", "third", "double", "extra", "another"),
    "series": ("row", "series", "line", "stack", "column", "comb", "run"),
}
NEG_KIND_OF = {w: g for g, ws in NEG_KIND_GROUPS.items() for w in ws}

# One form for the words that name a cracked or etched surface, so "gold-etched" meets "gold etching".
NEG_ETCH_CANON = {"etched": "etching", "etch": "etching", "etches": "etching", "fractures": "fracture",
                  "veins": "vein", "gilding": "etching", "gilded": "etching"}

# What an object is made of or lit with, as opposed to the kind of thing it is. A negative that names a
# material forbids that object in that material, not the object: "an unadorned gold handle" and "steel claws"
# are not bans on handles and claws. So a material only conflicts when the tier line names the same one, and
# it is never enough on its own once the negative has also named a kind.
NEG_MATERIALS = set("""gold silver bronze copper brass iron steel chrome obsidian bone ivory gilding gilded
dark white black red orange yellow crimson violet purple teal cyan blue pink mauve plum lavender charcoal
grey gray cream lilac""".split())
NEG_STOP = set("""a an the of or and with without in into on at to it its any kind sort this that where is are
not forbidden no number fixed small from by has have does as so which whose there be been up out over under
every each all both one two three whole very only still than then if when their them they he she we you i
like""".split())


def _neg_words(text):
    return re.findall(r"[a-z][a-z-]*", text.lower())


def _neg_canon(word):
    return NEG_SYNONYMS.get(word, word)


def _neg_nouns(words):
    return {_neg_canon(w) for w in words} & {_neg_canon(n) for n in NEG_OBJECT_NOUNS}


def _neg_kinds(words):
    """The words a negative puts on its object, split into the kind of thing and what it is made of."""
    nouns = _neg_nouns(words)
    rest = {w for w in words if _neg_canon(w) not in nouns and w not in NEG_STOP}
    return rest - NEG_MATERIALS, rest & NEG_MATERIALS


def negative_conflicts(fam, tier):
    """Objects a tier line asks for that the family's own negatives forbid, with the kind they forbid them in."""
    summary = fam["tiers"][tier]["summary"].lower()
    sw = _neg_words(summary)
    s_nouns = _neg_nouns(sw)
    s_lit = _lit_colours(sw)
    if s_lit:
        s_nouns = s_nouns | {"light"}
    s_kinds, s_mats = _neg_kinds(sw)
    s_groups = {NEG_KIND_OF[w] for w in sw if w in NEG_KIND_OF}
    try:
        negs = [str(n) for n in W.negatives(fam["id"])]
    except Exception:
        return []
    out = []
    for neg in negs:
        low = neg.lower()
        # No negative is skipped for the way it is worded. A clause that states its own permission ("... is not
        # forbidden where the tier line asks for it") is the exemption this reader exists to refuse: we write the
        # tier lines, so a permission written into a negative lets any forbidden thing we type later become
        # allowed. A tier line cannot grant what the weapon's own block withholds; if a tier line asks for a
        # forbidden thing that is a conflict, resolved in favour of the block and reported.
        nw = _neg_words(low)
        n_nouns = _neg_nouns(nw)
        n_kinds, n_mats = _neg_kinds(nw)
        n_groups = {NEG_KIND_OF[w] for w in nw if w in NEG_KIND_OF}
        # A negative that bans a material "anywhere on the weapon" bans the whole object, not a part of it, so it
        # does not need to share a part noun with the tier line: every tier line that names that material is a
        # hit. This is the gold sentence, and the hole it was falling through: its objects are veins and etching,
        # neither of which a tier line says, so a reader that insists on a shared part noun found nothing at all
        # and gold read as legal in every family while the exemption clause was still in place.
        # The material has to be banned as the thing the negative names, not as metal in general: these blocks
        # forbid "gold fracture veins or gold etching anywhere on the weapon" and allow a solid gold fitting, and
        # twin_fangs' block argues that distinction at length. So the tier line must carry the banned form - a
        # vein, a fracture or etching - beside the material, and a plain gold band is not a hit.
        # "gold-etched" is one token to the word splitter, so the parts are read as well as the whole word; without
        # this the compound hides both the material and the banned form, and gold-etched passed as legal.
        banned_forms = {"vein", "fracture", "etching", "etch", "gilding"}
        n_parts = set(nw) | {p for w in nw for p in w.split("-") if p}
        s_parts = set(sw) | {p for w in sw for p in w.split("-") if p}
        n_mats_p = n_mats | (n_parts & NEG_MATERIALS)
        s_mats_p = s_mats | (s_parts & NEG_MATERIALS) | s_lit
        n_forms = {NEG_ETCH_CANON.get(w, w) for w in n_parts} & banned_forms
        s_forms = {NEG_ETCH_CANON.get(w, w) for w in s_parts}
        if "anywhere" in nw and (n_mats_p & s_mats_p) and (n_forms & s_forms):
            out.append((sorted(n_mats_p & s_mats_p), neg + " [banned anywhere on the weapon]"))
            continue
        shared = n_nouns & s_nouns
        if not shared:
            continue
        # a negative that carries no kind and no material bans the object outright. One that carries a kind
        # bans only that kind, so the tier line has to carry the same kind, in the same word or in a word that
        # means the same. One that carries only a material bans the object in that material.
        if n_kinds:
            if not (n_kinds & s_kinds) and not (n_groups & s_groups):
                continue
        elif n_mats:
            # a negative about a light is met by the colours this sentence lights, and a negative about an
            # object is met by the colours it puts anywhere. Without that split, violet thread grips would
            # answer a negative about violet light.
            cmp_mats = s_lit if "light" in n_nouns else s_mats
            if not (n_mats & cmp_mats):
                continue
        out.append((sorted(shared), neg))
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


# The ladder has to reach the prose, not only the identity list. A part moved onto the ladder is removed
# from the identity list for the tiers below it, and the construction paragraph and the weapon's-light line
# are printed verbatim into every tier, so both of them went on describing the part and the model went on
# drawing it. void_spear's tier 1 came back with the ravens and the flame coil on it, drawn from a prompt
# whose identity list no longer carried them, because the prose under the list still did.
#
# The filter below drops the clauses that describe a part absent at this tier. The key is the part's own
# leading noun, the first part noun in the part that the remaining identity does not also name, so a ladder
# part that sits on the collar is keyed on "raven" and not on "collar": the collar is the family's at every
# tier and a clause about it must survive. A clause is dropped when that key noun appears in its opening
# words, which is how a clause announces what it is about.
LADDER_PROSE_WINDOW = 8

# Part nouns plus the words that announce a finish or a light rather than a part, because a ladder part can be
# a band or a core as easily as a raven or a coil.
LADDER_KEY_WORDS = tuple(PART_NOUNS) + ("core", "band", "coil", "loop", "sleeve", "ring", "sheen", "inlay",
                                        "plating", "engraving")


def _ladder_absent_parts(fam_id, tier):
    return [p for t, ps in (W.tier_parts(fam_id) or {}).items() if t > tier for p in ps]


def _ladder_keys(fam_id, tier):
    """For each part that first appears above this tier, the noun a clause would lead with to describe it."""
    present = " ".join(W.identity_parts_for_tier(fam_id, tier)).lower()
    out = {}
    for t, ps in (W.tier_parts(fam_id) or {}).items():
        if t <= tier:
            continue
        for part in ps:
            low = part.lower()
            # the key is the first noun the part itself names that the remaining identity does not, so a
            # part announced as "two ravens perched on the collar" is keyed on the raven and not on a wing
            # further along its sentence, nor on the collar, which every tier carries
            hits = []
            for word in LADDER_KEY_WORDS:
                m = re.search(r"\b%s(e?s)?\b" % re.escape(word), low)
                if m and not _literal(word, present):
                    hits.append((m.start(), word))
            if hits:
                out.setdefault(min(hits)[1], t)
    return out


def _filter_fragments(text, keys, dropped):
    """Drop the comma-level fragments that lead with a part absent at this tier."""
    toks = re.split(r"(;|\.|,\s+and\s+|,)", text)
    kept = []
    for i in range(0, len(toks), 2):
        frag = toks[i]
        sep = toks[i + 1] if i + 1 < len(toks) else ""
        opening = " ".join(frag.lower().split()[:LADDER_PROSE_WINDOW])
        hit = next(((w, t) for w, t in keys.items() if _literal(w, opening)), None)
        if not hit and frag.strip():
            # a fragment can keep its opening and still name an absent part further along ("one at each side
            # of the haft at the middle and one low above the flame"): the reference to a part that is not in
            # the drawing is what has to go, so the fragment is split again on "and" and the piece naming it
            # is dropped. The part that stays is about a part that is here.
            late = next(((w, t) for w, t in keys.items() if _literal(w, frag.lower())), None)
            if late:
                pieces = [x for x in re.split(r"\s+and\s+", frag) if x.strip()]
                keep_pieces = []
                for piece in pieces:
                    if any(_literal(w, piece.lower()) for w in keys):
                        dropped.append((piece.strip(), late[0], late[1]))
                    else:
                        keep_pieces.append(piece)
                frag = " and ".join(keep_pieces)
        if hit and frag.strip():
            dropped.append((frag.strip(), hit[0], hit[1]))
            if kept:
                kept[-1] = (kept[-1][0], (sep + " " if sep.strip() else "") or kept[-1][1])
        else:
            kept.append((frag, sep))
    out = ""
    for j, (frag, sep) in enumerate(kept):
        out += frag
        if j < len(kept) - 1:
            out += sep if sep.strip() else "; "
    return re.sub(r"(,\s*and|,|;)\s*$", "", out.strip()).strip()


def _light_arrives_with_ladder(fam_id, tier, remaining_light, tier_line):
    """RETIRED 2026-12-10. It decided whether a tier carries light by asking whether the family's colour appeared in a
    ladder part, which is a fact inferred from the wording of prose. It returned the right answer only while the prose
    happened to contain the word, and it gave twin_fangs tier 1 a lit sentence the moment tier 2's part was reworded.
    The answer now comes from weapon_model.LIGHT_FROM_TIER. Kept only so the next reader can see what replaced it.
    """
    return False

def _drop_ladder_prose(text, keys):
    """Drop the clauses that describe a part absent at this tier, and return the text with what was dropped.

    Two levels, because a construction is usually a run of semicolon-separated parts and a family's finish
    text is usually one long sentence with the parts comma-separated. A semicolon clause whose opening names
    an absent part is dropped whole: the words that follow it describe that same part, and dropping only its
    first fragment would leave "facing inward, wings raised and spread" behind, which is the part again with
    its name taken off. A semicolon clause that keeps its opening but mentions an absent part further along is
    filtered at the comma instead, so one comma fragment about a ladder part does not cost the clause.
    """
    if not keys:
        return text, []
    dropped, out = [], []
    toks = re.split(r"(;|\.)", text)
    for i in range(0, len(toks), 2):
        big = toks[i]
        sep = toks[i + 1] if i + 1 < len(toks) else ""
        if not big.strip():
            continue
        opening = " ".join(big.lower().split()[:LADDER_PROSE_WINDOW])
        hit = next(((w, t) for w, t in keys.items() if _literal(w, opening)), None)
        if hit:
            dropped.append((big.strip(), hit[0], hit[1]))
            if out:
                out[-1] = (out[-1][0], (sep + " " if sep.strip() else "") or out[-1][1])
            continue
        if any(_literal(w, big.lower()) for w in keys):
            out.append((_filter_fragments(big, keys, dropped), sep))
        else:
            out.append((big, sep))
    text_out = ""
    for j, (frag, sep) in enumerate(out):
        text_out += frag
        if j < len(out) - 1:
            text_out += sep if sep.strip() else "; "
    return re.sub(r"(,\s*and|,|;)\s*$", "", text_out.strip()).strip(), dropped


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
    _keys = _ladder_keys(fam["id"], tier)
    _construction, _dropped_c = _drop_ladder_prose(fam["construction"], _keys)
    a(_construction)
    if _dropped_c:
        a("")
        a("One or more clauses of the construction above are omitted at this tier, because each describes a")
        a("part this family's ladder adds at a higher tier and that part is not in this drawing. The omission")
        a("is deliberate and the missing part is not to be drawn back in.")
    a("")
    a("THE REFERENCE is this family's master, %s. Draw this tier from that weapon: its" % master)
    a("construction is fixed by the identity list above, and the tier changes only what the tier line names.")
    a("")
    a("TIER, and it overrides any other material wording: T%d %s." % (tier, summary))
    a("Materials, finish, glow and colour change between tiers freely. A part changes only where this line")
    a("names that part, and no tier may drop or replace an identity part.")
    a("")
    # The guard main asked for, and it is a guard rather than a habit: every sentence in this prompt that
    # describes the weapon is checked for the parts this tier does not have, and the build stops rather than
    # emitting a prompt whose prose contradicts its own identity list. The negatives are exempt, because a
    # negative has to name the thing it forbids.
    _leak = [w for w in _keys
             if _literal(w, _construction) or _literal(w, " ".join(parts))]
    if _leak:
        raise SystemExit("%s tier %d: the prose still describes %s, which first appears above this tier. "
                         "A prompt whose identity list drops a part and whose prose keeps it tells the model "
                         "to draw it." % (fam["id"], tier, ", ".join(sorted(_leak))))
    _light, _dropped_l = _drop_ladder_prose(W.glow_tier(fam["id"], tier) or W.glow(fam["id"]), _keys)
    _leak_l = [w for w in _keys if _literal(w, _light)]
    if _leak_l:
        raise SystemExit("%s tier %d: the light line still describes %s." % (fam["id"], tier, ", ".join(_leak_l)))
    # The declaration decides, not the prose. _light_arrives_with_ladder used to decide this by looking for the
    # family's colour inside a ladder part, and it was wrong the moment the part was reworded.
    if tier < W.light_from_tier(fam["id"]):
        a("The weapon carries no light of its own at this tier. Every light this family names arrives with a")
        a("part the ladder adds above it, so the weapon is matte and unlit, and a light in this drawing is a")
        a("failure of the drawing rather than a choice of finish.")
    else:
        a("The weapon's own light is %s." % _light)
    if _dropped_l:
        a("A light this family's ladder adds at a higher tier is omitted from that sentence for the same")
        a("reason: it is not on this drawing.")
    # Declared, not read off the prose: FLAME_SHAPED says which families carry a flame-shaped part, and the sentence is
    # emitted below the tier that lights it. Reading it from the word "flame" inside a ladder part meant a reworded part
    # silently lost the paragraph.
    if W.flame_shaped(fam["id"]) and tier < W.light_from_tier(fam["id"]):
        a("A flame-shaped part is shape and not light at the tiers below the one that lights it: the flame")
        a("tongues here stand off the edge as unlit silhouette, the same dull material as the blade, with no")
        a("glow, no brightening at the tips and no lit inner face.")
    a("")
    a("Not in the drawing: %s." % "; ".join(W.negatives(fam["id"])))
    a("")
    a("SIZE. %s" % _size_facts(fam["id"], tier))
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
    open_list, neg_record = {}, {}
    if os.path.exists(DISAGREE):
        _rec = json.load(open(DISAGREE))
        open_list = {k: set(v) for k, v in _rec.get("open", {}).items()}
        neg_record = _rec.get("negatives_vs_tier_lines", {})
    written = kept = 0
    disagreements, new_disagreements, negative_hits, negative_new = {}, [], [], []
    delta_hits, tier_conflicts = [], []
    for fam in D.WEAPONS:
        if not fam.get("identity_parts"):
            raise SystemExit("refusing: %s has no identity set, so no tier of it can be drawn" % fam["id"])
        for tier in (1, 2, 3):
            if not fam["tiers"][tier]["summary"].strip():
                raise SystemExit("refusing: %s tier %d has no tier line" % (fam["id"], tier))
            text, st = prompt_for(fam, tier)
            rendered = S.render(text, TIER_SOURCES()) + "\n"
            path = os.path.join(OUT, "%s_t%d.txt" % (fam["id"], tier))
            old = open(path).read() if os.path.exists(path) else None
            if rewrite or old != rendered:
                open(path, "w").write(rendered)
                written += 1
            else:
                kept += 1
            S.write_sidecar(path, text, TIER_SOURCES(), prompt_rel=os.path.relpath(path, os.path.join(ROOT, "NERO")))
            for clause in delta_flags(fam, tier):
                delta_hits.append("%s tier %d: %r names a part the family already has and changes no "
                                  "material, finish, colour or shape" % (fam["id"], tier, clause))
            for noun, t in tier_part_conflicts(fam, tier):
                tier_conflicts.append("%s tier %d names %s, which first appears at tier %d"
                                      % (fam["id"], tier, noun, t))
            n = negative_conflicts(fam, tier)
            if n:
                key = "%s::t%d" % (fam["id"], tier)
                objs = ", ".join(sorted({x for shared, _ in n for x in shared}))
                line = ("%s tier %d asks for %s, which its own negatives forbid: %s"
                        % (fam["id"], tier, objs, n[0][1]))
                (negative_hits if key in neg_record else negative_new).append((key, line))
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
    if negative_new:
        print("\nA TIER LINE ASKS FOR WHAT ITS OWN NEGATIVES FORBID, and it is not recorded as decided:")
        for _, line in negative_new:
            print("  " + line)
        print("\nEither the tier line changes to a material the family carries, or the negative is narrowed to")
        print("the part it was written for. Record the decision in %s under negatives_vs_tier_lines."
              % os.path.relpath(DISAGREE, ROOT))
        return 1
    if negative_hits:
        print("\nTIER LINES THAT ASK FOR WHAT THEIR OWN NEGATIVES FORBID, each one recorded:")
        for key, line in negative_hits:
            print("  [%s] %s" % (neg_record[key].get("status", "no status"), line))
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
