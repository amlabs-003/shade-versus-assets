# Character block, NERO Base Form

The character every weapon family is drawn on. Written from the Base Form in
`NERO/tools/nero_data.py` (`FORMS[0]`), from the canonical image
`NERO/reference/character/canonical_base_form.png`, and from the measurements recorded in
`NERO/docs/character_drift_baseline.json`.

Why this file exists: on 2026-12-09 the same nine-line identity paragraph produced three different
builds across three block tests, 145747, 198932 and 142223 px of figure. A paragraph of adjectives
cannot pin a character. This block is written the way the weapon blocks are: everything that matters
is countable or measurable, and everything that matters is said more than once, once in the identity
paragraph and again in the identity lock.

## Canonical image

`NERO/reference/character/canonical_base_form.png`. It is a cutout of the character region, head and
pauldrons, taken from the approved `war_hammer` master with the weapon out of frame. It is the file to
attach to an anchor draw. It is not the armour showcase renders in `NERO/reference/armor/`: those are
the five alternative armour sets, not this character.

## The block

Identity paragraph:

> Character identity, fixed by the canonical reference: a bare head, no hood, no helm, no horn, no
> visor and no mask, with the face in deep shadow under the fringe and no readable features, no eyes, no
> mouth, no jaw line; spiky black hair with a violet underlayer along the fringe and the outer spikes,
> reading as spikes in silhouette and never as a smooth cap; three layered plates on each shoulder, each
> pauldron carrying three long spikes with the outermost pointing away from the body, the right shoulder
> carrying the larger pauldron; matte black plate carrying thin gold fracture lines in a web across the
> chest, the pauldrons and the greaves, and the gold belongs to the armour and never to the weapon; a
> high dark collar with a red inner lining on the near side and a violet inner lining on the far side;
> black plated gauntlets with fingers segmented in plate and no bare skin anywhere; a ragged waist wrap
> and a torn skirt whose tears read as tears and not as a hem; red rim light on the near side and violet
> rim light on the far side, and no other light on the figure.

Build, as ratios of body height, measured on the canonical image:

> body height 1.000; head width 0.134; head height 0.175; waist span 0.422; leg length 0.811. The
> figure keeps those ratios within 12 percent in every drawing. A drawing outside them is a different
> build, not a different pose.

Identity lock, repeated wherever the other rules that matter are repeated:

> CHARACTER IDENTITY LOCK. It is the same character in every family and every row: a bare head with the
> face in shadow and no readable features, spiky black hair with a violet underlayer, three layered
> plates and three long spikes on each pauldron, matte black plate with thin gold fracture lines, black
> plated gauntlets with no bare skin, a torn skirt, red rim light near and violet rim light far. The
> build is fixed by the ratios above. Never a helm, a hood, a horn, a visor, a mask, a visible face, a
> bare hand, a second character, a different build, or gold on the weapon.

## What may not change, and what may

- Hair, head, pauldron count and spike count, gauntlet plating, skirt tears, rim light colours: fixed.
- Pose, framing, which hand holds what: free, and every family differs.
- The armour sets in `NERO/reference/armor/` are alternative looks for the same character, not this
  block. A family drawn in another set is a decision for main, not a drift.

## How it is checked

`NERO/tools/character_drift.py` measures head width, head height, waist span and leg length as ratios of
body height on any drawn frame and compares them to `NERO/docs/character_drift_baseline.json`. Its
history file records every run, starting with the three block tests that motivated it.

## The full-body canonical, attempted and not produced

Main asked for a full-body canonical derived by masking the weapon out with `band_motion.body_mask`.
Attempted on 2026-12-09 on five approved masters and it does not work with this instrument: the mask
removed 0.9 % of the opaque pixels on war_hammer, 0.7 % on shadow_blade, 1.2 % on doom_axe, 1.5 % on
twin_fangs and 0.9 % on the first soul_reaper block test, and the rendered result still shows the whole
weapon, hammer head and haft included. That is the same weapon-finder defect recorded for the finish
gate: on this art the weapon is fused into the body, so a component-based finder returns fragments
rather than the weapon.

So the crop, `canonical_base_form.png`, is the canonical character image for now, as the fallback main
named. A full-body canonical needs a weapon mask someone stands behind, drawn by hand on one approved
master, not a finder's pick; that is its own piece of work.
