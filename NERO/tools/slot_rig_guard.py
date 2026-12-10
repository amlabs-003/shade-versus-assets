#!/usr/bin/env python3
"""Guard the two traps that sit between the rig and the slot list.

1. A rig bone and an armour slot can carry the same id. upper_arm_far is both. An edit aimed at the slot by pattern
   matched the bone first and took a bone out of the rig; the slot count moved, the slot list still showed the entry,
   and nothing failed. Every fitted piece downstream would have been placed against a rig missing a joint.

2. A slot-only change must not move the rig. Removing three slots should leave NERO/manifests/rig_manifest.json
   byte-identical, and if it does not, the change reached into the rig.

So this records the collisions as a known list - not an error, they are legitimate, the bone and the slot are
different things that happen to share a name - and it records the rig's hash. Then:

  python3 NERO/tools/slot_rig_guard.py --record     record the current state (deliberate, reviewed)
  python3 NERO/tools/slot_rig_guard.py --check      fail if the collision list changed or the rig moved

Both are cheap and both belong in front of any slot edit.
"""
import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import nero_data as D  # noqa: E402

RIG = os.path.join(ROOT, "NERO", "manifests", "rig_manifest.json")
RECORD = os.path.join(ROOT, "NERO", "manifests", "rig_slot_guard.json")


def rig_hash():
    """The RIG, not the file it lives in. rig_manifest.json carries the slot table as well as the bones, so hashing the
    whole file made a legitimate slot change look like a rig change - the guard fired on the cuirass, which moves no
    bone. What must not move under a slot edit is the bones and the scale block."""
    with open(RIG) as fh:
        m = json.load(fh)
    core = {"bones": m.get("bones"), "scale": m.get("scale")}
    return hashlib.sha256(json.dumps(core, sort_keys=True).encode()).hexdigest()[:12]


def state():
    bones = [b[0] for b in D.BONES]
    slots = [s[0] for s in D.SLOTS]
    return {"rig_manifest_hash": rig_hash(),
            "bone_count": len(bones),
            "slot_count": len(slots),
            "ids_that_are_both_a_bone_and_a_slot": sorted(set(bones) & set(slots)),
            "note": "an id in the list above names two different things. An edit aimed at one of them by pattern will "
                    "hit whichever comes first in nero_data.py, which is how a slot removal deleted a rig bone and "
                    "failed nothing. Edit by line, and run this guard after.",
            "rig_rule": "a change to the slot list must leave the rig byte-identical; if the rig hash moves, the "
                        "change reached into the rig"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", action="store_true", help="record the current state as the known state")
    ap.add_argument("--check", action="store_true", help="fail if the collision list or the rig has moved")
    a = ap.parse_args()
    now = state()
    if a.record or not os.path.exists(RECORD):
        with open(RECORD, "w") as fh:
            json.dump(now, fh, indent=1)
            fh.write("\n")
        print("recorded: %s" % os.path.relpath(RECORD, ROOT))
        print("rig %s, %d bones, %d slots" % (now["rig_manifest_hash"], now["bone_count"], now["slot_count"]))
        print("ids that are both a bone and a slot: %s" % (", ".join(now["ids_that_are_both_a_bone_and_a_slot"]) or "none"))
        return 0
    known = json.load(open(RECORD))
    bad = []
    if now["rig_manifest_hash"] != known["rig_manifest_hash"]:
        bad.append("the rig moved: it was %s and is now %s. A slot change must leave the rig byte-identical; if you "
                   "meant to change the rig, change it in its own commit and re-record with --record"
                   % (known["rig_manifest_hash"], now["rig_manifest_hash"]))
    if now["ids_that_are_both_a_bone_and_a_slot"] != known["ids_that_are_both_a_bone_and_a_slot"]:
        bad.append("the set of ids that are both a bone and a slot changed: was %s, now %s. Record it deliberately "
                   "with --record once you have checked it is what you meant"
                   % (known["ids_that_are_both_a_bone_and_a_slot"], now["ids_that_are_both_a_bone_and_a_slot"]))
    for b in bad:
        print("FAIL " + b)
    if not bad:
        print("rig unchanged at %s; %d ids are both a bone and a slot (%s)"
              % (now["rig_manifest_hash"], len(now["ids_that_are_both_a_bone_and_a_slot"]),
                 ", ".join(now["ids_that_are_both_a_bone_and_a_slot"]) or "none"))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
