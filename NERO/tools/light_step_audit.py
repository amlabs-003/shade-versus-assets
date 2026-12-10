#!/usr/bin/env python3
"""Report whether a family's lit tiers are separated by more than one clause, and where its light words live.

Why this exists. On 2026-12-10 the user looked at the shadow_blade ladder and said there was no difference
between tier 2 and tier 3. He was right and it was measurable: red-hot area 0.0375 at t2 against 0.0311 at
t3. The cause was not the drawing. `build_tier_prompts.py` writes the light paragraph from
`weapon_model.glow()`, which returns one bare colour word per family, so every lit tier of a family receives
an identical light sentence, and the only thing separating the tiers is one clause inside the TIER line.

This script answers, for every family at once and without a draw:
  - what light sentence each tier receives,
  - whether the lit tiers' light sentences are identical,
  - which sections of the prompt actually differ between the lit tiers,
  - which light words sit in the shared construction paragraph, which prints at every tier.

IT IS A REPORT, NOT A GATE. Nothing here passes or fails a family, and no reading in it is evidence about a
drawing: it reads generated text. Its job is to say where the next family would repeat the fault.

Run from the repo root: python3 NERO/tools/light_step_audit.py [--verbose]
"""
import difflib, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import nero_data as D
import build_tier_prompts as B

LIGHT_WORDS = ("white-hot", "pale", "glow", "glowing", "glows", "lit", "luminous", "heat", "molten", "ember",
               "embers", "bright", "brightest", "orange", "orange-yellow", "red", "blue", "blue-white",
               "violet", "purple", "teal", "cyan", "silver", "plum", "flame", "burning", "burn")


def _sections(body):
    """Attach a section name to every line, so a changed line can be named by the field it belongs to."""
    cur, out = "head", []
    for ln in body.split("\n"):
        s = ln.strip()
        if s.startswith("ACCEPTANCE IS NOT IN THIS FILE"):
            cur = "boilerplate"
        elif s.startswith("IDENTITY, and it overrides"):
            cur = "identity list"
        elif s.startswith("CONSTRUCTION, verbatim"):
            cur = "construction"
        elif s.startswith("TIER, and it overrides"):
            cur = "tier line"
        elif s.startswith("The weapon's own light") or s.startswith("The weapon carries no light"):
            cur = "light sentence"
        elif s.startswith("Not in the drawing"):
            cur = "negatives"
        elif s.startswith("SIZE."):
            cur = "size"
        elif s.startswith("FRAMING IS NOT STATED"):
            cur = "framing"
        out.append((cur, ln))
    return out


def _light_sentence(sec):
    got = [ln.strip() for name, ln in sec if name == "light sentence" and ln.strip()]
    return " ".join(got)


def _construction(sec):
    return " ".join(ln.strip() for name, ln in sec if name == "construction" and ln.strip())


def _skip(line):
    s = line.strip()
    return (not s or s.startswith("Tier prompt ") or s.startswith("ACCEPTANCE IS NOT IN THIS FILE")
            or s.startswith("tier is accepted") or s.startswith("verdict lives in"))


def audit_family(fam):
    tiers = {}
    for t in (1, 2, 3):
        body = B.body_for(fam, t)
        sec = _sections(body)
        light = _light_sentence(sec)
        tiers[t] = dict(body=body, sec=sec, light=light,
                        lit=not light.startswith("The weapon carries no light of its own"))
    lit = [t for t in (1, 2, 3) if tiers[t]["lit"]]
    rec = dict(family=fam["id"], lit_tiers=lit, lights={t: tiers[t]["light"] for t in (1, 2, 3)},
               identical_lit=len({tiers[t]["light"] for t in lit}) <= 1 if len(lit) > 1 else None,
               diffs={}, construction_light_words=sorted({w for w in LIGHT_WORDS
                                                          if re.search(r"\b%s\b" % re.escape(w), _construction(tiers[1]["sec"]).lower())}))
    for i, a in enumerate(lit):
        for b in lit[i + 1:]:
            la = [ln.strip() for ln in tiers[a]["body"].split("\n") if not _skip(ln)]
            lb = [ln.strip() for ln in tiers[b]["body"].split("\n") if not _skip(ln)]
            sm = difflib.SequenceMatcher(None, la, lb)
            changed = []
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag == "equal":
                    continue
                for ln in la[i1:i2]:
                    changed.append(("t%d only" % a, ln))
                for ln in lb[j1:j2]:
                    changed.append(("t%d only" % b, ln))
            fields = {}
            for side, ln in changed:
                name = next((n for n, l in tiers[a]["sec"] if l.strip() == ln), None)
                if name is None:
                    name = next((n for n, l in tiers[b]["sec"] if l.strip() == ln), "unmatched")
                fields.setdefault(name, []).append((side, ln))
            rec["diffs"]["t%d_vs_t%d" % (a, b)] = fields
    return rec


def main():
    verbose = "--verbose" in sys.argv
    recs = [audit_family(fam) for fam in D.WEAPONS]
    flagged = []
    print("%-14s %-9s %-8s %s" % ("family", "lit tiers", "lights", "what separates the lit tiers"))
    print("-" * 100)
    for r in recs:
        same = r["identical_lit"]
        fields = {}
        for k, v in r["diffs"].items():
            for name, items in v.items():
                fields.setdefault(name, 0)
                fields[name] += len(items)
        desc = ", ".join("%s %d line(s)" % (n, c) for n, c in sorted(fields.items())) or "nothing"
        print("%-14s %-9s %-8s %s" % (r["family"], ",".join(str(t) for t in r["lit_tiers"]) or "-",
                                      "SAME" if same else ("differs" if same is False else "-"), desc))
        if same:
            flagged.append(r)
        if r["construction_light_words"]:
            print("               light words in the shared construction: %s"
                  % ", ".join(r["construction_light_words"]))
        if verbose:
            for t in (1, 2, 3):
                print("               t%d light: %s" % (t, r["lights"][t][:150]))
    print()
    print("families whose lit tiers receive an identical light sentence: %d of %d"
          % (len(flagged), len(recs)))
    for r in flagged:
        print("  %s: t%s all read \"%s\"" % (r["family"], "/".join(str(t) for t in r["lit_tiers"]),
                                             r["lights"][r["lit_tiers"][0]][:110]))
    print()
    print("A family flagged here is not broken and a family not flagged here is not proven: this reads the")
    print("generated text, not the drawing. The fault it finds is structural - one light sentence for two")
    print("tiers - and the fix is to put the amount in the sentence that carries the amount.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
