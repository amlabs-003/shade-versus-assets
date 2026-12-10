#!/usr/bin/env python3
"""Check every prompt in the tree against the header it carries.

This is the instrument for the class that cost the night: a fact duplicated across files that nobody re-derives. Two
clauses changed in weapon_model.py, no file on disk changed, and 640 frame prompts went on telling the model the older
thing. A forced rebuild found it. This finds it without a forced rebuild.

What is checked, per file:

  a prompt with a STAMP block      the stamp against the body below it (a hand edit) and every BUILT FROM hash against
                                   the file it names (a source that moved on).
  a frame prompt                   the two hashes it already carries, Limb spec and Weapon block, against the current
                                   fingerprint for that family and the current weapon block. The frames were written
                                   with this header before the STAMP block existed, and it answers both questions, so it
                                   is verified as it stands rather than restamped for uniformity.
  a record, not a prompt           named in RECORDS and reported as exempt: the side form that was sent, the
                                   *_as_drawn* copies, the README.

The compact channel is reported but not failed: its builder refuses to write the whole channel while one family's
derived weapon text is over the composer's limit, so every compact file in the tree is frozen by that refusal rather
than by a decision about its text.

Exit 0 when every prompt agrees with its header, 1 when any does not.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import limb_spec
import prompt_stamp as S

PROMPTS = os.path.join(ROOT, "NERO", "prompts")

RECORDS = re.compile(r"(as_drawn|\.note\.|^README\.md$|^forms/base_side\.txt$|^trials_.*\.md$|^armor_samples/)")


def weapon_block(family):
    """The weapon block hash a frame header must carry, from the same function that writes it."""
    import build_family_prompts as B
    return B.weapon_stamp(family)


def frame_problems(rel, path, text, require_weapon=True):
    """A frame prompt carries Limb spec and Weapon block instead of a STAMP block.

    The redraw set carries the limb spec alone: it was written before the weapon block line existed and its rows have
    been drawn, so it is checked for the number it does carry and the absent one is counted rather than failed.
    """
    family = rel.split(os.sep)[1] if len(rel.split(os.sep)) > 2 else None
    if not family:
        return ["%s: not under a family directory" % rel]
    out = []
    limb = re.search(r"^Limb spec ([0-9a-f]{12})", text, re.M)
    weap = re.search(r"^Weapon block ([0-9a-f]{12})", text, re.M)
    if not limb:
        return ["%s: no Limb spec line" % rel]
    if not weap and require_weapon:
        return ["%s: no Weapon block line" % rel]
    want_limb = limb_spec.fingerprint(family)
    if limb.group(1) != want_limb:
        out.append("%s: header says limb spec %s, the current spec for %s is %s - the text is stale"
                   % (rel, limb.group(1), family, want_limb))
    if not weap:
        return out
    want_weap = weapon_block(family)
    if weap.group(1) != want_weap:
        out.append("%s: header says weapon block %s, the current block for %s is %s - the text is stale"
                   % (rel, weap.group(1), family, want_weap))
    return out


def sources_named(text):
    """[(label, rel)] as the header names them, so the current hash can be read from the file it names."""
    out = []
    for line in S.split(text)[0].splitlines():
        m = re.match(r"BUILT FROM (\S+) ([0-9a-f]{12}) \((\S+)\)", line)
        if m:
            out.append((m.group(1), m.group(3)))
    return out


def sidecar_problems(path, rel, text):
    """Check one prompt against the provenance recorded beside it.

    The stamp moved out of the prompt file and into <name>.stamp.json, because a header inside the file went to the
    model with the instructions. The two questions are unchanged: does the body still hash to the stamp it was built
    with, and is every source it was built from still the source in the tree.
    """
    side = S.read_sidecar(path)
    out = []
    body = text.rstrip("\n")
    if S.sha(body) != side.get("stamp"):
        out.append("%s: its sidecar says %s and the prompt file hashes to %s - the file was edited by hand"
                   % (rel, side.get("stamp"), S.sha(body)))
    for label, info in (side.get("built_from") or {}).items():
        src_rel = info.get("path")
        try:
            now = S.source_hash(os.path.join(ROOT, src_rel))
        except OSError:
            out.append("%s: its sidecar names source %s, which is not in the tree" % (rel, src_rel))
            continue
        if info.get("hash") != now:
            out.append("%s: built from %s %s, but that file is now %s - the text is stale"
                       % (rel, label, info.get("hash"), now))
    return out


def main():
    problems, exempt, frozen, checked = [], 0, 0, 0
    for dirpath, _, names in os.walk(PROMPTS):
        for name in sorted(names):
            if not name.endswith(".txt") and not name.endswith(".md"):
                continue
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, PROMPTS)
            text = open(path).read()
            if RECORDS.search(rel):
                exempt += 1
                continue
            if rel.startswith("compact" + os.sep):
                frozen += 1
                continue
            if S.read_sidecar(path) is not None:
                checked += 1
                problems += sidecar_problems(path, rel, text)
            elif S.read_stamp(text):
                checked += 1
                live = [(label, r, S.source_hash(os.path.join(ROOT, r))) for label, r in sources_named(text)]
                problems += S.verify(path, live)
            elif rel.startswith("frames" + os.sep):
                checked += 1
                problems += frame_problems(rel, path, text)
            elif rel.startswith("redraw" + os.sep):
                checked += 1
                problems += frame_problems(rel, path, text, require_weapon=False)
            else:
                problems.append("%s: no sidecar and no header, so whoever holds it cannot tell which text it is" % rel)
    for p in problems:
        print("FAIL " + p)
    print("\n%d prompts checked, %d problems" % (checked, len(problems)))
    print("%d records exempt (as_drawn copies, the side form that was sent, the hand-written sample prompts, "
          "the README)" % exempt)
    print("%d compact files frozen by the composer limit refusal, reported and not failed" % frozen)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
