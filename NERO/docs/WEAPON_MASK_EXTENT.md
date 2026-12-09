# The weapon-mask extent check

The measure that says whether the weapon is the same weapon, at the same size, from one frame
and one row to the next. Written down because whatever route replaces independent frame drawing
has to be gated by it, and because the drawing route that failed on 10 December 2026 failed here
before it failed anywhere else.

Tool: `NERO/tools/weapon_mask_scale_check.py`
Reference case: `NERO/manifests/weapon_mask_reference_case/`
Earlier scan: `NERO/manifests/weapon_mask_scale_scan_2026-12-09.json`

## Why the finder is load-bearing

`hand_locator.weapon_component` finds the weapon, and every band centroid, step, reversal and
alignment shift in the motion measure is computed on the body silhouette, which is the figure
minus that weapon. So the whole instrument rests on the finder returning the same weapon for the
same artwork at another scale. It does not always.

Three failures recorded in the tool's own docstring:

- One frame rendered at 0.998 and at 0.9994 returned a weapon of 24,355 px ending at row 475 and
  one of 30,880 px ending at row 751. That is the blade end against the whole shaft.
- On the frame where the lower shaft stayed in the body, the hips band centroid sat 7.8 px left
  of where it sat when the shaft was removed, on a derived hold whose own pixels move 0.6 px.
- On twin_fangs the finder returned one dagger at the frame's own scale and the other dagger at
  0.996: two masks with no pixel in common.

The flip is not monotone in scale. One frame swept 0.9960 to 1.0040 in steps of 0.0005 returned
the blade only at 0.9980 and at 1.0010 and the whole shaft at every other scale, so a finder
stable at one pair is not necessarily stable. Hence a sweep and not a pair.

## What the check gates, and what it only reports

Gated:

- the weapon component's own centroid, within 2 px of the frame's own component;
- the weapon component's own area, within 10 percent;
- the hips and legs band centroids on the body silhouette, within 2 px across the sweep. This is
  the quantity the instrument exists to protect, so it is a gate and not an observation.

Reported and not gated: the component's extent in artwork coordinates, its symmetric difference
against the reference, its overlap share with the reference, and the number of weapon components
the frame returns with their sizes.

Position and mass are gated rather than boundary so an antialiased blade tip entering and leaving
the mask under the double resample cannot move them, while every real failure moves them
enormously: a sibling dagger puts the centroid hundreds of pixels away, the blade end against the
whole shaft is 27 percent on area.

## The reference case

`NERO/manifests/weapon_mask_reference_case/` holds frames 1 and 2 of the derived void_spear IDLE
row: the same artwork at scale 0.9980 and at 0.999382 about the sole baseline row 968. Pinned at
finder revision 2ee60c68, with the alpha-weighted canonical grid:

| | frame 1 (0.9980) | frame 2 (0.999382) |
|---|---|---|
| weapon px | 56,929 | 56,583 |
| weapon rows | 108 to 763 | 107 to 763 |
| weapon cols | 505 to 1011 | 507 to 1010 |
| body box | 242, 109, 790, 968 | 241, 108, 790, 968 |
| hips centroid | 443.2 | 442.7 |
| legs centroid | 475.6 | 475.2 |
| head centroid | 727.5 | 728.4 |

The 0.5 px hips difference on a 0.14 percent scale change is the standard this case was built to
hold. It supersedes the pre-canonical masks recorded in f11f83f, where frame 1 read 24,355 px
ending at row 475, which was the blade end rather than the whole shaft.

How to reproduce:

    python3 NERO/tools/weapon_mask_scale_check.py \
      --frame NERO/manifests/weapon_mask_reference_case/frame1.png --sweep
    python3 NERO/tools/weapon_mask_scale_check.py \
      --frame NERO/manifests/weapon_mask_reference_case/frame1.png \
      --frame NERO/manifests/weapon_mask_reference_case/frame2.png --sweep
    python3 NERO/tools/weapon_mask_scale_check.py --sheet SHEET.png --frames N
    python3 NERO/tools/weapon_mask_scale_check.py --scan-raws --family void_spear

Exit code is 0 when every frame passed and 1 when any frame failed, so it can gate a build.

## The extent measure, which is the point of this record

The extent is the weapon component's bounding box in the frame the paste uses, in cell pixels at
the family scale. It is reported per frame and it is the one number that catches a weapon drawn
at the wrong size between rows, which the centroid and area gates cannot: a spear drawn twice as
long is still the spear, in the right place, with the right mass for its own drawing.

The judging pass on 10 December 2026 measured the void_spear spear at about 140 px in IDLE against
about 270 px in DEATH. That is a factor of 1.9 on the same weapon in the same family, and it is a
fail at any tolerance worth setting.

Proposed gate for the replacement route, since nothing in the repo enforces extent today:

1. Measure extent on the artwork that will ship, never on a rescaled or re-rendered copy. A
   measure taken through a second resample is the failure this whole file is about.
2. Per family, take the median extent over every frame of every row, and require each row's median
   within 10 percent of it.
3. Within a row, require each frame's extent within 5 percent of that row's median. A row where
   the weapon grows or shrinks across frames is a different animation problem, not a scale one,
   and it should read as a fail rather than as motion.
4. Report the extents per row beside the gate result, so a row that passes at 9 percent is visible
   and a row at 40 percent is unmistakable.

## State at b1a5cf9

The reference case does not reproduce against the current tree. Run at scales 0.9980 and 0.9994
it reports the reference component at 1,700 px and fails both frames, where the fixture pins
56,929 px on frame 1. Called directly on the first cell of each of the thirteen void_spear sheets,
`hand_locator` refused ATTACK_1 and SPECIAL_ATTACK with `weapon_lost_on_unmap` and returned
something that call could not read as a mask on the other eleven, and the tool's own `--sheet`
mode printed nothing in 80 seconds, so the per-row extent table has not been taken yet. The
direct call was mine and may not match how the tool calls the finder; what is certain is that the
pinned fixture fails today.

`hand_locator` belongs to the foundation lane, so this is recorded here rather than fixed here:
either the fixture needs re-pinning against the current finder or the finder has moved, and until
one of those is settled the centroid and area gates cannot be trusted on any row. The extent
measure is not exposed to that question in principle, because it is read off the mask that ships,
but its reference numbers in this file should be re-taken at the same time.
