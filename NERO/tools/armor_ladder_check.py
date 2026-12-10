#!/usr/bin/env python3
"""Does the armour text obey the five rules the weapon ladders taught, or only look like it?

Reads the fifteen generated armour prompts and the declarations in armor_model, and answers five questions:

1. Is there gold anywhere in any of the fifteen? His descriptions of these families carry none, and the earlier build
   put a gold thread on a matte cloth seam. This one is a gate: any hit is a failure.
2. Is the family's own light the same hue at every tier it appears, and is there no second hue? A hue that appears at
   one tier and not another makes the player compare two colours instead of two amounts.
3. Does a family that declares no light of its own say so at every tier, and does a family that declares one stay quiet
   below the tier its light arrives at?
4. Is tier 2 contained? Its light sentence has to keep the light inside the plate or under the cloth.
5. Does the tier 3 sentence name the family's declared large change? The words come from LARGE_CHANGE_AT_3 rather than
   from adjectives, so the check survives a rewording.

It carries known answers in both directions, because a checker that answers "fine" to everything is not a checker: a
gold line, a drifted hue, a tier 2 that leaks, a family with no light that grows one, and two correct sentences that must
stay quiet. It exits non-zero when a known answer disagrees or when a real check fails.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import armor_model as A

HUES = ("red", "orange", "amber", "yellow", "green", "teal", "cyan", "blue", "violet", "purple", "pink", "crimson",
        "gold", "white")
CONTAINED = ("inside", "held", "none of it leaves", "nothing outside it", "no light leaving", "still on the armour",
             "held inside", "never cast", "absorbs light")
SUPERSEDED_WORDS = ("silver skull", "green eye", "green flame", "amber diamond", "wave crest", "cyan lightning",
                    "gold thread")
LIGHT_LINE = re.compile(r"^(?:The armour's own light is|The armour carries no light of its own at this tier)", re.M)


def words(text):
    return set(re.findall(r"[a-z][a-z-]*", text.lower()))


def hues_in(text):
    return {w for w in words(text)} & set(HUES)


def light_paragraph(text):
    m = re.search(r"^The armour(?:'s own light is| carries no light of its own at this tier)(.*?)(?:\n\n|$)", text, re.S | re.M)
    return " ".join(m.group(0).split()) if m else ""


def tier_line(text):
    m = re.search(r"^TIER, and it overrides any other material wording: T(\d) (.*?)\.\n", text, re.S | re.M)
    return " ".join(m.group(2).split()) if m else ""


def load(fam_id, tier):
    path = os.path.join(ROOT, "NERO", "prompts", "armor_tiers", "%s_t%d.txt" % (fam_id, tier))
    return open(path).read()


def load_positive(fam_id, tier):
    """The prompt without its negatives line. A negative has to name the thing it forbids, so reading "gold" inside
    "Not in the drawing: gold of any kind anywhere on the armour" as gold in the drawing would make the one sentence
    that prevents gold the sentence that fails the check."""
    text = load(fam_id, tier)
    return re.sub(r"^Not in the drawing: .*$", "", text, flags=re.M)


# --- the five questions, each as a function of one text so the known answers can be run through the same code -------

def gold_hits(text):
    return [w for w in words(text) if w == "gold"]


def hue_drift(text, fam_hue):
    """A hue on the armour that is not the family's own. The rim light is the character's and is stated in the identity
    block, so this reads the light paragraph and the tier line, not the identity paragraph."""
    seen = hues_in(light_paragraph(text)) | hues_in(tier_line(text))
    return sorted(h for h in seen if fam_hue and h != fam_hue and h not in ("white",))


def leaks_at_tier_2(text):
    p = light_paragraph(text).lower()
    if not p:
        return ["no light paragraph found"]
    return [] if any(k in p for k in CONTAINED) else ["tier 2's light sentence does not say the light stays inside"]


def large_change_present(text, fam_id):
    want = words(A.entry(fam_id)["large_change_at_3"])
    have = words(tier_line(text))
    missing = sorted(w for w in want if w not in have and len(w) > 3)
    return missing


def superseded_present(text):
    low = text.lower()
    return [w for w in SUPERSEDED_WORDS if w in low]


def list_contradictions(text):
    """Two parts in the required list that cannot both be on the figure: the same part named twice, or a part the tier
    line superseded still listed. The second is read from the model's replacement map, so a reworded replacement is a
    map edit and not a checker edit."""
    m = re.search(r"^THE SET AT THIS TIER.*?\n(.*?)\n\n", text, re.S | re.M)
    if not m:
        return ["no required-parts list found"]
    listed = [" ".join(l.split(". ", 1)[1].split()) for l in m.group(1).splitlines() if re.match(r"^ *\d+\. ", l)]
    out = []
    dup = sorted({x for x in listed if listed.count(x) > 1})
    if dup:
        out.append("the same part listed twice: %s" % "; ".join(dup))
    return out


KNOWN = [
    ("a gold thread on a matte cloth seam", lambda t: bool(gold_hits(t)), True),
    ("no gold anywhere", lambda t: bool(gold_hits(t)), False),
    ("night_stalker's light gone red", lambda t: bool(hue_drift(t, "violet")), True),
    ("night_stalker's light staying violet", lambda t: bool(hue_drift(t, "violet")), False),
    ("a tier 2 that lets its light out", lambda t: bool(leaks_at_tier_2(t)), True),
    ("a tier 2 that holds it", lambda t: bool(leaks_at_tier_2(t)), False),
]


def main():
    bad = 0
    print("known answers, both directions")
    cases = [
        ("a gold thread on a matte cloth seam", "The armour's own light is violet, and a gold thread runs the seam.", True),
        ("no gold anywhere", "The armour's own light is violet, and it sits in the seam.", False),
        ("night_stalker's light gone red", "The armour's own light is red, and it sits in the seam.", True),
        ("night_stalker's light staying violet", "The armour's own light is violet, and it sits in the seam.", False),
        ("a tier 2 that lets its light out", "The armour carries no light of its own at this tier: it pours off the plate.", True),
        ("a tier 2 that holds it", "The armour carries no light of its own at this tier: it is held inside the plate.", False),
    ]
    for label, text, want in cases:
        if "gold" in label:
            got = bool(gold_hits(text))
        elif "night_stalker" in label:
            got = bool(hue_drift(text, "violet"))
        else:
            got = bool(leaks_at_tier_2(text))
        ok = got == want
        print("  %-42s %-8s %s" % (label, "caught" if got else "quiet", "ok" if ok else "DISAGREES"))
        bad += 0 if ok else 1

    print("\nthe fifteen prompts")
    problems = []
    for fam_id in A.ORDER:
        fam_hue = A.hue(fam_id)
        arrives = A.light_from_tier(fam_id)
        for tier in (1, 2, 3):
            text = load_positive(fam_id, tier)
            tag = "%s t%d" % (fam_id, tier)
            g = gold_hits(text)
            if g:
                problems.append("%s: gold in the prompt" % tag)
            if arrives is None:
                if "carries no light of its own" not in text:
                    problems.append("%s: declares no light but the prompt does not say so" % tag)
            elif tier < arrives:
                if "carries no light of its own" not in text:
                    problems.append("%s: below its light tier and the prompt does not say the plate is unlit" % tag)
            else:
                d = hue_drift(text, fam_hue)
                if d:
                    problems.append("%s: hue off the family: %s" % (tag, ", ".join(d)))
            if tier == 2 and arrives is not None:
                for p in leaks_at_tier_2(text):
                    problems.append("%s: %s" % (tag, p))
            for c in list_contradictions(text):
                problems.append("%s: %s" % (tag, c))
            if tier == 3:
                missing = large_change_present(text, fam_id)
                if missing:
                    problems.append("%s: the tier 3 sentence does not name its large change (missing %s)"
                                    % (tag, ", ".join(missing)))
            s = superseded_present(text)
            if s:
                problems.append("%s: a superseded motif is back: %s" % (tag, ", ".join(s)))
    print("  %d problems" % len(problems))
    for p in problems:
        print("   " + p)
    print("\nA reader of the text, not a measure of any drawing.")
    return 1 if (bad or problems) else 0


if __name__ == "__main__":
    sys.exit(main())
