# What the master gate must fail on

Written 2026-12-09 after the gate failed a clipped master and then failed to fail a detached weapon in
the same morning. Both times the number it needed was already in its hand: it printed "2 components" and
passed, and it printed an alpha box starting at y 0 and passed. So the rules are a list here, with the
measurement each one uses, and this list is the thing to check against when a new failure mode appears.
A gate added to one defect at a time will keep missing the next one.

Every rule below is implemented in `NERO/tools/master_check.py` unless it names another file, and every
one of them is a failure, not a note. A note is for something a human should look at; a failure is
something the gate refuses.

| # | The gate fails when | The measurement | Where |
| --- | --- | --- | --- |
| R1 | the ground is not clean white | share of the border ring with every channel at or above 245, and the four corner pixels; 99.5 % required | `master_check.check_frame` |
| R2 | there is a second object on the frame | connected components of the non-ground mask with 8-connectivity; any component other than the figure with **200 px or more** of opaque area fails. Under 200 px it is an artefact: the clean path whitens it and the note records its box and area, and the removal goes in `ARTEFACT_LOG.md` | `master_check.check_frame`, `SECOND_OBJECT_PX` |
| R3 | the drawing comes near a canvas edge | the object box from the frame's alpha (or from the non-white mask when the frame is opaque), margins to all four edges; **8 px minimum** on every side | `master_check.check_frame`, `EDGE_MIN` |
| R4 | there is no figure | largest component as a share of the canvas; 0.5 % minimum | `master_check.check_frame` |
| R5 | the prompt set disagrees with its sources | every frame prompt re-derived from `limb_spec` and the weapon and character models, and the compact set re-checked against the full set; any mismatch fails | `master_check.check_prompt_set` |
| R6 | the character is a different build | head width, head height, waist span and leg length as ratios of body height against `character_drift_baseline.json`, 12 % relative tolerance | `character_drift.py` (screen, see below) |
| R7 | an armour tier does not grow | the top tier's ink that falls more than 6 px outside the tier below it, as a share of the top tier's own ink; **6 % minimum** from tier 2 to tier 3, reported beside the ink box width, which is reported but is not the gate | `prep_armor_tier.py --previous` |

### Why R7 is the ink outside the previous tier and not the ink box width

A bounding box cannot see a mass that arrives inside the box. On void_sovereign the tier 3 eclipse ring and
shard crown both land inside the outline the pauldrons already set, so the width moved 2.27 % while 8.16 % of
tier 3's ink sat where tier 2 had none. The width alone would have called that ladder flat.

Two known answers decide it, both measured on delivered files on 2026-12-10 with the same 6 px rule:

| family | ink box width t2 to t3 | new ink outside tier 2 | the eye |
| --- | --- | --- | --- |
| night_stalker | +23.65 % | 29.67 % | passes |
| shadow_hunter | +10.88 % | 14.77 % | passes |
| iron_reaper | +5.68 % | 10.53 % | passes |
| void_sovereign | +2.27 % | 8.16 % | passes |
| infernal | +3.69 % | **2.73 %** | **fails** |

The accepted cases run 8.16 % to 29.67 % and the one failure sits at 2.73 %, so 6 % separates them with room
on both sides. Infernal is the failure the metric was tested against: its tier 3 added a heavy spiked collar
and layered skirt plates, both the right parts at the wrong scale, and the eye read tiers 2 and 3 as one
picture. The width alone did not separate them either, at 3.69 % against void_sovereign's passing 2.27 %.

R7 is a gate from 2026-12-10 on main's ruling, with both cases recorded above as its proof. The ink box width
stays in every delivery as a sanity check only: it catches an outline that balloons or collapses absurdly, and it
is not the ladder gate. The two numbers that demote it are void_sovereign passing at +2.27 % width while infernal
failed at +3.69 %, so the width ordered the two cases backwards. A check that orders its cases backwards is worse
than no check, because it hands out a clean number to hide behind.

### R7 does not transfer to the weapon ladders

Measured on the eight delivered weapon ladders on 2026-12-10, the same 6 px rule: width change from tier 2 to tier
3 runs -55.44 % (war_claws) to +6.44 % (twinblade), and new ink outside the previous tier runs 8.21 % (void_spear)
to 94.12 % (twinblade). Both numbers are noise on weapons, and the reason is structural rather than a bad
threshold: a weapon's tiers are separate drawings of the same object in different poses, so the tier below is not
a baseline the tier above stands in. Two different poses barely overlap, which is why twinblade reads 94 %, and a
blade that turns end-on reads 8 %, and neither says anything about whether the ladder grew.

Armour is the case the rule fits: the same body in the same pose, so the previous tier's silhouette is a real
baseline and the ink outside it is the mass that arrived. The weapon ladders stay on their own rule - the envelope
along the long axis, checked on the delivered file, plus the eye, which is how all eight were accepted.

## The gate validates the machine, not the drawing

This goes above every other rule in this file, because it is what the two days of green numbers were actually about.

Every row in this tree is composed. A master sprite is placed by a declared transform - grip, angle, scale, carry, layer
offset - and the composer writes the row. So a measure that compares a distance on the row with the same distance on the
master is comparing a rigid transform with itself. It reads 1.000 because the transform is rigid, not because the drawing
is right, and it cannot fail for any reason that lives in the art.

What the gate can honestly check is the machine: that the composer put the sprite where the declaration says it should be,
at the angle, scale and carry it says, inside the cell it says. That check is falsifiable and it is ours to get right.
Whether the weapon is drawn well is judged by looking at it, which is what the strips are for, and no measure we can build
will tell us that.

Two days of green numbers were being read as though they said something about the art. They never did. The honest
structure is a gate that checks the pipeline and a person who checks the drawing, and a report that says which of the two
it is reporting on.

## A measure names its anchor, and reports not applicable when the anchor is missing

This is the rule the three withdrawals below are instances of, and it goes first because it is the general one.

Every measure divides the drawing by something: the master's own reading of the same feature, the figure's height, the
grip axis, the declared blade angle. That thing is the anchor, and a measure is only meaningful where its anchor is
present and is the thing the measure believes it is. Three measures in this gate were withdrawn or corrected inside one
night for the same reason and not three different reasons:

- **haft thickness** was anchored to a quantised pixel count that changed with the cell, so the same thirteen rows
  changed verdict on eight of them when only the canvas changed.
- **width over figure height** was anchored to a figure span that, on a weapon-only row, was the weapon's own bounding
  extent and therefore moved with the pose: the head moved a fifth of a percent and the ratio crossed a five percent band.
- **head length, area, overlap and width** were anchored to a box the gate invented when the hand locator refused a
  master, and that box landed on different flame lobes as a blade swung.

So: a measure names its anchor in the code beside the call, and where the anchor is missing it reports NOT APPLICABLE with
the reason. It never substitutes a denominator of its own choosing, and it never reports a pass. A row whose whole measure
set is not applicable is UNMEASURED, which is a state and not a pass, and a report that shows such a row green is
reporting the absence of a question as the answer to one.

## Rules that are screens, not verdicts

- **Text and watermark shapes.** Components whose shape is glyph-like are noted, never failed: the
  measure is a shape heuristic and a strap end can look like a glyph. A human reads the note.
- **Character drift, R6.** The four ratios separate a changed build from a changed pose only partly: a
  three-quarter turn narrows the shoulders and a raised arm moves the waist minimum. As built it flags
  all three 2026-12-09 block tests (head width 0.157, 0.197, 0.330 against the canonical 0.134) and it
  also flags three delivered masters whose difference is pose, so it cannot yet be called a gate. It is
  recorded in `character_drift_history.csv` and its tolerance must not be widened to make a delivered
  master pass; the measure needs to become pose-aware first.

## The two misses this list came from

1. **A clipped master passed.** The crown's spikes left the top of the canvas and the alpha box started
   at y 0. The gate checked ground, components, specks and text, and nothing about distance to an edge.
   R3 is the rule that would have caught it, and it now does, with the margins printed on every pass so
   the numbers are on the record rather than a bare PASS.
2. **A detached weapon passed.** The weapon stood beside the figure, the hands held nothing, and the
   gate printed "2 component(s)" and passed because the second component was a 4 px speck and the
   figure-plus-weapon were one blob where the haft touched the arm. R2 now fails any second object at or
   above 200 px, and the note about the speck is a note, not a pass.

## The ground line is an anchor, not a floor

Decided 2026-12-10, from the shadow_blade t3 frame set. The ground line is a placement anchor for the
soles. It is not a floor. A weapon may cross it and draws in front of it, because the character is
nearer the camera than whatever the game puts at that line, which is true of every sprite in a side
view. On that set the blade crosses the line on 12 of 13 rows, by 74 px (BLOCK) to 153 px (WALK), with
IDLE 142, JUMP 136, DEATH 132, VICTORY 126, HIT 124. That is geometry, not a defect: a 620 px blade
held at waist height on a 900 px figure cannot hang without passing the line. The only hard limit is the
canvas edge plus the declared margin: R3 on a delivered master, the cell's own `edge` on a composed
frame. This was decided rather than measured, so it is not to be re-measured as a defect.

### Three limits that are not the same limit

The same night produced three numbers that each read as "the row fits" and each measure a different
thing. They are written down together because confusing any two of them is how a clean report gets
believed.

- **The hand limit.** `WX`/`WY` in `limb_spec`, derived from the cell, and what the fit clamp measures.
  A row can satisfy it and still be wrong.
- **The row cell.** `limb_spec.row_cell` sizes the canvas to the row's declared travel. It does not see
  the blade below the ground line: it returns 1536 for shadow_blade WALK, whose tip reaches y 1513,
  153 px below the ground.
- **The canvas edge plus margin.** The only wall.

The evidence is that `clamp_audit.py` reports zero clamped frames for all thirteen shadow_blade rows
while four of those rows are composed at a cell that does not hold their ink inside the declared 40 px
edge: SPECIAL_ATTACK 25 px, WALK 22, IDLE 33, JUMP 39. Both numbers are right. The hand was measured
and the blade was not.

Rule: a check that reports "fits" must name which of the three it measured, and the answer that matters
is always the third.

## A record's name is a claim about its contents, and one of them was false

Every 1024 record was opened and its frame 1 read against its family's weapon block. 44 records looked at, 31 hold the
weapon they are named for, and 13 do not: every shadow_blade record shows a plain straight sword with a simple
crossguard and a round pommel, with none of the openwork winged guard, the two horns, the red cross burst or the spiked
finial the block's identity test requires. The pipeline's own shadow_blade rows do show those, so the build is right and
the records are a different weapon. The list is in `NERO/manifests/record_integrity.json` with what each record
actually shows, and `weapon_gate.find_sheet` refuses to return a quarantined record, so nothing measures a weapon
through a picture of another one.

This is the same fault as a pointer that resolves to nothing, one step earlier: a name that resolves to the wrong
object. The check is a look, it costs minutes, and it is the only thing that can establish it.

**The rule that follows, and it is the important half: a record does not enter this tree until it has passed its
family's identity test.** Not audited afterwards - tested before it is accepted. The failure here was never that the
check was wrong; no check ran at generation time, the names were taken as evidence of contents, and it went unnoticed
for two days across thirteen files. An identity test per family already exists as a sentence in every weapon block
("one broad straight greatsword with an openwork winged guard ... is this weapon"), and a record that cannot show the
sentence's features is refused at the door rather than quarantined later.

The cost is on the debt list in `NERO/docs/draw_debt_2026-12-10.md`: 13 draws, parked behind the user's answer on the
Muse allowance, and the pipeline's shadow_blade row named there as the only true picture of that weapon until they are
redrawn.

## Which gates are trusted and which are waiting

A gate that has never rejected anything is a formality. This list is the record of that, so a reader opening this
file can see which checks are proved and which are waiting, instead of inferring it from what is missing. A gate moves
to the trusted column only when `NERO/tools/gate_self_test.py` builds it a known-good case and a deliberately broken
one and it passes the first and reports the second.

| Gate | Proxy for | Proved | Waiting |
|---|---|---|---|
| `clip_gate` | the weapon leaving the frame | yes: delivered frame clean, ink slid to an edge reported as `(1, 'left')`; margin is `limb_spec.EDGE_PX`, not a constant of its own | - |
| `figure_box` | the figure being the size the cell declared | yes: delivered frame measures 616, squashed to 60% measures 0.601 of source | - |
| `head_box` | anatomy: the weapon head found where the pose puts it | yes: a delivered frame where the finder fires, and the same frame with the head erased reporting no head with a reason | fires on only part of what it is handed - see below |
| `weapon_gate` | weapon size and place | the angle measure: -5 and +355 now give the same 5 degrees; head overlap, head area and blade width are out of the verdict | blade length fails the delivered set and is under investigation - see below |
| `weapon_gate` haft thickness | the haft staying the same thickness as its own master | the band is calibrated 0.80 to 1.20 from the accepted p10/p90 | **not proved, and it cannot be until the measure is continuous - see below** |
| `pad_delivery` | the delivered margin | no | no pinned case |
| `band_motion` | the row moving through its bands, on the ground row its cell declares | yes: omitted ground row refuses, declared row read from the sheet name, support column on a delivered cell; the blade case holds to 1.5 px against 19.9 px ink-anchored | - |
| `build_anim_sheets` | content inside the top margin and the bottom canvas edge, and the figure layer pinned to the declared ground | yes: both edges, a weapon layer refused with exit 2, a figure layer pinned with `sole_pin_px` 0, JUMP excluded by name | the weapon layer's pose transform is not owned by this tool |
| `weapon_mask_scale_check` | mask scale | one pinned case | bad case not yet built |

### Every haft number in this file is withdrawn

**Read this before the three sections below.** The haft thickness ratio, the continuous width, the station widths, the
0.412 to 1.220 spreads, the master's 31.48 against 15.53 to 16.55, the 12.2 and 26.7 percent fire rates, the sprite's
19.48 px, the expected 14.51 px and every ratio computed against it were all measured on a component that is not the
haft. `head_box.haft` selects every mask pixel under 32 px thick and then takes the largest connected component; on
shadow_blade ATTACK_1 frame 1 that is 30,320 of the figure's 38,478 pixels, and the component it returns is 12,504 px
in a 384 by 212 box - a piece of the figure.

None of those numbers is evidence about a weapon and none should be quoted. They are kept below rather than deleted
because the reasoning that produced them is the record of how the isolation fault was found, and because a reader who
finds the old figures in the git history needs to find the withdrawal beside them. The sections below are the trail, in
order, ending in the discovery.

### The haft thickness measure is quantised, so its band has about one step of resolution

`head_box.haft` returns `2 * median(distance transform)` over the haft pixels, and a distance transform on a mask only
takes values at its own steps. One row's thickness, frame by frame: 14.5, 15.6, 8.5, 6.0, 10.0, 14.1, 14.0, 10.0. Near
a 14.5 px master one step is about 14 percent, and the band is 20 percent, so the gate has roughly one and a half steps
of resolution and cannot separate a real 20 percent thinning from one quantisation step. `HAFT_HALF_MAX` 16 also caps
the measure at 32 px by construction.

The obvious explanation was foreshortening, and it was tested and refused. Over 180 frame-to-master pairs across all
five families: correlation between the ratio and cos of the haft angle change is 0.247; dividing by the cosine leaves
only 1 of the 22 out-of-band frames inside the band and pushes the population out-of-band count from 12.2 to 26.7
percent. The worst frames have almost no rotation to blame - soul_reaper ATTACK_2 f4 reads 0.412 at a 16.4 degree
change, SPECIAL_ATTACK f10 reads 0.412 at 9.9 degrees. A distance transform does not change when a shape is rotated in
the plane, so there was never a mechanism for a cosine in this measure.

**The replacement statistic is built and proved; the isolation it depends on is not, and that is now the blocker.**
The continuous width is the haft component's area over its length along its own axis. `NERO/tools/haft_width_test.py`
proves it on a synthetic bar: flat to 3.72 percent of a 40 px bar across 36 angles from 0 to 175 degrees, reading a
known width as itself within a constant +7 percent rasterisation bias that cancels in a ratio, and reading 8, 12, 20, 40
and 64 px bars as 8.34, 12.99, 21.88, 41.99 and 67.16. Its tolerance is measured rather than assumed: a square blob of
1.5 times the bar's own width at one end moves the reading 5 percent, and shaving an end never reaches 5 percent even at
199 px of a 400 px bar, because area and length fall together.

On real rows it is worse, not better, and the reason is the locator rather than the statistic. shadow_blade ATTACK_1
frame by frame: continuous width 16.83, 39.95, 15.30, 16.53, 16.54 px, ratios 0.517 to 1.228, against the quantised
thickness ratios 1.000, 0.620, 1.109, 1.000, 1.000. A width that nearly triples between frames of one row is not the
haft being drawn at two thicknesses; it is the component sometimes carrying a piece of the guard, which is the
contamination the synthetic test says costs 5 percent per blob of 1.5 times the width. Where the isolation is already
clean the statistic is tight: doom_axe WALK reads 0.918 to 1.012 across its frames and void_spear IDLE 0.882 to 1.130.

**The middle span was tried next, and it is right about the contamination and wrong about the master.** The synthetic
case with a guard blob and a pommel blob at the ends settles what the whole-component measure does with them: it reads
51.36 to 52.02 for a 40 px bar, a constant +30 percent, and it is stable to 1.6 percent across twelve angles. That is
why a rotation test alone would never have caught it - end contamination is a constant bias, not a wobble. The middle
span reads 40.24 to 41.22 on the same shapes, which is the bar's own width.

On real rows it helps one family and not the one that failed. doom_axe WALK, middle span: 0.959 to 1.017, tighter than
the whole component's 0.883 to 1.000. void_spear IDLE: 1.257 to 1.358, worse than 1.150 to 1.208. shadow_blade ATTACK_1:
1.000, 0.501, 1.432, 0.526, 0.493, 0.503, still swinging - and the reason is visible in the raw widths, where the master
frame reads 31.48 px and the other five read 15.53 to 16.55. **The master is the outlier, not the frames.** Trimming the
ends cannot fix a contaminated master, because the master is trimmed the same way and stays wide.

So the next thing to prove is not the statistic and not the span but the reference, and it is now split into the two
questions it always was. **Within-row consistency** divides each frame by the row's own median haft width: shadow_blade
ATTACK_1 comes out 0.925, 0.999, 1.000, 1.018 and one frame at 2.415, so the row agrees with itself to within 1.5
percent apart from a single frame where the locator clearly jumped. **Correctness against the weapon** divides by the
weapon's own sprite width scaled by the row's declared scale: sprite 19.48 px at scale 0.74519 gives an expected 14.51
px, and the frames read 1.054 to 1.160 of it, with the same frame at 2.752. A row whose provenance names no sprite
reports that it is not checked rather than falling back to frame 1 - soul_reaper ATTACK_2 is in that state today.

Frame 1 stops being special in either check. That was the point: "frame 1 is the master" was a fact about a drawing
that the gate treated as a property of the instrument.

So the width is reported beside the thickness in every per-frame record as `haft_width_ratio` and it does not gate. The
gate still reads the quantised thickness, because switching to a number that fails five frames of five on shadow_blade
would be a false-failure machine, and a false failure is as bad as a false pass. What has to be proved next is the
isolation: which component the locator hands the measure, shown to be the haft and not the haft plus a horn, before any
statistic on top of it can be trusted.

### The haft isolation is not isolating the haft, and every haft number measured the figure

`head_box.haft` selects every mask pixel whose distance transform is at most `HAFT_HALF_MAX` 16, then takes the largest
connected component of that set inside a corridor between the head and the body. On shadow_blade ATTACK_1 frame 1 the
figure mask is 38,478 px and 30,320 of them - 79 percent - pass the thinness rule, because the rule is "under 32 px
thick" and most of a character's armour is. The largest component is 12,504 px in a 384 by 212 box with a median
distance transform of 8.1. That is a piece of the figure, not the weapon's grip.

So the haft thickness gate, the continuous width, and the station widths measured on that component were all measuring
armour. That is why the thickness ratio sat near 1.0 on most frames, why the master read 31.48 against 15.53 to 16.55,
and why a row could read a dead-flat 25.02 px while another read 16.5. None of those numbers is evidence about a haft.

Two obvious fixes were tried and both failed, so they are recorded rather than repeated. Restricting the component to
the middle span does not help: the master's own component is the wide one and it stays wide. Taking run lengths across
the segment from the hand to the head centre does not help either: the head centre is the weapon lobe's centre, and the
line from the hand to it crosses the body, so the widths come back 99 to 394 px.

What a real isolation needs is the weapon's own geometry, which the provenance already carries: the hand point, the
declared blade angle, and the sprite the row was derived from. The haft is a short segment from the hand toward the
guard along the declared angle, and its width is the mask's run length across that segment at stations on it - a
measure of the drawn weapon, not of a component chosen by a global thinness threshold. Until that exists, the haft
gate is not waiting for a proof, it is measuring the wrong object, and that is a stronger statement than the waiting
column carried before.

### The caller audit: one thin-threshold in the tree, and it sits on both sides of the comparison

Before the helper changes, every caller, and what each one is actually selecting.

`HAFT_HALF_MAX` (16) and `HAFT_MIN_PX` (150) are read only inside `head_box.haft`, at lines 207, 217, 223 and 234.
No other module shares the threshold.

`head_box.haft` has exactly two callers, both in `weapon_gate.py`:

- `weapon_gate.py:324` - the per-frame measurement.
- `weapon_gate.py:804` - the sprite reference: `shf = head_box.haft(sa, sfound, mask=head_box._mask(sa))`.

That second caller is the finding. The measurement and its reference were produced by the same selector, so a ratio
between them can look reasonable while both numbers are describing armour. An instrument wrong in the same way on both
sides of a comparison reports agreement, not error. It is why the sprite ratio never settled, and it is the likeliest
reason the master came out as the outlier: the master was the row where the selector caught a different piece.

Distance-transform users elsewhere, and what each one is for:

- `feature_check.py:124` - maximum thickness of an already-selected pale component, printed into the failure text.
  Thickness is an output, not a filter. Does not ask for a thin thing.
- `figure_separation.py:281` - opens the body and subtracts it to find protrusions in the shoulder band. It does ask
  for thin things, and by design: a pauldron spike is thin. It selects every protrusion in the band and labels them,
  never the largest one, so it does not share the failure. It is the nearest neighbour in intent, not in mechanism.
- `hand_locator.py:157, 406, 530, 627` - a length scale for the finder's tolerances. No selection.
- `handedness_check.py:205` - half-width of an already-selected colour crescent. Colour and extent selected it.
- `matte_sheet.py:91, 128, 165` - nearest-solid indices for a fill, `return_distances=False`. No selection.
- `repair_harness.py:83` - minimum distance to a boundary, for erase bookkeeping. No selection.

Largest-component users elsewhere (`argmax(sizes)`), and whether the biggest blob is the intended target: `band_motion`
line 555 motion blob, `build_ref_template` line 48 template figure, `figure_separation` line 113 figure, `hand_locator`
line 324 body core, `handedness_check` line 279 figure, `master_check` line 341 strays and it is guarded in the comment
- only small components are killed - and `weapon_pos` line 39 weapon glow. In every one of those the biggest blob is
the thing wanted.

`head_box.py:231` is the only place in the tree where "the biggest blob" is applied to a named part, and it is applied
to a set already filtered by a global thin threshold. Both steps ask the wrong question for a part: the first admits
79 percent of the figure, and the second picks the biggest thing inside that 79 percent.

So the change is confined to one function and its two callers - and the second caller is the reason the wrong number was
never caught.


### The grip profile's bands, named after looking at them

Crops first, at 10 px stations either side of the axis, on shadow_blade IDLE frame 1: `/tmp/gp_near.png` covers stations
-40 to 40, `/tmp/gp_far.png` covers 40 to 90, `/tmp/gp_ticks.png` is the whole frame with a station line every 20 px.
The full frame shows a red-glowing blade pointing down, a winged crossguard at the hand, and a pommel spike pointing up.

What is actually there, station by station from the hand point along the declared blade angle, positive away from the
blade:

- **0 to 36 px** - the narrow lit shaft the hand closes on. That is the haft as drawn. The profile reads 14 to 18 px
  across it, with a 3 px spread over nine frames.
- **40 to 56 px** - a widening to 26 to 35 px where the shaft meets the pommel collar. The spread across frames grows
  to 11 px here (25 to 36 at station 52), so this band is pose-dependent and is not part of the haft measure.
- **60 to 84 px** - a red-lit spike tapering to nothing. There is no ink within 80 px of the axis past station 84.
- Negative stations are the blade, which is why they are not haft: the blade continues for the whole 620 px reach.

So the haft as drawn is the 0 to 36 band. Span 36 px, ten stations at a 4 px step, nine frames agreeing within 3 px. At
the declared scale 0.74519 that is 48 sprite px, which is what the sprite's own profile shows: 20 to 23 px wide over
stations 0 to 48.

**The sprite and the rows agree over the whole hilt once the scale is applied**, not only over the grip. The rows' flare
peaks at station 52 and the sprite's at 68, which projects to 50.7. The rows run out of ink at 84 and the sprite's at
112, which projects to 83.5. This corrects an earlier report of mine that the two diverged past station 36: they do not,
and that report was made from the 4 px stations without projecting the sprite's stations through the scale. The flare's
own shape does differ past its peak - the rows drop from 35 to 12 between stations 52 and 64 where the sprite falls more
slowly - which is drawing variation in a decorated pommel, not a scale error.

A short span is the thing to be careful about. 36 px gives ten stations at 4 px, which is a mean over ten and not a
two-station guess, but it is sensitive to where station 0 sits, and station 0 is the hand point. On this weapon the hand
point lands on the haft rather than on a fist: the profile at station 0 reads 15 px, the same as the rest of the band,
where a fist on the axis would read wide. That is the property to check on every family before the span is used, because
a family whose hand point sits on the fist would put hand width into the grip mean.


### The hand-point check: it passes on all thirteen shadow_blade rows, and it cannot run on the other four families

The check the grip span depends on: station 0 must sit on the haft, not on a fist. Run over every row with per-frame
provenance, comparing station 0 with the median of stations 4 to 32.

shadow_blade, thirteen rows, up to eight frames each: station 0 reads 16.0 to 17.0 px against a grip median of 16.0 to
16.5 px, ratios 0.97 to 1.03. The hand point lands on the haft on every row. This is the strongest form of the check
available - it is the same property across thirteen poses, not one frame of one row.

The other four families (doom_axe, soul_reaper, twin_fangs, void_spear) could not be measured, and the reason is
structural rather than a bug in the instrument. Their sheets are the 1024 `anim_*` records, which carry no per-frame
provenance: `provenance_for` returns no `per_frame`, so there is no hand point and no declared blade angle to measure
from. Only shadow_blade has pipeline rows in the tree.

So the grip profile can gate pipeline rows today and nothing else. That is not a reason to fall back to the frame's own
first drawing or to a centroid, both of which are the "frame 1 is a standard" mistake again. It is a scope statement:
until a family has rows with per-frame provenance, the profile has nothing to measure it from, and the haft gate for
those families stays in the waiting column with that reason rather than a number.


### The alpha-weighted width is proved on bars and does not work on the asset yet

The occupancy profile's resolution is one pixel across the axis however finely the stations are spaced, so stepping the
stations finer does not sharpen it. Alpha carries sub-pixel position, so `head_box.grip_profile_alpha` sums alpha across
the axis and divides by the plateau instead of counting occupied positions.

**Proved on bars.** Synthetic bars at true widths 40.0, 40.4, 40.8 and 41.2, each at four sub-pixel offsets, drawn at
eight times resolution and box-filtered so the edges carry real alpha: worst error 0.122 px on a 40 px bar, 0.30
percent, and the same reading at every offset - the offset dependence is gone, which is the property the occupancy
count cannot have. `haft_width_test.py` section 9 holds it.

**It does not survive the real asset, and the numbers say so plainly.** On shadow_blade t3 v09 the sprite reads a mean
of 16.84 px with a range of 8.31 to 20.00, where the occupancy profile reads 21.3 with a range of 20 to 23. The rows
read 11.46 (IDLE) and 12.22 (ATTACK_1) where occupancy reads about 16. So the estimator under-reads on the asset and
its spread is wider, not narrower.

**Why, as a hypothesis to be checked and not a conclusion.** The drawn haft is not a flat bar. Along the across-line at
station 16 of IDLE frame 1 the alpha is a plateau near 0.85 to 0.9 for about twelve pixels, then a single pixel at 1.00,
then 0.22, then zero, then a separate fragment of 0.06 at the far end. A single bright pixel at one edge is the maximum
and is not the plateau, and a silhouette whose interior sits at 0.9 does not divide by 1.0. The rework merges gaps of
two pixels and divides by the median of the inked values, which recovers some of it and not enough.

The next step is a pixel-level look at the haft's cross-section - the alpha values across it at several stations on the
sprite and on a row - before the divisor or the run definition is chosen again. Choosing them now would be picking a
normalisation to make the number land, which is the mistake this whole line of work came from.


### Full width at half maximum, and the winged structure that broke the first two attempts

The alpha width as FWHM, with the definition stated so it cannot be read as a parameter: a soft edge has no single
pixel that is "the edge", so the width of a soft-edged structure is taken at half its plateau. The plateau is the
median of the inked values, which one hot pixel cannot move, and the half-height threshold scales with the plateau, so
the same drawing at 0.9 alpha and at 0.6 alpha give the same width. The crossings are interpolated between the pixels
either side of each one.

**Proved on bars, including the two cases that separate a definition from a parameter.** Bars at true widths 40.0, 40.4,
40.8 and 41.2 at four sub-pixel offsets: worst error 0.194 px, 0.49 percent. Then the same 40.4 px bar with its plateau
set to 0.70 instead of 1.00, and with one pixel at an edge forced to 1.00: drift 0.002 px across all four variants. The
width does not depend on how bright the drawing is, nor on a single hot pixel, and `haft_width_test.py` section 9 holds
all of it.

**What broke the first two attempts is worth more than the estimator.** At a single station the cross-section crosses
three separate solid runs, each 12 to 20 px wide and each at about 0.9 alpha: the haft, and a wing on either side. The
occupancy count kept the largest run and the first FWHM kept the run containing the brightest pixel, so on some stations
the measure was of a wing. That is the original bug in miniature - a selector that keeps the wrong piece of the same
object - and it survived two rewrites because both versions looked at the wrong end of the line. The haft is the run the
grip axis passes through, which is a statement about the weapon's construction rather than about brightness or size.

The far fragment the earlier cross-sections showed beyond the 0.22 step is a wing, not part of the haft. FWHM excludes
it because it is a separate run, not because a gap-merging rule was invented to exclude it.

**On the asset, with the axis-anchored run.** The sprite reads 18.71 px over stations 0 to 36 (stations 18.46 to 21.33,
standard error 0.30), and at the declared scale 0.74519 that is 13.94 px expected on a row. All thirteen delivered
shadow_blade rows, 80 frames: row medians 13.71 to 14.31 px, ratios 0.984 to 1.026, median 1.003, spread 4.3 percent.
Within a row the frames agree to about one percent. No band was tuned to make that happen; the numbers came out of the
definition.

It is reported, not gated. A band is the next decision, and it should be set from the spread this measure actually has
rather than from the band the withdrawn measure carried.


### The assembler pins the figure layer, not the composite's lowest ink

The assembler used to place every cell by the composite's lowest ink, which on 12 of 13 shadow_blade rows is the blade:
WALK would have lifted the soles 153 px. The fix is not "find the real sole row" - it is that a weapon layer is never
pinned to the ground at all. `--layer figure|weapon` is required with no default. A figure layer's crop is placed on
`row_cell`'s declared ground, and the report carries `declared_ground_px`, `sole_pin_px` (what the pin moved the crop
by) and `pin_excluded`. A weapon layer is refused with exit 2, naming the pose transform as the thing that places it and
this tool as not owning it. That refusal is final: the frame lane's sheets are weapon-only and transparent, its builder
never opens a body file, and the game composites the weapon layer at runtime. The figure branch's first real input is the
draw lane's body layers, which are not in this tree yet - the frame lane's rebuild does not exercise it, because those
are weapon layers and they refuse here.

A mixed layer cannot reach the pin either: a blade below the soles on a figure layer is dropped as a fragment before
placement (measured, a 40 px blade gives `dropped_fragments` 1), so the 153 px lift could only ever happen on the weapon
path. Recorded here so the next reader does not try to build that case. JUMP and FALL are excluded by name in `PIN_EXCLUDED`, not by being lowest.

Two numbers stay apart on purpose: the declared ground is the fact, the measured sole row is a measurement. A delta over
tolerance is a defect in the drawing and is reported, never corrected by the pin - a pin that also corrected the drawing
would hide the frames a gate should catch.

### Settled: the 620 is a swing envelope, not a blade length

`limb_spec`'s own comment says the cell "leaves 460 px above the crown for a 620 px reach to swing through". The 620 is the
reach the cell was sized to hold, not a length any blade was asked to be, and the delivered masters confirm it - their blade
lengths are 395.1 px (twin_fangs), 411.6 (doom_axe), 504.4 (shadow_blade), 519.3 (void_spear) and 570.6 (soul_reaper). A
blade shorter than the envelope is expected and is not a defect. Do not re-open this as one.

What is a real question is why a delivered blade measures short of **its own master**, and that is answered next.

### Blade length: a real quantity measured on the wrong axis

This was the first gate tonight that measured a **real quantity on the wrong axis** rather than the wrong object, and the
two look identical in the output: a clean number, plausible, wrong. The tell is that the error is a cosine of the pose
angle, so it varies with the pose and reads like a per-family drawing problem. It was not one. shadow_blade BLOCK f2 to f4
read 16.2 to 16.4 percent short, and the frames are whole.

The measure that shipped projected the weapon's ink onto a window around the tip. The window is a disc, so a rotated blade
fills a different share of it, and the extent along any axis inside it is bounded by the window rather than by the blade.
Grown from the gate's own radius to 6x, the same row reads -16.4 percent at 1x, +4.8 percent at 2x, +1.3 percent at 4x and
-0.5 percent at 6x. A number that moves with the window is not a length.

The measure that replaces it: **grip to the outermost ink along the row's own declared blade angle, with no window.** The
declared angle is a fact the derivation writes down (`derive_weapon_row.py` records `hand` and `blade_angle_deg` per frame
in the row's provenance), so the gate reads it rather than guessing it. The proof, from the frame lane, on the assets:

- the master through 13 angles from 0 to 180 degrees: 643.00 to 644.24 px, a 1.24 px spread, 0.20 percent
- all 80 delivered frames, each along its own row's declared angle: 642.85 to 645.18 px, a 2.34 px spread, 0.36 percent
- ATTACK_1 f6 at 34 degrees: 643.46 cos 34 = 533.45 against a vertical span of 534.00, a 0.55 px difference
- ATTACK_2 f1 at 30 degrees: 557.18 against 557.00, a 0.18 px difference

So the derivation does not scale, and blade length closes as a tight tolerance (0.5 percent, `blade_length_tol` in
`NERO/manifests/weapon_gate.json`) on the right axis, not as a calibrated standard. The windowed extent stays in
`per_frame` as `window_len`, labelled, because it is the number that read a whole blade as short and it must stay visible
as the evidence for this rule.

**The vertical span is unusable and the gate is blind to it.** The frame lane reports that on large-step frames the PNG
contains the arc from the previous pose, which extends the vertical span by up to 228 px on some frames. Baked smear is
deliberate in animation, so that is a fact about the assets, not a defect; a measure that reads the span measures the
smear.

**A row with no declared angle is incomplete, not passed.** The gate reports `verdict: incomplete` and names
`blade_length` in `unmeasured`. A measure that examined nothing cannot return the answer of a measure that examined
everything and was satisfied. The provenance is also checked against the pixels before it is used: if the recorded tip
does not land on the sheet's ink on more than half the frames, the provenance describes some other build and the row is
incomplete.

**Two tip definitions, stated together.** The declared 620 is grip to the tip row (832 px above the grip on the pipeline's
sprite, tip row 960). The outermost ink at `ALPHA_MIN` 24 sits beyond it, because the sprite's edge is feathered: 32 sprite
px, which is 23.8 px at a 620 px reach. `ALPHA_FRINGE_PX = 23` in `limb_spec.py` carries that measurement and states both
definitions in one place. No threshold may mix them: the manifest's reach keeps the declared 620 and says which definition
it is, and a pixel measure holds to the outermost-ink definition because that is the one that needs no tuned threshold.

### Blade length measured on the pipeline's own rows: 0.38 percent

The frame lane's 1536 rows landed at `NERO/weapons/shadow_blade/t3/rows/` with their sidecars beside them, so the measure
that was built and idle now has input. Measured grip to outermost ink at ALPHA_MIN along each frame's declared angle, on
11 of the 13 rows (the other two were skipped by the harness's animation-name parsing, not by the gate): 51 frames,
636.42 to 638.78 px, a 2.36 px spread, 0.38 percent of the 620 reach. The worst frame-to-master deviation inside a row is
0.34 percent. That reproduces the frame lane's own 0.36 percent on independent code, which is the agreement that makes the
0.5 percent tolerance safe rather than convenient.

### The four fates, and the numbers that decided three of them

Distributions over the accepted set with every frame fired (223 frames, 44 sheets; the locator fires on all of them once
it is asked with the family's class and the row's animation):

| measure | min | p10 | median | p90 | max |
|---|---|---|---|---|---|
| head overlap | 0.059 | 0.201 | 0.460 | 0.731 | 0.939 |
| head area | 0.111 | 0.477 | 0.779 | 1.037 | 2.638 |
| haft angle vs forearm (deg) | 0.01 | 1.12 | 9.01 | 62.44 | 136.52 |
| haft thickness | 0.412 | 0.844 | 1.000 | 1.165 | 2.219 |
| windowed blade length | -0.319 | -0.244 | -0.134 | +0.009 | +0.214 |
| blade width | -0.922 | -0.435 | -0.057 | +0.111 | +6.461 |

**head overlap and head area: report-only, both.** A set running 0.059 to 0.939 on overlap and 0.111 to 2.638 on area
cannot support a threshold that separates a defect from a pose: an arm across the face in a swing is a legitimate 0.06
and a head turned away is a legitimate 0.94. They stay in `per_frame` as descriptors and never enter the verdict. The 0.85
overlap floor this class used to carry was never a standard he met; it was a number that looked like one, and it is
written down here so nobody sets it again.

**haft thickness: a real gate, calibrated.** The band is 0.80 to 1.20, the accepted set's own spread (p10 0.844, p90
1.165) opened slightly at both ends, labelled calibrated in the manifest with the accepted set named as the standard it
was calibrated against. It measures drawing variation across the flattened sheets rather than a transform, so the spread
is expected, not noise to squeeze.

**haft angle against the forearm: report-only, and the investigation is what decided it.**, because a median of 9 degrees with a p90 of 62
and a maximum of 136 is either a measure that is mostly pose or a set of rows that really move the weapon against the arm.
The investigation was visual and it started at the maximum, not at the mean, and the high values are legitimate
poses: void_spear ATTACK_2 f7 at 136.5 degrees is a two-handed sideways thrust with the shaft pointing away from the
forearms; soul_reaper SPECIAL_ATTACK f6 at 132.7 is the scythe raised overhead with the blade arcing over the head;
soul_reaper VICTORY f2 at 62.9, the p90, is the upright carry with both hands across the body. Nothing at the top of the
distribution is a blade pointing backwards out of a forward swing. The measure also reads a change against the row's own
master frame, and on a drawn row the weapon and the figure are separate drawings, so that change is the pose rather than
drift. It stays in `per_frame` as a descriptor.

### head_box's nine refusals: a named limitation, not a bug to route around

The rest-pose rule looks for a head outboard of the shoulder spikes and above the shoulder line, which assumes a figure
standing on the ground line. A weapon-alone sprite has neither, so the rule cannot apply and the finder refuses with the
reason it saw. That is right and it stays: 9 of the 67 weapon sprites in this tree refuse that way, all t1 and t2 v01
compact families, and the refusal names the quadrant it looked in. A caller that knows it holds a weapon-alone sprite
passes `weapon_alone=True` and gets the tip method, recorded in the result as `head-tip-weapon-alone`. What must not
happen is a weapon-alone sprite passing the head check because the finder was handed a rule that cannot apply to it.

### An instrument that defaults to the most specific rule it has will report the general case as a failure

`weapon_gate_distribution` asked `head_box` whether it fired by calling `HB.find(a)` with no class and no animation. That
selects the rest-pose quadrant rule, which only means anything for a compact head in an idle pose, so it ran on every
frame of every family: it fired on 164 of the 310 delivered cells, and the number was read as a defect in the locator.
Asked the way the gate asks - the family's class and the row's animation - it fires on 310 of 310. The tell was in the
call itself. A distribution that measures an instrument through a different call than the one under test reports the
call, not the instrument.

### What the 1024 sheets are, and a pairing that must not be repeated

Every `anim_*_v0*` sheet in this tree - all 112 of them, including the 44 accepted ones - is the draw lane's flattened
1024 drawing, made before the cell moved to 1536. They are the record of what he accepted, and his verdict on the drawings
is not a verdict on a file layout. They are labelled as records in `NERO/manifests/weapon_manifest.json`: every delivered
sheet carries `state: "record"`, `do_not_measure: true` and the build that supersedes it, and the manifest's `sheet_rule`
states the cell as a fact read from `nero_cells` rather than restating 1024. **Do not measure a 1024 sheet and take a clean
number off it.** The frame lane's pipeline has never produced a 1024 file or an `anim_` name: it writes `f01..fNN` per
cell, `row_<ANIM>_<n>x1536.png`, and `provenance.json` beside the row. A grep for `1536` across this tree returns nothing,
so no 1536 asset is in the repo yet.

One pairing to record as withdrawn. `NERO/manifests/shadow_blade_t3_ATTACK_1.provenance.json` is an early run of the
frame lane's script at a 1024 cell, with a local sprite filename from before the repo path was fixed. It was paired with
`anim_shadow_blade_ATTACK_1_6x1024_v01.png`, which is a flattened figure-plus-weapon drawing from the draw lane. One tip
landing on ink out of six frames is what two unrelated files give, and it says nothing about either. **The rule that comes
out of it: a row's provenance is read from the row's own directory and nowhere else**, so the image and the numbers that
describe it travel together. `weapon_gate.provenance_for` looks beside the sheet and refuses to look anywhere else.

The gate's own check caught this and refused rather than measuring, which is what it is for: a provenance whose recorded
tip does not land on the sheet's ink on more than half the frames is not used, and the row reports `verdict: incomplete`.
That check would catch a real mismatch too, so it stays.

### Rows are discovered by path today, and a future pattern has to match both forms

When the `.pre_rebuild` marker was first added, nothing searched the rows directory by name, which is why that rename
broke nothing. That is no longer true: `weapon_gate.find_sheet` now searches `NERO/weapons/<family>/*/rows/` before the
delivered sheets, matches both row name forms, and passes what it finds through `prefer_live`, which drops a
`.pre_rebuild` sheet whenever a live one sits beside it. The marker is load-bearing in the gate now, and the pattern is
what decides which build a row is measured from.

It will not stay that way, and there are two forms to match. The pre-rebuild row is `row_<ANIM>_<n>x1536*.png`:
the cell in the name records which build composed it, and the wildcard is there because the same row carries a
`.pre_rebuild` marker after its name once a rebuilt row exists. The rebuilt row is `row_<ANIM>.png`, with no cell at
all, because a rebuilt row's cell is its own and lives in the sidecar beside it. A discovery pattern has to match both
forms, and neither form may be read as evidence that a row is live: the `.pre_rebuild` marker and the sidecar decide
that, not the name.

A pattern that matches only the pre-rebuild form skips every rebuilt row, and one that matches only
`row_<ANIM>_<n>x1536.png` without the wildcard also skips the six marked sheets, so either mistake measures part of the
library and reports a clean result on what it found. That is rule 1 above with a different spelling, and it is more
likely now rather than less, because the two builds of a row no longer share a name shape.

The warning then came true inside the hour, which is worth recording because it is the clearest case in this tree of
why these rules exist. It was written at `44a6aa41`, and by the time the six rebuilt rows landed, `find_sheet` was
matching only the cell form: on IDLE, ATTACK_1, ATTACK_2, JUMP, SPECIAL_ATTACK and WALK it resolved to the
pre-rebuild sheet, so the gate would have reported the old build as current on exactly the six rows that had just been
rebuilt. Nothing was wrong with the sheets and nothing was measured wrongly - the gate found a sheet every time and
said nothing about which one. Caught and fixed at `70dff05a`, which matches both forms and keeps `prefer_live` so a
live sheet beats a `.pre_rebuild` record, with `gate_self_test` at 40 of 40 including a case for each form. A pattern
that stops matching is silent, so the count of what it found is the only warning you get.

`derive_weapon_row.py` is source, not a tool. Its pose table lives in its own `arc()` function, and for the eleven
rows that had no sheet it is the only record of the arc those rows were built from. Treat it as the record, and change
it the way a record is changed.

### A test that reports a dramatic drift is as likely to be wrong as the thing it tests

`weapon_length_rotation_test.py` was built to catch the other instruments and its first version reported a blade reading
cos(60) = 0.53 at 30 degrees, a dramatic drift that would have condemned every drawing in the library. The cause was its
own sign: it passed +deg to a measure whose axis is in image coordinates, so it measured an axis error of twice the angle
it applied. That is the tenth instance of this theme tonight and the first one from the instrument built to catch the
others. The sign is commented in the code rather than quietly fixed, and the rule is general: when a check returns a
result that is too dramatic to be plausible, suspect the check before the asset.

### weapon_gate fails everything, so it cannot be given a bad case yet

Measured on the delivered sheets: **0 of 44 pass**. A sample of 8 sheets produced 145 failures - head overlap 28, blade
length 26, head area 24, haft angle 22, blade width 22, haft thickness 3. The most common failure is head overlap under
0.7 (values seen 0.588, 0.613, 0.650).

Update, same night. The angle measure was unwrapped: `abs(a - b)` reported 355 degrees for an error of -5, which is why
p90 came out at 284 degrees in both the fired and not-fired groups. `angle_delta` now wraps to [-180, 180] and the self
test proves -5 and +355 give the same 5 degrees. head overlap and head area are **out of the verdict** - not report-only -
because the fired group scored lower than the not-fired group, so neither number measures the head, and a number about
nothing in a gate's output is worse than a missing number; they stay in `per_frame` for the distribution. Blade width is
out as report-only. What still fails the delivered set is blade length, and that is a question about the drawings and the
declared reach rather than a threshold.

That is a finding in its own right and it blocks the both-directions rule: a gate that rejects everything is as useless
as one that accepts everything, and a known-bad case proves nothing while there is no known-good one. Two candidate
causes, and they have to be separated before any threshold moves: the locator that feeds the measures (`head_box` fires
on only 15 of 23 delivered t3 sprites and 189 of 318 anim cells), or thresholds set against a master that the drawings do
not reproduce. Calibration must come from the accepted set - the 44 delivered sheets are what was accepted - and only
then from a synthetic bad case.

### band_motion's band is anchored to the declared ground

The band used to come from each frame's own lowest ink, so on a row whose blade hangs below the soles the body's ground
reference was the blade. Across 272 delivered cells the change moves 19 support columns by more than 1 px, the largest by
19.3 px (soul_reaper DEATH cell 1), and 9 cells now report **no ground contact** where the old instrument invented a
support column and printed it as clean - every one of the 9 is a JUMP or FALL cell. That count is the only record of how
much of the old output was about the weapon. Per-cell numbers are in
`NERO/docs/band_reference_superseded_2026-12-10.md`, which also lists the stored foot-slide figures taken on the old
reference and not edited. That doc carries the full table - all 272 delivered cells with both references and the delta, no
threshold applied - so nobody has to ask which side of a 1 px line a cell sat on.

band_motion's hip and foot slide are figure-sheet measures. The slide is the movement of a frame's own ground
contact group, which is a foot, taken only from frames with a single contact group and only on the idle and block
classes. A weapon row is a layer with no body in it, so those measures do not exist there: do not read a weapon row as
passing or failing them, and do not carry a body sheet's slide number onto one. BLOCK's 116 px foot slide against a
20 px limit, measured on a body sheet on 2026-12-09, is a real defect that belongs to that body sheet. That defect is
open: this paragraph records where the number belongs, not that the slide was fixed.

### head_box fires on part of what it is given

Measured on delivered material: the finder finds a head on **189 of 318 sampled anim cells** and on **15 of the 23
delivered t3 weapon sprites**. So a "head_box passed" on a frame where it found nothing means nothing at all, and the
gate is failing open on a large share of what it is handed, the same shape as `weapon_gate`'s filename pattern. It is
only visible because the self-test went looking for a frame where the finder fires instead of assuming any frame would
do.

Until the finder is fixed, its pass is only a pass where it reports a box: the count of frames it measured and the count
it found nothing in belong in the output, and a run that found nothing in every frame is a failure, not a pass.

Two rules that came out of this list:

1. **A gate that discovers its inputs by a filename pattern reports how many it found and fails at zero.** A check
   that examined nothing must never return the same answer as a check that examined everything and was satisfied.
   `weapon_gate` looked for `*x1024_v01.png`, found nothing on a 1536 tree, and said nothing; its silence read as a
   pass. The cell is now read off the sheet itself, and a sheet's height is its cell.
2. **A cell never goes into a delivered sheet's filename, except where the cell is the record.** A number in a name
   goes stale silently and takes every reader of that name with it. New sheets are
   `anim_<family>_<anim>_<frames>x_v01.png`: frame count stays, cell does not appear. The cell lives in the provenance
   and the manifest, where it is read rather than matched. The delivered `x1024` names stay as they are, because they
   record what was delivered at a 1024 cell. **This rule is scoped to the delivered `anim_` sheets**, where a cell in
   the name went stale the moment the cell moved. The pipeline's rows are `row_<ANIM>_<n>x1536.png` and their cell is
   deliberate: it records which build composed the row, and it is the only thing that tells a pre-rebuild row from a
   rebuilt one, which is why the six marked sheets could not simply drop it when the marker was added. A row's cell is
   confirmed against the sheet's own height, so the name can be read at a glance but the pixels decide.

The proof travels with the change: any commit that touches a gate runs `gate_self_test.py` and pastes its output into
the commit message. Cases proved once and then edited leave the gate a formality again, and the commit message is the
only place that cannot drift away from the change it describes.

## The gate's first non-sword: void_spear composed from a declaration, 2026-12-10 04:55

The shadow_blade rows were built by `derive_weapon_row.py`, whose `measure_sprite` finds the grip as "the rows above the
widest row". That is a sword: on an axe the widest row is the head and on a scythe it is the blade. void_spear is
composed instead by `NERO/tools/frames/derive_from_declaration.py`, which takes the grip from the family's
`grip_declaration.json` and REFUSES rather than proceeds when the declaration is not `status: declared`, when the
master's sha256 is not the one the declaration was made against, when the family has no reach in the weapon manifest,
or when a frame's blade does not reach the declared reach from the hand (a transform that has gone wrong shows up there
rather than in a preview; it caught exactly that in this module's own first build).

**The family's own numbers, not inherited.** reach 900 px from `weapon_manifest.json` (shadow_blade's 620 is a
different number, not a default). Grip (198.5, 660) declared on the master, sprite carry 180 deg (the master is drawn
blade-up, the arc's angle 0 means blade down), pose offset 0 (see below). Scale 1.41509 = 900 / 636.

**The cell grew, and the growth is recorded as an origin offset.** A 900 px rigid weapon on an arc that swings it
through +-900 px, plus the character, does not fit a 1536 px cell. The rows are 3072 px square and their provenance
carries `centre_x`, `ground_y` and `layer_origin_offset_px` = (+74, +69): the offset from the 1536 px character cell's
origin (758, 1360) at which this layer composites. The gate reads a square cell from the sheet, which is why the cell is
square rather than 2048x3072.

**Pose offset is 0, and the alternative was measured before it was rejected.** At offset 0 the point sits 402 px below
the ground line in the low poses. That is not a defect: the ground line in this layer is the character's feet, not a
floor the weapon has to stay above, and the shadow_blade rows cross it too. Offset 180 (point-up rest) was rejected
because with the point up a positive arc angle carries the tip toward -X, so ATTACK_1's forward swing would come out as
a swing behind the character. The arc's relative motion is not mirrored.

**The pivot question, answered two ways.** The declared point moved from x=197.0 to x=198.5 because two statistics that
both look like "the centre line" disagree on this master by 2 px: the midpoint of the median left and right edges (197.0)
and the median of the per-row run centres (199.0 in the grip's own +-60 window, 198.5 over the bare shaft, 198.5 over
the blade, 198.5 over the whole weapon). Three independent windows agree on 198.5, so that is what is declared. The
uncertainty is +-1.5 px, because the vine spirals the whole shaft and pulls the right edge out by up to 8 px at any one
row; at row scale that is 2.1 px of pivot offset on a 900 px weapon, a sway of 0.23 percent of its reach.

`NERO/tools/shaft_axis.py` measures the other half: that every frame of a row turns the same rigid weapon about the
declared point. Take a frame's alpha-weighted centroid, express it relative to that frame's hand, turn it back by that
frame's angle and divide by its scale; if the row is one rigid object that point is identical in every frame. Proved
both ways before use: 0.14 px spread when every frame is placed about the declared grip, 5.95 px at the frame placed
about a pivot 6 px off it. All 13 rows: worst spread 0.77 px. **What this measure cannot do** is tell whether the
declaration sits on the shaft's axis, because a rigid transform about a point beside the axis is still rigid. That
question belongs to the master, where the axis is visible.

**The gate on the 13 rows.** Eight rows pass with no failures: IDLE, WALK, BLOCK, HIT, ATTACK_1, ATTACK_2, GET_UP,
FALL. Five fail, every failure the same measure:

| row | frames failing | haft thickness, as a ratio of the master's |
| --- | --- | --- |
| RUN | 6 of 8 | 1.90 to 1.95 |
| SPECIAL_ATTACK | 1 of 10 | 1.34 |
| JUMP | 4 of 6 | 0.72, 1.44 |
| DEATH | 2 of 6 | 0.53, 0.66 |
| VICTORY | 1 of 6 | 0.54 |

**The class, written down before anything is fixed.** `haft_thickness` takes its stations on the page: a fixed vertical
span below the grip, a fixed span of pixels. On a sword held near vertical that span lands on the haft in every pose.
On this weapon it lands on the winged collar in some poses (1.9x) and on the vine or in a gap in others (0.5x). The
measure is pose-dependent in a way the drawings are not: the same rigid sprite, whose rigidity is measured at 0.77 px
across all 80 frames, reads a haft width from 0.53x to 1.95x of the master's. **Nothing has been tuned.** The tolerance
is untouched, no row was re-cut, and no measure was moved to make a row pass. The fix is to take the stations along the
row's declared blade angle rather than down the page, which is the same fix the blade-length measure already had, and
that is a change to a delivered instrument that needs a ruling and its own proof both ways.

## The haft thickness verdict is WITHDRAWN, 2026-12-10 05:00, for cause and not because it was superseded

`haft_thickness` is withdrawn as a verdict. It stays in the gate's output as a reported number, and no row's pass or
fail depends on it until a replacement has passed the proof below.

**The cause.** The same thirteen void_spear rows, geometrically unchanged, changed verdict on eight of them when only
the cell changed. Before the per-row resize RUN failed 6 of 8 frames, SPECIAL_ATTACK 1 of 10, JUMP 4 of 6, DEATH 2 of 6,
VICTORY 1 of 6, and ATTACK_1 and GET_UP passed. After the resize, with no pixel of the weapon moved relative to the hand
(the rigidity measure still reads 0.77 px worst spread), all five of those pass and ATTACK_1 and GET_UP fail. A verdict
that moves when the frame moves is a reading of the frame size, not of the drawing.

**The same test on the sword family, which is why this is a statement about the measure and not about the sword.**
shadow_blade IDLE re-emitted in a 1792 px cell with every pixel at the same absolute position: identical verdict,
identical grip numbers (0.983 to 0.999 against the sprite reference), identical haft px (16.0). So the measures are not
cell-dependent in themselves. What differs is whether the haft locator finds the same structure from frame to frame: on
a sword held near vertical it finds the same clean bar every time, and on this weapon it finds the collar in some poses
and the vine or a gap in others. That is the same failure the winged find had, one layer down.

**And the number it produces is not the haft.** On void_spear it reads 12.8 to 19.7 px in every pose, where the haft at
this row's scale is 38 px. It passed eleven rows reading half the haft.

**What a replacement has to do before any row is re-judged.**
1. Its stations follow the row's declared blade angle, not the page. Proved both ways on a synthetic haft: flat when the
   stations follow the angle, swinging when they follow the page.
2. Its reference is taken in the same anchor as the measurement. A ratio across two anchors is a number with no meaning
   at all, and it would have looked fine.
3. The span is expressed in physical units and scaled per row. The current grip profile takes 36 px on the sprite and
   36 px on the row, and 36 px is a different length of the weapon in each: on this master the sprite's window runs from
   the shaft into the winged collar (the profile goes 24 px at station 8, 34 at 12, 52 at 24) while the row's window
   stops short of it. Where the two windows do correspond, the row and the sprite agree to about one percent at the
   scale ratio.
4. The window covers the part the question names. On this weapon the shaft above the grip is short and the collar starts
   12 to 16 px up, so a fixed 36 px span is not the grip on this family at all. A per-family span is a declaration and
   needs to be recorded as one.
5. On the master, where the haft can be stated independently, the measure reproduces that width in both directions, on a
   profile shown to be single-peaked or handled as double.

**The profile shape, measured rather than assumed.** At the declared grip row the master's alpha across the shaft is a
flat saturated plateau with sharp edges: 0 to 247, then 255 across 28 px, then 247, 255, 104, 0. Single-peaked. On
void_spear IDLE f3 the row's cross-sections at stations 6, 18 and 30 px along the blade are the same: saturated, flat,
single-peaked. So the double-peak mechanism was checked and is NOT what produced the half-width reading here. The
mechanism is the window, as in point 3 above.

## Layer memory, per layer and not as a union, 2026-12-10 05:00

The 637 MB figure for one weapon family is a review cost, not a ship cost, only if the ship asset is two layers. Measured
in RGBA (megapixels x 4 bytes), which is what an engine loads:

| layer | what it is | frames | MP | RGBA |
| --- | --- | --- | --- | --- |
| character anim | the existing 1024-cell sheets in NERO/anim | 80 | 83.9 | 335 MB |
| weapon layer, void_spear | per-row cells sized to each row's own ink | 80 | 159.2 | 637 MB |
| baked composite at the 1536 gameplay cell | one layer, weapon and character together | 80 | 188.7 | 755 MB |

The weapon layer is nearly as expensive as baking the composite, because a 900 px weapon that swings a full turn needs a
cell about 1800 px on a side, which is 3.9 times the area of the 1536 frame. So the modular arrangement saves memory only
if the weapon layer is no larger than the frame, and this family's weapon layer cannot be. That is a decision for the
project owner and not a rule for this lane: either the weapon layer stays bigger than the frame and costs what it costs,
or the weapon is allowed to leave the frame, or the deliverable is baked composites. The per-row origin offset is the
record that makes any of the three possible without re-deriving it.

## Layer memory at a twelve-frame IDLE, 2026-12-10 05:35

The IDLE cycle is twelve poses over twelve degrees from 2026-12-10, so a family is 86 frames and not 80
(`rowspec.FRAMES`, `rig_manifest.animation_frame_counts`). The table above stays as the record of the
80-frame measurement. These are the same measures at 86, the weapon layer summed over each family's 13
rows at the cells those rows carry:

| layer | frames | MP | RGBA |
| --- | --- | --- | --- |
| weapon layer, shadow_blade | 86 | 67.0 | 267.9 MB |
| weapon layer, void_spear | 86 | 165.4 | 661.7 MB |
| weapon layer, doom_axe | 86 | 100.9 | 403.6 MB |
| weapon layer, soul_reaper | 86 | 172.8 | 691.2 MB |
| the four families together | 344 | 506.1 | 2024.4 MB |
| character anim, one family, 1024 cell | 86 | 90.2 | 360.7 MB |

At 80 frames the same sums were 485.7 MP for the four weapon layers (1942.8 MB) and 83.9 MP for one
family's character layer (335.5 MB). The twelve-frame idle adds 81.6 MB across the four weapon layers and
25.2 MB per character layer.

Read the units, and read the build with them. Every number in this table is the 1024 build: one character
frame is 1024 x 1024 = 1.048 MP, so 80 frames is 83.9 MP and 86 frames is 90.2 MP, which in RGBA is 335.5 MB
and 360.7 MB. The 512 shipping build of the same layer is 83.9 MB at 80 frames and 90.2 MB at 86, because
512 x 512 x 4 bytes is the same number of bytes as 1024 x 1024 x 1 pixel. The two builds therefore print the
same 83.9 and 90.2 and mean different things by a factor of four: 83.9 MB is the 512 build, 83.9 MP is the
1024 build. A memory figure without its build in the same sentence is worth nothing.

## The replacement haft measure, proved both ways, 2026-12-10 05:02

`NERO/tools/haft_measure.py`. The proof, printed by `--prove`, on a synthetic bar of a stated width turned through 0, 15,
30, -25 and 45 degrees:

| bar width | stations on the declared angle | stations down the page |
| --- | --- | --- |
| 38.0 px at 1:1 | 37.99, 38.05, 38.53, 37.89, 37.77 (spread 0.76 px) | 37.99, 39.31, 43.88, 41.89, 53.77 (spread 15.78 px) |
| 53.8 px at 1.415:1 | 53.62, 53.83, 53.45, 53.58, 53.59 (spread 0.38 px) | 53.62, 55.51, 61.96, 59.16, 71.30 (spread 17.67 px) |

The angle-following measure reproduces the bar's stated width to within 0.6 percent at every angle and both scales; the
page-following one swings by 42 percent, which is the 1/cos behaviour that made the withdrawn measure move with the pose.
Both ways: PASS. The span and the station step are passed in MASTER pixels and multiplied by the row's scale inside, so the
window covers the same length of weapon on the sprite and on the row.

Still open, and it is a declaration rather than a measurement: the span itself. On this master the shaft above the declared
grip is short and the winged collar starts 12 to 16 px up, so a 36 px window is not the grip on this family. The span has
to be declared per family, and until it is, the measure's number is a width of something rather than the width of the grip.

## The scale-dependent thresholds: corrected, and the re-run list

The pixel-length sweep found four thresholds written as lengths of the page where they are lengths of the drawing.
They are corrected here, and the correction was re-run against every row whose verdict reads them.

| where | was | now |
| --- | --- | --- |
| `weapon_gate.GRIP_SPAN_PX` / `GRIP_STEP_PX` | 36 / 4, a row-pixel number measured off shadow_blade at 0.74519:1 | `GRIP_SPAN_MASTER_PX 48` / `GRIP_STEP_MASTER_PX 5.37`, times the row's own scale |
| `head_box.HAFT_HALF_MAX` | 16, flat | master px, times the row's own scale (`haft_half_max(scale)`) |
| `head_box.HAFT_MIN_PX` | 150, flat, and a pixel COUNT | master px², times scale squared (`haft_min_px(scale)`) |
| `finish_gate.MIN_MASK_PX` | 200, flat, and a pixel COUNT | master px², times scale squared (`min_mask_px(scale)`) |
| `haft_probe.THIN_HALF` / `MIN_SPAN` / `BAND` / `MIN_INLIERS` | flat | scaled, and the probe is marked `superseded_by: grip_profile_alpha, haft_measure.width` |

The span is the case that shows why the unit matters: 36 row px on shadow_blade is 48 px of the drawing, and on
void_spear at 1.41509:1 the same 36 row px is 25.4 px of the drawing, which walks into the winged collar and reads the
collar's width as the haft's. At each family's own scale the window is the same physical length:

| family | scale | span | step | haft_half_max | haft_min_area |
| --- | --- | --- | --- | --- | --- |
| shadow_blade t3 | 0.74519 | 35.77 px | 4.00 px | 11.9 px | 83 px² |
| doom_axe | 0.91463 | 43.90 px | 4.91 px | 14.6 px | 125 px² |
| void_spear | 1.41509 | 67.92 px | 7.60 px | 22.6 px | 300 px² |

shadow_blade reproduces its old 36 / 4 to within the rounding of the master's own numbers, so the family the constant was
chosen on is undisturbed by the correction. That is the first direction of the proof.

### The re-run list, and what changed

Each row was run twice on the same sheet: once with the correction in the tree, once with it stashed, and the two JSON
outputs were compared field by field, not by eye.

| row | verdict before | verdict after | fails before / after | haft_thickness before → after |
| --- | --- | --- | --- | --- |
| shadow_blade t3 ATTACK_1 (`t3/rows/row_ATTACK_1.png`) | fail (f3 haft 0.62) | fail (f3 haft 0.62) | 1 / 1 | 16.1, 10.0, 18.4, 16.1 → identical |
| doom_axe ATTACK_1 (`rows/row_ATTACK_1.png`) | fail (9 fails) | fail (9 fails) | 9 / 9 | 16.1, 12.2, 16.1, 17.0 → identical |
| void_spear ATTACK_1 (`rows/row_ATTACK_1.png`) | incomplete (blade_length unmeasured) | incomplete | 0 / 0 | 10.2, 10.8, 10.0 → identical |

No verdict changed, and no per-frame number changed, on any row re-run. The correction is live (the rows carry
`transform.scale` and the gate reads it) and it is inert on these three rows, because no structure on them has a
distance-transform half-width above the old flat 16 px floor, so nothing was being excluded that the old threshold was
wrongly excluding on these particular drawings. It remains a correction and not a tuning: it changes what the threshold
MEANS, and it will bite on the first family drawn coarser than shadow_blade, which is the case it was written for.

### The finding that came out of proving it: `head_box.haft` under-reads a bar of known width

`NERO/tools/haft_scale_test.py` draws a haft of known width and asks the instrument for its width. On a 38 px bar at 1:1
it returns **15.86 px**, 0.42 of the truth; on the same bar drawn at 1.41509:1 (53.8 px on the page) it returns 23.48 px.
Both readings are unchanged by the threshold correction, which is how the test failed: the direction that was supposed to
show the old threshold losing the haft did not fail, because the threshold is not what limits this instrument.

So `head_box.haft`'s width is not a width. The haft thickness verdict that reads it is already withdrawn for the
cell-dependence cause, and this is a second, independent reason not to bring it back: the number it reports is not the
haft's width even on a bar where the width is known exactly. The replacement measure (`haft_measure.width`, proved both
ways on the same 38 px bar reading 37.77 to 38.53 px across five angles) is the one any future verdict reads. The test is
kept and its failing direction is kept as the record of how this was found, rather than deleted once it had served.

## The pale rim, measured on soul_reaper: in the master, and it survives the 512 build

The crescent's outer edge carries a pale rim, and on a near-black weapon going onto a dark HUD it is the only reason the
weapon reads at all. A one or two pixel edge is exactly what an area-average downscale eats, so it is measured rather
than looked at (`NERO/tools/rim_check.py`).

Measured on the master and on the export at 0.7075 (the row scale 1.41509 times the 512 build's 0.5):

| | body luminance | edge luminance | rise | rim thickness |
| --- | --- | --- | --- | --- |
| master 1:1, 760x1024 | 21.6 | 104.8 | +83.1 | 2 px |
| export x0.7075, 538x724 | 21.8 | 95.1 | +73.3 | 2 px (2.83 master px) |

The two criteria were declared before the numbers, from reasons rather than from the spread they judge:

- **legible**: the rim is at least 3:1 against the body's luminance. 3:1 is the minimum contrast a large graphic
  element needs to be separable from what it sits on (WCAG 2.2 non-text contrast), and the weapon sits on a dark HUD.
  Export reads 4.36:1 - PASS.
- **survives**: the rim is at least 1.5 px thick in the export's own pixels, because a bilinear sample needs more than
  one source pixel for an edge to still read as an edge. Export reads 2 px - PASS.

So on soul_reaper the rim is in the master drawing and not something a preview adds, and it survives the shipping
resolution. This is one family and not the library: doom_axe's flame edge and void_spear's blade edge have not been
measured, so no sentence here may be read as a claim about all eight. It thins
in luminance terms by 9 percent and does not thin in thickness terms at all, which is the right shape of result for an
area average on a two-pixel edge. No change to the master is needed. The comparison at 5x nearest is beside the numbers
at `NERO/weapons/soul_reaper/rim/`.

## The head off the declared line: a constant of the drawing, not a drift

The question was whether the head is drawn below the line the composition declares. Two things had to be separated
first, because the earlier attempt at this measure ran a head locator on a composed row and produced nonsense - the same
locator whose width reading a synthetic bar has already discredited:

- **the offset** of the head's mass from the shaft axis. For an axe or a scythe this is a design property: the blade
  side carries the mass, so the head hangs off the haft. It is a property of the MASTER, measured once, because the rows
  are a rigid copy of the master.
- **the variation** of that offset from frame to frame in a delivered row. That is the defect test, and it reads
  `row_rigidity.json` rather than a new measurement.

Head region: ink more than 45 percent of the drawn grip-to-tip distance from the grip. Axis: the declared grip
declaration's own measured axis centre. Tolerance on the VARIATION, declared before the numbers: **2.5 master px**,
because at the 512 build a character standing 360 px tall on a 900 px figure has 2.5 master px in one display pixel, and
a movement smaller than a display pixel cannot show.

| family | head centroid off the axis | as row px | as % of the head's own width | head reaches L / R of the axis | worst per-frame variation |
| --- | --- | --- | --- | --- | --- |
| doom_axe | -88.0 master px | -80.5 | -13.5% | 350 / 303 | 1.18 px |
| soul_reaper | +73.5 master px | +84.9 | +10.4% | 320 / 385 | 0.96 px |
| void_spear | +0.3 master px | +0.4 | +0.1% | 174 / 174 | 0.77 px |

All three are inside the tolerance, so the offset is a constant of each drawing and not a per-frame drift. The numbers
say what the eye saw: an axe head sits 80 row px to its blade side and a scythe head 85 row px to its own, which is what
a hafted head does, while a spear's head is on the axis to within half a pixel. The "drawn down" reading was the axe's
design, and it is the same amount in every frame.

Also: the head's centroid sits at 64 percent of the drawn grip-to-tip distance on doom_axe (420.5 of 656), 70 percent on
soul_reaper (474.0 of 676) and 64 percent on void_spear (406.2 of 636), so the mass of every head is nearer the hand than
the tip is. That is a fact about where the mass sits, not a defect, and it is recorded so nobody measures it again and
calls it one.

## shadow_blade re-derived on the declared-grip composer: what the old composer was hiding

shadow_blade's thirteen rows were the last built by the older composer, which sized a fixed cell, placed the row from
`ground_y = cell - 56`, and emitted no `layer_origin_offset_px`. All thirteen are now re-derived through the same
declared-grip `--fit` composer as the other three families, from a new grip declaration whose point is the shaft's own
axis centre (512.0, 128.0) and whose sprite carry is 0 because this sprite is drawn blade-down, the opposite of the two
masters drawn head-up with carry 180.

Every row was gated twice on the same sheet, old build and new, and the outputs compared field by field. Verdicts moved
on nine of thirteen rows:

| row | before | after |
| --- | --- | --- |
| ATTACK_1 | fail 1 | fail 2 |
| ATTACK_2 | fail 2 | fail 5 |
| BLOCK | pass | pass |
| DEATH | fail 2 | **pass** |
| FALL | pass | pass |
| GET_UP | fail 3 | fail 2 |
| HIT | pass | pass |
| IDLE | incomplete | **pass** |
| JUMP | pass | fail 3 |
| RUN | pass | fail 4 |
| SPECIAL_ATTACK | fail 1 | fail 1 |
| VICTORY | fail 2 | fail 4 |
| WALK | pass | fail 4 |

**Every single one of those changes is the withdrawn haft-thickness measure.** Not one new failure, and not one cleared
failure, belongs to any other measure: the diffs are 18 haft-thickness failures appearing and 9 disappearing, on the
same drawings, with nothing redrawn.

That is the third independent demonstration that the measure is cell-dependent, and the sharpest, because it runs in both
directions at once: a row that failed now passes (DEATH) and a row that passed now fails four times (WALK). The art did
not move. The cell did. A measure whose verdict on an unchanged drawing flips sign with the canvas is not measuring the
drawing.

The consequence for the library, stated plainly: shadow_blade's rows cannot be gated on haft thickness at all until
`haft_measure.width` - the replacement proved both ways on a 38 px bar at five angles - is wired into the weapon gate.
Until then the haft row of every shadow_blade verdict is noise, and the honest reading of the table above is that eleven
of the thirteen rows are clean on every measure except the one that has been withdrawn.

Containment after the re-derivation: 52 rows checked across all four families, 0 failed. Before it, shadow_blade's IDLE
was the one row whose ink ran to the cell edge and whose declared tips sat outside the cell.

## The haft gate: the withdrawn measure is gone, and four checks are recorded as deleted rather than disabled

`haft_measure.width` now carries the haft verdict. The gate measures the full width at half maximum of the run the
declared grip axis passes through, from the row's own declared hand point and blade angle, with the span in master
pixels multiplied by the row's scale, and compares each frame to that row's own master frame. The instrument and its
both-ways proof are in `NERO/tools/haft_measure.py`: a 38 px bar turned through five angles reads 37.77 to 38.53
following the axis and 37.99 to 53.77 following the page, and it holds 0.6 percent at 1.415:1 scale. That proof is
cited in the gate beside the call, not only here.

The quantised `haft_thickness` measure is REMOVED from the gate, not kept beside the replacement as an alternative.
Its input, the ratio it produced and its class key `haft_thickness_tol` are all gone; the class key is now
`haft_width_tol`. Why it went is the worked example above: the same thirteen rows changed verdict on eight of them when
only the cell changed, in both directions at once.

The tolerance is the one the withdrawn measure declared, 20 percent, and it has NOT been recalibrated against the new
instrument. That is stated in the manifest note beside it rather than left to be assumed, because a band carried over
from a withdrawn measure is a flag until the replacement's own fire rate has been observed, and on the gated rows it
has never fired: across 52 rows and every frame, the haft width ratio on a derived row is 1.000, because a derived row
is a rigid transform of one sprite. The measure earns its place on a drawn row, and it is honest to say that no drawn
row has yet exercised it.

A row with no grip declaration is an ERROR and the haft width is not reported at all. There is no fallback to the
master's axis, to a measured grip, or to a page-vertical scan: a missing input is an error, the same rule as the cell.
The first full-tree run of the new gate demonstrated it without being asked to, because the gate's default sheet for
three families resolves to the old `NERO/anim/` sheet, which carries no provenance, and every one of those rows failed
loudly on the missing declaration instead of silently reporting a haft width measured from nothing.

Four checks that were present in the gate as `if False and ...` are now DELETED rather than left in place: head overlap
against the master, head area against the master, haft angle against the frame's own forearm, and blade width across the
drawn axis. Each one is either a pose descriptor or a number no threshold in its range separates, each is recorded with
its reasoning in the class notes, and each keeps its number in `per_frame` as a descriptor. A floor that is written,
documented and permanently switched off is worse than one that was never written, because a reader sees the floor and
believes it is enforced.

## Width over figure height: withdrawn for weapon-only rows, live where a figure is declared

This measure divides the head's width by `figure_span`. On a character row that denominator is the figure's height, which
is fixed, and the measure means what it says. On a weapon-only row there is no figure in the frame, so the ink the span
measures IS the weapon, and the denominator becomes the weapon's own bounding extent, which changes with the pose by
design.

doom_axe IDLE, twelve frames, the same composer and the same sprite in every frame:

| frame | head width | figure span | ratio |
| --- | --- | --- | --- |
| 1 (master) | 550 | 910 | 0.604 |
| 7 (the +6 top) | 551 | 865 | 0.637 |

The head moved a fifth of one percent. The denominator moved 4.9 percent. The ratio crossed the 5 percent band and the
measure reported a defect in a drawing that had not changed - the withdrawn haft measure in a different costume, a
number divided by something that moves with the pose and reported as though the numerator had moved.

twin_fangs showed the same shape at the same pose: span 364 to 379 across the sway, head width 240 to 264 (the head box's
own noise on a rigid sprite), ratio crossing 5 percent at the extreme.

So the measure is not retired, it is made to know what it is looking at. A row whose provenance does not declare
`figure_present: true` reports width over figure height as NOT APPLICABLE, in the notes and in `per_frame`, and it is
neither passed nor failed on it. The composer that places the weapon and nothing else now writes `figure_present: false`
into every sidecar it produces, so the declaration travels with the row rather than being inferred from its ink.

Consequence for the record: doom_axe IDLE carries no row defect. The failure recorded against it at f4 of six and f7 of
twelve was this measure, not the drawing, and the row-defect label is withdrawn with it.

## What the sweep actually measured: 78 rows, 75 pass, 3 fail, and both live measures are self-satisfying

An earlier version of this section carried a table of "94 failures to 43", and before that a table of "78 rows, 39
measured and green, 39 unmeasured". Both are gone rather than adjusted. The first was wrong because for three of the four
families the gate's rows glob was matching the six-frame anim sheets under `NERO/anim/` rather than the pipeline rows
under `NERO/weapons/<family>/rows/`. The second was wrong because the gate returned early whenever the master's head
could not be located, which dropped measures that never needed the locator. A number measured on the wrong file and a
number measured on no file at all are both numbers about something other than the drawing.

The sweep, 2026-12-10 07:10, every row found by both layouts, each measure either run or marked not applicable:

| family | class | rows | measures run per row | not applicable | verdict |
| --- | --- | --- | --- | --- | --- |
| shadow_blade | long_blade | 13 | blade length, haft width | head length, area, overlap, width: computed through the gate's own fallback box and out of the verdict (`head_box` fired on part of what it was given), kept in `per_frame` as descriptors | pass 13 |
| soul_reaper | long_blade | 13 | blade length, haft width | same | pass 13 |
| void_spear | long_blade | 13 | blade length, haft width | same | pass 13 |
| doom_axe | compact_head | 13 | blade length, haft width | head measures not applicable: `Refuse: master: no_haft`, so `head_measures.state = not applicable` and no box is substituted | pass 13 |
| twin_fangs | compact_head | 26 | blade length, haft width | same as doom_axe: `Refuse: master: no_haft` | pass 23, fail 3 |

78 rows: 75 pass, 3 fail, 0 incomplete. Every row runs two measures and no more. `per_frame` is populated on all 78
rows now, so the "empty per_frame" state recorded here before is gone, and the early return that produced it is gone with
it.

### The three states

A row is PASS when every measure it was supposed to carry ran and came back clean, INCOMPLETE when a measure it was
supposed to carry could not run, and FAIL when one ran and came back outside its band. INCOMPLETE is its own verdict, not
a soft fail and not a pass, because a row nothing was asked of is not a row that passed.

### And the marker that matters more than the verdict

Every one of the 78 rows is a composed row: its provenance carries `generated_by` and a `transform`. On a composed row
the frames are one sprite placed by a rigid transform, so blade length along the declared angle and haft width at the
declared grip are distances compared with themselves. They are recorded in `self_satisfying` on every row of the tree, and
that marker is the honest headline of this sweep: 78 rows pass, and both measures that carried the verdict on all 78 are
measures that cannot fail for a reason in the drawing.

### The two measures are now reports, and the floor is why

Ruled 2026-12-10 07:11: declared-angle length and haft width are descriptors on a composed row, not verdict-bearing. The
proof that decides it is `NERO/tools/declared_length_floor.py`: a bar of known length is drawn, rotated through the whole
angle range, downsampled to a row scale and measured with the same `declared_length` the gate calls.

| anchoring | scale 1.0 | scale 0.65 |
| --- | --- | --- |
| the bar's own angle (right) | -0.07% to +0.42%, spread 0.49 pp | -0.28% to +0.58%, spread 0.86 pp |
| an angle 10 degrees off (wrong) | -0.46% to -1.04%, systematic shortfall | -0.39% to -1.20% |
| the page axis (wrong) | -100% to 0% | -100% to 0% |

Right anchoring is flat and wrong anchoring visibly fails, so the anchoring is correct and what is left is the raster. At
a row scale the floor is 0.58 to 0.86 percentage points, which is wider than the 0.5 percent band these measures were
gating on. A band narrower than the instrument's own floor cannot separate a defect from the raster, so the three
twin_fangs readings below were never evidence of anything, and they are no longer failures.

### The floor at each family's own scale, not at two samples

Read out of the sidecars, then measured with the same script. A floor quoted at a scale no family uses is the same class
of error as the numbers this file has been withdrawing all night.

| family | row scale | own-axis floor | spread |
| --- | --- | --- | --- |
| twin_fangs | 0.39062 and 0.39088 | -0.59% to +0.94% | 1.52 pp |
| doom_axe | 0.91463 | -0.14% to +0.41% | 0.55 pp |
| soul_reaper | 1.15385 | -0.19% to +0.35% | 0.54 pp |
| void_spear | 1.41509 | -0.04% to +0.31% | 0.35 pp |
| shadow_blade | not read: its rows sit under `NERO/weapons/shadow_blade/t3/rows/`, which the sidecar glob here missed | | |

twin_fangs composes at 0.39, the smallest scale in the tree, and its floor is 1.52 pp - three times the 0.5 percent band
the measure gated on, and wider than every one of the three readings it used to fail. The family whose rows were red was
the family whose instrument was noisiest, and the band was never a property of the drawing at all.

### The reconstruction: the sidecar does reproduce its own row, and the first pass was a reader error

The test that decides whether a reproduction measure is possible: throw away the delivered PNG and rebuild a frame from
the sprite and the sidecar alone, with no composer code in the path. Independent forward map, bilinear sampling, cell
geometry read from the sidecar.

twin_fangs IDLE right, twelve frames, cell 256 x 512, sheet 3072 x 512:

| rebuild | mean alpha IoU | worst frame | best frame |
| --- | --- | --- | --- |
| declared grip (517.5, 222) | 0.9716 | 0.9697 | 0.9744 |
| grip rounded to the whole pixel (518, 222) | 0.9795 | 0.9782 | 0.9822 |
| grip floored (517, 222) | 0.9618 | 0.9590 | 0.9644 |

So the row is reproducible from its declaration to about 0.98, and the half-pixel in the declared grip is worth 0.8 points
of that: the delivered rows match a whole-pixel grip better than the declared half-pixel one. The composer places at the
declared float, so either the rows were built with a rounded grip or the affine lands on the whole pixel either way. That
is recorded as measured and not resolved.

**The first pass of this test reported the opposite, and the error was in the reader.** It sliced columns 0 to 512 of a
sheet whose cells are 256 wide, measured two adjacent frames as one cell, found two daggers in it, and reported a
composition defect that did not exist. Every number in it was real and every one described a rectangle twice as wide as
the cell it claimed. The sidecar held `cell_w: 256` and `cell_h: 512` the whole time.

### The cell rule

Any measure about a cell reads `cell_w` and `cell_h` from the sidecar, asserts that the sheet's width divides by `cell_w`
and its height divides by `cell_h` with no remainder, asserts that the width divided by `cell_w` equals the declared frame
count, and prints all four numbers - sheet width, sheet height, cell width, cell height - beside whatever it reports. The
division check is what would have caught the error at the moment of the mistake instead of three messages later.

### The class all eleven of tonight's defects belong to

The page axis measured a bar in the wrong frame. The glob searched one of two layouts. The head box anchored to a flame
lobe instead of a haft. The gate read anim sheets instead of pipeline rows. A reader sliced two cells and called them one.

And six more of the same kind before the night was out: an angle perturbation that was passed and never added, a harness
that rounded the grip it was meant to keep as a float, a sweep whose output filename was keyed on the basename so 78 rows
collapsed to 39 because five families all have a `row_IDLE.png`, a discovery glob that named one layout and found half the
tree, a search over 25 grip offsets that reported a fit better than the instrument's own ceiling, and a band for the tree
derived from one sprite.

Not one of those was a bug in the drawing, the composer or the arithmetic. Every one was a tool making an assumption about
the thing in front of it instead of reading the thing in front of it. So the rule is not "be careful": it is that every
instrument reads its geometry, its path and its anchor from the artefact, and prints what it read next to what it
measured. And every sweep prints what it found next to what it expected, and a count that does not match stops the run
before it reports anything: three of the eleven were caught by nothing except a count that did not look right.

### The reproduction measure's sensitivity, on a real row

Same independent rebuild, one declared term wrong at a time, twelve frames of twin_fangs IDLE right:

| what is wrong | mean alpha IoU |
| --- | --- |
| nothing (its own row) | 0.9716 |
| carry 180 (the other hand's carry) | 0.1427 |
| carry 90 | 0.0311 |
| angle off by 5 degrees | 0.6154 |
| angle off by 2 degrees | 0.7822 |
| grip off by 3 px in y | 0.8884 |
| grip off by 1 px in x | 0.9155 |
| angle off by 0.5 degrees | 0.9120 |
| grip off by 3 px in x | 0.8227 |
| scale off by 1 percent | 0.9316 |
| scale off by 0.5 percent | 0.9526 |

The wrong hand's carry fails hard, which is the defect the per-hand model exists to prevent and the one a future edit is
most likely to reintroduce. The smallest perturbation tested - half a degree, one pixel, half a percent - reads 0.91 to
0.95, and the row against its own declaration reads 0.97. A band anywhere between 0.955 and 0.968 separates every case in
this table with margin on both sides. The band is not set yet: it gets set from the distribution over all 78 rows, not
from this one row, and the value that goes in will be the lowest row's reading minus a margin rather than a number chosen
because it looks comfortable.

The composer now writes `rotation_sign: 1` and the forward map into every sidecar it produces, so a reader does not have
to run the transform twice to find out which way it turns. Sidecars already in the tree do not carry it; that field
arrives with the next rebuild rather than by re-composing 78 rows to add a key.

### The three twin_fangs failures, as they were read before the floor was proved

| row | frame | reading | band |
| --- | --- | --- | --- |
| twin_fangs DEATH right | 6 | +0.60% (300.8 px against the master frame's 299.0 px) | 0.5% |
| twin_fangs VICTORY left | 4 | +0.54% (300.5 px against 298.9 px) | 0.5% |
| twin_fangs JUMP right | 3 | +0.50% (300.3 px against 298.8 px) | 0.5% |

These are the first readings of the declared-angle length measure on those rows: before the early return was removed,
twin_fangs was never measured at all. They are marginal and they sit where the resampling floor sits, not where a drawing
defect sits: the same measure reads 643.08 to 643.84 px across the twelve shadow_blade frames, a 0.12% spread, and the
twin_fangs spread crosses 0.5% on three of twenty-six rows. A rigid rotation of a raster sprite can change a measured
length by a few tenths of a percent without any ink moving.

So the band is not being widened and the failures are not being waived. Two readings are open and the next person needs
to know which is being taken:

- If the declared-angle length is a measure of the compositor on composed rows, it belongs in `per_frame` as a report and
  not in the verdict, and its noise floor has to be proved both ways on a synthetic bar rotated through the row's angle
  range before anything else is concluded from it.
- If it stays in the verdict, then three delivered twin_fangs rows are red at the resolution of the raster, and the
  correct next move is to re-compose those frames and see whether the reading follows the sprite or the resampling.

Nothing was re-composed and nothing was re-tuned while writing this. The rows stand as delivered. After the floor was
proved they are descriptors in `per_frame` with the floor stated beside them, and the rows are INCOMPLETE rather than PASS
because the measure that can fail on a composed row, reproduction, is not built yet. INCOMPLETE here means exactly what it
says: the row has not been checked, not that it is wrong.

## The reproduction measure: the first gate that can fail for a reason in the thing it measures, 2026-12-10 07:28

`NERO/tools/reproduce_row.py` rebuilds every frame of a row from its sidecar and its sprite alone and compares that rebuild
with the delivered pixels. A wrong grip, a wrong angle, a wrong scale, a wrong carry or the other hand's carry all make the
rebuild miss the row, and every one of those would ship a broken frame. The forward map is written out inside the measure:

    p_out = hand + scale * [[cos, sin], [-sin, cos]] * (p_in - grip),   th = declared angle + carry

and the composer's code is not called anywhere in the path. If it were, a bug in the composer would appear on both sides of
the comparison and the measure would go green on exactly the defect it exists to catch.

The negative test is permanent and it reads the same way every run: a twin_fangs right-hand row rebuilt with the left hand's
carry of 180 reads 0.1427 against 0.9716 for the row against its own declaration. Carry 90 reads 0.0311. The measure sees
the defect the per-hand model exists to prevent.

### The band is per row, against that row's own ceiling

A ceiling is the same row rebuilt the way the composer builds one - same declaration, same cell, same scale, same angles -
and read back by this measure, so the only difference between the two numbers is the two resamplers. The ceiling is not one
number for the tree and it cannot be: the cost of the resampling fringe scales with the perimeter of the ink in the cell, so
a long thin blade in a large cell has a lower ceiling than a compact one. Measured per row, sweep of 2026-12-10 07:28:

| family | rows | delivered, worst frame | own ceiling, worst frame | worst gap | verdict at margin 0.005 |
| --- | --- | --- | --- | --- | --- |
| doom_axe | 13 | 0.9586 | 0.9586 | -0.0001 | pass 13 |
| twin_fangs | 26 | 0.9376 | 0.9352 | -0.0002 | pass 26 |
| soul_reaper | 13 | 0.9137 | 0.9108 | +0.0020 | pass 13 |
| void_spear | 13 | 0.9331 | 0.9299 | +0.0022 | pass 13 |
| shadow_blade | 13 | 0.8940 | 0.9195 | -0.0282 | fail 13 |

65 pass, 13 fail. A row passes when it is within `MARGIN` of its own ceiling, and the margin is 0.005: five times the worst
gap among the 65 rows that sit at their ceiling, so the worst good row uses a fifth of the allowance and shadow_blade sits
nearly six times outside it.

### Two things withdrawn while building it, both by the same argument

- **A one-to-two pixel grip offset.** A +/-2 px search over the declared grip made soul_reaper and void_spear read 0.9684,
  which is above their own ceilings of 0.9108 and 0.9299. A fit cannot beat the ceiling, because the ceiling is what the
  same row reads when the declaration is exactly right. The search was fitting the fringe on a soft-edged mask, so the
  finding is withdrawn, and so is the ruling it earned: the sidecar does not need an effective-transform field to explain
  these rows.
- **A single band for the tree.** 0.955 was set from one sprite at five scales and produced 53 failures, all of which were
  rows sitting at their own ceiling. One band for five ceilings is the same error as comparing every drawing against a
  ratio carried over from another drawing.

### Open: shadow_blade does not match its own description

All thirteen shadow_blade rows fall between -0.0254 and -0.0282 of their own ceilings, a range of less than three
thousandths. That tightness is the finding: it is one systematic term in that family, not thirteen separate problems. It
does not move under translation, it is not the fringe, and it is not explained yet. Scale and rotation convention are the
candidates and neither has been tested, so this stays open rather than guessed at. The other 65 rows reproduce their
declarations to within the instrument's own ceiling.

## ALL.png is a contact sheet, not a reconstruction

The rule, ruled 2026-12-10 after a first attempt at native width produced a 9216 px sheet and roughly 120 megapixels: a
fixed cell height of **160 px**, each cell's width taken from its own aspect ratio so nothing is distorted, cells butted
with no gaps, one row per animation in `rig_manifest.json` order, transparent padding on the right of any row narrower
than the widest. That is deterministic from the manifest plus the per-animation strips, so anyone can regenerate the same
file, and it stays a size a person opens.

The trade is detail for overview and it was checked rather than assumed: at 160 px a 1024-wide cell is about a sixth of
native, and on both families that have an ALL.png the silhouette still reads - doom_axe's crescent head and haft, and
soul_reaper's blade and hanging chains, are identifiable in every row. An overview where the weapon is a smear would not
be an overview, so the check belongs with the rule.

A first attempt at this rule said "native width, stacked". It was wrong for a reason worth keeping: a sheet whose purpose
is one glance at every row cannot be at the resolution of the rows.

## Head length is not measured on a master hand_locator refuses

The head measures are anchored on a feature hand_locator finds in the master: it returns the head mask and the haft
angle the box is placed by. When it refuses a master it is saying it cannot find that feature, and the gate used to
answer that by falling back to a box of its own invention and then reporting the result in the same typeface as a
measurement. That fallback is gone. On a refused master, head length, head area, head overlap and head width report NOT
APPLICABLE with the locator's own reason, and the row is judged on the measures that need no anchor: the frame count,
the cell, the provenance pairing, the haft width from the declared grip, and the blade length the row declares, which is
measured from the row's own grip and angle, frame by frame, with no window.

The measure is unchanged wherever the locator can read the master, and that is where the real head-length failures are:
void_spear WALK reads identically before and after this change, frame for frame.

The evidence that the fallback was the thing failing. On twin_fangs WALK the weapon's ink area is 18,885 to 18,940 px
across the eight frames, a spread of 0.29 percent, so the sprite is one rigid drawing in every frame. The fallback box
read the head at 134.7 x 90.0 px on the master and 103.4 x 60.0 px on frame 2, 23.2 percent shorter and 31.3 percent
narrower, in a box at [105,28,229,152] inside a 320x512 cell, so the cell was not clipping it. The box was landing on a
different flame lobe as the blade swung. twin_fangs IDLE, whose angles run -4 to -2 degrees, passed through the same
box; every animation with a real swing failed through it.

What this changed here: twin_fangs had 24 of its 26 rows failing head length and now reports the measure not applicable,
with all 26 passing. doom_axe WALK read IoU 0.202, area 0.28, window length -21.9 percent and across -50.9 percent
through the same fallback, which is not a measurement of anything. The lane's tree-wide sweep after this lands is the
authoritative count; this entry is the rule, not the number.

## The row's ink is read at the same threshold as the rebuild and the ceiling

shadow_blade sat 2.8 points below its own ceiling on DEATH, 0.9051 at the family minimum against 0.9332, and it did not
move under translation. It was not the row. `check_row` read the delivered row's ink at alpha > 0 while the independent
rebuild and the ceiling were both read at ALPHA_INK, the composer's own component threshold of 24. The row's
anti-aliased edge therefore counted as ink the rebuild was accused of not drawing.

Measured on shadow_blade IDLE frame 1: of the 1,762 pixels the row has and the rebuild lacks, 97.3 percent are below
alpha 24, median 5 and p90 16, and only 47 pixels are at or above it. The row's soft edge is 6.19 percent of its ink,
the largest share of the five families (void_spear 2.78, soul_reaper 2.73, doom_axe 1.14, twin_fangs 1.17), and it is
the same 6.19 percent in two different cell sizes, 320x832 and 832x832, so it tracks the sprite's edge and not the cell.
That is why one family carried the whole error and the other four did not.

With the row read at ALPHA_INK, DEATH read 0.9483 against its ceiling of 0.9470 and IDLE 0.9638 against 0.9612, every
family sat within 0.0014 of its own ceiling, and the sweep over all 78 rows read 78 pass with the gap between -0.0001
and +0.0029.

Then the same defect was found one layer down, by the foundation lane: the rebuild still returned its mask at alpha > 0,
so it was the one side of both comparisons still read at a looser threshold than the other two. It now returns at
ALPHA_INK, and the ceilings were re-derived from it rather than carried over, because the ceiling is that rebuild
compared with the composer's render. All 78 ceilings moved, by -0.0015 to +0.0237. At a common threshold on all three
sides the sweep reads 78 pass with the gap between -0.0010 and +0.0004, every family sits within a thousandth of its own
ceiling, and no row changed from pass to fail.

The measure still fails what it must, on the row that was failing and on a green one. shadow_blade DEATH: correct row
0.9544 against a ceiling of 0.9549; the wrong hand's carry 0.0420, a grip 3 px off 0.7953, a scale 1 percent off 0.9432.
doom_axe IDLE: correct 0.9619; the same three read 0.0613, 0.8844 and 0.9101. Its floor, stated rather than smoothed: a
0.5 percent scale error on shadow_blade DEATH reads 0.9579, above that row's correct 0.9544 and inside its margin, so a
half percent of scale is below this measure's resolution on a soft edge.

The rule this adds to the ones above it: a comparison that reads its two sides under different definitions is measuring
its own asymmetry. Ink means alpha >= ALPHA_INK on every side of every comparison, or the number is not about the
drawing. And a ceiling built out of one side of a comparison is re-derived whenever that side changes: keeping the old
ceiling against a new rebuild would be a second asymmetry wearing the first one's fix.

## The reproduction measure's two edges, recorded in the tree rather than in a message, 2026-12-10 09:47

The measure now reads ink at alpha >= ALPHA_INK on every side of every comparison - the row, the rebuild and the ceiling -
and all 78 ceilings were re-derived from it. Every one moved: 70 up and 8 down, largest rise +0.0237 on shadow_blade BLOCK,
which is the row with the most soft edge per unit ink, smallest change -0.0015 on twin_fangs DEATH left. The sweep is 78
rows, 78 pass, gaps -0.0010 to +0.0004.

Two edges of this instrument belong written down, because the next person will otherwise assume it is stronger than it is.

- **One row sits 1.02 thousandths under its ceiling.** shadow_blade IDLE reads 0.9206 against a ceiling of 0.9206 - the gap
  is -0.0010, the only row outside a thousandth of its own ceiling. It passes on the 0.005 margin with five times the room.
  Nothing is widened for it and this file must not be read as saying the tree is all-within-a-thousandth, because it is not.
  It is not being chased: the threshold fix was a rule and code disagreeing about what ink means, which is a correctness
  question about the instrument, while this is one row sitting marginally less tight inside a margin that already has room.
  If a row fails outright that changes, and the negative tests are what would say so.

- **Half a percent of scale is below this measure's resolution on a soft edge.** On shadow_blade DEATH the correct row reads
  0.9544 against a ceiling of 0.9549, and the same row rebuilt with its scale 0.5 percent too large reads **0.9579** - above
  the correct value and above the ceiling, so it passes inside the margin. At 1 percent too large it reads 0.9432 and
  fails. A wrong scale can read better than the right one on a soft-edged mask, which is the same shape as the offset search
  that once beat the ceiling: the measure cannot be trusted to catch a sub-percent scale error, and it is not asked to.

The negatives, re-run on this tree: shadow_blade DEATH correct 0.9544 pass, wrong hand's carry 0.0420 fail, grip 3 px off
0.7953 fail, scale 1 percent off 0.9432 fail. doom_axe IDLE correct 0.9619 pass, carry 0.0613 fail, grip 3 px 0.8844 fail,
scale 1 percent 0.9101 fail.
