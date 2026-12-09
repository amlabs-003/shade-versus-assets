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

## Placement is two things: whether cells are free, and which cells must touch the ground

The row flag says whether the cells of a row are placed freely. The class rule says which cells must
touch the ground. They are independent: a row can be airborne, with cells placed freely, and still
have cells that have to sit on the ground line. Three shapes exist, and a fourth belongs in the class
table below rather than in a new flag:

| class shape | which cells are pinned | why |
| --- | --- | --- |
| fall | from the first cell that reaches the ground line onward | a fall descends and lands; the absorb must not ride high |
| jump | the first and last cell, with every cell between left exactly as drawn | a jump starts and ends on the ground; pinning the middle is what flattened the lift |
| grounded (idle, block, and the rest) | every cell | the feet are planted throughout |

Each shape here was earned by a strip that showed the paste getting it wrong: FALL's last cell 22 px high,
JUMP's first cell 19 px and its landing 34 px, both before their shape existed. A fourth shape gets the
same treatment, and a row that none of the three describes is raised with main rather than given a new
flag of its own.

JUMP gates on shape, three clauses: the first and last cells sit on the ground line; at least one cell
between them is clearly above it, 20 px, so a jump that never leaves the ground fails; and the sole
series rises to a single peak and returns, with a 2 px deadband so a rounding step between two cells
both on the line is not counted as a second peak.

FALL gates on direction, three clauses: frame 1 has the highest sole in the row; the sole descends
monotonically to the first cell that touches the ground line and every cell from that one onward sits
on it; and the body centroid descends monotonically across the whole row, absorb included.

## Rulings, 2026-12-09

- Hips and legs travel no longer gate a RUN or a WALK row: travelling hips are what a run cycle is.
- The IDLE step limit is 0.012 of figure height, replacing a flat 5 px, so it scales with the figure.
- Foot slide is the measure that matters most. It is the only one that failed a row for a reason that
  survived every challenge, and it is reported on every row.
- The vertical judgement on a row is main's eye on the contact strip. The sole-line series is reported
  beside every strip, per frame, as information; it passes and fails nothing. The head locator does not
  find the head on delivered frames, so no crown-to-sole number is used for judgement; see the known
  limitation below.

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
| idle | legs, hips | worst step at most 0.012 of figure height | derived: feet planted, weight does not shift; the flat 5 px this replaces did not scale with the figure |
| idle | head, shoulder | at most 1 direction change | derived: a breath goes out and comes back |
| walk | foot slide | hips and legs travel no longer gate a walk row: travelling hips are what a walk cycle is | derived: gait sway; slide reported on every row |
| run | foot slide | hips and legs travel no longer gate a run row: travelling hips are what a run cycle is | derived: running displacement; slide reported on every row |
| attack | hips, legs | worst step at most 25 percent of figure height | derived: a body-driven swing carries the hips that far |
| death | hips, legs | at most 1 direction change | derived: down and still; travel size not gated |
| get_up | hips, legs | at most 1 direction change | derived: one direction up |
| jump | shape, both ends | first and last cells on the ground line, at least one cell clearly airborne, sole series rising to a single peak and returning | derived: a jump starts and ends on the ground; travel size not gated |
| fall | direction and class | frame 1 is the highest cell, every following cell lower, last cell grounded, soles not pinned; the sole-line series is information and passes nothing | derived: one direction down, feet not planted |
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

There is no loop-closure quantity. For a row that loops, the wrap step, frame N back to frame 1, is
an adjacent step and is measured against the same adjacent tolerance as every other step.

Whether a row loops is a fact about the brief, not a choice: the animation table in
docs/animation_set_spec.md gives each row a type, and four of the thirteen are `loop` — IDLE, WALK,
RUN and FALL. BLOCK is a `hold` and the remaining eight are `one-shot`. A hold or a one-shot never
plays frame N back to frame 1, so the wrap is not a motion it has and must not be judged on it: a
death that ends does not have to return to its first frame, and a hold that is entered and held does
not either. The wrap is measured only for the four loop rows.

`band_motion` currently folds the wrap into the step series for every row, because it is given a
strip and a frame count and nothing that says whether the row loops. On BLOCK's first draw that cost
62.0 px of reported worst step, all of it wrap, against 48.1 px on the worst adjacent step; the
verdict was the same either way, but a hold that passed its adjacent steps would have failed on a
motion it never plays. The fix belongs in the tool, which needs the row's type, and it is named here
rather than applied because the file is the foundation lane's.

## The alpha threshold is a spec parameter

`ALPHA_MIN` is pinned at **64** and is not a lane choice. It decides which pixels count as figure,
it sets the figure box, and figure height is the denominator of every fractional tolerance here,
so two numbers taken at different thresholds are not comparable.

The value comes from the key's own fringe rather than from a preference for a round number. The
bottom rows of a matted frame carry faint anti-aliased pixels: alpha 15 to 20 under the sole of
doom_axe WALK, and 1 to 11 under shadow_blade WALK. Counting them moves the figure box by up to
6 px of height, which moves every fractional tolerance with it. At 64 the fringe is excluded and
what remains is the drawn figure.

Every number this measure reports states the threshold it was taken at. Pinning it changed one
verdict: shadow_blade WALK's legs step moves from a 0.3 px margin to a 0.5 px failure, which is
outside the instrument's sensitivity and is therefore a verdict rather than a coin flip.

## Precision

The band centroid is deterministic and exact under translation. Repeating a measurement returns
identical values, and shifting a frame by 1, 2, 5, 10, 20 or 50 px moves the reported centroid by
exactly that amount, residual under 0.001 px.

It is not insensitive to the choices around it. Moving `ALPHA_MIN` between 8 and 64 moves the hips
centroid by up to 0.4 px and the figure height by up to 2 px, and the figure height is the
denominator of every fractional tolerance. So a verdict that rests on less than about half a pixel
is a margin, not a verdict: shadow_blade WALK fails its legs rule by 0.3 px, which is inside that
band, and it is recorded as a margin case rather than a failure.

## Provisional verdicts

Every verdict is provisional on the family-scale re-cut, and the table is
`manifests/motion_verdicts_2026-12-09.json` with that stated in its own header. Tolerances are
fractions of figure height, and figure height is about to move: the library height came out at
about 768 px against rows now measuring 851 to 901, and the library height is itself provisional
because the widest content is clipped. Re-run the table after the first family is re-cut and diff
the verdicts.

## Unavailable bands, and partial judgement

A gated band that is unavailable makes the row unjudged on that band. For ground and air rows
(death, get_up, jump, fall, hit) the row is still judged on the bands that are available, and the
gap is named, because the legs band is the one a carried weapon cannot enter and it is enough to
judge direction and reversal count. A row with no usable gated band is listed as unjudged and
counted in no total.

## Library finding: a hold in this library is not a hold

Both block rows fail their class by roughly four times the amplitude a planted hold allows
(soul_reaper 99.6 px against 26.9, void_spear 128.4 against 26.3 on a 876 px figure). That is a
finding about the library rather than about two rows: the holds were drawn as small moves. Main
also reported on 2026-12-09 that void_spear BLOCK clips on all four cells, so that row is failed
twice over and for two different reasons.

## Contamination is handled once, not twice

A gated band whose mass leaves the row median on any frame is not judged on that row. The mass
rule already handles contamination, and widening a tolerance to cover it would do the same job
twice. A row whose only failing band is contaminated passes with the gap named; a row with no
judged gated band is unjudged.

Applying that rule dropped the judged set sharply: 5 pass, 8 pass with a named gap, 12 fail, 6
unjudged, against 17 pass and 14 fail when contaminated bands were still judged. That count was
superseded the same night by the whole-body rule, then the body-placed bands, then the retirement of
the mass guard below, which are the rules that govern: 19 pass and 12 fail across the library, of
which the 23 upright rows are 11 pass and 12 fail with nothing unjudged, and the 8 whole-body rows
pass on the body box. That is the rule
working as written, and it also shows the 20 percent deviation threshold is too blunt at the row
level: it was calibrated on two rows that barely move, and in a death or a jump the bands
legitimately change mass by more than 20 percent as the figure compresses. Whether the threshold
should be class-dependent, or the mass rule scoped to holds and locomotion, is open.

## Whole-body animations are not judged on band centroids

A band centroid answers one question: did a body that is supposed to stay upright stay upright? In
a death, a jump, a fall or a get-up the body redistributes its mass on purpose, so the centroid
moves because the animation is working. Reporting that as contamination makes the guard measure
the animation rather than a defect, and widening the threshold per class would be fitting the
instrument to the answer.

So the 20 percent mass guard applies only to the classes where the figure is upright and a band
should hold its mass: idle, block, walk, run, attack, hit and victory. For death, jump, fall and
get_up the band centroids are recorded as **not applicable**, and the row is judged on the figure
box instead: the direction of its vertical centre, and how many times that direction reverses.

The reversal allowances come from what each animation has to do, not from the rows: death goes
down and settles, 1 reversal; fall is one direction down, 1; get_up is one direction up, 1; jump
is up then down, 2, which leaves one for the take-off and one for the landing settle.

### The frame box is not the body, so the body box is built

The frame's alpha box includes the weapon, and the weapon is often the tallest thing in it. On
void_spear GET_UP the spear is planted and never leaves the ground: the frame box moves 11 px of
net travel with no reversals across five frames, while the body rises from kneeling to standing.
Judged on the frame box that row would pass for having done nothing, and before the body box it was
recorded unjudged because the pass was not evidence.

So a whole-body row is judged on the **body box**: the figure with the weapon taken out, using the
one weapon finder the library already has (`hand_locator.weapon_component`, the same one the
weapon gate uses), grown 6 px so the hand and the haft corridor go with it, and the largest
remaining component taken as the body. That is the grip anchor the weapon gate names as its own
open item, so one fix serves both gates rather than two. The frame box is recorded beside it, so a
reader can see which measure moved and which was held still.

The worked example is soul_reaper DEATH, where the fix is about the weapon and not about movement.
The body falls 546 px of height and 275 px of centre while the feet stay on the ground at row 966
to 968, so the motion is the body's; the frame box reads 185 px because the scythe comes down with
it. The same row's old failure, a legs band reversing twice while the body fell, was the instrument
complaining about a legitimate collapse.

### Clipping names its edge and its amount

A clipped frame is recorded with the edge, the frames it happens in, the frame box top row in each,
and the body box's clearance from that edge, so a reader can tell a clipped frame from a frame that
happens to be tall. Only one row in the library clips: void_spear JUMP leaves the top of the frame
in frame 3, and the body box still has 21.5 px of clearance there, so what leaves the frame is the
spear tip and the body reading is unaffected.

### An unreliable box cannot carry a verdict alone

Where the box is unreliable for any reason, the row is not a pass on the box measure. It is
unjudged on that measure, or judged on reversals with the gap named in the row. void_spear GET_UP
is the case that wrote this rule: it was unjudged on the frame box, and it is a pass on the body box
because the body rises 155 px with one reversal.

## A clean mass status does not mean the band is the body

The mass guard compares a band's mass to the row median. It therefore catches something that enters
or leaves a band, and it cannot catch something that moves with the body: a carried weapon held
steady keeps a steady mass and reads clean while the band is entirely weapon.

Measured on the delivered rows, the share of the head band's pixels that belong to the weapon on
frame 1: soul_reaper IDLE 1.00, BLOCK 1.00, HIT 1.00, ATTACK_1 1.00, SPECIAL_ATTACK 1.00, WALK
1.00; void_spear HIT 1.00, IDLE 0.86, ATTACK_1 1.00, ATTACK_2 1.00, SPECIAL_ATTACK 1.00; doom_axe
WALK 0.46, IDLE 0.37; shadow_blade WALK 0.00. soul_reaper IDLE and void_spear IDLE were a hundred
percent weapon in the head band in every frame and carried a clean mass status, which is a gate
certifying a measurement it did not make.

So every band reports its weapon share per frame, and a band whose alpha mass is more than half
weapon is unjudged on that frame. The half is a statement about what the band is for, not a
calibration: a band that is mostly weapon is not a body part, and no tolerance makes it one. A
counted band that is unjudged is not judged on its reversals either, and a row whose every gated
band is unjudged is unjudged rather than a pass with a gap, because a gap means something was
judged and something was not.

Bands on the body box were tried first and rejected. The body box changes height with the pose, so
the bands slide over the figure, and the mass guard then fires on legitimate compression: nine
passing rows became passes with a gap for a reason about the denominator and not about the row. The
frame box keeps the denominator steady, which is what the mass guard was calibrated against, and the
weapon share asks the separate question the guard cannot answer.

What the weapon share changed, on the 23 upright rows: 4 pass, 4 pass with a named gap, 11 fail, 4
unjudged, against 10 pass and 13 fail before it. Eight rows moved and none of them turned a failure
into a pass or a pass into a failure: six passes lost their judgement to a band that was mostly
weapon, and two failures (twin_fangs RUN and void_spear VICTORY) lost their judgement the same way.
The rows that still fail fail on bands that are the body.

## Judged on every frame of the row, or unjudged

The share guard is exactly the thing that will tempt the next person to truncate: drop the frame the
guard retired and report the row over the rest. That is not a verdict. A frame whose band looked
wrong is often the frame whose motion is the outlier, so the dropped frame is the one the tolerance
was there to catch, and a step taken between its neighbours is a two-frame displacement compared
against an adjacent-frame allowance.

The rule for every band: judged on every frame of the row, or unjudged. No truncation, no partial
series, no verdict over a subset presented as the row's. In the instrument, `stats()` returns the
band unavailable the moment any frame is missing, names the missing frames, and takes no step across
the gap; a band that is unjudged is not judged on its reversals either.

BLOCK's pass on the first draw was computed over three of four frames. It was not a pass, it was a
subset verdict, and it is withdrawn on that ground as well as on the re-draw.

## One table of limits, and the measure it is written against

The limits live in one place, `docs/CLASS_LIMITS.md`, generated from `band_motion.CLASS_RULES`:
twenty-two rows, every limit a fraction of the figure height or a reversal count, each with its
source named, and the one pixel limit retired. The measure they are applied to is named in
`band_motion.MEASURE`. A lane does not keep a second table.

A limit is only meaningful on the measure it was derived on. The pixel limits this gate first used
were 0.03 of a 900 px figure; carried onto a row of a different height, or onto a measure with a
different denominator, the same number is a different requirement. The denominator here is the
figure height on the body box of the aligned frames, taken as the row median.

A figure quoted for soul_reaper BLOCK, 41.6 px, does not follow from this table on the aligned
measure: that row's aligned figure height is 694 px, so the block fraction 0.03 gives 20.8 px and
the body-box figure gave 25.2. 41.6 is 0.06 of 694, the walk fraction, and it is looser than the
body-box limit rather than tighter, which is the wrong direction: the aligned denominator is
smaller, so the aligned limit on the same fraction is smaller too. That figure is context until
foundation settles the table; any verdict that rests on it is marked as resting on a disputed
limit.

## Bands belong on the body, and the guard belongs on the body's own mass

Bands are measured on the body box. There is no frame-box variant of this measure, and a band taken
as a fraction of the frame box is not a worse measurement of the hips, it is a measurement of
something else: on a tall-weapon row the frame box top is the weapon tip, so the hips band lands on
the belt and the lower chest, a hundred and twenty pixels above the body's own hips on void_spear
HIT. Two bands that far apart are different anatomy, and a number from one must never be quoted
beside a number from the other or used to judge a row.

Any frame-box figure in this file's history is context at best and is labelled as such where it
survives, including the legs figure of 54.5 that the shadow_blade WALK overrule was first made on.
That reversal stands on the body box whatever the frame box said.

A band placed by fractions of the frame box is not a body part on a row whose weapon is the tallest
thing in the frame: on the tall-weapon rows the head band was the scythe or the spear head. Bands
are placed on the body box, found with the library's weapon finder and the largest remaining
component.

Placement alone does not empty the band. The weapon share of the head band on the body box runs from
0.00 to 0.76 across the rows: 0.00 on shadow_blade, 0.40 and 0.49 on doom_axe, 0.32 to 0.67 on
void_spear, up to 0.76 on soul_reaper BLOCK. The haft crosses the head, so a body-placed head band is
still up to two thirds weapon. Placement cut the share from 1.00 and did not remove it, which is why
the weapon share stays a guard of its own rather than a substitute for placement.

The mass guard is referenced to the frame's own body mass: a band's mass as a share of the body's
mass on that frame, against the row median of that share. A band on a body box holds a roughly
constant share of the body whatever the pose is doing, so a figure that compresses between frames no
longer reads as contaminated. On the frame box the same guard marked nine passing rows unavailable
for that reason alone, which was the denominator talking rather than the row.

What it changed, on the 23 upright rows: 8 pass, 1 pass with a named gap, 10 fail, 4 unjudged,
against 4 pass, 4 pass with a gap, 11 fail, 4 unjudged on the frame-placed measure. Three rows that
carried a gap came back as full passes because the weapon left the band (soul_reaper ATTACK_1,
void_spear ATTACK_1, void_spear SPECIAL_ATTACK). One failure came back as a pass (void_spear HIT,
whose hips reversal count was two on the frame box and one on the body box). One failure withdrew to
unjudged (soul_reaper BLOCK), and one unjudged row came back as a failure (twin_fangs RUN, legs
103.1 against 77.2). None of the four unjudged rows came back as a pass.

The nine failures that hold, hold by a distance rather than a margin: doom_axe IDLE legs 15.8 against
5.0, shadow_blade IDLE hips 34.8 against 5.0, soul_reaper IDLE hips 14.7 against 5.0, void_spear
IDLE hips 46.3 against 5.0, void_spear BLOCK hips 97.8 against 25.2, void_spear RUN hips 198.0
against 89.7, void_spear WALK hips 71.2 against 48.7, soul_reaper VICTORY legs 97.3 against 46.7,
twin_fangs RUN legs 103.1 against 77.2.

One row needs its owner's eye again: shadow_blade WALK. The frame-placed measure failed it on legs by
0.5 px, inside the instrument's sensitivity, and that was overruled as a margin case. On the
body-placed measure the hips band is judged rather than unavailable, and it fails by 37 px, 91.0
against 54.0, with legs at 54.4 against 54.0. The margin ruling was made on the only failure the
frame box could show; the body box shows a larger one underneath it.

## The mass guard measures cloth, so it is context

The mass guard was a band's mass against the row median. It was calibrated on two nearly static rows
and it retired verdicts on eight rows tonight before anyone asked what the spread was made of.

It was asked, on the rows where it fired, with the weapon share measured inside the same band:

| row | hips band mass, per frame | weapon share in the band |
| --- | --- | --- |
| soul_reaper BLOCK | 9.36M, 6.43M, 6.70M, 6.87M | 0.235, 0.154, 0.170, 0.157 |
| soul_reaper ATTACK_2 | 7.92M down to 4.19M | 0.073 to 0.312 |
| soul_reaper SPECIAL_ATTACK | 4.18M up to 8.96M | 0.000 to 0.311 |
| void_spear HIT | 8.82M, 7.61M, 9.07M | 0.046, 0.175, 0.062 |
| void_spear BLOCK | 9.25M down to 7.47M | 0.096 to 0.000 |

The weapon share is low on every one of them and the mass still spreads by up to 90 percent. What is
in the band is the tattered cape: it hangs through hip height and swings with the pose, which is not
contamination at all. The guard was measuring the cloth, which is the same error as counting blobs on
a garment.

So the mass guard is retired to context. Each band still reports its mass and the frames that departed
from the row median, beside the reason printed in the band, and it retires nothing. The weapon share
is the contamination guard: a band more than half weapon is unjudged, and that is the only thing that
retires a verdict.

Retiring it judged the four rows it had been holding unavailable, and the answer was not comfortable:
soul_reaper ATTACK_2 and SPECIAL_ATTACK pass, soul_reaper BLOCK and void_spear VICTORY fail. The guard
was hiding failures as well as hiding passes, which is what a guard that measures the wrong thing
does. The upright rows are 11 pass and 12 fail, with nothing unjudged.

## The head is found, not banded

A head band on a row whose weapon stands beside the face is half weapon whatever box it is placed on,
so the band cannot judge the head there. Two candidates were tested on void_spear IDLE and doom_axe
IDLE.

Foot-anchored bands, as fractions of the row's median body height measured up from the sole row: the
numbers move by about a pixel and the head band is not recovered. On void_spear the head band's
weapon share stays 0.50 to 0.60 against 0.50 to 0.52 on the body box, and the worst head step goes
from 25.9 to 26.9 px. The anchor is not the cause; the spear beside the head is, and no anchor moves
the spear.

The head rule is therefore judged on the figure's own head box, found by `figure_head.find`, which
excludes the weapon by construction and returns a box on every frame of both rows. Its centre is the
series, and it reads: void_spear IDLE 3 reversals with steps of 12.0, 12.5, 7.0, 12.0 and 7.0 px and
a 36.5 px wrap; doom_axe IDLE 3 reversals with a 17.0 px worst step. Both rows fail the head rule on
that measure, which is what the band had been unable to say.

No verdict changed when the head rule moved, because every row that fails it already failed on hips
or legs, and every passing row passes it. What changed is that no row carries an unjudged band any
more: the share guard still retires a band, and the head is no longer one of them.

## The canvas is a spec parameter

Every number here assumes a 1024 frame. The platform route returns its own size, 1254 by 1254 on the
template test, so a frame has to be fitted to the canvas before anything measures it, and every
number states its canvas the way it states ALPHA_MIN. Two numbers taken at different scales are not
comparable, and comparing them produces a confident defect on a frame that is fine.

## The weak link in the walk class

The walk allowance is 6 percent of figure height: 3 percent from gait kinematics, doubled by
judgement for skirt and plate. The first 3 percent is a measurement; the second is not. It is still
the weakest number in the class rules and should be revisited when a walk is genuinely redrawn,
rather than hardened by being quoted.

It no longer decides anything for shadow_blade WALK. The sequence is kept because it shows evidence
changing rather than a decision wobbling:

- On the frame box the row failed the legs rule by 0.5 px, 54.5 against 54.0, which is 6.06 percent
  against the 6 percent allowance. That figure is a frame-box figure and is context only: it is
  recorded because it is what the overrule rested on, not because it is comparable with anything
  below it. It is inside the instrument's sensitivity, and main ruled on 2026-12-09 that the row
  passes, on the ground that a redraw spent on one hundredth of a percentage point would be spent on
  the doubled judgement rather than on the row.
- Bands then moved to the body box, where the hips band is judged instead of unavailable. The row
  fails hips by 37 px, 91.0 against 54.0, with legs at 54.4 against 54.0. Main reversed the ruling
  the same night: a ruling made on a margin does not survive the margin disappearing, and the
  body-placed hips band is the measurement the row should be judged on.
- The doubling is untouched by either reading: 91.0 against 54.0 fails on any interpretation of the
  second 3 percent, so the weak link is still the weakest number here without deciding this row.

So the row is a fail, recorded as reversed with both numbers and both reasons.

## shadow_blade WALK: four measures, four verdicts, and the fourth blocked

Recorded as a sequence of measures rather than a decision wobbling, because three verdicts on one row in
one night is what a record has to explain:

- **Frame box, 54.5 against 54.0.** Failed on the legs rule by half a pixel, 6.06 percent against the 6
  percent allowance. That is a frame-box figure and is context only: on a tall-weapon row the frame box top
  is the weapon tip, so a band taken as a fraction of it is not measuring the legs.
- **Overruled on that margin.** A redraw spent on one hundredth of a percentage point would have been
  spent on the doubled judgement in the walk allowance, not on the row.
- **Body box, 91.0 against 54.0.** The overrule was reversed the same night: a ruling made on a margin does
  not survive the margin disappearing, and the body-placed hips band is the measurement the row should be
  judged on.
- **Aligned measure, 28.0 and 35.2 against 54.0.** Registration was most of the 91.0: the row's alignment
  shifts run -19, -47, -9, -25, 0, -90, -15, -39, so a paste that re-centred each frame on a content box
  including the blade was being read as motion.
- **Fourth reading, blocked.** On the merged instrument every band on the row reports 4 to 5 reversals,
  which is not a pose. Frames 6 and 8 have body boxes starting at x=0 and x=19: they are pasted partly off
  the left edge of the canvas, and the legs step of 222.6 px is that clip. The row is held out until it is
  re-pasted, and the edge-refusal rule in the paste gate now catches this instead of an eye.

## The lesson this gate exists to carry

A gate calibrated only on accepted rows will pass whatever the accepted rows happened to be.
IDLE v03 passed the first version of this gate, whose numbers all came from shipped rows, while
jittering in every band including the legs. So every class needs at least one tolerance derived
from what the animation must do, not from what we have shipped.

## A detached fragment is judged by its distance, not its existence

A drawn frame can carry small components that do not touch the main mass. That is not by itself a
defect: the void_spear's vine ornament throws petals that detach by a pixel or two, and the accepted
ATTACK_2 sheet carries fragments of 401, 124, 15 and 5 px in four of its eight cells. A rule of "one
blob per cell" would have failed rows this library has already accepted.

The measure is the gap: the distance from the fragment's nearest pixel to the nearest pixel of the
main mass. Every fragment on an accepted row measures 3 to 6 px, and the 77 px petal on void_spear
BLOCK frame 4 measures 4 px. A weapon or a limb that has actually come away sits tens of pixels from
the body, so a fragment within 10 px of the main mass is ornament and a fragment beyond it is a
defect to be named per cell.

## The user accepted the RUN rows as drawn, 2026-12-09 04:14

The RUN failures were shown to him as the contact strip, four frames per family with the step into each
frame, and then the re-cut of soul_reaper f3 to f6 with the culprit frame in it. He accepted the frames
as they are: shadow_blade RUN, soul_reaper RUN, void_spear RUN and twin_fangs RUN. No redraw.

What that does and does not change. The rows stay fails in the governing table and their numbers stand
untouched: shadow_blade hips 179.1 against 81.4, soul_reaper hips 179.5 and legs 223.0, void_spear legs
282.3 and hips 122.3, twin_fangs hips 93.6 against 91.1. What changed is the queue: the redraws are off
it, and each row carries a `user_accepted` record naming what he saw and when, so the decision is
recoverable instead of showing up later as an unexplained failure.

No limit moved, then or since. The run limit is still derived from a walk basis and still has no known
good run row to calibrate against; that is now recorded as an open question with no owner rather than as
a pending fix. The twin_fangs question, whether the row was a drawing defect or a limit that is wrong for
a run, closes with it.

This is not a general approval. BLOCK, IDLE and the body-box reversals have not been shown to him and
stay open.

## Head and shoulder reversals are unjudged where the band's mass leaves the median, 2026-12-09 04:23

A check that scores a carried weapon as a moving head is wrong, and the fix is unjudged rather than
failed. The instrument already measures, for every band and every frame, the alpha mass the band holds;
a frame whose band mass departs from the row median by more than MASS_DEVIATION, 20 percent, has
something in that band that is not the body. Head and shoulder reversal checks now return unjudged on
such a row instead of failing it, and the frames are named in the check.

The evidence that decided it. doom_axe IDLE v03 failed on head and shoulder reversals, 3 against a
limit of 1, while passing both step checks and the foot slide. Its head band runs 2.29 to 3.96 million
pixels against a median of 2.55, a 55 percent departure on frame 5, and its shoulder band departs 85
percent on the same frame, while the torso band moves 1.1 px. A head cannot travel 80.5 px with the
torso still: the axe is in those bands on that frame. The weapon-occlusion share reads 0.00 there,
which is why the occlusion gate alone did not catch it and the mass does.

Rows it changed: doom_axe IDLE v03 goes from fail to pass with two unjudged checks, and void_spear IDLE
has its head and shoulder checks unjudged on frames 1 and 2, though it still fails on hips 8.6 against
6.0 and legs 17.6 against 6.0. Every other row was re-judged under the rule and did not change.
shadow_blade IDLE is unaffected and its shoulder reversal failure is a real body motion: its head band
does not move at all on the frame where the shoulder and the torso both travel 55 to 61 px.

The count moves from 22 pass and 17 fail to 23 pass and 16 fail, of 39 measured rows.

Two decisions recorded the same day, neither of them a pass: doom_axe IDLE v02 is within noise (legs
8.1 against 6.9, 1.2 px over on a band whose noise floor is 0.63 px) and soul_reaper IDLE is accepted
by main at hips 11.1 against 6.8 as a one percent sway rather than a displaced frame, reopenable if the
idle ever reads as dead.

## A death row must go down, 2026-12-09 04:27

void_spear DEATH fails the reversal rule with steps of 5.0, -7.5, 9.5, -1.5 and -3.5 px against a 5.2 px
deadband, a body box that travels 2.0 px net, and a box height that changes 6 px on an 860 px figure.
The reversal check is the wrong question for that row: the row is a standing frame with a wobble, and no
reversal count can say so. The criterion for a death row is therefore stated in prose in the row's
manifest entry: it must actually go down, and its settle must not rise again. The comparison the library
has is soul_reaper DEATH, net 109.5 px down with the box height shrinking 215 px, against void_spear
DEATH's 2.0 px and 6 px, an order of magnitude apart in both quantities, which is why the criterion is
direction of travel and not a new threshold.

## Weapon material drift in the delivered rows, 2026-12-09 04:42

shadow_blade VICTORY came back with a glowing violet energy blade while JUMP, FALL, GET_UP and DEATH in
the same family came back with the black blade and thin rim. A modular library cannot have that: the
weapon has to be the same object in every row, so every prompt now carries a WEAPON IDENTITY LOCK block
and the delivered rows were measured for the same drift rather than assumed clean.

Method. One frame of each delivered sheet is canonicalised, the weapon component is taken from the weapon
finder, and the share of that component's own pixels that are bright saturated violet, meaning glow, is
measured. It is a coarse instrument and it is named as one: the component size ranges from 2,634 to
103,961 pixels across the library, so a small or partial component makes the share noisier, and the
number says "this weapon glows" rather than measuring a material.

Result, share of the weapon's own pixels. shadow_blade IDLE 0.176, with every other shadow_blade row
between 0.000 and 0.007: the IDLE weapon glows and the rest of the family does not. void_spear IDLE 0.154
against a family median of 0.065, 2.4 times. soul_reaper BLOCK 0.058 against a 0.034 median, 1.7 times,
inside the normal spread. doom_axe and twin_fangs read 0.000 to 0.001 on every row.

On the redraw list from this measurement: shadow_blade IDLE, and void_spear IDLE less certainly. The row
the user saw glowing, shadow_blade VICTORY, has no sheet in NERO/anim, so it stays unmeasurable in the
table and cannot be checked until the sheet lands.

## Airborne is derived from the animation class, and the centre-based reversal numbers on grounded rows are withdrawn, 2026-12-09 04:44

Two rows of the same class were assembled differently: soul_reaper FALL went in airborne and shadow_blade
FALL went in grounded. Airborne was a command-line flag, so the assembler planted every frame's lowest
pixel on the ground line for one and kept the vertical travel for the other. That is a pipeline bug, not a
measurement one, and it means no vertical judgement about any row was trustworthy while the flag could
differ between rows of a class.

Airborne is now derived from the animation class in build_anim_sheets.py. JUMP and FALL are airborne for
every family; IDLE, WALK, RUN, BLOCK, HIT, ATTACK_1, ATTACK_2, SPECIAL_ATTACK, VICTORY, DEATH and GET_UP
are grounded. An animation not in the table is refused rather than defaulted, and an explicit --airborne
that disagrees with the class is refused too, so a row cannot pick up the wrong flag again.

Withdrawn with it: the body-box centre reversal numbers on grounded rows. On a grounded row the assembler
pins the feet to y=968 on every frame, so translation between frames is removed by construction and the
centre cannot see a rise or a fall. The height series is the quantity that can, and it separates the rows
cleanly: soul_reaper DEATH runs 898 down to 528, a figure going down; void_spear DEATH runs 941 to 937,
which is not. Those centre numbers stay in the artifact as history and are not to be read as verdicts.

Redraw list from this, in the order main set: shadow_blade FALL on height not trending down, void_spear
DEATH on height not falling at all, shadow_blade JUMP because its bottom is pinned on every frame and so
it never leaves the ground, then shadow_blade IDLE and void_spear IDLE for a weapon that glows when the
rest of the family's does not. shadow_blade GET_UP is withdrawn from the list: its redraw rested on a
centre number the assembler had flattened.

## The weapon mask over-claims on soul_reaper, and the weapon-removed box is not fit for vertical questions, 2026-12-09 04:45

The body box removes the weapon and keeps the largest connected component. On ten delivered sheets that
component is a fragment rather than a body, and all ten are soul_reaper: BLOCK, DEATH, FALL, GET_UP, HIT,
IDLE, JUMP, RUN, SPECIAL_ATTACK and VICTORY. Largest component as a share of the remaining body: JUMP 67.6
percent, GET_UP 75.3, DEATH 86.3, BLOCK 86.3, VICTORY 87.3, SPECIAL_ATTACK 91.1, HIT 93.0, IDLE 93.9,
FALL 95.9, RUN 97.1. Every other family reads 98 to 100 percent on one component.

The cause is the weapon mask, not the key and not the drawing. On soul_reaper the finder returns a
component larger than the body it is subtracted from: JUMP 217,665 weapon pixels against 62,400 body
pixels, GET_UP 185,498 against 78,673, DEATH 201,967 against 96,689. For scale, void_spear's largest
weapon mask is 79,786 px and shadow_blade's 72,265. The scythe's blade is long, curved and touches the arm
and pauldron, and the dark plate merges into it, so the component runs from the blade into the figure.

It does not decide verdicts on its own: 6 of the 19 failing rows are fragmented and 4 of the 23 passing
rows are. But the ten rows judged through a fragment are exactly soul_reaper's ten, and its two passes,
JUMP and GET_UP, are the two worst fragments in the library, so those two are the least trustworthy
numbers in the table.

Proposal, in the order it should be done. Repair the finder on soul_reaper so its component stops at the
blade, checked against the frames rather than against a threshold. Then stop using a weapon-removed box
for the vertical question at all: vertical extent comes from figure_head's crown and sole, which excludes
the weapon by construction. The weapon mask stays for the weapon checks. A morphological close, if it is
needed at all, is a second step and not the first.

Band-based scoring is frozen until that re-run happens, and the re-run is one pass of 39 rows.

## Weapon finder: the inflation is in the mapping back, and one condition was not enough, 2026-12-09 04:47

Three changes to hand_locator.weapon_component, each measured in the frame it is given and checked by eye.

1. The extend step now takes a joined component whole only when it is comparable in size to the weapon
   already found, and trims it to the axis corridor when it is much larger. In canonical space this cut
   soul_reaper GET_UP's weapon mask from 94,430 px to 30,213 px, 0.92 of the rest mask to 0.29. It changed
   nothing on JUMP, DEATH, VICTORY or either void_spear IDLE frame.
2. The mask is intersected with the figure it was selected against after the canonical mapping back.
3. The mask is intersected with the incoming frame's own alpha, because the figure the finder carries is
   the unmapped canonical figure and not the ink in the frame it was given. This is where the gross
   inflation was: on soul_reaper JUMP the returned mask was 185,330 px against 122,957 px of ink, so the
   subtraction that builds the body box removed more than the weapon. After the intersection it is
   48,001 px, 0.39 of the figure.

The eye check, which is the part that decides whether this is fixed: not fixed. On soul_reaper JUMP, DEATH
and VICTORY the mask still includes patches of the body, the cape and skirt where the blade crosses the
dark plate, and on void_spear IDLE it now stops at the blade and drops the shaft. So the extend condition
and the two intersections remove the gross over-claim, and the component choice underneath still merges
the scythe into the figure where they touch.

Next step, and it is not another condition in extend: the weapon has to be separated where it crosses the
plate, which means the component selection itself. Until then band-based scoring stays frozen and the
table is not re-run.


## 2026-12-09 05:09 - the weapon-removed body box is deleted, not switched off

Removed from `NERO/tools/band_motion.py`: `body_stats` is rewritten to read the figure's
crown and sole from `figure_head`, and `body_box_series` is gone from the file. Nothing calls it,
nothing is left behind behind a flag.

Why it went, both reasons measured:

1. It kept only the largest connected component of the weapon-removed mask. On ten of the 42
   sheets that fragment is not the body. All ten are soul_reaper, worst JUMP at 67.6 percent of
   the mask lost and GET_UP at 75.3 percent.
2. Inside a single row it was computed two ways. Where the weapon finder returned something the
   frame got the weapon-removed box, where it refused the frame got the plain figure box. One
   series therefore mixed two definitions, and a step between a frame of one kind and a frame of
   the other is a step between definitions, not a step in the pose.
3. The finder that feeds it still over-claims where the scythe crosses the dark plate: on
   soul_reaper JUMP the mask is 185,330 px in a frame holding 122,957 px of ink. There is no
   version of a weapon-removed box that is worth keeping on top of that.

What it cost. The vertical questions lose the weapon silhouette: extent, travel and the
rise-or-fall direction now come from the crown-to-sole height series only, which is the same
measure the placement rule uses, so the weapon is excluded by construction instead of by
segmentation. The box-reversal check that used to fire on the weapon-removed series no longer
fires on the crown-to-sole series, and that check is reported as unjudged on those rows rather
than as a pass.

What replaced it:

- Vertical extent and travel: `figure_head` crown and sole, per frame, canonical grid.
- Band motion: the full silhouette with the weapon in it, bands as fractions of the alpha figure
  box, which is what the player actually sees. The alpha mass guard marks a band whose mass
  leaves the row median unjudged by name; no mask is built to compensate.
- The alpha bounding box is kept for the vertical questions that decided tonight's redraws.
- The weapon glow share is kept for continuity.

Planted weapons. There is no per-row "planted" determination any more: the geometry that would
have said "planted" was the box that was deleted. A row whose gated band (hips, legs) holds the
weapon is named unjudged through the contamination share instead, with the band and the share in
the reason string. Rows that came out that way in this re-run: none so far.

Re-run state. The manifest is being re-judged on the new instrument. 27 of 42 measured rows are
done; 15 still carry the old box and are listed in `rejudge_state.remaining` in the manifest
header. The manifest must not be pushed until that list is empty: a row judged on the old box is
a row judged with a different instrument, and the two do not belong in one table.

## Known limitation, 2026-12-09: the head locator does not find the head on Muse raws

This file says the vertical measure is `figure_head` crown and sole. Measured on the frames as they
are delivered, that measure does not land on the head, on either family. It is recorded here so
nobody adopts it a second time on the strength of this document.

Measured on the eight twin_fangs RUN frames, with the weapon set passed in so both daggers are cut:

| frame | head box ink fraction | weapon boxes found | crown-to-sole | head box overlapping a weapon box |
|---|---|---|---|---|
| 01 | 1.000 | 1 | 643 | 0 |
| 02 | 0.291 | 0 | 752 | 0 |
| 03 | 0.291 | 1 | 852 | 0 |
| 04 | 0.986 | 1 | 645 | 0 |
| 05 | 0.301 | 0 | 788 | 0 |
| 06 | 0.427 | 0 | 846 | 0 |
| 07 | 0.275 | 0 | 750 | 0 |
| 08 | 0.197 | 0 | 824 | 0 |

Crown-to-sole spreads 643 to 852 across one run cycle, ratio 1.325. The single-weapon control,
shadow_blade RUN, spreads 587 to 829, ratio 1.412, so the spread does not separate the two cases and
would not have caught this.

Looked at full size, the returned box is not on the head:

- twin_fangs RUN frames 2, 3 and 6: the box sits on a raised dagger.
  `evidence/2026-12-09_twin_fangs_head_box_on_blade_fullsize.png`
- twin_fangs RUN, all eight frames with the returned box:
  `evidence/2026-12-09_twin_fangs_run_head_boxes.png`
- shadow_blade GET_UP frames 1 and 4, the single-weapon control: the box sits on a raised forearm on
  frame 1 and above the hair on frame 4.
  `evidence/2026-12-09_shadow_blade_getup_head_box_control.png`

On the 1024 rig canvas it lands where it should: shadow_blade IDLE cell 1 gives a 143x129 box at
fig_h 756, GET_UP cell 1 a 125x113 box at fig_h 659, and the master a 167x150 box at fig_h 880, which
matches the module's own calibration note of 171x154 on a 901 px figure. So the measure locates the
head on the rig canvas and not on the delivered frames, in both families: it is not a paired-weapon
problem and not a twin_fangs problem.

One thing was not tested, because main ruled that no further work goes into this measure: this file
describes the measurement as taken on the canonical grid, and the frames measured above were taken as
delivered, before any canonical placement. Whether calling the locator after canonical placement
fixes it is unknown. Nobody should assume either answer.

The ink fraction is not a usable check either way: a box on a blade and a box on a head are both
dense, and the control reads 0.94 to 1.00 on frames where its box sits on the shoulder plate.

## What the vertical gate is, after that finding

The vertical judgement on a row is main's eye on the contact strip. The numbers are not.

- The sole-line series is reported beside every strip, per frame, as information: it is what caught
  the real defect on shadow_blade FALL v02, which rises 98 px into an apex and ends 26 px above where
  it started. It passes and fails nothing.
- Looking at the strips caught both defects that mattered: FALL rising into an apex, and VICTORY
  turning into a guard stance.
- The numbers caught one real pipeline bug, the pinned soles, and one arguable threshold, doom_axe
  IDLE.

That is the division of labour, and no instrument is to be built to replace the head measure.


## 2026-12-09 05:19 - the head locator does not hold on the raw frames, so the vertical question is not measured

Found by the main agent on twin_fangs RUN and confirmed on shadow_blade GET_UP and shadow_blade RUN, in two
families, single weapon and paired: `figure_head.find` works on the rig canvas and does not work on the Muse
raws. The crown it returns on a raw is not the figure's crown.

Consequences recorded here so nobody re-derives them:

- Crown-to-sole is not a measure that can go into the record on raw input. No replacement instrument is being
  built for vertical motion: the gate on a row is the eye on the strip.
- The box reversal check, `box_reversals`, is UNJUDGED on every row from this commit on, not passed and not
  failed. The count is still recorded as information. Unjudged is not a pass and the record does not blur them.
- The head and shoulder reversal counts are recorded as information and do not gate a row. The gate documents
  both bands as reported, not gated; a verdict that rests on one of them is not a verdict.
- What the deleted weapon-removed box cost the vertical questions: the weapon silhouette, entirely. Extent,
  travel and the rise-or-fall direction rode that box, and on the crown-to-sole series they lose it.
- The checks that still decide a row: band motion on hips and legs over the full silhouette with the weapon
  in it, the clip and scale gates, foot slide where the brief plants the feet, and the identity check.


## 2026-12-09 05:22 - the head locator numbers, and the planted rows named by hand

Head locator, on the 8-frame strip the diagnosis measured (twin_fangs RUN), frame order 01 to 08.
These numbers were reported by the diagnosis. They are NOT re-measured by the gate lane and they are
recorded here as the diagnosis gave them:

    crown           318, 192,  81, 302, 193, 130, 174, 124
    sole            961, 944, 933, 947, 981, 976, 924, 948
    crown to sole   643, 752, 852, 645, 788, 846, 750, 824
    head box ink fraction  1.000, 0.291, 0.291, 0.986, 0.301, 0.427, 0.275, 0.197

What they show: the crown moves 237 px between frames 03 and 04 of one clip, and the head box ink
fraction moves with it, from 1.000 to 0.986 on one frame to 0.291 and 0.301 on the next. A finder that
returns the whole head box on some frames and a fifth of it on others is locking onto different objects
frame to frame, which is why the crown-to-sole series cannot carry a verdict on the raws.

Planted weapons, named by hand. `NERO/manifests/planted_weapon_rows.json` holds the list, one line of
reason per row, written from a frame-by-frame look at each strip. It is not a flag, not a threshold and
not a segmentation result, and nothing computes it. Naming a row there retires its fail: the row is
recorded as unjudged with `planted_weapon` in its unjudged checks, and its numbers stay as information.

    void_spear IDLE     the spear butt sits on the ground line at the left of the stance in all six frames
    void_spear BLOCK    the butt is on the ground line beside the left foot in all four frames
    soul_reaper IDLE    the shaft runs down behind the figure to the ground line in every frame
    void_spear GET_UP   already recorded: the planted spear holds the frame box top while the body rises

The rows that stayed failed after that cross-check: doom_axe IDLE v01 and v02, shadow_blade BLOCK, IDLE
and RUN, soul_reaper BLOCK, RUN and VICTORY, twin_fangs RUN, void_spear RUN. Nine of those ten are the
RUN rows and the two holds whose weapon is not on the ground, which is the RUN distribution question the
main agent asked for, not a planting question.


## 2026-12-09 05:33 - the rulings, the five redraws, and the RUN rule

IDLE. Limit raised from 0.006 to 0.012 of figure height by the main agent's ruling, on the labelled contact
sheet of every measurable IDLE row. The number is a proxy and the record says so: the real question on an idle
is whether the weapon arm holds steady, and that is judged on the strip. What the sheet decided: doom_axe v02
at 8.9 px is a slow sway and passes; doom_axe v01 at 27.2 px has the weapon arm going from raised to fully down
and back across six frames, which is a gesture and fails.

RUN AND WALK. Hips and legs travel do not gate locomotion. Vertical oscillation of the pelvis is what a run
cycle is, and a gate that says the hips must not travel is a stance-holding check applied to locomotion. The
travel numbers stay on the row as information and are marked unjudged. What gates a locomotion row instead,
as the main agent named it:
- the loop closes. Judged as the wrap step, frame N back to frame 1, against the class's own adjacent tolerance,
  which is 0.10 of figure height for run and 0.06 for walk. No new threshold was introduced for it.
- at least one foot on the ground in every frame with none floating: RECORDED AND UNJUDGED. The assembler pins
  the lowest pixel of every grounded frame to the baseline, so a frame cannot float by construction and the
  check cannot fail on this instrument. Unjudged, not passed.
- the grounded foot does not slide: RECORDED AND UNJUDGED. The slide measure compares each frame's own support
  reference with the next frame's, so on locomotion a change of support foot reads as a slide, and a run changes
  feet every stride. A per-contact-interval measure does not exist yet. Unjudged, not passed, and not replaced
  by a second threshold.

What the loop check found, hips and legs wrap step against the class tolerance:
    soul_reaper RUN   6.1 px against 76.5, closes, PASS
    shadow_blade RUN 85.1 px against 81.4, does not close, FAIL
    twin_fangs RUN  108.4 px against 91.1, does not close, FAIL
    void_spear RUN  152.8 px against 74.0, does not close, FAIL
    all four WALK rows close: doom_axe 4.0 against 69.1, shadow_blade 37.1 against 68.8, soul_reaper 10.3
    against 68.8, void_spear 13.0 against 61.9

THE REDRAW LIST, FIVE ROWS, as the main agent ruled:
- doom_axe IDLE v01, the weapon arm gesturing across the six frames
- shadow_blade BLOCK, foot slide 116.0 px against 22.2
- shadow_blade IDLE, weapon identity (bright silver blade where the family carries black with a thin rim) and
  weapon arm drift
- soul_reaper BLOCK, foot slide 62.8 px against 6.8
- soul_reaper VICTORY, already rejected by eye for turning into a guard stance; 189.2 px of hip travel agrees

Rows that are failing and are NOT on that list, so the two lists are not confused: shadow_blade RUN,
twin_fangs RUN and void_spear RUN fail the loop-closure check the ruling introduced, and none of the three is a
drawing verdict yet because the loop tolerance has never been tested against a row the eye has approved.


## 2026-12-09 05:34 - rulings on the loop check, and the redraw queue of six

Main agent's rulings on the three RUN rows the loop-closure check failed:

- shadow_blade RUN: PASS. Wrap step 85.1 px against 81.4, which is 3.7 px on an 814 px figure and inside
  the instrument's noise floor. A measure that cannot separate a defect from its own noise does not get to
  fail a row. Recorded as a main ruling on the row; the failing check stays beside it, marked overruled.
- twin_fangs RUN: PASS. 108.4 px against 91.1 on a 911 px figure, 1.19x, which is inside the spread of a
  run cycle where the wrap step is one stride among strides that already vary.
- void_spear RUN: REDRAW. 152.8 px against 74.0, 2.07x. A run that does not close hitches once every cycle,
  forever, and no amount of looking at the art fixes a loop that does not meet itself.

THE REDRAW QUEUE, SIX ROWS
1. doom_axe IDLE v01 - the weapon arm goes from raised to fully down and back across six frames. Hips 27.2 px
   against the raised 13.8 px idle limit; the gesture, not the number, is the reason.
2. shadow_blade BLOCK - foot slide 116.0 px against 22.2.
3. shadow_blade IDLE - weapon identity: bright silver blade where the rest of its family carries black with a
   thin rim; weapon arm drift 26.6 px against 13.6.
4. soul_reaper BLOCK - foot slide 62.8 px against 6.8.
5. soul_reaper VICTORY - already rejected by eye for turning into a guard stance; 189.2 px of hip travel
   against 90.2 agrees.
6. void_spear RUN - loop does not close: wrap step 152.8 px against 74.0, 2.07x.

The two locomotion checks left unjudged stay unjudged, and the record keeps the reason: the contact check
cannot fail on this instrument because the assembler pins the lowest pixel to the baseline, and the slide
measure cannot tell a change of support foot from a slide. Neither was replaced by a second threshold.

Totals after the rulings: 33 pass, 6 fail, 3 unjudged, 64 unmeasurable.

## Known limitation, 2026-12-09: the slide measure cannot separate a change of support foot from a slide

`foot_slide_px` takes one contact group per frame. It labels the bottom 2 percent of the figure into
connected groups and keeps the lowest as the support reference, then carries that reference forward by
nearest column. On a two-foot stance that holds fine, because both boots are in the band at the same
height and the reference is one of them. It breaks the moment one boot sits higher than the other: only
the lower boot is in the band, so the support reference is whichever boot happens to be down.

When the support alternates, the reference alternates with it, and the number reported is the distance
between the two boots rather than the travel of either. Nothing has slid, and the measure says a foot
moved most of a cell width.

shadow_blade BLOCK v02 is the case that names it. The row reported 736.8 px against a 20.0 px limit.
The aligned reference sat at x 207.7, 874.7, 212.7 and 949.5 across the four cells, with exactly one
boot on the ground line in each cell and the other lifted 21, 34, 24 and 57 px, the support going
left, right, left, right. The reference was changing feet four times. The row was rejected by eye for
that same shuffle, so the number and the eye agreed on the defect and disagreed on what it was.

A second cause gives the same symptom and is not the one at work here: where a pose puts the weapon
tip lower than the sole, the band picks the weapon up as the contact group. Main predicted that for
BLOCK in advance. It did not happen on BLOCK, where the lowest pixel is a boot toe in all four cells,
checked at full size. Both causes are live on other rows, and the measure cannot tell either of them
from a slide.

What follows from it:

- The slide number is information on every row. It is not a verdict on its own, on any class, however
  large it reads.
- For a hold class the gate is the eye on the base crop: every cell at full size on a dark canvas,
  cropped to the base rather than the whole figure, with the ground line drawn and the planted boot
  marked. That crop is what rejected BLOCK v02, and the numbers above are what made the crop readable.
- The measure was not tuned to this case, no second threshold was added, and no per-row flag was
  invented for it. A threshold cannot separate the two things it cannot distinguish.


## 2026-12-09 06:14 - delivered records of redraw rows marked superseded, not deleted

Rows on the six-row redraw queue that carried a delivered record in NERO/manifests/rows.jsonl dated 2026-12-08
are now marked `superseded`, with the ruling date, the reason and a note that the frames are still in the repo.
Nothing was deleted. A record of a delivery that was later rejected is worth keeping, and a record that silently
disappears is how a later session concludes the row was never drawn. shadow_blade BLOCK has no delivered record
in the file at all, so there was nothing to mark there.


## 2026-12-09 06:30 - soul_reaper BLOCK leaves the redraw queue: it is derived now, not drawn

The six-row queue in this record listed soul_reaper BLOCK for its foot slide. That row has since been rebuilt
by the drawing lane as a derived row: one drawn frame, the other three cells resampled from it by
NERO/tools/derive_held_row.py, uniform whole-layer scale per axis, vertical anchored on the sole line. The
reason it was rebuilt is that three drawn attempts could not hold a stance: the model treats every frame as a
new pose and alternated the scythe up behind the shoulder in frames 1 and 3 with the weapon low across the
body in frames 2 and 4.

It is not a redraw any more. v01 passes every check the instrument can make: hips 1.0 px against 27.1, legs 1.7
against 27.1, hips reversals 0 against 1, foot slide 7.7 against 13.0, contact band centroid within 0.9 px
across the row. The main agent read the strip on 2026-12-09 and accepted it.

The queue is therefore five rows, not six: doom_axe IDLE v01, shadow_blade BLOCK, shadow_blade IDLE,
soul_reaper VICTORY, void_spear RUN.

The pack record is a new line in NERO/manifests/rows.jsonl dated 2026-12-09 carrying a `supersedes` field that
names the 2026-12-08 delivery at the same sheet path. The old line is kept, and it points at the new one, so a
reader cannot take the delivery as the current state of the row. One open question is recorded there: the
delivered v01 peak is 0.970 / 1.020 and the 0.955 / 1.030 peak is a candidate rendered beside it and awaiting
the main agent's choice.


## 2026-12-09 06:34 - soul_reaper BLOCK final: the 0.955 peak is delivered, and the 06:30 numbers are superseded

The 06:30 section above carries the numbers of the 0.970 first attempt (hips 1.0, legs 1.7, slide 7.7). That
render was superseded within the same session, and the delivered row is the 0.955 peak. Final figures, from
the drawing lane's commit 489b9e39 and the parameter record it names:

    delivered brace   cell 1 1.000; cells 2 and 4 at 0.9775 and 1.015; cell 3 at 0.955 and 1.030
    cells             804, 786, 768, 786 px tall; 709, 719, 730, 719 px wide; sole at 968 in all four
    contact centroid  472.9, 472.2, 470.9, 472.2, a spread of 2.0 px
    instrument        hips step 1.4 px against 27.1; legs step 2.1 against 27.1; hips reversals 0 against 1;
                      foot slide 11.8 px against 13.0, per-step 10.9, 11.8, 11.8

The basis was the main agent's choice on the full-size comparison of the two peaks: at 0.970 the head barely
drops and the compression has to be pointed out. His earlier figures for the half cells did not halve the peak,
the drawing lane caught it and rendered the smoother version, and the peak question is closed.

THE SLIDE NUMBER CARRIES A QUALIFIER AND THE QUALIFIER TRAVELS WITH IT. The 13.0 px limit is not this row's own
foot: the instrument borrowed it from the family median foot length of 52 px because both boots touch in every
cell, so the row has no single-contact frame to measure a foot on. The 11.8 is a pass against a borrowed limit,
and the contact centroid moving 2.0 px says the feet are not travelling. Recorded, not tuned.

Both superseded renders are kept and named so the values stay traceable rather than gone:
- NERO/anim/soul_reaper/anim_soul_reaper_BLOCK_4x1024_peak0970_comparison.png (brace 1.000, 0.985:1.010, 0.970:1.020, 0.985:1.010; cells 804, 792, 780, 792; slide 7.7)
- NERO/anim/soul_reaper/anim_soul_reaper_BLOCK_4x1024_half0985_comparison.png (brace 1.000, 0.985:1.010, 0.955:1.030, 0.985:1.010; cells 804, 792, 768, 792; slide 17.2, over the limit)
The parameter record at NERO/manifests/drafts/soul_reaper_BLOCK_derived_params.json carries the base frame's
sha256, the delivered brace, both comparisons and the slide note.


## 2026-12-09 07:45 - library inventory against the brief, and a defect it found

NERO/docs/INVENTORY.md is the full inventory: 8 families x 13 animations, the state of every cell, the frame
count against the brief's 640, and every cell that is not missing named with the evidence behind its state.

What it says, in one line: 42 of 104 rows have a sheet, 262 of 640 frames exist, 8 rows are accepted final
(7 before the reference method, 1 under it), 4 are rejected and on the redraw queue plus doom_axe IDLE which is
on the queue with two later versions and no acceptance recorded, 27 are drawn or delivered with no acceptance in
the record, 3 are ambiguous, and 62 were never drawn.

The defect it found: a `no_frames` filler row shadows a sheet that lands later, so shadow_blade DEATH and
VICTORY read as never drawn while their sheets sat on disk. Fixed in verdict_governing.py and both are judged
now, both passing.

## 08:10, main's rulings on the 27 D strips, the two full-size judgements, and the capacity correction

**The acceptance standard, as main stated it and as it is to be read from here on:** a row is accepted on
instrument plus main's eye on the contact sheet, not at full size. It is an honest standard rather than a
perfect one and it is the only way through 640 frames. Where a row was judged at full size, the record
says which scale.

**Accepted, 24 rows**, on instrument and contact-sheet eye: soul_reaper IDLE, void_spear IDLE,
void_spear BLOCK, void_spear VICTORY; the four WALKs (shadow_blade, soul_reaper, void_spear, doom_axe);
the three HITs (shadow_blade, soul_reaper, void_spear); shadow_blade ATTACK_1, void_spear ATTACK_1,
shadow_blade ATTACK_2, soul_reaper ATTACK_2, soul_reaper SPECIAL_ATTACK; the three GET_UPs
(shadow_blade, soul_reaper, void_spear); soul_reaper JUMP, void_spear JUMP; soul_reaper FALL,
void_spear FALL; soul_reaper DEATH.

**Redraw, 2 rows**, main's ruling. soul_reaper ATTACK_1: frame 4 carries a bright red horizontal smear
across the figure, a broken frame inside a row the instrument passed, which is why the eye check exists.
shadow_blade SPECIAL_ATTACK: the shaft changes width between frames, a weapon identity failure, the
defect the reference method was built to stop.

**Full-size judgements made by the motion gate, 2 rows.**

doom_axe WALK: accepted on instrument and full size. Loop closure 4.0 px against a 69.1 px limit, pass,
which is the check that gates a walk; hips 16.5 and legs 16.6 recorded and not gating under the 05:21
ruling; foot slide 36.9 against 22.5 unjudged, because slide is judged on idle and block only. At full
size at least one boot is on the ground in every frame, lowest opaque pixel 963 to 968 against a 966
baseline, so no float and no pop. The white sliver is a thin bright ground-contact line under one or both
boots, 2 to 5 px, under both in f1 and under the right boot in f8: cosmetic, not the sole painted white,
and it is in the alpha so where it appears it sets the frame's lowest pixel. Recorded as cosmetic.

void_spear DEATH: queued for redraw, 6 frames. First reason: the class's own gating check is unjudged.
Death gates on figure-box reversals of 1 or less; the recorded value is 2 and the check is marked
unjudged because the crown-and-sole series does not hold on the raw frames, so the row's pass rests on
hips 50.2 px with 1 reversal and legs 88.3 px with 2 reversals, and death gates on neither. A row with no
verdict on its class requirement, wearing a pass, is worse than a fail. Second reason: the ground plane
does not hold. f1 has the front boot 49 px above the rear boot's contact; f6 has both boots 16 to 29 px
above the baseline with the spear butt as the lowest pixel, so the character floats about 30 px upward on
the last frame of a death. Measured in the raw cells as well (raw cell 1's lowest ink is a 27 px sliver at
the toe, raw cell 6's is a 4 px sliver at the spear butt), so it is in the drawing, not the matte or the
assembler. Everything else reads correctly: monotonic sink, the spear plants as a prop, the head bows, the
last frame is a kneel. The redraw fixes the ground plane, not the motion.

**Capacity correction.** Masters exist for shadow_blade and twin_fangs only, so IDLE can be derived for
two families today; the other six families each need one master drawn first, which buys five frames per
row rather than six. Six drawings for 30 frames saved is worth it and is not free. The derived method is a
shortcut through two classes, not a shortcut through the library: of the 13 classes one is proven (BLOCK),
two are designed and unproven (IDLE, the held portion of VICTORY), and ten are out of scope by the spec's
own rule, and 304 of the 378 missing frames are force work that must be drawn frame by frame.

**A generator defect found while making the box_mode change.** Running `verdict_governing.py` today merges
its cache back in and re-inserts the three pre-rename doom_axe IDLE keys (v01 fail, v02 and v03 pass), two
of which name sheets that no longer exist. So a regeneration today would restore paths that are gone, which
is the fifth record-and-disk disagreement of the night and the only one inside a generator. The box_mode
passthrough was reverted with it rather than shipped untested: the change is one line in the record
assembly, and `judge()` does return `box_mode`, but the run that was meant to prove it never re-judged the
row because `--force` was not in the arguments, so the field is still unproven. All 106 rows stay marked
`figure_box.recorded: false` with the reason, which is the honest state: 16 rows have a raw box file and 90
have none, and no row records whether its verdict used one.

## 08:36, soul_reaper VICTORY: the rejection stands and the instrument pass sits beside it

Main's ruling, 2026-12-09 08:35. The row is **rejected on the stance clause**, and the instrument result is
recorded next to it in full rather than instead of it: frame mode, pass on the two band steps, hips 68.0 px,
legs 74.3 px, and foot slide 495.3 px against a 33.0 px limit recorded and unjudged for the victory class.
The reason, in one sentence: the instrument measures band motion and does not measure a stance clause, so a
pass here is silent on the thing that rejected the row. It is not marked unjudged, because it was judged, by
main, and an instrument that cannot see the defect does not get to overrule the verdict that saw it or erase
its own result.

The artifact carries it as `row_state: rejected` with `instrument_result: pass` and a `read_this_first` line,
so a reader cannot take the pass at face value. The general rule is written in `NERO/README.md` under
"Instrument verdict and human verdict": the human verdict governs the row's state, the instrument result is
recorded beside it with its limits named.

On the number itself: 495 px of slide against a 33 px limit on a row whose slide is a support swap is exactly
why slide is unjudged for the class. That is fine. What was not fine was a reader taking the pass at face
value, which is what the field now prevents.

## 09:30, the queue: masters first, and the arithmetic behind it

Main's ruling 2026-12-09, and this document is the queue's only home.

**Order.** The five masters go at the front, ahead of everything except the two redraws already committed:
soul_reaper, doom_axe, war_hammer, war_claws, twinblade. Then the two redraws, soul_reaper ATTACK_1 at six
frames and shadow_blade SPECIAL_ATTACK at ten. Then the victories, then the rest family by family, finishing
a family before starting one.

**The arithmetic.** A family's three hold classes are sixteen cells: IDLE six, BLOCK four, VICTORY six. With
an approved master in place, IDLE comes from the master at no further drawing, BLOCK costs one drawing and
VICTORY costs two, with the master as frame one and the peak held. So one master frame plus three drawings
closes sixteen cells.

**The derivation, from the cells, because a total nobody can reproduce is not a number.** Per family the
three hold classes are sixteen cells: IDLE six, BLOCK four, VICTORY six. What it costs to close them depends
on one thing only, how many drawings VICTORY takes, because IDLE comes from the master and BLOCK derives from
it for free (shadow_blade BLOCK from one drawn frame, twin_fangs BLOCK from the master itself).

- Modelled shape, the one in the lane's table and in main's ruling: one master plus two VICTORY drawings is
  three images for sixteen cells, so thirteen saved per family. Five families is fifteen images for eighty
  cells, **sixty-five saved**, and the masters are inside that fifteen rather than on top of it.
- Measured shape, from the only VICTORY actually built: soul_reaper VICTORY took three drawings plus the peak
  held, four images for six cells (`4bc912d3`, and `DRAW_LOG.md` line 41). With the master that is five images
  per family, eleven saved, and five families is twenty-five images for eighty cells, **fifty-five saved**,
  which is the figure the lane published.

So both totals are reproducible and they differ by one thing: whether VICTORY costs two drawings or four. The
fifty-five is the number for the shape that has been built once; the sixty-five is the number for the shape
that is planned. Neither is wrong and the document should not carry one without the other, because a queue
ordered on sixty-five is a queue that will look ten images short the first time a VICTORY is drawn.

One correction to the lane's own line, offered without editing their file: it says eleven of the sixteen cells
are saved by the master alone. The master alone replaces IDLE's six cells for one image, a net five; eleven is
sixteen minus five, which mixes a cell count with an image count.

**The stronger reason, which outranks the ratio.** A master is a prerequisite, not an optimisation: the
reference method needs a family's approved master as reference image two for every other row in that family.
For a family with no master, the hold classes are not the only thing blocked, and the marginal cost of the
master is zero against work that cannot start without it.

**Where the pack stands, measured from the artifact at 09:30, not counted by hand.** 107 rows: 41 pass, 3
fail, 3 unjudged, 60 unmeasurable. 47 rows have a sheet, holding 290 of the brief's 640 frames. Hold classes
by family: shadow_blade IDLE, BLOCK and VICTORY all pass, so shadow_blade is closed at thirteen rows; twin_fangs
IDLE and BLOCK pass with VICTORY still to draw; doom_axe IDLE passes with BLOCK and VICTORY to draw; the other
five families have none of the three.

twin_fangs BLOCK was built on the derived method at 09:28 and judged in its recorded mode, fixed box and row
mask: pass, hips 3.3 px and legs 6.0 px against 13.8, foot slide 14.3 against 17.5. It had been sitting in the
artifact as `no_frames` while its sheet was on disk, which the write gate now refuses.

**The drawn_frames log cannot corroborate capacity.** `NERO/manifests/drawn_frames_2026-12-09.jsonl` holds 95
frame records and only 6 of them carry a timestamp, so it cannot say when the other 89 were drawn. It was cited
once as evidence for a frames-a-night figure and that citation is withdrawn. The fix belongs to the lane that
writes the log, and until records carry their time no capacity question can be answered from it.

**The capacity figure, on one leg.** 210 images a day divided by a 31-call run is about 6.8 runs, times the 15
usable frames a run measured on 2026-12-09 is about 100 usable frames a night. The 31 calls all landed between
00:02 and 00:28, which is what shows the cap is a daily balance rather than Muse's two-per-35-minute window:
thirty-one calls passed in twenty-five minutes. What is unmeasured is the Shorts lane's share of the day, and
there is no meter for it in reach, so the remaining balance is closed only by a test call.

## 09:50 - master_check runs again, and the derived check was pointed at the writer

`master_check.py` could not run at all tonight: its first check unpacked
`check_prompt_numbers.check_all()` as two values and that function returns three
`(checked, mismatches, skipped)`, so it raised before a single frame was checked, and a tool that dies
before checking looks exactly like a tool that found nothing. It now unpacks three, turns a raise or a
bad unpack into a named refusal, and refuses on a zero prompt population. Two injections prove it: a
two-value return gives "no longer returns (checked, mismatches, skipped); it returned 'tuple' of length
2. Refusing to run a frame check...", and a zero return gives "the prompt check read 0 frame prompts.
That is not a pass". `build_prompts.py` refuses on a shape change and fails the build on a skipped
prompt.

**The derived check was checking against the wrong writer.** `check_derived()` re-derived the hand and
the head with the weapons lane's `build_weapon_frame_prompts.family_row`. That function no longer writes
these prompts: `NERO/tools/limb_spec.py` does, through `frame_spec(anim, frames, family, i)`. On
shadow_blade IDLE frame 1 the old re-derivation returns hand (84, 750) and head (457, 254) against the
file's (283, 623) and (264, 690), and it disagreed on all 160 frames of the two derived families. It also
reported those 640 disagreements as "hand and head absent", which is 640 lines that look like
measurements and are one broken pattern.

The check now re-derives each frame with `limb_spec.frame_spec`, the writer itself, 0-based, and
compares the stated hand, head and four joints to it: 160 frames of shadow_blade and twin_fangs, in the
space the prompt states (x from the body centre line, y above the ground line). A pattern that matches
nothing is reported once, as "not checked", and never as a row of findings. Fault injection on
shadow_blade IDLE frame 1 (lead hand 283 to 284, head 264 to 265) is caught as `lead_x stated 284,
derived 283` and `wx stated 265, derived 264`, and the clean file passes.

**Masters machine-checked, first time tonight.** All three masters on main pass both gates, the prompt
set (640 full, 320 compact, 160 derived) and the frame:

| master | components | figure px | share of canvas | notes |
| --- | --- | --- | --- | --- |
| master_shadow_blade.png | 1 | 214725 | 20.5% | - |
| master_twin_fangs.png | 5 | 197279 | 18.8% | 6 px speck outside the figure at [463, 644, 464, 646], whitened in the clean copy; a speck on a master returns in every frame of its row |
| master_soul_reaper.png | 1 | 162343 | 15.5% | - |

No master was modified and no limit was touched to reach these. The drawing lane can read a master as
machine-cleared on these two gates; a row still needs its own frame judgement.

## 09:58 - what a held row can and cannot express

A hold class is not the prompt curve. `NERO/tools/derive_held_row.py` takes one drawn frame and
produces the rest of the cells from those same pixels, by three bounded fractions along a per-cell
arc: compress (the body above the hip line shortens, max 0.06), drop (the hip line descends, max
0.08), widen (the stance widens about the body's own axis, max 0.04), with compress plus drop capped
at 0.12. The remap is a three-segment vertical resample with a ramped horizontal widening, and the
sole is pinned to the baseline on every cell.

That is what the numbers on a derived IDLE are: the head bob is compress and drop; the body centroid
moves 0.1 px because the widening is symmetric about the body's own axis and cannot move it; the blade
spread is zero because the weapon is resampled with the same uniform scale as the body, so its angle
relative to the body cannot change.

Expressible: a squat, a stance widening, vertical breathing.
Not expressible: any rotation (no torso counter-rotation, no shoulder roll), any lateral translation of
the upper body independent of stance width, any change of limb angle (arms and weapon are carried as
pixels), and any asymmetry.

A weight shift is therefore two warps, not one parameter: a lateral shift of the upper segment ramped
through the hip band (a shear, cheap, moves the centroid), and a torso rotation (needs a rotate step,
softens edges at non-integer angles, changes figure height and head x, which the ground line and the
centre line key on). Main's 2026-12-09 ruling recorded in that tool's docstring is that a warp variant
is not delivered, so adding one is a decision about the delivered method, not a code cost. Not built:
waiting on that decision.

Gap found while reading the records: there is no `soul_reaper_IDLE_derived_params.json`. The records on
disk are shadow_blade IDLE and BLOCK, twin_fangs IDLE and BLOCK, doom_axe IDLE, soul_reaper BLOCK. If
the soul_reaper IDLE row was derived, its parameter record is missing, and the method is supposed to
record the source, its hash, the three parameters, the arc and the applied pixel numbers beside the
strip. Which method made that row is a question for the assembly lane, because a drawn row's numbers
come from the prompt curve and not from the remap.
