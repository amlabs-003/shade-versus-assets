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