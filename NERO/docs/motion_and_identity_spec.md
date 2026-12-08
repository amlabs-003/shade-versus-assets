# Motion and identity measures: what each one is for, and what it would miss

Every gate in this pipeline was built after a defect was found, and three of them
were built on numbers we invented. So each measure below states its purpose and
its blind spot. A measure that cannot be trusted to catch something is still
worth having as a record, but it must not be read as a check.

## 1. The wrap step replaces loop closure

Loop closure, meaning the distance from the last frame back to the first, is not
a valid test for a cyclic row. A walk cycle's last frame is not supposed to equal
its first; it is supposed to be one step away from it. Measuring a distance
between two frames that are deliberately different measures nothing.

The test is the wrap step: frame N to frame 1, measured exactly like every other
adjacent step, against the same adjacent tolerance. There is no separate closure
number. A row is then a list of steps, one of which happens to be the wrap, and a
hitch at the wrap is the most visible kind because that is the loop point.

Measured this way, doom_axe WALK v01 has a wrap step of 35 px against a 30 px
tolerance. It fails by 5 px, and the record says exactly that: the worst step in
the row is the one at the loop point. It is not an accepted marginal and it is not
a re-cut against a moving tolerance.

The fix is assembly, and it goes last. The row is a cycle, so the last frame's job
is to be one step from the first; if the row was drawn as eight poses where the
eighth repeats the first's work, dropping it makes the cycle close by construction.
Re-cut that way, then re-measure the wrap. If it still will not come under 30, the
row is redrawn after the rest of the library: a 5 px hitch on one row does not hold
640 frames.

Would miss: a row that is internally smooth but whose poses do not read as the
animation. The wrap step says nothing about whether the gait is a walk.

## 2. One motion series, from bands the drawing lane publishes

The weapon-head locator only works where the head is a large saturated glow. On the
dark-blade families it locks onto armour rim light and the series jump by hundreds
of pixels between adjacent frames: shadow_blade WALK reads 262 then 672 then 203,
soul_reaper ATTACK_2 reads 762 then 264. A gate that cannot run on half the library
is not a gate, so the weapon-head series is a diagnostic where the head is a glow
and a gate nowhere.

The primary series is the alpha-weighted centroid of horizontal bands per frame:
head, shoulder, hips, legs. It needs no per-family locator, it is pose-robust, and
it works the same on a dark blade and a glow. The hips band feeds the wrap step, the
adjacent step and the reversal count. All four bands are reported so a reader can see
which part of the figure moved.

The lane publishes the band boundaries, the centroid formula and the rule for a frame
where a band comes out empty. This repository imports them. It does not define head,
shoulder, hips and legs from height fractions, because two implementations of one
series disagree in the third decimal and then in the tenth, and then nobody knows
which number is the row.

Centroids are measured relative to the frame's figure box centre, not in absolute
frame coordinates, because the figure box centre is what the paste aligns on. A
relative number and an absolute number about the same row differ by several pixels,
and comparing them is how a delivered row gets a verdict it did not earn.

Would miss: motion along the view axis, and any motion that moves a band's mass
without moving its centroid, such as a limb swinging symmetrically about its centre.

## 3. Reversal count, because one worst-delta number hides a twitch

A single worst adjacent delta cannot tell a breath from a twitch. IDLE v03 has a
clean loop and a worst adjacent delta of 27, and its series reads 356, 344, 341, 368,
358, 344: deltas of -12, -3, +27, -10, -14, which is three direction changes in six
frames. That is not a breath going out and back. On an idle it reads as a twitch; a
walk moving 16 px between frames is nothing, an idle moving 27 is visible.

So the adjacent tolerance is set per animation class, calibrated by the calmest
delivered row of that class with that row named, and every row reports a reversal
count alongside its worst delta.

Would miss: a reversal that is large but slow, spread over several frames.

## 4. Identity, measured on rigid ratios

A drifted identity is the defect that invalidates a whole row rather than a frame, so
it is measured on rigid ratios rather than on a face:

- head width against pauldron width
- gauntlet length against boot length
- head width against the distance from head centre to sole

These are pose-invariant if the landmarks are chosen well, and they are what drift
breaks. Each frame reports the ratio set, the spread within its row and the spread
across its family. A spread wider than the family's own accepted rows means a frame
drifted. Every frame also carries a mislocation flag, naming the landmark the
extraction could have got wrong, so a bad head band is not read as drift.

The head box falls out of the head band, so the box that sets the family scale and
the box this measure reads are one object, measured once.

Would miss: a drift that scales the whole figure uniformly, which the family scale
catches, and a drift confined to a part no ratio covers, such as a hand.

## 5. Derived holds

This is the method for every family, not a repair for one. All four families whose idle rows
were measured fail the idle class rule, in the legs and hips, which are the bands a breath must
not touch: doom_axe IDLE v01 legs 40.7 and hips 27.4 against 5, shadow_blade 27.5 and 33.3,
void_spear 38.1 and 45.3. Four independent families failing the same rule in the same bands is
evidence about the method of drawing a hold, not about four rows. Nothing draws an idle from now
on. Each family's idle derives from its own master, which keeps the idle weapon-specific because
the master carries that family's weapon.

IDLE, and the held portion of BLOCK and VICTORY, may be derived from the approved
master rather than drawn. Six independent renders of a still pose always jitter,
because each render is an independent guess at the same thing: our idle rows change
more of the frame per step than our walk rows do, shadow_blade IDLE 21 to 28 percent
against soul_reaper WALK 12 to 18.

The transform: scale amplitude 0.3 to 0.6 percent about the sole baseline, vertical
travel 2 to 4 px, one cosine phase across the row so there is exactly one direction
change, first and last frame identical by construction. A derived hold is built at
the family scale and the common baseline directly, so a hold row is structurally
incapable of failing the pivots check rather than checked for it.

Each derived row records provenance `derived`, the source sheet and frame with its
sha256, the transform parameters and their per-frame values, `drawn: false`, and the
master's sha256 so a master revision shows every derived row stale. It also carries
this sentence: a derived hold carries no new pose information, so it is evidence
about the master and not about the character.

Nothing with a force in it is derived: not ATTACK_1, ATTACK_2, SPECIAL_ATTACK, WALK,
RUN, JUMP, FALL, DEATH, GET_UP or HIT.

Would miss: a wrong master. A derived row cannot reveal that the approved pose is
wrong, only that it was reproduced.

## 6. Coverage: what exists against what the library is meant to be

Measured 2026-12-09 from the tree. Rows are animation sheets present; frames are cells
in those sheets; raws are raw frames behind them, which is a different number and the
one that decides whether a row can be re-cut.

| family | animations present | rows | frames | raws in the tree |
|---|---|---|---|---|
| doom_axe | idle (3 versions), walk | 4 | 26 | 20, NERO/anim/doom_axe/raws |
| shadow_blade | idle, walk | 2 | 14 | 43, NERO/weapons/shadow_blade/raw |
| soul_reaper | all 13 | 13 | 80 | 79, under VOID_WARRIOR/raw/ |
| twin_fangs | run | 1 | 8 | 8, NERO/weapons/twin_fangs/raw |
| void_spear | all 13, attack_1 twice | 14 | 86 | 24, NERO/raws/void_spear |
| **total** | | **34** | **214** | **79** |

Two facts worth reading off it. The library is 214 frames, not the 640 that five
families times thirteen animations suggests, because three of the five families have
two rows or fewer. And exactly one family has raws in the repo, so exactly one family
is re-cuttable today; the other four are pasted frames whose raws live in their lanes'
own workspaces.

soul_reaper DEATH has six delivered frames against five raws. The brief requires six (line 68),
so the delivered count is right and the raw set is short by one: this is a missing raw, not a
padded frame, and the sixth frame gets drawn rather than removed. The duplicate check found no
identical pair in that row, which is consistent with it not having been padded.

## 7. Raws are published in the same run that draws them

A lane publishes its raws in the same commit that draws them, never at the end of the
lane. One lane's sandbox restarted four times in a night and a row's raws were lost,
which makes that row un-recuttable and freezes it at whatever rule pasted it. The raws
are the asset; the sheet is a function of them and the pipeline.

## 8. The walk band of 30 px does not survive its own calibration

The 30 px walk band was calibrated on doom_axe WALK v01, the only drawn walk with a trustworthy
measurement. Three other families' walks exceed it. Measured against each row's own mean figure
height:

  doom_axe     figure 845-875, mean 860 | hips 22.6 = 2.6% | legs 10.8 = 1.3%
  shadow_blade figure 874-883, mean 878 | hips 42.2 = 4.8% | legs 54.4 = 6.2%
  void_spear   figure 799-813, mean 806 | hips 58.3 = 7.2% | legs 62.1 = 7.7%

As a fraction of figure height the three walks run 2.6 to 7.2 percent on the hips, so there is no
single band all three support. Either the quietest walk we have set the number, in which case the
band is a property of one row rather than of the class, or two rows are wrong. Both readings are
open and neither is settled here. Until the lane re-derives the band as a fraction of figure
height, WALK's status is ungraded for shadow_blade and void_spear and passed for doom_axe.

## 9. One figure height for the whole library

NERO is one character, so its height in a 1024 cell has to be the same number in every
family. If it is not, a player switching from doom_axe to void_spear watches the character
change size, which is what the brief's common scale is protecting (line 154). There is
therefore one library figure height, and every row targets it: re-cut from raws, normalised
from a sheet, or derived as a hold.

Derived as the largest value at which the widest family's content still fits the cell with
the margin. Measured on the delivered sheets, the widest content relative to the tallest
figure in the same row is 1.282 (provisional: that content is clipped, see section 11) (void_spear HIT, content 1024 wide against a figure 799
tall), so 984 / 1.282 gives a library figure height of about 768 px.

That number is provisional for one reason worth stating: several void_spear rows measure a
content width of exactly 1024, which is the cell edge, so their content is clipped and the
ratio is a measurement of the clip rather than of the weapon. The brief forbids cropping
(line 154), so those cells are a defect in their own right and the ratio has to be
re-derived once they are re-cut.

A row median normalises a row to itself and is a diagnostic of how much the retired band
moved things, not a target. A normalised sheet records the library height as the target
applied and the row median as the figure it was before.

## 10. Raws stay in git, no LFS

Decided by main on 2026-12-09. Raws stay in git rather than LFS, because LFS would make him
install a tool to clone his own project and the failure mode being defended against is a
lost sandbox, not a large repository.

The trigger is written down rather than hoped for: at one gigabyte, or when a family is
accepted and its re-cut signed off, that family's raws move to a release asset, and the tree
keeps the box files, the sheets and a pointer naming the release. Nothing moves while a
family is still being re-cut.

## 11. Every statistic, and the population it is taken over

Three times in one night a statistic taken over a mixed population produced a number from
the wrong population. This section exists so the next reader meets that problem here rather
than in a verdict.

| statistic | population | what excludes a frame |
|---|---|---|
| figure height | per cell, from the figure box | nothing; a crouched or downed frame is genuinely shorter |
| content/height ratio | **rows**, not cells: the widest content in a row against the tallest figure in that row | the tallest figure is the upright one, so a downed frame cannot set the ratio |
| library figure height | the worst row ratio across all families | as above, plus rows whose content is clipped are flagged, because a clip makes the content too wide |
| adjacent step, wrap step, reversals | per band, per row, on the hips and legs bands | a band whose alpha mass departs from the row median by more than MASS_DEVIATION is unavailable for that frame |
| identity ratios | per frame, inside the figure box, compared frame to frame | a frame whose landmark could have been mislocated is flagged and not read as drift |
| clip | per cell, content box against the cell edge | nothing; a clip is a clip |
| duplicate frames | every frame against every other in its row, then across the library | nothing |

The rule this table encodes: a statistic is not usable until its population is named, and a
frame that belongs to a different population than the one the statistic is about must be
excluded by a stated rule rather than averaged in.

## 12. Every clipped cell is a paste defect, not a drawing defect

Measured on every raw in the tree: 174 raw frames across five families, not one of them
reaches its own edge. Every clipped cell in the delivered sheets, 22 cells across 9 rows,
is therefore a clip introduced by the paste and repaired by pasting again. No generation
is needed for any clip in the library.

That distinction is the one to check before costing work: test the raw as well as the
sheet, and label each clipped cell raw clip or paste clip. A raw clip means the frame was
drawn past the cell and only a redraw or a wider cell fixes it; a paste clip costs a paste.

The clean-raw result is a statement about the rows whose raws exist, and it must not be read
as covering a row that has none. Where a sheet is clipped and no raw was ever published, the
clip is unclassified rather than a paste clip, and re-pasting is not available because there
is nothing to paste from. In void_spear that is BLOCK, clipped on all four cells, HIT on cell
3 and JUMP on cell 3: three rows, six cells, where the delivered sheet fails the brief's
no-crop rule and the only route out is a redraw.

## 14. A clip is never cleared by re-scaling

Shrinking a clipped cell can pull its content box back inside the 2 px margin and satisfy the
clip gate, because the gate measures the box the cell now shows. The pixels the crop removed
are already gone, so a pass obtained that way is a green number over a broken frame. No row is
ever cleared of a clip by re-scaling: a clip is cleared by re-pasting from a clean raw, or by
drawing the frame again. This applies with the same force to a normalising pass, which is
otherwise the cheap route for a row with no raws.

## 13. Every inventory states its own completeness

An inventory must say how many it found and whether the search was cut short. A listing
that stopped at a limit is a partial list and must be labelled partial in the artefact, not
remembered as partial in a message. If a count cannot be asserted, the artefact says the
count is unknown rather than printing a number that looks like one.

Three times in one night a statistic or a listing taken over a partial set was read as a
complete one: the maximum ratio over cells instead of rows, a frame count against the wrong
target, and a truncated file listing read as an absence of raws that were there.

## 14. A normalisation never runs after a check, and a check that cannot fail is not a check

The build applied the family scale and then, if the scaled height exceeded the cell, quietly
rescaled the frame to exactly 1024 with the width and no record. That was a second scale,
applied to height alone, running before the margin check. The margin check therefore could not
fail for a tall frame: by the time it ran, the frame had already been shrunk to fit. It could
only ever catch a frame that was too wide, which was the axis that had already been fixed.

The consequence was invisible for as long as it lasted, because the shrink was doing the right
work for the wrong reason. At 804 the breaking-frame curve named 21 soul_reaper frames that
would not fit; those are exactly the 21 frames the shrink was silently resizing. The pipeline
had been quietly solving, by making the character smaller, the problem the manifest was about
to ask a human to solve by composing the pose.

Two rules, both learned here:

- A normalisation never runs after a check. A check placed after the transform it is meant to
  catch is not a check, and it will pass everything.
- A check that cannot fail is not a check. When a refusal is added, prove it fires: the
  self-test that ships with `fits_cell` exists because a frame one pixel narrower than the cell
  passes a test written against the frame and fails one written against the margin.

This sits beside the clip rule for the same reason: a clip is never cleared by re-scaling. A
frame that does not fit is named, and composition is a human decision recorded in the row, not
a resize applied in the builder.

Worked example, for the next reader: commit 13a1cece deleted the shrink; the 21 frames it had
been hiding were then named by the refusal, and they were the same 21 the curve predicted.
