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
SYNONYMS_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             "manifests", "prompt_synonyms.json")

# region -> list of requirements; a requirement is a tuple (label, any_of[list of phrases])
# phrases are matched case-insensitively on whitespace-normalised text
REQUIRED = {
    "soul_reaper": [
        ("blade: bright red cutting edge", ["bright red cutting edge"]),
        ("spine: thin backward-swept barbs of varying length", ["thin backward-swept barbs", "backward-swept barbs"]),
        # The blanket proportion ("each tooth a third to a half of the blade's width") was retired at
        # f560e3d2: it described the two long teeth as if they were all of them, and a serration satisfies
        # that sentence exactly. The read that replaces it is positional, from the reference: five teeth at
        # roughly 0.06, 0.39, 0.49, 0.56 and 0.73 of the edge from the socket, the ones at 0.49 and 0.73 the
        # long ones at about half a blade width, the rest about a tenth, last quarter smooth to the tip.
        ("spine: per-tooth height as a fraction of blade width", ["half a blade's width", "a tenth of the blade's width"]),
        ("spine: five teeth and no others", ["five teeth along the whole edge and no others"]),
        ("spine: last quarter of the edge smooth to the tip", ["last quarter of the edge is smooth"]),
        ("spine: needles radiating around the specular flash", ["radiating around", "radiating round"]),
        ("spine: the word long", ["long thin barb"]),
        ("spine: unevenly spaced with bare edge between", ["unevenly spaced", "smooth stretches", "bare edge again", "bare edge for the first third"]),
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
    # war_claws, written 2026-12-09 from the region read of w_war_claws.jpg. Every label carries the
    # station it is checked against: the claw row at the fingertip end, the knuckle end where the claws
    # meet the fist, the elbow end where the horns sit, the forearm shell, the far hand, the background.
    # A requirement with no station is the same class of defect as a prompt sentence with no place, so
    # the features the reference read records and the prompt drops on purpose keep the station in their
    # label and are excused through prompt_omissions.json rather than left out here.
    "war_claws": [
        ("claw row: the three long claws left, the hooked claw right", ["three long claws occupy the left of the claw row and the hooked claw the right"]),
        ("claw row: the hook's tip curves back toward the long claws", ["tip curving back toward them"]),
        ("claw row: four claws, three long and one hooked like a thumb", ["four claws of glowing cyan-white crystal"]),
        ("claw row: the three long claws of different lengths", ["different lengths"]),
        ("knuckle end: the claws emerge at the knuckle", ["at its knuckle end four claws"]),
        ("elbow end: two curved horns with glowing cyan edges", ["two curved horns with glowing cyan edges"]),
        ("elbow end: the tall horn's place", ["upper right curving up and inward", "at the upper right"]),
        ("forearm shell: long angular hexagonal cyan seam outlines", ["hexagonal"]),
        ("forearm shell: thin branching cracks off the seams", ["branching cracks"]),
        ("forearm shell: the cobalt scale reads as surface, not glow", ["cobalt-blue scale texture", "scale reading as surface colour and not as glow"]),
        ("far hand: the plain gauntlet, no claw assembly", ["the other hand wears the same plain black plated gauntlet", "carries no claw assembly"]),
        ("weapon colour: no gold anywhere on the weapon", ["no gold anywhere on the weapon"]),
        ("background: pure white, no smoke and no cast shadow", ["plain pure white studio background", "no cast shadow"]),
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
    # declared synonyms: the read keeps the reference's word, the prompt may use the drawing word,
    # and the join lives in the manifest so it is visible and one line to revert
    try:
        syn = json.load(open(SYNONYMS_PATH)).get(family, {})
    except (OSError, ValueError) as e:
        raise SystemExit("cannot read the synonym map at %s: %s" % (SYNONYMS_PATH, e))
    syn = {norm(k): v.get("prompt_words", []) for k, v in syn.items()}
    print("family %s, prompt %s (%d chars)" % (family, path, len(text)))
    bad, excused = [], []
    for label, alts in reqs:
        neg = [a for a in alts if a.startswith("!")]
        pos = [a for a in alts if not a.startswith("!")]
        extra = syn.get(norm(label), [])
        if extra:
            pos = pos + list(extra)
        ok = True
        for a in neg:
            if norm(a[1:]) in text:
                ok = False
        if pos:
            ok = ok and any(norm(a) in text for a in pos)
        if ok:
            if extra:
                print("  %-52s agrees (synonym: %s)" % (label, ", ".join(extra)))
            else:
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
