# shadow_blade t3 IDLE: motion note for the animation pass

Recorded 2026-12-10 by the frame pipeline from the built row. Row
`NERO/weapons/shadow_blade/t3/rows/row_IDLE.png`, 6 frames, 1600 px cells, sidecar
`shadow_blade_t3_IDLE.provenance.json`. No pixel was changed for this note and nothing here is a gate
result.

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
