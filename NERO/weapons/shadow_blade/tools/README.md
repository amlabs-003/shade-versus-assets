# Limb spec generator

SUPERSEDED, kept as history. These three modules do not produce the LIMB SPEC line in the 160 SHADOW
BLADE and TWIN FANGS frame prompts and did not produce the committed ones either: those come from
`NERO/tools/limb_spec.py`, which is the one derivation for every family, with the prompt text from
`NERO/tools/build_family_prompts.py`. This was the lane's own local copy of that derivation, written
before the shared one existed; `limbspec.py`, `rowspec.py` and `gen_prompts.py` are not run by any
builder any more.

The one thing here that is still live is `build_weapon_frame_prompts.py`, described below.

## Files

- `limbspec.py` - the derivation. One motion profile per animation (`prof`), one gain row per
  animation (`G`), one stance baseline per family (`BASE`), and `spec_line()` which renders the
  numbers for one frame. Also holds the duplicate check: every frame in a row must produce a
  different spec line, or the row is a dead animation before a single image is generated.
- `rowspec.py` - the pose sentence per frame, and the frame count per animation. The sentence is
  the intent; the numbers are the instruction.
- `gen_prompts.py` - writes the prompt files from the two above.
- `build_weapon_frame_prompts.py` - the reach fit for the two families, and the mirror. It derives
  each row's head positions from the joints and the row's carry, records the class, the factor and
  the reason in `NERO/manifests/drafts/<family>_<ANIM>.json`, then calls
  `NERO/tools/build_family_prompts.py` for the prompt files and copies them into
  `NERO/weapons/<family>/prompts/`. It writes no prompt text of its own: it used to, and its copies
  had drifted from the canonical sentences. The copy is a path for this lane, not a source; if the
  two disagree, `NERO/prompts/frames/` is right. Its last step runs
  `NERO/tools/check_prompt_numbers.py` and exits non-zero if any prompt's numbers or spec hash
  disagree with what the spec computes, the same gate `build_prompts.py` ends with for the other
  four families, so a rebuild of these two families cannot ship a number nobody checked.
- `family_row()` in that generator derives a row's gripping hand and blade head from the joints and
  the row's carry, and it feeds the carry drafts. It is not what the prompts state and it is not what
  the value check re-derives: the prompts and the check both go through `limb_spec.frame_spec`, and
  `check_derived()` compares the numbers parsed out of each file against that. A stated head that
  drifted from the spec fails the build instead of reaching the canvas.

## The model, in three layers

1. **Profile.** `prof(animation, p)` maps a normalised position in the row, p from 0 to 1, to a
   scalar in roughly -1 to 1: a sine cycle for locomotion, an asymmetric rise for a strike, a
   two-lobe curve for a two-hit combination, a ramp for a collapse. This is the motion, and it is
   the same shape whatever the weapon is.
2. **Gains.** One row per animation saying how far each channel moves: near shoulder, near elbow,
   near wrist height, far shoulder, far elbow, far wrist height, hip, knee, head pitch, foot
   stride, weapon head x, weapon head y. A heavy axe and a light dagger differ only here.
3. **Baseline and offset.** `BASE` is the family's neutral stance in degrees and px, and a small
   per-animation offset (`OFFS`) keeps two rows from sharing a baseline, so IDLE and BLOCK do not
   come out identical.

Everything is in degrees from the neutral joint, side view facing right, ground line y=968, body
centre line x=512. Weapon head travel is the difference between this frame's tip position and the
previous frame's, which is what makes a row read as motion rather than as a set of stills.

## Dual wield

`frame_values` computes the far hand from a phase-shifted profile (`p + 0.4`) when the family is a
pair. That is what stops two blades reading as one sword moved twice. Any paired weapon should do
the same, and the prompts should say the two hands carry different values in the same frame.

## Adopting it for another family

Set `BASE` for the family's stance and reach, set the gain rows to the weapon's mass and arc, and
leave the profiles alone. Then run the duplicate check before generating anything: if two frames
in a row render the same spec line, the row cannot animate.
