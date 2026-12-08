#!/usr/bin/env python3
"""Write the VOID_SPEAR redraw prompts for BLOCK, HIT and JUMP. Writes text only; draws nothing.

These three rows are the redraw list: BLOCK and HIT fail their own animation class on motion and all
three have no published raws, so their clipped cells cannot be repaired by pasting again.

The words come from the brief and from band_motion.CLASS_RULES, never from the delivered sheets,
because the sheets are the defect these prompts replace. The per-frame numbers come from
limb_spec.frame_spec, exactly as the delivered rows did, so a frame still says what body to draw.

Output goes to NERO/prompts/frames/void_spear_redraw/ and never over the delivered rows' prompts,
which are the record of what drew the defect.

Run:  python3 NERO/tools/build_void_spear_redraw_prompts.py
"""
import json
import os
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import limb_spec
import nero_data as D
import build_void_spear_prompts as BASE

FAMILY = "void_spear"
MANIFEST = os.path.join(N, "manifests", "redraw_void_spear.json")


def main():
    if not limb_spec.has_stance(FAMILY):
        raise SystemExit(f"{FAMILY} has no recorded stance, so it has no numbers to write prompts from.")
    spec = json.load(open(MANIFEST))
    fam = next(f for f in D.WEAPONS if f["id"] == FAMILY)
    stamp = limb_spec.fingerprint(FAMILY)
    out_dir = os.path.join(N, "prompts", "frames", "void_spear_redraw")
    os.makedirs(out_dir, exist_ok=True)
    written = []
    for anim, row in spec["rows"].items():
        frames = row["frames"]
        phases = row["phases"]
        if len(phases) != frames:
            raise SystemExit(f"{anim}: {len(phases)} phase words for {frames} frames")
        for i in range(frames):
            s = limb_spec.frame_spec(anim, frames, FAMILY, i)
            limb = limb_spec.limb_line(s, i, frames, family=FAMILY, anim=anim)
            text = f"""NERO gameplay frame, one pose only: {fam['name']} {anim}, frame {i + 1} of {frames}
Limb spec {stamp} (NERO/tools/limb_spec.py). A prompt whose hash is not the current
spec is stale: rebuild it rather than drawing from it.
This prompt belongs to the REDRAW of {anim}: it replaces a delivered row that fails, and the delivered
sheet is not a reference for this pose.

A single 2D fighting-game sprite frame. One figure, one pose, no sheet layout, no strip, no second
pose anywhere in the image, no border or frame lines. Strict 2D side view, character facing RIGHT,
full body from head to feet.

Animation context for {anim}: {row['context']}

WHAT THE MOTION MUST DO, from the animation class ({row['class']}): {row['class_requirement']}
The row is judged on that requirement once it is drawn. The frame itself is drawn from the numbers
below, which are the spec's, not a restatement of the requirement.

POSE: {phases[i]}.
{limb}
THE POSE COMES FROM THE LIMB SPEC NUMBERS, NOT FROM A MOOD WORD. If the generated body does not
match the shoulder, elbow, wrist, hip, knee, foot and weapon head values above, the frame is wrong
even if it looks good. Every frame in this row carries different numbers, so a row generated from
these prompts animates instead of repeating one pose.

Weapon: the {fam['name']}, {fam['construction']}. Grip: {fam['hands']}-handed, {fam['grip']}.
The weapon's own glow is {BASE.GLOW}; it is the family's colour and never the same colour as the
far-side rim light.
The weapon stays gripped in the hands in this frame: it never detaches, never floats free, never
lies on the ground, is never left standing beside him, and there is only one weapon in the image.
Reach is {fam['reach_px']} px, mass {fam['mass']}, balance {fam['balance']}; the pose must show that
weight and leverage, not a generic sword swing.

{BASE.IDENTITY}

Framing: figure height {spec['figure_height_px']} px on the 1024 canvas, feet on the ground line at y=968,
centred on x=512, the whole weapon inside the frame with margin.

{BASE.STUDIO}

{BASE.CANVAS}"""
            p = os.path.join(out_dir, f"{anim}_f{i + 1:02d}.txt")
            with open(p, "w") as fh:
                fh.write(textwrap.dedent(text).strip() + "\n")
            written.append(p)
    print(f"{FAMILY}: {len(written)} redraw prompts written to {os.path.relpath(out_dir, ROOT)}, stamped {stamp}")


if __name__ == "__main__":
    main()
