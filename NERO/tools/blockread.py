#!/usr/bin/env python3
"""Diff a generated family prompt against the recorded reference read for that family.

The read lives in NERO/docs/REFERENCE_READS.md, region by region, and it is a measurement of the
reference. The prompt is an instruction about what we want drawn. They are not required to agree:
a prompt may drop a feature the reference really has, on purpose.

So a divergence is not a failure. An UNRECORDED divergence is. Every feature the read records and the
prompt drops must be named in NERO/manifests/prompt_omissions.json with the reason it was dropped.
The check passes when every divergence has an entry, and stops when one does not.

Four invented specifications reached a block before this check existed: a plain haft, a dagger and a
cross, ten large barbs, and the crescents on opposite sides of the crown. Each one was found by eye
after a draw. This script looks for them before the click.

Usage: python3 blockread.py FAMILY NERO/prompts/weapon_showcase/<family>_t1.txt
Exit 0 when every divergence is recorded, 1 when any is unrecorded.
"""
import json
import os
import re
import sys

OMISSIONS_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                              "manifests", "prompt_omissions.json")

# region -> list of requirements; a requirement is a tuple (label, any_of[list of phrases])
# phrases are matched case-insensitively on whitespace-normalised text
REQUIRED = {
    "soul_reaper": [
        ("blade: bright red cutting edge", ["bright red cutting edge"]),
        # the feature is the backward-swept fringe on the back edge; the block may call them barbs or teeth
        ("spine: thin backward-swept barbs of varying length", ["thin backward-swept barbs", "backward-swept barbs", "backward-swept teeth", "short thin backward-swept teeth"]),
        ("spine: proportion of a blade width", ["a third to a half of the blade's width", "a third to a half"]),
        ("spine: needles radiating around the specular flash", ["radiating around", "radiating round"]),
        ("spine: the word long", ["long thin barb"]),
        ("spine: unevenly spaced with bare edge between", ["unevenly spaced", "smooth stretches"]),
        ("spine: largest near the root", ["near the blade root", "near the root"]),
        ("spine: no count in the line", ["!eighteen", "!about ten", "!twenty"]),
        ("spine: forbids the even comb", ["even comb of evenly spaced teeth"]),
        ("crown: four-pointed star core", ["four-pointed bright red star core", "four-pointed star core"]),
        ("crown: both crescents on the left", ["on the left", "left of the socket"]),
        ("crown: one long thin spike sweeping up and away", ["sweeping up"]),
        ("haft: star clusters with glowing red centres", ["glowing red core", "glowing red centre"]),
        ("haft: no plain-haft clause", ["!plain dark haft"]),
        ("chains: five strands", ["five thin dark chain", "five chain"]),
        ("charms: star pendants, no dagger and no cross", ["no dagger and no cross"]),
        ("ferrule: spiked point at the butt", ["ferrule"]),
        ("ribbons: crimson, torn, between the clusters", ["ribbons"]),
    ],
}


def norm(s):
    return re.sub(r"\s+", " ", s).lower()


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    family, path = sys.argv[1], sys.argv[2]
    reqs = REQUIRED.get(family)
    if not reqs:
        raise SystemExit("no recorded requirements for %s; write them from REFERENCE_READS.md first" % family)
    text = norm(open(path).read())
    try:
        omissions = json.load(open(OMISSIONS_PATH)).get(family, [])
    except (OSError, ValueError) as e:
        raise SystemExit("cannot read the omission list at %s: %s" % (OMISSIONS_PATH, e))
    omitted = {norm(o["requirement"]): o for o in omissions}
    print("family %s, prompt %s (%d chars)" % (family, path, len(text)))
    bad, excused = [], []
    for label, alts in reqs:
        neg = [a for a in alts if a.startswith("!")]
        pos = [a for a in alts if not a.startswith("!")]
        ok = True
        for a in neg:
            if norm(a[1:]) in text:
                ok = False
        if pos:
            ok = ok and any(norm(a) in text for a in pos)
        if ok:
            print("  %-52s agrees" % label)
            continue
        entry = omitted.get(norm(label))
        if entry:
            excused.append(label)
            print("  %-52s omitted (recorded): %s" % (label, entry["dropped_because"][:110] + "..."))
        else:
            bad.append(label)
            print("  %-52s DISAGREES, no omission recorded" % label)
    print("")
    if excused:
        print("%d divergence(s) recorded as deliberate omissions in %s." % (len(excused), OMISSIONS_PATH))
    if bad:
        print("STOP: %d unrecorded divergence(s): %s" % (len(bad), "; ".join(bad)))
        print("Either fix the prompt or record the omission with its reason in the omission list. Do not draw on an unrecorded divergence.")
        return 1
    print("READY: every divergence is recorded. Draw, one send, no second attempt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
