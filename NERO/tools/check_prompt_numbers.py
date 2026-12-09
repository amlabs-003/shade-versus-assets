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
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import limb_spec as L
import weapon_model as WM
import nero_data as D
import build_prompts_compact as BC

FRAMES_DIR = os.path.join(N, "prompts", "frames")
COMPACT_DIR = os.path.join(N, "prompts", "compact", "frames")

# The void register is the authority for which prompt sets are stale on purpose. A void row stays on
# disk so the correction can be audited against what was actually used, which means its spec stamp no
# longer matches the module and never will: that is the state the register records, not a defect. Read
# from the register itself rather than a list kept here, so a family voided later is picked up without
# this file being edited, and a family un-voided is checked again without anyone remembering to.
VOID_REGISTER = os.path.join(N, "manifests", "void_rows_2026-12-09.json")


def void_families():
    """{family: register entry} for prompt sets marked void, read from the void register.

    Empty dict when the register is absent, which is a different thing from nothing being void: the
    caller that prints void_note() prints nothing either way, so a missing register is checked for in
    the tests rather than assumed here.
    """
    if not os.path.exists(VOID_REGISTER):
        return {}
    reg = json.load(open(VOID_REGISTER, encoding="utf-8"))
    return {e["family"]: e for e in reg.get("void", []) if e.get("state") == "void"}


def void_note():
    """One line naming every prompt set left out because the register marks it void, or "" if none.

    An exclusion nobody states is indistinguishable from a family that was checked and passed, so every
    caller prints this beside its own verdict. It names the counts, the commit the text came from and
    the reason recorded in the register, so a reader can see what the verdict does not cover.
    """
    void = void_families()
    if not void:
        return ""
    parts = []
    for fam, e in sorted(void.items()):
        parts.append("%s (%s frame + %s compact prompts, text from %s, voided because: %s)"
                     % (fam, e.get("frame_prompts", "?"), e.get("compact_prompts", "?"),
                        e.get("text_commit", "?"), e.get("why", "no reason recorded in the register")))
        # A register entry that has already been rebuilt describes text that is no longer in the tree. The
        # exclusion still stands for the rows drawn from the old text, but a reader who is told only "void"
        # will take the current prompts for void ones, which is the record-lying-about-itself class.
        if e.get("prompts_rebuilt_in"):
            parts[-1] += ("; the prompts were rebuilt in %s, so the current text is not the void text and is "
                          "void only as the source of the rows drawn from it" % e["prompts_rebuilt_in"])
    return ("NOT CHECKED, void by manifests/void_rows_2026-12-09.json: " + "; ".join(parts))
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
    void = void_families()
    for fam in sorted(os.listdir(FRAMES_DIR)):
        d = os.path.join(FRAMES_DIR, fam)
        if not os.path.isdir(d):
            continue
        if fam in void:
            # stale by design and recorded as void: its stamp is expected to disagree, so counting it
            # as a mismatch would put a permanent red line on a gate people have to trust. Left out of
            # both the checked and the bad counts, and named by void_note() at every call site.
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
                if key == "haft" and not WM.has_haft(fam):
                    continue          # a hand-mounted weapon has no haft angle, and demanding one is how
                                      # the prompt came to describe a haft the family does not own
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
    void = void_families()
    for fam in sorted(os.listdir(COMPACT_DIR)):
        d = os.path.join(COMPACT_DIR, fam)
        if not os.path.isdir(d):
            continue
        if fam in void:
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
            if not WM.has_haft(fam):
                # a hand-mounted weapon has no haft angle in either file, so its absence on both sides is
                # not a mismatch; the numbers that do exist still have to agree
                a.pop("haft", None)
                b.pop("haft", None)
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
    """(frames checked, mismatches) for the numbers the prompt writer derives instead of reading.

    The writer of these prompts is NERO/tools/limb_spec.py: frame_spec(anim, frames, family, i) takes
    the row's own drive curve and returns the gripping-hand position, the blade head and the joints
    for one frame. This re-derives the same frame with that same function and compares it to what the
    file states, so a prompt that drifted from the writer (a hand-edited file, a prompt built before a
    spec change) is caught. frame_spec is 0-based: file frame N is frame_spec(..., N-1).

    Coordinate space, for both the stated values and frame_spec's: x in pixels from the body centre
    line, positive toward the facing side; y in pixels above the ground line; joints in degrees from
    the neutral joint.

    It used to re-derive with the weapons lane's build_weapon_frame_prompts.family_row, which is a
    second implementation that no longer writes these prompts. On shadow_blade IDLE frame 1 it
    returns hand (84, 750) and head (457, 254) against the file's (283, 623) and (264, 690), and it
    disagreed on all 160 frames of the two derived families: a check against a writer that is not
    the writer reports two implementations disagreeing, not a fault in a row.
    """
    import limb_spec as L

    lead_re = re.compile(r"lead hand x=(-?\d+) y=(-?\d+)")
    head_re = re.compile(r"weapon head at x=(-?\d+) px from the body centre line, "
                         r"y=(-?\d+) px above the ground line")
    bad = []
    checked = 0
    unparsed = 0
    for fam in DERIVED_FAMILIES:
        d = os.path.join(FRAMES_DIR, fam)
        if not os.path.isdir(d):
            continue
        for anim, frames in ANIM_FRAMES.items():
            heads = []
            for idx in range(1, frames + 1):
                fn = f"{anim}_f{idx:02d}.txt"
                path = os.path.join(d, fn)
                if not os.path.exists(path):
                    bad.append((fam, fn, "file", "missing", ""))
                    continue
                line = next((l for l in open(path).read().splitlines()
                             if l.startswith("LIMB SPEC")), None)
                if line is None:
                    bad.append((fam, fn, "LIMB SPEC", "missing", ""))
                    continue
                ml, mh = lead_re.search(line), head_re.search(line)
                j = {k: _num(p, line) for k, p in JOINT_RES.items()}
                if not ml or not mh or any(v is None for v in j.values()):
                    unparsed += 1
                    continue
                try:
                    spec = L.frame_spec(anim, frames, fam, idx - 1)
                except Exception as exc:
                    bad.append((fam, fn, "frame_spec", "raised", f"{type(exc).__name__}: {exc}"))
                    continue
                checked += 1
                stated = {"lead_x": int(ml.group(1)), "lead_y": int(ml.group(2)),
                          "wx": int(mh.group(1)), "wy": int(mh.group(2))}
                derived = {k: int(round(spec[k])) for k in stated}
                for key in stated:
                    if stated[key] != derived[key]:
                        bad.append((fam, fn, key, stated[key], derived[key]))
                for key in ("sh", "el", "fsh", "fel"):
                    if abs(float(spec[key]) - j[key]) > 0.05:
                        bad.append((fam, fn, key, j[key], round(float(spec[key]), 2)))
                heads.append(derived["wx"])
            # a row whose derived head never moves is a still dressed as an animation, and reading the
            # shared spec never saw it: three rows passed the old check that way
            if len(heads) > 1:
                travel = sum(abs(b - a) for a, b in zip(heads, heads[1:]))
                if len(set(heads)) == 1 or travel < 12:
                    bad.append((fam, f"{anim} (row)", "head travel", travel,
                                "the row's derived blade head does not move"))
    if unparsed:
        bad.append(("derived", "(pattern)", "LIMB SPEC line",
                    "%d frame(s) unparsed" % unparsed,
                    "the line no longer carries the hand and head phrasing this check reads, so those "
                    "frames were not checked at all; fix the pattern, do not read this as a pass"))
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
    _void = void_families()
    if _void:
        print(void_note())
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
        if fam in _void:
            print(f"  {fam:14s} {n:3d} prompts  VOID, not held to a stamp and not counted above")
            continue
        own = "stance entry" if L.has_stance(fam) else "no stance entry, module hash only"
        print(f"  {fam:14s} {n:3d} prompts  stamp {stamps[fam]}  {own}  "
              f"mismatches {per_fam.get(fam, 0)}")
    for row in bad[:40]:
        print("  ", row[0], row[1], row[2], "file", row[3], "spec", row[4])
    compact_checked, compact_bad = check_compact()
    print(f"compact prompts checked: {compact_checked}")
    if compact_checked == 0:
        # zero is only a pass if there is nothing to check. Here the only compact files on disk belong to
        # the void family, so this line says which state it is instead of printing a clean 0.
        print("  no non-void compact prompt exists on disk yet: the only compact set is the void twinblade "
              "one, so 0 checked is an empty population and not a pass")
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
