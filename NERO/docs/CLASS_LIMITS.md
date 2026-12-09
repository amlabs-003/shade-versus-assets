| class | band | quantity | limit | source |
| --- | --- | --- | --- | --- |
| idle | legs | step fraction of figure height | 0.006 | the idle noise floor, unchanged tonight. It was briefly raised to 0.012 as twice the idle arc's worst adjacent step, 4.9 px on an 804 px figure, because a limit one tenth of a pixel above a correct arc is a coin flip rather than a limit. That arc was measured by a weapon finder now known to flip between components under a sub-pixel scale change, so the derivation is recorded here as a proposal and not as a limit: a limit moved on top of an unstable instrument is a limit tuned to a bug. Re-derive it on the canonical pixel grid. |
| idle | hips | step fraction of figure height | 0.006 | the idle noise floor, for the same reason and with the same withdrawn proposal as the legs |
| idle | head | reversals | 1 | requirement of the animation: one breath, one direction change |
| idle | shoulder | reversals | 1 | requirement of the animation, as the head |
| walk | hips | step fraction of figure height | 0.06 | gait kinematics (3 percent of stature per half cycle), doubled for the silhouette |
| walk | legs | step fraction of figure height | 0.06 | gait kinematics, doubled for the silhouette |
| run | hips | step fraction of figure height | 0.1 | gait kinematics (5 percent of stature), doubled for the silhouette; provisional until run rows are measured against it |
| run | legs | step fraction of figure height | 0.1 | gait kinematics, doubled; provisional |
| attack | hips | step fraction of figure height | 0.25 | the reach of a body-driven swing: convention, not measured on a row |
| attack | legs | step fraction of figure height | 0.25 | convention, as the hips band |
| death | figure box | reversals | 1 | requirement of the animation |
| get_up | figure box | reversals | 1 | requirement of the animation |
| jump | figure box | reversals | 2 | requirement of the animation, with the take-off and landing settle allowed by convention |
| fall | figure box | reversals | 1 | requirement of the animation |
| hit | hips | reversals | 1 | requirement of the animation |
| hit | legs | reversals | 1 | requirement of the animation |
| block | hips | step fraction of figure height | 0.03 | requirement of the animation: a hold, not a move. The amplitude is a convention chosen to sit above idle |
| block | legs | step fraction of figure height | 0.03 | requirement of the animation: planted |
| block | hips | reversals | 1 | requirement of the animation: one settle |
| victory | hips | step fraction of figure height | 0.08 | requirement of the animation: a hold with a larger gesture. The amplitude is a convention chosen between block and attack |
| victory | legs | step fraction of figure height | 0.08 | requirement of the animation: planted, larger gesture |
| victory | hips | reversals | 1 | requirement of the animation: one settle |

Measure: band centroid on the body box of frames aligned to the body silhouette by translation only, figure height as the denominator, adjacent frames only

## Instrument noise floor

Measured on the repaired instrument: 25 perturbations of one frame, five scales from 0.998 to 1.002 crossed with zero and one pixel of translation on each axis. Band centroid spread on the relative series, which is what the verdicts read: head 1.56 px, shoulder 0.92, torso 0.89, hips 0.78, legs 0.63. The reversal deadband is 0.006 of figure height, about 6.9 px on a 1150 px figure, which is roughly four times that floor, so the deadband catches genuine idle movement rather than covering for the ruler. The earlier 3.7 px floor was measured on the instrument before the canonical grid and the alpha weighting and is superseded.

## Method limits

The hand is not separable from the haft on the art shipped so far. On shadow_blade ATTACK_1 frame 1 the head is found in all three spaces, 163x147 on the 1254 raw, 132x119 resized to 1024 and 165x148 on a canonical frame, so the head path is space-free in practice. The fist stage finds no profile bump at all beyond the body span in any of those three spaces: zero runs of 11 to 20 px, not one at the wrong distance. The hand is drawn merged into the haft and the body, so the 30 to 140 px window is not what fails; there is nothing in it. Rows that depend on the fist stage are a method limit and not a defect, and the reason code says the hand is merged into the haft.

The consequence is wider than one row: if the hand is never separable by a profile bump, then hand and grip placement is not measurable by this method on any frame in the library, not only on the frames measured above. The drawing prompts are not changed to make it measurable, because consistency with the frames already drawn outranks measurability, and a set whose last twelve frames use a different hand convention from the first two hundred is worse than a column nobody can check. The avenue not yet tried, recorded so it is not lost: the hand may be findable by something other than a profile bump, such as a distinct tone or the terminus of the arm.

## Coordinate space, per function

figure_head.find is space-free: it derives the axis, the sole and the crown from the frame it is given, so it accepts a 1254 raw, a sheet cell or a canonical frame. head_box.find is fixed-cell: BODY_X 512, BASELINE 968 and SHOULDER_Y 228 assume a 1024 cell, so it must be given a frame in that space, and on a canonical frame it answers nothing at all. Every measuring function states the space it expects in its own docstring and the caller converts. The two head finders should eventually be one; until then the fixed-cell one is the one that lies when it is handed the wrong frame.