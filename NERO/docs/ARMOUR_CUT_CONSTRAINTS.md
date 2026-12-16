# Cutting a painted set out of one figure: what is settled, and what cannot be built

Written 2026-12-16, the night the first single full-figure draw was made and cut. Read this before
building anything that fits a cut piece to the rig.

## Settled: a painted body is not the rig's body, so the pose has to be right in the paint

Draw 01 of the Shadow Hunter tier-1 set (`NERO/raws/armor/shadow_hunter/t1/set_t1_master_draw01.png`,
1152x2048) is a good painted full side view. Put on the rig frame by one crown-to-sole scale, its
silhouette against `NERO/base/body/nero_body_base_side_v01.png` gives an IoU of 0.594, and it runs 20
to 70 px wide of the body from the shoulder to the shin. At the same pinned height the painted thigh
is 1.66 times the rig thigh's width. That is a different build in a different pose, not one body at
the wrong scale, and no alignment closes it without distorting the painting.

Two alignments were tried on that draw and both are recorded with their sheets
(`NERO/manifests/armor_set_align_experiment_2026-12-16.json`):

- **per-limb row stretch** (`cut_painted_set.py --align per-limb`): each slot's painted span laid
  onto the rig limb's span row by row. It shears. The thigh's rows compress by about a third, the
  boots smear, the plate flattens into a band.
- **per-slot affine** (`--align slot-affine`): one scale per axis per slot, the painted limb's box
  onto the rig limb's box. It cannot be produced for 8 of 11 slots, because the painted traces are
  merged with another body part on 49 to 86 per cent of their rows.

So the pose and the separability have to be in the draw. The prompt that asks for them is
`NERO/prompts/forms/armor_set_full_figure_v02.txt` (revision 3): head up, far leg stepped back and
out with background between the legs, far arm hanging away from the torso with background between
it and the body, waist wrap ending at the top of the thigh with no skirt.

## Constraint: the tracer cannot tell near from far, so no automatic per-slot fit can be built on it

`piece_geometry_read.trace_limb` follows one connected object from the rig's pivot, row by row, by
overlap. In a painted figure the near and far limbs of the same pair are that one object, so the
traces come back identical: on draw 01, `thigh_near` and `thigh_far` returned the same rows, the same
width ratio and the same centre offset, and so did the two shins, the two boots and the two head
slots. Any per-slot map built from those traces is fitting a slot to a limb it may not be the slot
for, and it will look plausible while being wrong.

A per-slot fit therefore needs **hand-placed correspondences**, one set per slot, in the shape
`NERO/tools/manual_drift.py` already uses for its five landmarks, with the overlay kept beside the
numbers. Do not build it on the trace, and do not read a per-slot residual out of a map that was
constructed to zero that residual: a span-based residual after a span-based map is zero by
construction and is not evidence.

## Constraint: the geometry read cannot fail on a cut row

`piece_geometry_read` measures a slot's own component mask against the body. A cut piece keeps that
mask unchanged, so the read returns the same answer whatever the painting did inside it. On a cut
row it is a structural check that the slot still sits on its limb, and it is recorded, not counted as
a pass. What judges the painting is the eye on the sheet plus the style checks in
`NERO/manifests/armor_set_style_checks.json`.

## Constraint: a ground that is not white needs its own key

The set brief asks for a flat neutral mid-dark grey ground, and `matte_sheet.matte` keys near-white
only. On the first run it keyed nothing, the whole canvas read as figure, the crown landed on row 0
and the cut was scaled wrong. `cut_painted_set.load_figure` now reads the ground colour off the
frame's own border and keys everything further than 12 levels from it, keeping the largest connected
component. The white-ground path is unchanged and still reproduces the 2026-12-12 draw 03 dry run.
