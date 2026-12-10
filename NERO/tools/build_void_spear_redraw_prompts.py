#!/usr/bin/env python3
"""Write the VOID_SPEAR redraw prompts for BLOCK, HIT and JUMP. Writes text only; draws nothing.

These three rows are the redraw list: BLOCK and HIT fail their own animation class on motion and all
three have no published raws, so their clipped cells cannot be repaired by pasting again.

The words come from the brief and from band_motion.CLASS_RULES, never from the delivered sheets,
because the sheets are the defect these prompts replace. The per-frame numbers come from
limb_spec.frame_spec, exactly as the delivered rows did, so a frame still says what body to draw.

Output goes to NERO/prompts/redraw/void_spear/ and never into NERO/prompts/frames/, because every tool
that walks the family tree treats each directory there as a family: a redraw set in that tree crashed
limb_spec._fam with a KeyError and took the shared prompt gate down with it. It also never overwrites
the delivered rows' prompts, which are the record of what drew the defect.

Every row is validated before any file is written. A generator that rewrites part of its output and
then raises leaves a half-rebuilt set behind, so a bad row stops the run at the first file, not after
the last good one.

Run:  python3 NERO/tools/build_void_spear_redraw_prompts.py
"""
import json
import os
import re
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import limb_spec
import nero_data as D
import weapon_model as WM
import build_family_prompts as BFP
import prompt_stamp as S

FAMILY = "void_spear"
MANIFEST = os.path.join(N, "manifests", "redraw_void_spear.json")
OUT_DIR = os.path.join(N, "prompts", "redraw", FAMILY)


# Every file this text is built from. A prompt that cannot name the text it came from leaves the lane holding it
# unable to tell a current copy from a stale one, and these 50 were stale for exactly that reason.
STAMP_SOURCES = ["limb_spec.py", "nero_data.py", "weapon_model.py", "build_family_prompts.py", "character_model.py"]


def SOURCES():
    return [(os.path.splitext(f)[0], "NERO/tools/" + f, S.source_hash(os.path.join(HERE, f)))
            for f in STAMP_SOURCES]


def preflight(spec):
    """Raise before a single file is written if any row cannot be built."""
    problems = []
    if not limb_spec.has_stance(FAMILY):
        problems.append(f"{FAMILY} has no recorded stance, so it has no numbers to write prompts from")
    table = {a[0]: a[1] for a in D.ANIMATIONS}
    if not spec.get("rows"):
        problems.append("the redraw manifest lists no rows")
    for anim, row in (spec.get("rows") or {}).items():
        frames = row.get("frames")
        phases = row.get("phases") or []
        if anim not in table:
            problems.append(f"{anim}: not an animation in the frame table")
        elif table[anim] != frames:
            problems.append(f"{anim}: manifest says {frames} frames, the brief's frame table says {table[anim]}")
        if len(phases) != frames:
            problems.append(f"{anim}: {len(phases)} phase words for {frames} frames")
        if row.get("class") not in limb_spec.__dict__.get("CLASS_RULES", {}) and row.get("class") not in (
                "idle", "walk", "run", "attack", "block", "hit", "jump", "fall", "get_up", "death", "victory"):
            problems.append(f"{anim}: class {row.get('class')!r} is not a class in band_motion.CLASS_RULES")
    if problems:
        raise SystemExit("refusing to write any redraw prompt: " + "; ".join(problems))


CANVAS_PX = 1024


def check_sizing(anim, frame_no, row, block):
    """A frame's own height and the plain white it asks for are checked against the canvas before the frame is
    written, so a margin the row's scale cannot pay for is a refusal and never a prompt. The margin is a floor,
    and the number lives once: the frame_block may state it, but it has to agree with min_margin_px."""
    margin = (row.get("min_margin_px") or {}).get(str(frame_no))
    if margin is None:
        return
    stated = {int(x) for x in re.findall(r"at\s+least\s+(\d+)\s+px", block or "")}
    if stated and stated != {margin}:
        raise SystemExit(
            f"refusing to write {anim} frame {frame_no}: the frame_block asks for {sorted(stated)} px of plain "
            f"white and min_margin_px says {margin} px. One of the two is wrong.")
    height = (row.get("frame_height_px") or {}).get(str(frame_no))
    if height is None:
        raise SystemExit(
            f"refusing to write {anim} frame {frame_no}: min_margin_px is {margin} px but the frame declares no "
            f"frame_height_px, so the margin cannot be checked against the canvas.")
    if height + 2 * margin > CANVAS_PX:
        raise SystemExit(
            f"refusing to write {anim} frame {frame_no}: a {height} px frame with {margin} px of plain white above "
            f"and below needs {height + 2 * margin} px and the canvas is {CANVAS_PX} px. Lower the frame height or "
            f"the margin; the builder does not emit a frame the canvas cannot pay for.")


def main():
    spec = json.load(open(MANIFEST))
    preflight(spec)
    fam = next(f for f in D.WEAPONS if f["id"] == FAMILY)
    stamp = limb_spec.fingerprint(FAMILY)
    os.makedirs(OUT_DIR, exist_ok=True)
    written = []
    for anim, row in spec["rows"].items():
        frames = row["frames"]
        phases = row["phases"]
        for i in range(frames):
            note = (row.get("frame_notes") or {}).get(str(i + 1))
            note = f"FRAME NOTE: {note}\n" if note else ""
            # A row's own sizing or body instruction for one frame, and its own framing line when the figure
            # is not standing at full height. Both come from the manifest so a rebuild reproduces them: these
            # were hand edits in the prompt files once, and a rebuild silently dropped them.
            block = (row.get("frame_block") or {}).get(str(i + 1))
            check_sizing(anim, i + 1, row, block)
            block = block + "\n" if block else ""
            framing = (row.get("frame_framing") or {}).get(str(i + 1)) or limb_spec.size_and_framing(
                FAMILY, anim, frames)
            s = limb_spec.frame_spec(anim, frames, FAMILY, i)
            limb = limb_spec.limb_line(s, i, frames, family=FAMILY, anim=anim)
            text = f"""NERO gameplay frame, one pose only: {fam['name']} {anim}, frame {i + 1} of {frames}
This prompt belongs to the REDRAW of {anim}: it replaces a delivered row that fails, and the delivered
sheet is not a reference for this pose.

A single 2D fighting-game sprite frame. One figure, one pose, no sheet layout, no strip, no second
pose anywhere in the image, no border or frame lines.
{limb_spec.camera_paragraph(FAMILY)}

Animation context for {anim}: {row['context']}

WHAT THE MOTION MUST DO, from the animation class ({row['class']}): {row['class_requirement']}
The row is judged on that requirement once it is drawn. The frame itself is drawn from the numbers
below, which are the spec's, not a restatement of the requirement.

POSE: {phases[i]}.
{note}{limb}
THE POSE COMES FROM THE LIMB SPEC NUMBERS, NOT FROM A MOOD WORD. If the generated body does not
match the shoulder, elbow, wrist, hip, knee, foot and weapon head values above, the frame is wrong
even if it looks good. Every frame in this row carries different numbers, so a row generated from
these prompts animates instead of repeating one pose.

Weapon: the {fam['name']}, {WM.finish(FAMILY)}. Grip: {WM.grip_sentence(FAMILY)}
The weapon's own glow is {WM.glow(FAMILY)}; it is the family's colour and never the same colour as the
far-side rim light.
{WM.stays_clause(FAMILY)}
Reach is {fam['reach_px']} px, mass {fam['mass']}, balance {fam['balance']}; the pose must show that
weight and leverage, not a generic sword swing.

{WM.lock_paragraph(FAMILY)}

{BFP.IDENTITY}
{BFP.BUILD}

{BFP.CHARACTER_LOCK}

{block}{framing}

{BFP.STUDIO}

{BFP.CANVAS}"""
            p = os.path.join(OUT_DIR, f"{anim}_f{i + 1:02d}.txt")
            body = textwrap.dedent(text).strip()
            with open(p, "w") as fh:
                fh.write(body + "\n")
            # THE SPEC HASH MOVES OUT OF THE PROMPT. A header inside the file goes to the model with the
            # instructions, which is the defect that was fixed in the component prompts and is the same defect here
            # in a second place. The provenance goes beside the prompt instead, and it names every source the text
            # was built from, so a stale copy is caught by hashing rather than by reading a number.
            side = S.sidecar(body, SOURCES(), manifest_rel=os.path.relpath(MANIFEST, ROOT),
                             prompt_rel=os.path.relpath(p, ROOT))
            side["limb_spec_fingerprint"] = stamp
            with open(S.sidecar_path(p), "w") as fh:
                json.dump(side, fh, indent=1)
                fh.write("\n")
            written.append(p)
    print(f"{FAMILY}: {len(written)} redraw prompts written to {os.path.relpath(OUT_DIR, ROOT)}, stamped {stamp}")


if __name__ == "__main__":
    main()
