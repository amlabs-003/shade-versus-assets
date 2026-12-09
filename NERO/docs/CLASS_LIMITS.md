| class | band | quantity | limit | source |
| --- | --- | --- | --- | --- |
| idle | legs | step fraction of figure height | 0.012 | the main agent's ruling of 2026-12-09 on the labelled IDLE contact sheet: 0.012 separates doom_axe v02, a slow sway at 8.9 px, which passes, from doom_axe v01, where the weapon arm goes from raised to fully down and back across six frames at 27.2 px, which fails. THE NUMBER IS A PROXY: the real question on an idle is whether the weapon arm holds steady, and that is judged on the strip, not by this number. The earlier 0.006 was the idle noise floor; it was withdrawn because it failed a sway the eye calls an idle |
| idle | hips | step fraction of figure height | 0.012 | the same ruling and the same proxy note as the legs: 0.012 of figure height, chosen on the contact sheet, not derived from a row |
| idle | head | reversals | 1 | requirement of the animation: one breath, one direction change |
| idle | shoulder | reversals | 1 | requirement of the animation, as the head |
| walk | hips and legs | step fraction of figure height | 0.06, recorded and NOT gating | main agent's ruling 2026-12-09: travel does not gate locomotion. The numbers stay on the row as information. What gates a WALK row: the loop closes, judged against this same 0.06 as an adjacent step. Ground contact and foot slide are recorded and unjudged, and the reasons are named on the row |
| run | hips and legs | step fraction of figure height | 0.10, recorded and NOT gating | main agent's ruling 2026-12-09: vertical oscillation of the pelvis is what a run cycle is, and a gate that says the hips must not travel is a stance-holding check applied to locomotion. The numbers stay on the row. What gates a RUN row: the loop closes, judged against this same 0.10 as an adjacent step |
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