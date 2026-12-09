#!/usr/bin/env python3
"""Diff a generated family prompt against the recorded reference read for that family.

The read lives in NERO/docs/REFERENCE_READS.md, region by region, and it is the authority. Four
invented specifications reached a block before this check existed: a plain haft, a dagger and a cross,
ten large barbs, and the crescents on opposite sides of the crown. Each one was found by eye after a
draw. This script looks for them before the click.

Usage: python3 blockread.py FAMILY NERO/prompts/weapon_showcase/<family>_t1.txt
Exit 0 when every region agrees, 1 when any region disagrees.
"""
import re
import sys

# region -> list of requirements; a requirement is a tuple (label, any_of[list of phrases])
# phrases are matched case-insensitively on whitespace-normalised text
REQUIRED = {
    "soul_reaper": [
        ("blade: bright red cutting edge", ["bright red cutting edge"]),
        ("spine: sparse long thin barbs of varying length", ["sparse long thin", "sparse"]),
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
    print("family %s, prompt %s (%d chars)" % (family, path, len(text)))
    bad = []
    for label, alts in reqs:
        neg = [a for a in alts if a.startswith("!")]
        pos = [a for a in alts if not a.startswith("!")]
        ok = True
        for a in neg:
            if norm(a[1:]) in text:
                ok = False
        if pos:
            ok = ok and any(norm(a) in text for a in pos)
        print("  %-52s %s" % (label, "agrees" if ok else "DISAGREES"))
        if not ok:
            bad.append(label)
    print("")
    if bad:
        print("STOP: the block disagrees with the reference read on %d region(s): %s" % (len(bad), "; ".join(bad)))
        print("Do not draw. Tell main which regions disagree and wait for the block to be rewritten.")
        return 1
    print("READY: every recorded region agrees with the block. Draw, one send, no second attempt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
