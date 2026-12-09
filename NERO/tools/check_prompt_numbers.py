#!/usr/bin/env python3
"""Fail if a frame prompt's numbers disagree with what limb_spec computes for that frame, or if a
compact prompt disagrees with the full prompt it is built from.

A prompt file is generated text, and generated text can fall out of step with the module that
generates it: a spec change that is committed without the files being rebuilt leaves every lane
drawing from numbers nobody is checking any more. This compares the numbers parsed out of each file
against frame_spec at the current commit, and the spec hash stamped into the file against the module's
own fingerprint, and exits non-zero on any mismatch, so a spec change that the text does not follow
cannot pass.

The compact set is a build artefact of the full prompts, so it gets the second half of the check: a
compact file whose numbers differ from its full prompt was not rebuilt, and a lane that pastes from it
draws from numbers nothing else is checking. Two copies of a prompt that can disagree is the same
failure as a spec and a prompt that disagree, one level up. It cost two commits of confusion on
2026-12-08 before it was closed.

Run from the repo root:  python3 NERO/tools/check_prompt_numbers.py
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import limb_spec as L
import nero_data as D
import build_prompts_compact as BC

FRAMES_DIR = os.path.join(N, "prompts", "frames")
COMPACT_DIR = os.path.join(N, "prompts", "compact", "frames")
ANIM_FRAMES = {a[0]: a[1] for a in D.ANIMATIONS}
# families whose prompt text is written by build_prompts.py and carries the spec's own weapon head
BUILDER_FAMILIES = {"doom_axe", "war_hammer", "war_claws", "twinblade", "void_spear"}
# shadow_blade and twin_fangs are not in it: their generator derives the hand and the blade head
# from the joints and the reach, so those values are checked by check_derived against the
# generator itself rather than against frame_spec's direct numbers. Every other family that has
# prompts in prompts/frames is compared here, because a family missing from this set has its
# hand and head skipped, which is a green result for a number nobody measured.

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
    """(frames checked, mismatches, skipped) for every frame prompt on disk.

    An empty mismatch list means every file matches its family's limb_spec stamp. `skipped` holds the
    files that could not be checked at all, which is not the same as checked and passing: a caller that
    reports only the first two numbers is reporting a population it has not named.

    Three values, and the arity is part of the contract. A caller that unpacks two raises rather than
    measuring a smaller set than it thinks: master_check.py and build_prompts.py both unpack all three
    and both refuse to continue if the shape changes.
    """
    skipped = []
    bad = []
    checked = 0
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
            want_hash = L.fingerprint(fam)
            stamp = re.search(r"Limb spec ([0-9a-f]{12,40})", text)
            if not stamp:
                bad.append((fam, fn, "spec hash", "absent", want_hash))
            elif stamp.group(1) != want_hash:
                bad.append((fam, fn, "spec hash", stamp.group(1), want_hash))
            line = next((l for l in text.splitlines() if l.startswith("LIMB SPEC")), None)
            if line is None:
                bad.append((fam, fn, "LIMB SPEC", "missing", ""))
                continue
            try:
                spec = L.frame_spec(anim, frames, fam, idx - 1)
            except KeyError as e:
                # one family with no entry in the data tables must not take down the whole run,
                # and its skips must not be counted as mismatches: a skip is not a defect.
                skipped.append((fam, fn, str(e)))
                continue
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

    return checked, bad, skipped


def check_compact():
    """(compact files checked, mismatches) against the full prompt each one is built from.

    Both sides are read off disk, so this catches a stale rebuild, a hand-edited compact file and a
    compact file whose full prompt has gone, without trusting the generator to agree with itself.
    """
    bad = []
    checked = 0
    if not os.path.isdir(COMPACT_DIR):
        return checked, bad
    for fam in sorted(os.listdir(COMPACT_DIR)):
        d = os.path.join(COMPACT_DIR, fam)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".txt"):
                continue
            full_path = os.path.join(FRAMES_DIR, fam, fn)
            comp_path = os.path.join(d, fn)
            if not os.path.exists(full_path):
                bad.append((fam, fn, "orphan", "compact file has no full prompt", ""))
                continue
            full_line = next((l for l in open(full_path).read().splitlines()
                              if l.startswith("LIMB SPEC")), None)
            comp_line = next((l for l in open(comp_path).read().splitlines()
                              if l.startswith("Limb ")), None)
            if full_line is None or comp_line is None:
                bad.append((fam, fn, "line",
                            "no LIMB SPEC" if full_line is None else "no Limb line", ""))
                continue
            a = BC._parse_full(full_line)
            b = BC._parse_compact(comp_line)
            checked += 1
            diff = {k: (a.get(k), b.get(k)) for k in b if a.get(k) != b.get(k)}
            if diff:
                bad.append((fam, fn, "numbers", "compact vs full", str(diff)))
    return checked, bad


# Families whose prompt text is written by the weapons lane's own generator. Their gripping hand
# and blade head are not in limb_spec: the generator derives them from the joints. The patterns
# below read what the file states for them, and check_derived re-derives it from the file's own
# joints with the generator's own function.
DERIVED_FAMILIES = ("shadow_blade", "twin_fangs")
DERIVED_RE = {
    "shadow_blade": re.compile(
        r"sword head at x=(-?\d+) px from the body centre line, y=(-?\d+) px above the ground line, "
        r"the gripping hand at x=(-?\d+) y=(-?\d+)"),
    "twin_fangs": re.compile(
        r"right-hand blade head at x=(-?\d+) px from the body centre line, y=(-?\d+) px above the "
        r"ground line, the gripping hand at x=(-?\d+) y=(-?\d+)"),
}
LEFT_RE = re.compile(
    r"left-hand blade head at x=(-?\d+) y=(-?\d+) above the ground line, carried by the other hand "
    r"at x=(-?\d+) y=(-?\d+)")
JOINT_RES = {
    "sh": r"shoulder \+(-?\d+\.?\d*) raised forward",
    "el": r"elbow (-?\d+\.?\d*) flexed",
    "fsh": r"(?:far arm|left arm|left hand): shoulder \+(-?\d+\.?\d*)",
    "fel": r"(?:far arm|left arm|left hand): shoulder \+[-\d.]+, ?elbow (-?\d+\.?\d*)",
}


def _num(pat, line):
    m = re.search(pat, line)
    return float(m.group(1)) if m else None


def check_derived():
    """(frames checked, mismatches) for the numbers the weapons lane derives instead of reading.

    The gripping hand and the blade head are not in limb_spec: build_weapon_frame_prompts derives
    them from the joints, and the row-wide fit is part of that derivation. So a prompt could carry a
    head that clipped the canvas while every compared joint still matched, which is exactly how the
    blade head went unchecked. This re-derives a row from the joints parsed out of its own files,
    with the generator's own function, and compares the result to what the file states. Two fault
    injections that changed the stated hand and head did nothing before this existed.
    """
    lane_tools = os.path.join(N, "weapons", "shadow_blade", "tools")
    if lane_tools not in sys.path:
        sys.path.insert(0, lane_tools)
    try:
        import build_weapon_frame_prompts as G
    except Exception as exc:
        # The generator is the other lane's, and it is the only thing that can re-derive these
        # numbers. A traceback here would land after the rest of the report and take the exit code
        # with it; a silent skip would let the check pass without running. So it is a named failure.
        return 0, [("derived", "-", "cannot run", f"import failed from {os.path.relpath(lane_tools)}",
                    f"{type(exc).__name__}: {exc}")]

    bad = []
    checked = 0
    nomatch = 0
    for fam in DERIVED_FAMILIES:
        d = os.path.join(FRAMES_DIR, fam)
        if not os.path.isdir(d):
            continue
        for anim, frames in ANIM_FRAMES.items():
            joints, stated = [], []
            complete = True
            for idx in range(1, frames + 1):
                fn = f"{anim}_f{idx:02d}.txt"
                path = os.path.join(d, fn)
                if not os.path.exists(path):
                    complete = False
                    break
                line = next((l for l in open(path).read().splitlines()
                             if l.startswith("LIMB SPEC")), None)
                if line is None:
                    bad.append((fam, fn, "LIMB SPEC", "missing", ""))
                    complete = False
                    break
                m = DERIVED_RE[fam].search(line)
                if not m:
                    # a pattern that matches nothing is a broken instrument, not a row of mismatches:
                    # 640 "absent" lines read as 640 findings when the truth is that the check never
                    # ran. Count them and report once, with the phrasing the pattern expects.
                    nomatch += 1
                    complete = False
                    break
                j = {k: _num(p, line) for k, p in JOINT_RES.items()}
                if any(v is None for v in j.values()):
                    bad.append((fam, fn, "joints", "absent", "cannot re-derive without them"))
                    complete = False
                    break
                joints.append(j)
                entry = {"head_r": (int(m.group(1)), int(m.group(2))),
                         "hand_r": (int(m.group(3)), int(m.group(4)))}
                if fam == "twin_fangs":
                    ml = LEFT_RE.search(line)
                    if not ml:
                        bad.append((fam, fn, "left hand and head", "absent", ""))
                        complete = False
                        break
                    entry["head_l"] = (int(ml.group(1)), int(ml.group(2)))
                    entry["hand_l"] = (int(ml.group(3)), int(ml.group(4)))
                stated.append(entry)
            if not complete:
                continue
            geom = G.family_row(fam, joints, anim)
            for idx, (want, got) in enumerate(zip(stated, geom), start=1):
                fn = f"{anim}_f{idx:02d}.txt"
                checked += 1
                for key in ("hand_r", "head_r", "hand_l", "head_l"):
                    if key in want and want[key] != got[key]:
                        bad.append((fam, fn, key, want[key], got[key]))
            # a row whose derived head never moves is a still dressed as an animation, and reading
            # the shared spec never saw it: three rows passed the old check that way
            pts = [g["head_r"] for g in geom]
            travel = sum(abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in zip(pts, pts[1:]))
            if len(set(pts)) == 1 or travel < 12:
                bad.append((fam, f"{anim} (row)", "head travel", travel,
                            "the row's derived blade head does not move"))
    if nomatch:
        bad.append(("derived", "(pattern)", "DERIVED_RE",
                    "%d row(s) unparsed" % nomatch,
                    "the LIMB SPEC line no longer carries the phrasing DERIVED_RE expects for this family, "
                    "so the hand and the head were not checked at all; fix the pattern, do not read this as "
                    "a pass"))
    return checked, bad


def family_counts():
    """How many frame prompts each family has on disk, so the per-family line has a denominator."""
    out = {}
    for fam in sorted(os.listdir(FRAMES_DIR)):
        d = os.path.join(FRAMES_DIR, fam)
        if os.path.isdir(d):
            out[fam] = sum(1 for fn in os.listdir(d)
                           if re.match(r"[A-Z_0-9]+_f\d\d\.txt$", fn))
    return out


if __name__ == "__main__":
    checked, bad, skipped = check_all()
    stamps = {f: L.fingerprint(f) for f in sorted(os.listdir(FRAMES_DIR))
              if os.path.isdir(os.path.join(FRAMES_DIR, f))}
    print(f"frame prompts checked: {checked} against per-family limb_spec stamps "
          f"({len(set(stamps.values()))} distinct across {len(stamps)} families)")
    print(f"mismatches: {len(bad)}")
    print(f"skipped: {len(skipped)}"
          + (f" ({sorted({s[0] for s in skipped})} have no entry in the tables; their prompts are NOT checked)"
             if skipped else ""))
    # One line per family, printed whether or not anything is wrong: the stamp each family's files
    # are held to, whether that stamp comes from a stance entry or from the module alone, and the
    # count checked. A total of zero is only worth as much as the denominators behind it.
    per_fam = {}
    for fam, fn, key, found, want in bad:
        per_fam[fam] = per_fam.get(fam, 0) + 1
    for fam, n in family_counts().items():
        own = "stance entry" if L.has_stance(fam) else "no stance entry, module hash only"
        print(f"  {fam:14s} {n:3d} prompts  stamp {stamps[fam]}  {own}  "
              f"mismatches {per_fam.get(fam, 0)}")
    for row in bad[:40]:
        print("  ", row[0], row[1], row[2], "file", row[3], "spec", row[4])
    compact_checked, compact_bad = check_compact()
    print(f"compact prompts checked: {compact_checked}")
    print(f"compact mismatches: {len(compact_bad)}")
    for row in compact_bad[:40]:
        print("  ", row[0], row[1], row[2], row[3], row[4])
    derived_checked, derived_bad = check_derived()
    print(f"derived hand and blade head checked: {derived_checked}")
    print(f"derived mismatches: {len(derived_bad)}")
    for row in derived_bad[:40]:
        print("  ", row[0], row[1], row[2], "file", row[3], "derived", row[4])
    # Containment is not a number in a prompt, so the stamp check cannot see it: one line per family,
    # naming how the hands were measured against the weapon or why they could not be. A family that is
    # neither measured nor exempted by name is a hole in the gate, not a pass.
    for line in L.containment_report():
        print("containment: " + line)
    sys.exit(1 if (bad or compact_bad or derived_bad) else 0)
