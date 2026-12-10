# shadow_blade t3 IDLE: motion note for the animation pass

Recorded 2026-12-10 by the frame pipeline. Row `NERO/weapons/shadow_blade/t3/rows/row_IDLE.png`,
6 frames, 1600 px cells, sidecar `shadow_blade_t3_IDLE.provenance.json`. No pixel in this row was
changed for this note and nothing here is a gate result. It is carried forward to the animation pass.

## The number

Blade tip travel across the loop, in the 1536 character frame: **129.6 px**. ATTACK_1 on the same
grip travels **1375.6 px**. The idle moves 9.4 percent of what the attack moves.

| frame | angle | tip (x, y) | step from previous |
|---|---|---|---|
| 1 | -6 | 781.2, 1478.6 | - |
| 2 | -3 | 813.6, 1477.2 | 32.4 |
| 3 | 0 | 846.0, 1475.0 | 32.5 |
| 4 | 3 | 878.4, 1477.2 | 32.5 |
| 5 | 6 | 910.8, 1478.6 | 32.4 |
| 6 | -6 | 781.2, 1478.6 | 129.6 |
| loop to 1 | -6 | 781.2, 1478.6 | 0.0 |

## What the shape says

Two things, both visible at 12 fps, neither of them a pixel defect:

- The return is a single-frame snap. Four frames drift 32 px each, then frame 6 jumps 129.6 px back,
  four times the drift step, inside one 83 ms frame.
- Frame 6 duplicates frame 1 in pose (both -6.0) and in tip position, so the loop ends on a dead
  frame: 0 px of movement into the loop point.

The row as built is therefore a drift, a snap and a hold rather than a breathing idle.

## Why it is recorded

A hero weapon's idle is the pose a player looks at most. In the four-family preview rendered on
2026-12-10, with each weapon fitted to a 720 px panel height, the shadow_blade idle tip moves 75 px
against 675 to 758 px for its attack, so next to the swing it reads as close to still. Main's call on
2026-12-10: record it against this row, do not change the row, and do not put it to the user as a
decision.

## What a fix would look like, not done here

The angle track is shared across the families built so far (idle -6, -3, 0, 3, 6, -6 and attack 1
-115, -130, -60, 20, 62, 34 on all four), so a change to the sway is an animation-pass change that
lands on every weapon at once rather than a shadow_blade row edit. Three candidate shapes: widen the
sway past 12 degrees, ease the return across two frames instead of one, or add a slow secondary
rotation so the tip keeps moving through the loop. The third also removes the dead sixth frame.
