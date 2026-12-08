#!/usr/bin/env python3
"""Fail if a frame prompt's numbers disagree with what limb_spec computes for that frame.

A prompt file is generated text, and generated text can fall out of step with the module that
generates it: a spec change that is committed without the files being rebuilt leaves every lane
drawing from numbers nobody is checking any more. This compares the numbers parsed out of each file
against frame_spec at the current commit and exits non-zero on any mismatch, so a spec change that
the text does not follow cannot pass.

Run from the repo root:  python3 NERO/tools/check_prompt_numbers.py
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import limb_spec as L
import nero_data as D

FRAMES_DIR = os.path.join(N, "prompts", "frames")
ANIM_FRAMES = {a[0]: a[1] for a in D.ANIMATIONS}
# families whose prompt text is written by build_prompts.py and carries the spec's own weapon head
BUILDER_FAMILIES = {"doom_axe", "war_hammer", "war_claws", "twinblade"}

PATTERNS = [
    ("sh", r"shoulder \+(-?\d+\.?\d*) raised forward", float, 0.15),
    ("el", r"elbow (-?\d+\.?\d*) flexed", float, 0.15),
    ("fsh", r"(?:far arm|left arm|left hand): shoulder \+(-?\d+\.?\d*)", float, 0.15),
    ("fel", r"(?:far arm|left arm|left hand): shoulder \+[-\d.]+, ?elbow (-?\d+\.?\d*)", float, 0.15),
    ("hip", r"hip (-?\d+\.?\d*) flexed", float, 0.15),
    ("knee", r"knee (-?\d+\.?\d*) flexed", float, 0.15),
    ("head", r"head pitched ([+-]?\d+\.?\d*)", float, 0.15),
    ("ff", r"front foot (-?\d+) px", int, 0),
    ("fb", r"back foot (-?\d+) px", int, 0),
    ("haft", r"haft ([+-]?\d+\.?\d*) degrees", float, 0.15),
    ("lead_x", r"(?:gripping )?lead hand x=(-?\d+)", int, 0),
    ("lead_y", r"(?:gripping )?lead hand x=-?\d+ y=(-?\d+)", int, 0),
    ("wx", r"weapon head at x=(-?\d+) px", int, 0),
    ("wy", r"weapon head at x=-?\d+ px[^;]*?y=(-?\d+) px", int, 0),
]

def check_all():
    """(frames checked, mismatches). Empty mismatch list means every file matches the spec."""
    bad = []
    checked = 0
    want_hash = L.fingerprint()
    for fam in sorted(os.listdir(FRAMES_DIR)):
        d = os.path.join(FRAMES_DIR, fam)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            m = re.match(r"([A-Z_0-9]+)_f(\d\d)\.txt$", fn)
            if not m:
                continue
            anim, idx = m.group(1), int(m.group(2))
            if anim not in ANIM_FRAMES:
                bad.append((fam, fn, "animation", anim, "not in the frame table"))
                continue
            frames = ANIM_FRAMES[anim]
            if idx < 1 or idx > frames:
                bad.append((fam, fn, "frame", idx, f"row has {frames} frames"))
                continue
            text = open(os.path.join(d, fn)).read()
            stamp = re.search(r"Limb spec ([0-9a-f]{12,40})", text)
            if not stamp:
                bad.append((fam, fn, "spec hash", "absent", want_hash))
            elif stamp.group(1) != want_hash:
                bad.append((fam, fn, "spec hash", stamp.group(1), want_hash))
            line = next((l for l in text.splitlines() if l.startswith("LIMB SPEC")), None)
            if line is None:
                bad.append((fam, fn, "LIMB SPEC", "missing", ""))
                continue
            spec = L.frame_spec(anim, frames, fam, idx - 1)
            checked += 1
            for key, pat, cast, tol in PATTERNS:
                if key in ("wx", "wy") and fam not in BUILDER_FAMILIES:
                    continue          # the weapons lane derives its head from the hand and the reach
                if key in ("lead_x", "lead_y") and fam not in BUILDER_FAMILIES:
                    continue          # same: the weapons lane derives the hand from the arm angles
                mm = re.search(pat, line)
                if not mm:
                    if spec.get(key) is not None:
                        bad.append((fam, fn, key, "absent", spec.get(key)))
                    continue
                found = cast(mm.group(1))
                want = spec.get(key)
                if want is None:
                    continue
                if abs(found - want) > tol:
                    bad.append((fam, fn, key, found, want))

    return checked, bad


if __name__ == "__main__":
    checked, bad = check_all()
    print(f"frame prompts checked: {checked} against limb_spec {L.fingerprint()}")
    print(f"mismatches: {len(bad)}")
    for row in bad[:40]:
        print("  ", row[0], row[1], row[2], "file", row[3], "spec", row[4])
    sys.exit(1 if bad else 0)