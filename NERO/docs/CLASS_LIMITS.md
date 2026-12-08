# Class limits

Every limit in band_motion.CLASS_RULES, with its source, in one unit, against one measure. Two lanes were applying two limit sets to the same class; this is the one table.

| class | band | quantity | limit | source |
| --- | --- | --- | --- | --- |
| idle | legs | step fraction of figure height | 0.006 | requirement of the animation, with the number taken from the noise floor: 5 px on the 900 px figure it was first measured on, which is 0.0056 of stature. Restated as a fraction because the 900 px figure is retired and a pixel limit on a row of a different height is not the same requirement |
| idle | hips | step fraction of figure height | 0.006 | same as the legs: the requirement, with the noise floor as its size |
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

## A band is judged on every frame of the row, or it is unjudged

No truncation, no partial series, no verdict computed over a subset presented as the row's. A guard
that drops a frame and then reports a verdict over the rest can hide the worst step, because the
frame it drops is often the frame whose motion is the outlier: soul_reaper BLOCK passed at 11.1 and
12.1 over three of its four frames, and reads 50.1 and 74.1 on all four.

The weapon share is the only thing that retires a band, and it retires the band as unjudged rather
than as failed.

## The band mass guard is retired

It dropped a frame whose band mass left the row median, and it was measuring the tattered cape
rather than weapon contamination: on soul_reaper BLOCK the weapon share inside the hips band was low
on every frame where the guard fired while the mass still spread. Retiring it judged four rows that
had been held.
