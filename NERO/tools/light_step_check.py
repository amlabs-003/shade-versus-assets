#!/usr/bin/env python3
"""Is the light step an INCREASE, or only a difference?

light_step_audit.py answers the cheap half: whether the light sentence changes between lit tiers. Twin_fangs showed
how little that proves - its two tiers differed and the ladder ran backwards, tier 3 darker than tier 2. This reads
the generated prompts and asks the two questions that separate an increase from a difference:

1. Places. Every lit place the lower tier names must still be named at the higher tier, and the higher tier must add
   at least one. A tier that drops a lit place while adding another is a difference a player cannot rank.
2. Hue. A step that shifts the colour is not an increase either, because the player has to compare two colours
   rather than two amounts. Every hue in a lit tier's light sentence has to be a hue the family's own glow names.

It reads generated text and not drawings, so it is a report and not a gate, and a family it passes is not proven:
whether the drawing carries the light the sentence asks for is the draw lane's measurement, not this.
"""
import os, re, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import weapon_model as W

SURFACES = ("edge", "edges", "blade", "blades", "fracture", "fractures", "fissure", "fissures", "burst", "seam",
            "seams", "band", "core", "cores", "claw", "claws", "horn", "horns", "fuller", "fullers", "star",
            "coil", "window", "collar", "crack", "cracks", "veining", "motes", "shards", "plating", "guard",
            "hilt", "face", "spine", "spines", "window", "gem", "panel", "panels", "tassel", "tassels",
            "engraving", "clusters", "pendant", "pendants", "head", "socket", "tip", "mouth", "flame")
INCREASE = ("escapes", "brighter", "further", "whole", "every", "as well", "more", "wider", "reaches", "bleeds",
            "drifts", "lift", "lifts", "runs the whole", "two more", "and two more")
HUES = ("red", "orange", "orange-red", "yellow", "green", "teal", "cyan", "teal-cyan", "blue", "blue-white",
        "violet", "purple", "pink", "pale", "white", "white-hot", "crimson", "gold", "plum", "lilac")


def TIER_LINE(fam, tier):
    import nero_data as D
    for w in D.WEAPONS:
        if w["id"] == fam:
            t = w["tiers"]
            return (t.get(str(tier)) or t.get(tier))["summary"]
    return ""


def light_line(path):
    try:
        text = open(path).read()
    except FileNotFoundError:
        return None
    m = re.search(r"^The weapon's own light is (.*?)(?:\n\n|$)", text, re.S | re.M)
    if m:
        return " ".join(m.group(1).split())
    if re.search(r"^The weapon carries no light of its own", text, re.M):
        return ""
    return None


CARRY = ("as before", "as below", "as they did below", "as it did below", "as they do below",
         "as it does in the construction", "keeps its line", "as the construction says",
         "those three places", "the same three places", "those places", "those places and two more")
# A place named only to say it carries no light is not a lit place. doom_axe tier 2 names its fracture lines to say
# they are still pale blue and unlit, and reading that as a lit place made tier 3 look like it dropped one.
UNLIT = ("no light of their own", "no light of its own", "unlit", "carrying no light", "stay dark",
         "stays dark", "still dark", "dark cracks", "still a dark cut")


def words_of(sentence):
    """Words and their hyphen parts: 'blue-white' is blue-white and blue and white, and 'teal-cyan' likewise. Without
    this a family whose glow says 'teal-cyan' reads as naming a hue it does not own, which is the same mistake the
    gold reader made with 'gold-etched'."""
    out = set()
    for w in re.findall(r"[a-z][a-z-]*", sentence.lower()):
        out.add(w)
        out.update(p for p in w.split("-") if p)
    return out


def _canon(w):
    return w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w


def places(sentence):
    lit = sentence
    for clause in re.split(r"[,;:]", sentence):
        if any(u in clause.lower() for u in UNLIT):
            lit = lit.replace(clause, " ")
    # Singular and plural are the same place: "each blade's edge" at tier 2 and "the cutting edges" at tier 3 are one
    # place lit at both, and a check that reads them as different reports a drop that did not happen.
    return {_canon(w) for w in words_of(lit)} & {_canon(x) for x in SURFACES}


def hues(sentence, allowed):
    return words_of(sentence) & set(HUES) - allowed


def main():
    rows, problems = [], []
    for fam in ("shadow_blade", "twin_fangs", "void_spear", "soul_reaper", "war_hammer", "doom_axe", "war_claws",
                "twinblade"):
        # The family's own hues are the ones in its light and in its construction: doom_axe's band is cream-white-cyan
        # and its scrollwork pale blue in the construction, so neither is drift when the light sentence names it.
        allowed = (words_of(W.glow(fam)) | words_of(W.finish(fam))) & set(HUES)
        lit = []
        for t in (1, 2, 3):
            line = light_line(os.path.join(ROOT, "NERO", "prompts", "tier_sprites", "%s_t%d.txt" % (fam, t)))
            if line is None:
                problems.append("%s t%d: no light paragraph found" % (fam, t))
                continue
            if line:
                lit.append((t, line))
        for i, (t, line) in enumerate(lit):
            added, removed = set(), set()
            if i:
                prev = places(lit[i - 1][1])
                cur = places(line)
                # "as before", "as they did below", "as the construction says" carry the lower tier's places forward,
                # so the sentence does not have to list them again. The lower tier's own set is the one carried, so a
                # place can only leave the ladder by being dropped at two tiers running.
                carried = cur | (prev if any(c in line.lower() for c in CARRY) else set())
                added, removed = carried - prev, prev - carried
                cur = carried
            drift = hues(line, allowed)
            verdict = []
            if i == 0:
                verdict.append("floor")
            else:
                if removed:
                    verdict.append("DROPS %s" % ",".join(sorted(removed)))
                if not added and not any(k in line.lower() for k in INCREASE):
                    verdict.append("NO INCREASE: adds no place and says no increase word")
            if drift:
                verdict.append("HUE OFF THE FAMILY: %s" % ",".join(sorted(drift)))
            # A tier 1 whose own line says matte or plain cannot also carry a light sentence. This is the void_spear
            # defect exactly - a delivered tier 1 drawn lit because the text gave it light - and it bit this lane once
            # already, when a rewording of tier 2's part stopped carrying the family's colour and tier 1 fell through
            # to the lit sentence.
            if t == 1 and line:
                # Against the DECLARATION, not the tier line's wording. soul_reaper and twinblade are lit at tier 1 by
                # declaration and their tier lines also say "matte" about the blade while naming a lit edge, so a
                # wording test flags them for being right. W.light_from_tier is the fact; the prose is not.
                if W.light_from_tier(fam) > 1:
                    verdict.append("TIER 1 LIT while the family declares its light arrives at tier %d"
                                   % W.light_from_tier(fam))
            rows.append((fam, t, sorted(added), sorted(removed), " ".join(verdict) or "increase"))
            # A step counts as an increase on either of two grounds: it lights at least one place the tier below did
            # not, or it says the same place carries more. doom_axe tier 3 is the second kind - the band goes from
            # dull heat to glowing bright the whole way round and the flame standing off it lights with it - and
            # flagging it for adding no new noun would be the instrument confusing a wider light with a new one.
            if removed or (i and not added and not any(k in line.lower() for k in INCREASE)) \
                    or any(v.startswith("TIER 1 LIT") for v in verdict):
                problems.append("%s t%d: %s" % (fam, t, " ".join(verdict) or "no new place and no increase word"))

    print("%-13s %-3s %-34s %-20s %s" % ("family", "tier", "lit places added", "dropped", "verdict"))
    print("-" * 108)
    for fam, t, added, removed, verdict in rows:
        print("%-13s t%d  %-34s %-20s %s" % (fam, t, ",".join(added)[:34] or "-", ",".join(removed) or "-", verdict))
    print("\ntop tier, does the sentence put light outside the weapon's outline?")
    # A boundary phrase, not a list of the shapes built so far. The two-ended ladder put its light past the tip and in
    # a pool on the ground, and a literal list of those words said "no" to every other way of crossing the outline:
    # void_spear's flare along the thrust line, the tongues off the war_hammer's cap, the four streaks behind the
    # claws. The question is whether the sentence places light outside the silhouette, so it reads any of
    # outside/past/beyond/clear of within four words of "outline", and keeps the literal shapes for the older text.
    OUTSIDE = ("past the tip", "past the tips", "outside the weapon", "beyond the", "on the ground", "in a pool",
               "visible pool")
    # The possessive may be singular or plural: "the blade's outline" and "the blades' outline" are one question, and
    # the singular-only pattern read twinblade's sentence as carrying no boundary at all.
    BOUNDARY = re.compile(r"(outside|past|beyond|clear of)\s+(?:the\s+)?(?:[a-z-]+['\u2019]s?\s+)?(?:[a-z-]+\s+){0,3}outline")

    def crosses_outline(sentence):
        low = sentence.lower()
        return any(k in low for k in OUTSIDE) or bool(BOUNDARY.search(low))

    # Known answers, both directions: a test that answers yes to everything is no test. The "no" cases are real text
    # this tree generated before the six were built, light that stayed inside the object; the "yes" cases are the two
    # delivered two-ended shapes and one sentence from each new shape.
    KNOWN = [
        ("the light leaving the weapon past the tip as a soft red glow hanging in the air just beyond the point", True),
        ("the light leaves the blade along the line of the thrust as a short violet-pink flare, brighter than any "
         "light on the weapon itself, entirely outside the blade's outline", True),
        ("each claw leaves a short cyan streak hanging in the air behind it, entirely outside the hand's outline", True),
        ("the chain reads lit outside the blades' outline", True),
        ("the band glows bright teal-cyan the whole way round, and the flame standing off it is lit with it", False),
        ("the seams, horns and claws glow as below, and the cyan-etched bases and edges of the black crystal blades "
         "carry it too", False),
        ("the veining runs red across the black blade, the edge keeps its line, and a few restrained motes lift off "
         "the edge", False),
    ]
    known_bad = [t for t, want in KNOWN if crosses_outline(t) != want]
    outside_yes, outside_no = [], []
    for fam in ("shadow_blade", "twin_fangs", "void_spear", "soul_reaper", "war_hammer", "doom_axe", "war_claws",
                "twinblade"):
        top = light_line(os.path.join(ROOT, "NERO", "prompts", "tier_sprites", "%s_t3.txt" % fam))
        if not top:
            continue
        (outside_yes if crosses_outline(top) else outside_no).append(fam)
    print("  yes: %s" % (", ".join(outside_yes) or "none"))
    print("  no : %s" % (", ".join(outside_no) or "none"))
    print("  known answers: %d of %d reproduced" % (len(KNOWN) - len(known_bad), len(KNOWN)))
    for t in known_bad:
        print("    DISAGREES WITH ITS RECORDED ANSWER: %s" % t)

    print("\nfamilies whose step is a difference and not an increase: %d of 8"
          % len({p.split()[0] for p in problems}))
    for p in problems:
        print("  " + p)
    print("\nA report, not a gate: it reads the sentence, and whether the drawing carries it is a measurement.")
    return 1 if known_bad else 0


if __name__ == "__main__":
    sys.exit(main())
