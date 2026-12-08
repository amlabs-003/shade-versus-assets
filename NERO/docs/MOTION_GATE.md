# Motion gate

How a drawn row is checked for motion, and why each number is the number it is.

The measure is `tools/band_motion.py`: the alpha-weighted centroid of five horizontal bands of
the figure, per frame, with the bands taken as fractions of the figure box. It replaces the
weapon-head locator, which only worked where the weapon head is a large saturated glow and read
armour rim light on the dark-blade families.

## Two kinds of tolerance

**Derived from the requirement.** A number that follows from what the animation must do. It
holds until the animation changes, and it is not renegotiated because a row misses it.

**Calibrated from a row.** A number taken from a drawn row we believe is correct. It holds
until a better row exists, and it must name the row it came from.

Every class below says which kind each number is. A tolerance that does not say is a tolerance
nobody can safely change.

## Classes

### idle

| band | rule | kind |
| --- | --- | --- |
| legs | worst adjacent step at most 5 px | derived: the feet are planted, so the legs do not move at all |
| hips | worst adjacent step at most 5 px | derived: the body's weight does not shift |
| head | at most 1 direction change over the cycle | derived: a breath goes out and comes back |
| shoulder | at most 1 direction change over the cycle | derived: the breath carries the shoulder |

An idle whose legs move is not an idle with a tolerance problem. It is not an idle.

### walk

| band | rule | kind |
| --- | --- | --- |
| hips | worst adjacent step at most 30 px | calibrated on doom_axe WALK v01 (22.6) |
| legs | worst adjacent step at most 30 px | calibrated on the same row (10.8) |

### run

Hips and legs at 30 px, provisional, carried over from the walk class. Not calibrated: no drawn
run row has a trustworthy measurement yet.

### attack

Hips and legs at the library's existing 60 px band. Not recalibrated.

## Not gated, and why

Head and shoulder are reported for every row and gated only where a class rule counts their
direction changes. The head band is the most weapon-contaminated band in the figure: on
doom_axe WALK v01 its alpha mass swings from minus 38 to plus 31 percent of the row median as
the carried axe enters and leaves the top tenth of the box, and no tolerance on a contaminated
series means anything. A band whose mass leaves the row median by more than 20 percent is
reported unavailable for that frame instead.

## Wrap step

There is no loop-closure quantity. The wrap step, frame N back to frame 1, is an adjacent step
and is measured against the same adjacent tolerance as every other step.

## The lesson this gate exists to carry

A gate calibrated only on accepted rows will pass whatever the accepted rows happened to be.
IDLE v03 passed the first version of this gate, whose numbers all came from shipped rows, while
jittering in every band including the legs. So every class needs at least one tolerance derived
from what the animation must do, not from what we have shipped.
