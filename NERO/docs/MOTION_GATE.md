# Motion gate

How a drawn row is checked for motion, and why each number is the number it is.

The measure is `tools/band_motion.py`: the alpha-weighted centroid of five horizontal bands of
the figure, per frame, with the bands taken as fractions of the figure box. It replaces the
weapon-head locator, which only worked where the weapon head is a large saturated glow and read
armour rim light on the dark-blade families.

## Two kinds of tolerance

**Derived from the requirement.** A number that follows from what the animation must do. It
holds until the animation changes, and it is not renegotiated because a row misses it.

**Calibrated from a row.** A number taken from a drawn row we believe is correct. It holds until
a better row exists, and it must name the row it came from.

Every rule below says which kind it is, because a tolerance that does not say is a tolerance
nobody can safely change.

## Step tolerances as fractions of figure height

Where the pose sets the size of the movement, the tolerance is a fraction of the figure box
height, so it means the same thing on a 700 px figure and a 900 px one. The fractions come from
gait kinematics: pelvis lateral displacement is about 3 percent of stature in walking and about
5 percent in running, and the hips band is a silhouette centroid that also carries skirt and
plate, so each requirement allows double the kinematic figure. That gives 6 percent for walk and
10 percent for run. They replace a 30 px band that had been calibrated on doom_axe WALK at
22.6 px, which turned out to be the quietest walk in the library.

## Classes

| class | gated on | rule | kind |
| --- | --- | --- | --- |
| idle | legs, hips | worst step at most 5 px | derived: feet planted, weight does not shift |
| idle | head, shoulder | at most 1 direction change | derived: a breath goes out and comes back |
| walk | hips, legs | worst step at most 6 percent of figure height | derived: gait sway, doubled for the silhouette |
| run | hips, legs | worst step at most 10 percent of figure height | derived: running displacement, doubled |
| attack | hips, legs | worst step at most 25 percent of figure height | derived: a body-driven swing carries the hips that far |
| death | hips, legs | at most 1 direction change | derived: down and still; travel size not gated |
| get_up | hips, legs | at most 1 direction change | derived: one direction up |
| jump | hips, legs | at most 2 direction changes | derived: up then down, plus the take-off and landing settle; travel size not gated |
| fall | hips, legs | at most 1 direction change | derived: one direction down, feet not planted |
| hit | hips, legs | at most 1 direction change | derived: one displacement and a return |
| block | hips, legs | worst step at most 3 percent, at most 1 reversal | derived: a hold with the feet planted |
| victory | hips, legs | worst step at most 8 percent, at most 1 reversal | derived: a hold, larger gesture than a block |

## Not gated, and why

Head and shoulder are reported for every row and gated only where a class rule counts their
direction changes. The head band is the most weapon-contaminated band in the figure: on doom_axe
WALK v01 its alpha mass swings from minus 38 to plus 31 percent of the row median as the carried
axe enters and leaves the top tenth of the box, and no tolerance on a contaminated series means
anything. A band whose mass leaves the row median by more than 20 percent is reported unavailable
for that frame, and a gated band that is unavailable makes the row **unjudged** on that band
rather than failed: the gate cannot see it.

## Wrap step

There is no loop-closure quantity. The wrap step, frame N back to frame 1, is an adjacent step
and is measured against the same adjacent tolerance as every other step.

## The lesson this gate exists to carry

A gate calibrated only on accepted rows will pass whatever the accepted rows happened to be.
IDLE v03 passed the first version of this gate, whose numbers all came from shipped rows, while
jittering in every band including the legs. So every class needs at least one tolerance derived
from what the animation must do, not from what we have shipped.
