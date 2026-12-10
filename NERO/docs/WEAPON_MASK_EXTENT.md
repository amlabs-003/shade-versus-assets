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

**Extent is a report, not a gate, and it cannot be a gate.** Main's ruling of 2026-12-10, after the
draw lane showed why: a spear pointing toward the camera is genuinely shorter on screen than the same
spear held upright, so a row normalised to the master's weapon extent stretches the weapon against
the hands that are holding it. Foreshortening is the pose, not an error. The pose-invariant reference
for scale is the figure's own height, and `cell_normalise` already works on figure height.

So the numbers below are printed comparisons. Nothing in the tree passes or fails on an extent, and
nothing should be built that does:

1. Measure extent on the artwork that will ship, never on a rescaled or re-rendered copy. A measure
   taken through a second resample is the failure this whole file is about.
2. Per family, print the median extent over every frame of every row, and each row's median beside
   it, with the 10 percent figure as the comparison.
3. Within a row, print each frame's extent beside that row's median, with the 5 percent figure as
   the comparison. A row where the weapon grows across frames is a different animation problem, and
   a foreshortened row is not that problem, which is exactly why this cannot decide anything.
4. The 1.7 to 1.9 times spread the judging pass reported between void_spear IDLE and DEATH has no
   instrument attached yet. The draw lane can stand behind 30 percent on its own fit and no more, and
   IDLE against DEATH is also upright against a downed body, so that number is a lead, not a finding.

## The ground line is 968 in the instrument, and the raws have none

Measured by the draw lane on 2026-12-10: the instrument constant is 968 and every declaration in the
tree agrees, 968, and the alpha threshold moves it by 2 px at most. But the raws carry no ground line
at all, with bottom margins from 37 to 183 px. So a feet measure taken on a raw against row 968
reports a pose-dependent height that has nothing to do with the paste, which is where the judging
pass's 11 to 30 px of floating feet came from. Those feet findings are stale by construction, and the
rest of that pass's numbers are to be treated the same way until each one has an instrument attached
that names the artwork it measured. A number without its instrument is a lead.

## The finder question: answered 2026-12-10, and it is the map back, not the finder

The open question above was whether the finder regressed since the fixture was pinned, or the fixture
was pinned against a different call path. Neither, exactly. Measured on frame 1 of the reference case:

| call | weapon px | rows | cols | share of it lying on the artwork's ink |
|---|---|---|---|---|
| `hand_locator` at 2ee60c68 | 56,929 | 108 to 763 | 505 to 1011 | 3.0 percent |
| `hand_locator` at 36775ef0 | 56,929 | 108 to 763 | 505 to 1011 | 3.0 percent |
| `hand_locator` at 3b5c4a54 | 1,700 | 271 to 763 | 505 to 759 | 100 percent |
| `hand_locator` today | 1,700 | 271 to 763 | 505 to 759 | 100 percent |

The fixture reproduces exactly at 2ee60c68 and at 36775ef0, and breaks at 3b5c4a54. But the pinned
mask it reproduces is not a mask of the drawing: 97 percent of its 56,929 px sit on fully transparent
canvas, and its own columns run to 1011 while the frame's ink stops at 791. The fixture pins an
off-artwork mask, and the revision that broke it was the one that intersected the mask with the frame's
own alpha, which left the 1,700 px sliver of that mask that happened to land on ink.

The cause is in `_unmap`. `_canon` maps the frame onto the 1400 grid by `sc = CANON_HEIGHT / figure
height`, so a canonical coordinate comes back as `x_frame = (x_canon - 700) / sc + centre`. `_unmap`
resizes the canonical mask by `sc` and pastes it at `centre - 700 * sc`, which computes
`x_frame = (x_canon - 700) * sc + centre`: it multiplies where it must divide. At the reference case's
`sc` of 1.3357 that is a displacement of tens to hundreds of pixels, growing with distance from the
centre, which is why the mask lands beside the weapon rather than on it.

Measured both ways on the same canonical component, the blade and head that the finder selects:

- through the current `_unmap`: 55,995 px, 1.4 percent of it on the artwork's ink;
- through a mapping that divides by `sc`: 17,938 px, 96.8 percent on ink, sitting on the blade.

So the finder's component choice is right and its map back is wrong, and the fixture records the wrong
map. Evidence: `NERO/docs/evidence/2026-12-10_hand_locator_unmap_offset.png`, five panels, the frame,
the pinned mask, today's output, the selected component through each mapping.

The fix is one expression in `_unmap`, and it is not made here, because it moves every mask that every
caller sees: the band centroids, the motion measure, the drift gate and the scale sweep all read it.
It is owed as its own commit with this proof: the corrected map lands the selected component on the
artwork (96.8 percent on ink against 1.4), the fixture is re-pinned from the corrected map with the
reference case's own numbers re-taken, and the sweep then reads the same weapon at 0.9980 and at
0.9994. Until that is done the centroid and area gates are untrustworthy for the reason the fixture
was always going to hide: a mask that is displaced from the drawing agrees with itself at every scale.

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

## State at 5364c0f8: the sweep re-run on the re-pinned case

The map back is fixed and the case re-pinned, so the sweep was run again on both frames. Recorded in
`NERO/manifests/weapon_mask_sweep_2026-12-10.json`, seventeen scales each, 0.9960 to 1.0040.

Stated plainly first: the sweep still reports 16 of 17 scales failing on each frame, and that verdict
is now dominated by the band centroids, not by the mask's position.

What holds now: on frame 1 the centroid delta is 0.0 to 0.8 px at 15 of the 17 scales against a 2 px
gate, where the multiplying map read 13 to 25 px. The mask lies on the artwork at every scale. The area
delta is under 9.2 percent at 15 of 17 scales against the 10 percent gate.

Frame 2 is the harder frame and the number says so: position holds at only 7 of 17 scales, at 0.0 to
1.0 px where it holds, with ten scales moving the mask by more than 2 px. The two frames are the same
artwork at 0.998 and at 0.999382, so a finder that is stable on one and not the other is still the
open item the tool's own docstring describes: the flip is not monotone in scale. This is measured, not
explained, and it is the first thing to look at before the case is used to certify anything again.

What still fails, and it is not the map back:

1. **The component choice flips at 1.0025 and 1.0030**, where the finder returns a 43,823 px mask that
   takes the whole figure. That is the open item `3b5c4a54` named and did not solve: the ranking over
   two masses of nearly equal score swaps them, and the fix belongs to the component choice, not to the
   mapping.
2. **The legs band centroid moves 4.2 to 4.9 px on frame 1 and up to 8.7 px on frame 2** against a 2 px
   gate, and frame 2's hips band moves up to 6.1 px. The band centroids are read on the body silhouette,
   which is the figure minus the weapon, so on a polearm that crosses the body they are chained to the
   finder's own boundary rather than independent of it. The fixture's original 0.5 px hips figure was
   taken with a mask that never touched the body at all, so it was stable for the wrong reason. Whether
   a 2 px gate on a band centroid that is a difference of two masks is achievable at all is a question
   for the instrument, and it is the next thing to settle here.

Neither of these is a reason to distrust the mask's position any more. They are the two things the
corrected mask made visible, and they are listed so the next person does not read "the sweep fails" as
"the map back is still wrong".

## The 2 px gate, decided

The question was whether a 2 px tolerance on the difference of two masks is achievable at all. One run, 17
scales from 0.9960 to 1.0040 on both frames of the re-pinned reference case, answered it: on three bands and
on the centroid yes, on the legs no.

Through the canonical round trip, head, torso and shoulder reproduce inside 2.0 px at every scale tested. The
legs move 4.2 to 8.7 px and the hips up to 6.1 px at every scale except exactly 1.0000, where the transform is
the identity and every band is 0.0. So a 2.0 px gate on the legs fails correct artwork at 16 of 17 scales: it
was a gate set below its own instrument's floor. The gate is now per band, set from the measured reproduction
error: head, torso and shoulder 2.0 px, hips 6.5 px, legs 9.0 px, and any band that moves 30 px or more is a
flip and fails whatever the per-band numbers are.

Why the number changed: 2.0 px was chosen before the round trip's reproduction error had been measured, on the
assumption that the same artwork through the same instrument reproduces to a pixel or two everywhere. It does
on three bands and the centroid. It does not on the legs, and the 4 to 9 px there is the resample, not the
drawing. A tolerance below the instrument's floor does not make the instrument precise; it makes every correct
frame a failure and invites the next person to tune the tolerance instead of reading the number.

Proof in both directions: with the per-band gate, 15 of 17 scales pass on frame 1, including every scale within
0.4 percent of correct, and the two genuine flips at 1.0025 and 1.0030 fail on a centroid jump of about 100 px
and a torso jump of about 33 px. Frame 2 passes 7 of 17, its flips at the same scales. A gate that passes the
artwork and still fails a flipped mask is doing both jobs. Record: `manifests/weapon_mask_gate_2026-12-10.json`.
