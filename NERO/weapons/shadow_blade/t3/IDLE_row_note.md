# shadow_blade t3 IDLE: motion note for the animation pass

Recorded 2026-12-10 by the frame pipeline from the built row. Row
`NERO/weapons/shadow_blade/t3/rows/row_IDLE.png`, 12 frames of a 320x832 px cell fitted to this row's own
ink, sidecar `row_IDLE.provenance.json` (the live record; `shadow_blade_t3_IDLE.provenance.json` beside it is the superseded six-frame build, kept as history). No pixel was changed for this note and nothing here
is a gate result. The measurements in the next two sections were taken on the six-frame 1600 px row and are
kept as the record of why the track changed; they do not describe today's row. The decision, the numbers
behind it and the rule for checking the tree are at the end.

## The finding, measured on the row as it stood before the track change

Blade tip travel across the loop, in the 1536 character frame: **129.6 px**. ATTACK_1 on the same grip:
**1375.6 px**, so the idle moved 9.4 percent of what the attack moves. The track was -6, -3, 0, 3, 6, -6.

| frame | angle | tip (x, y) | step from previous |
|---|---|---|---|
| 1 | -6 | 781.2, 1478.6 | - |
| 2 | -3 | 813.6, 1477.2 | 32.4 |
| 3 | 0 | 846.0, 1475.0 | 32.5 |
| 4 | 3 | 878.4, 1477.2 | 32.5 |
| 5 | 6 | 910.8, 1478.6 | 32.4 |
| 6 | -6 | 781.2, 1478.6 | 129.6 |
| loop to 1 | -6 | 781.2, 1478.6 | 0.0 |

Two things in that shape, both visible at 12 fps, neither of them a pixel defect:

- The return was a single-frame snap. Four frames drifted 32 px each, then frame 6 jumped 129.6 px back,
  four times the drift step, inside one 83 ms frame.
- Frame 6 duplicated frame 1 in pose (both -6.0) and in tip position, so the loop ended on a dead frame:
  0 px of movement into the loop point.

## Where the row stands now

The shared track is now -6, -2, 2, 6, 2, -2, an even out-and-back with a 4 degree step in both directions
including across the loop point, and the four IDLE rows were rebuilt and re-gated at ed6badf. On the
rebuilt row the tip steps 43.2, 43.3, 43.2, 43.8, 43.2 and 43.2 px including the loop step, so the snap
and the dead frame are gone and the span is unchanged at 129.7 px.

What is left is sampling rather than shape: 4 degrees is 43 px of tip travel on a 620 px lever, and six
frames at 12 fps put the tip in six discrete positions per half second. Whether that reads as a drift or
as a tick belongs to the animation pass, not to a preview.

## Candidate shapes for the pass

All of these land on every family at once, because the track is shared.

- Widen the sway past 12 degrees.
- Ease the return across two frames instead of one. The even out-and-back above already does this, so
  this option is taken.
- Add a slow secondary rotation so the tip keeps moving through the loop point.
- Sample the same span over more frames, 8 or 12 per cycle instead of 6, so the tip moves less per frame
  without changing the pose range. This is the one the step measurement points at. Its cost, so the
  choice is made on numbers: the pose list doubles, so 12 poses to compose and gate per family instead of
  6, and the row's own pixel count doubles with it, 15.36 MP at 6 frames of a 1600 px cell against
  30.72 MP at 12. Under the sprite-plus-transform route the stored per-frame cost is a transform entry
  and stays small, so the real cost is the doubling of the pose work and the rebuild of every family. At a
  fixed 12 fps it also halves the speed of the sway, from a 0.5 s cycle to a 1.0 s cycle, unless playback
  goes to 24 fps with it.

## Decision, 2026-12-10: twelve poses at twelve degrees

**Chosen: twelve poses over the same twelve-degree span, an even out-and-back, composed by the pipeline at
those angles rather than rotated from the six.** The four IDLE rows were rebuilt at 12 frames with `--fit`,
so each row keeps the cell it already had, and re-gated. The animation's frame count is 12 in
`rowspec.FRAMES` and in `rig_manifest.animation_frame_counts`, and the family goes from 80 frames to 86.

Measured on the rebuilt rows and on the six-frame rows they replace, same method on both, blade tip in the
1536 character frame:

| family | frames | tip step per frame | loop step | span |
| --- | --- | --- | --- | --- |
| shadow_blade | 6 -> 12 | 42.0-45.2 -> 19.0-26.1 px | 45.0 -> 23.0 | 132.0 -> 132.0 |
| void_spear | 6 -> 12 | 62.0-64.1 -> 31.0-32.4 px | 62.0 -> 31.1 | 189.0 -> 189.0 |
| doom_axe | 6 -> 12 | 42.4-45.9 -> 21.2-23.4 px | 45.2 -> 22.1 | 125.0 -> 125.0 |
| soul_reaper | 6 -> 12 | 59.0-63.1 -> 29.1-32.3 px | 60.9 -> 32.0 | 165.0 -> 165.0 |

The pose range and the travel are unchanged. The step per frame halves, and the loop step stops being
twice every other step and becomes one of them.

The three rejected options, measured on the diagnostic's 720 px panel, where one blade tip is about 12 px
wide:

| option | sway | tip step per frame, shadow_blade / void_spear / doom_axe / soul_reaper | why it was not taken |
| --- | --- | --- | --- |
| 6 frames, 12 degrees, the track before this | 12 | 24.7 / 26.7 / 25.6 / 26.6 px | two tip widths per frame at 12 fps, which reads as a tick |
| 8 frames, 12 degrees | 12 | 18.5 / 20.0 / 19.2 / 20.0 px | smoother, still above one tip width per frame |
| 8 frames, 6 degrees | 6 | 9.3 / 10.0 / 9.6 / 10.0 px | the smoothest step, but at half the sway: it trades a tick for a freeze and stops reading as the motion the attack has |
| 12 frames, 12 degrees, chosen | 12 | 12.3 / 13.4 / 12.8 / 13.3 px | about one tip width per frame with the sway kept |

The evidence for the decision is in `../../../docs/evidence/`:

- `2026-12-10_nero_idle_sampling_diagnostic.mp4`, 16.0 s, 768 frames at 48 fps, 880x900: the four tracks
  per family, in the order 6f/12, 8f/12, 8f/6, 12f/12, each labelled, so the same sway can be compared
  against itself at four samplings.
- `2026-12-10_nero_idle_tip_<family>.png`: the same four tracks at 1:1 in a fixed window, so the tip step
  is measured rather than watched.

What the decision costs, in the units the layer table in `GATE_RULES.md` uses, every figure at the 1024
build: on the weapon layer the family goes from 65.4 MP to 67.0 MP (261.5 MB to 267.9 MB in RGBA) and the
character layer from 83.9 MP to 90.2 MP (335.5 MB to 360.7 MB). Across the four families the weapon layers
go from 485.7 MP to 506.1 MP (1942.8 MB to 2024.4 MB). At the 512 shipping build the same character layer is
83.9 MB at 80 frames and 90.2 MB at 86, which is the same pair of numbers in a different unit; state the
build beside the number or the number means nothing.

## The hand bob: the composer's arc ships, the second implementation does not

Two builds of the twelve-frame row exist. The composer's is the one in the tree; the other was built in a
separate lane from the same declaration, to check that the composer's twelve-frame output could be
reproduced independently. It could: cell, frame count, all twelve angles and the x offset match exactly,
the ink heights agree within 1 px frame for frame, and on shadow_blade every frame's x bbox and x centroid
match to 0.0 px.

They differ in one thing, the hand path, and the numbers are: 7.0 px of travel in both; the composer's is a
single arc peaking on frame 7, the +6 tilt, closing the loop with a 1.2 px step; the second build peaks on
frame 5, the +2 tilt, returns to its starting height by frame 9 and then dips and recovers across frames 10
to 12. Against the tree at 5526146 the second build's vertical centroid sits up to 5.1 px lower on frames 7
to 9, and 7.7 to 14.6 percent of pixels differ by more than 8 of 255, all of it vertical.

The composer's ships. Not because the difference is visible - at display size the two rows are
indistinguishable, which is why this was decided on numbers - but because of the shape: **one peak on the
tilt extreme, not two in the loop.** At twelve frames and about a second, a second bump in the tail reads
as the hand catching itself rather than as breath. The second build is kept as a validation build, and it
earned its place by reproducing the composer's cell, angles and x offsets from an independent
implementation.

## How the tree is checked

A check compares the tree against a fingerprint taken from the pushed tree, not against a build in a
sandbox. The one in force is `../../../docs/evidence/2026-12-10_nero_idle12_fingerprint_5526146.json`, taken
at 5526146: sha256 of each row, cell, frame count, `layer_origin_offset_px`, the twelve angles, the hand
path and the beats. A fingerprint of one's own output can only show that the output is stable; it can never
show that the tree is right.
