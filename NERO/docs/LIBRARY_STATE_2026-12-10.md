# The state of the animation library, measured

2026-12-10, draw lane. Every number below is measured on tonight's tree, on the canvas named beside it.

**272 cells measured against the 640 the brief asks for. Three of the eight weapon families have never
been drawn: war_hammer, war_claws and twinblade have no animation sheet on disk at all.** The rest of this
file is what is actually there, not a verdict on it. Nothing here passes or fails a pose.

## What is on disk

| family | rows | cells | of the brief's 80 |
| --- | --- | --- | --- |
| shadow_blade | 13 | 80 | 100% |
| soul_reaper | 13 | 80 | 100% |
| void_spear | 13 | 80 | 100% |
| twin_fangs | 3 | 18 | 22% |
| doom_axe | 2 | 14 | 18% |
| war_hammer | 0 | 0 | never drawn |
| war_claws | 0 | 0 | never drawn |
| twinblade | 0 | 0 | never drawn |
| **total** | **44** | **272** | **42%** |

The three missing families are not a measurement result. They are the state, and they are the reason the
library is less than half built on the animation side rather than broken.

## The instruments, and the canvas each one measures on

**A measure that fails its own test on the pinned reference case is not a measure of the artwork, it is a
measure of itself.** Read that before any column below, and read the retirement at the end of this file

before using an extent number from anywhere in the library.

Every number is in the 1024 px cell of the shipped sheet as it sits on disk, origin top left. The ground
line is declared at row 968 (`animation_set_spec.md` line 19, `limb_spec.SOLE_Y`, `audit_row.BASELINE`,
`hand_locator.BASELINE`), and the declarations agree.

| measure | instrument | canvas, and what it is exposed to |
| --- | --- | --- |
| clip | `clip_gate.cells_clipping`, 2 px edge margin, content box = figure plus weapon | the shipped cell, no resample |
| ground line, lowest ink | lowest row carrying any pixel at alpha >= 24 | the shipped cell, no resample |
| ground line, axis sole | `figure_head.find`, lowest figure pixel in a narrow column on the body axis | the shipped cell, no resample; the column can fall between feet planted apart |
| body height | `figure_head.find`, crown to sole on the body axis | the shipped cell, no resample; the crown is read with the weapon excluded, and the exclusion succeeds on 126 of 272 cells, so on the rest a weapon above the head can set the crown |
| head | `figure_head.find` head box, width over body height | the shipped cell; the box is calibrated off the IDLE master at 0.190 |
| weapon extent | `hand_locator.weapon_component`, the component's own length | **RETIRED as a measure on 2026-12-10**: it fails its own sweep on the pinned reference case, see the end of this file. The numbers are kept as an instrument record, not as evidence about the drawing |
| collar-top | `hand_locator.anatomy` socket, which the module's own head mask calls the socket collar, to the far tip of the head mask | the shipped cell, but it refuses far more often than it answers |
| provenance | `NERO/manifests/prompt_provenance_2026-12-09.json` | the record, not a measurement |

## Per family

| family | rows | cells | clip | ground line on 968 | body, tall rows | head/body | weapon-exclusion success | collar-top coverage |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shadow_blade | 13 | 80 | 0 | 75/80 | 729-791 px (1.084x) | 0.135-0.578 | 33/80 | 2/80 |
| soul_reaper | 13 | 80 | 2 | 73/80 | 847-886 px (1.045x) | 0.005-0.517 | 35/80 | 1/80 |
| void_spear | 13 | 80 | 0 | 75/80 | 727-801 px (1.102x) | 0.023-0.404 | 39/80 | 1/80 |
| twin_fangs | 3 | 18 | 0 | 18/18 | 759-796 px (1.049x) | 0.134-0.199 | 11/18 | 0/18 |
| doom_axe | 2 | 14 | 0 | 14/14 | 899-899 px (1.0x) | 0.127-0.213 | 8/14 | 0/14 |

Body, tall rows: the rows whose median body height is within 10 per cent of the family's tallest row,
named per family in the row tables below. The selection is by measured height, so the spread is a spread
among the tall rows and is not a test of the short ones.

Weapon extent is not in this table. It was retired as a measure on 2026-12-10 for the reason at the end of
this file: it cannot pass its own test on the pinned reference case, so a spread computed from it is a
fact about the finder. Weapon consistency is answered by looking at each family, not by this column.

## Per row

### shadow_blade

| row | cells | body px | head/body | lowest ink | axis sole | collar-top | anatomy refusal |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IDLE | 6/6 | 788.0 | 0.138 | 968.0 | 950.0 | - | no_haft x6 |
| WALK | 8/8 | 751.0 | 0.173 | 968.0 | 958.0 | - | no_haft x8 |
| RUN | 8/8 | 469.5 | 0.578 | 968.0 | 870.0 | - | no_haft x6, no_fist x2 |
| BLOCK | 4/4 | 707.0 | 0.215 | 968.0 | 909.0 | - | no_fist x4 |
| HIT | 3/3 | 694 | 0.238 | 968 | 957 | - | no_fist x2, no_body_span x1 |
| ATTACK_1 | 6/6 | 641.5 | 0.195 | 968.0 | 878.0 | - | no_haft x3, no_fist x2, no_body_span x1 |
| ATTACK_2 | 8/8 | 587.0 | 0.188 | 968.0 | 876.5 | - | no_haft x3, no_fist x3, no_body_span x2 |
| SPECIAL_ATTACK | 10/10 | 589.5 | 0.193 | 968.0 | 903.5 | - | no_fist x6, no_haft x2, no_body_span x2 |
| JUMP | 6/6 | 729.5 | 0.177 | 963.0 | 958.0 | - | no_haft x5, no_fist x1 |
| FALL | 4/4 | 791.0 | 0.223 | 966.5 | 966.5 | 282.4 (1 cell) | no_haft x1, no_fist x1, no_body_span x1 |
| GET_UP | 5/5 | 703 | 0.135 | 968 | 965 | 283.4 (1 cell) | no_body_span x3, no_fist x1 |
| DEATH | 6/6 | 749.5 | 0.221 | 968.0 | 966.0 | - | no_fist x4, no_body_span x2 |
| VICTORY | 6/6 | 731.5 | 0.185 | 968.0 | 963.0 | - | no_fist x3, no_body_span x3 |

### soul_reaper

| row | cells | body px | head/body | lowest ink | axis sole | collar-top | anatomy refusal |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IDLE | 6/6 | 847.5 | 0.108 | 967.5 | 967.5 | - | no_body_span x4, no_fist x2 |
| WALK | 8/8 | 886.0 | 0.005 | 968.0 | 967.0 | - | no_body_span x8 |
| RUN | 8/8 | 589.0 | 0.494 | 968.0 | 904.5 | - | no_fist x5, no_haft x3 |
| BLOCK | 4/4 | 616.0 | 0.247 | 968.0 | 865.0 | - | no_fist x3, no_body_span x1 |
| HIT | 3/3 | 526 | 0.517 | 967 | 905 | - | no_fist x2, no_body_span x1 |
| ATTACK_1 | 6/6 | 720.0 | 0.217 | 968.0 | 885.5 | 260.4 (1 cell) | no_haft x3, no_fist x2 |
| ATTACK_2 | 8/8 | 509.5 | 0.192 | 968.0 | 884.5 | - | no_haft x3, no_body_span x3, no_fist x2 |
| SPECIAL_ATTACK | 10/10 | 669.5 | 0.224 | 967.5 | 907.5 | - | no_haft x6, no_body_span x2, no_fist x2 |
| JUMP | 6/6 | 630.0 | 0.384 | 927.0 | 904.0 | - | no_haft x3, no_body_span x2, no_fist x1 |
| FALL | 4/4 | 752.5 | 0.094 | 940.0 | 909.5 | - | no_haft x4 |
| GET_UP | 5/5 | 795 | 0.362 | 968 | 967 | - | no_body_span x3, no_fist x1, no_haft x1 |
| DEATH | 6/6 | 760.5 | 0.005 | 968.0 | 966.0 | - | no_body_span x4, no_haft x2 |
| VICTORY | 6/6 | 734.0 | 0.15 | 968.0 | 959.0 | - | no_body_span x5, no_haft x1 |

### void_spear

| row | cells | body px | head/body | lowest ink | axis sole | collar-top | anatomy refusal |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IDLE | 6/6 | 772.0 | 0.109 | 968.0 | 946.5 | - | no_haft x6 |
| WALK | 8/8 | 801.5 | 0.118 | 968.0 | 968.0 | - | no_haft x8 |
| RUN | 8/8 | 658.0 | 0.404 | 968.0 | 968.0 | 337.3 (1 cell) | no_haft x6, no_fist x1 |
| BLOCK | 4/4 | 727.0 | 0.142 | 968.0 | 939.5 | - | no_haft x4 |
| HIT | 3/3 | 683 | 0.023 | 968 | 889 | - | no_haft x3 |
| ATTACK_1 | 6/6 | 619.0 | 0.166 | 968.0 | 835.0 | - | no_haft x3, no_fist x3 |
| ATTACK_2 | 8/8 | 639.5 | 0.146 | 968.0 | 836.5 | - | no_haft x6, no_fist x2 |
| SPECIAL_ATTACK | 10/10 | 620.5 | 0.167 | 968.0 | 874.0 | - | no_haft x6, no_fist x4 |
| JUMP | 6/6 | 732.0 | 0.162 | 954.5 | 951.5 | - | no_haft x6 |
| FALL | 4/4 | 755.5 | 0.13 | 967.5 | 967.5 | - | no_haft x4 |
| GET_UP | 5/5 | 655 | 0.171 | 968 | 960 | - | no_haft x4, no_fist x1 |
| DEATH | 6/6 | 681.5 | 0.272 | 967.0 | 960.5 | - | no_haft x5, no_body_span x1 |
| VICTORY | 6/6 | 792.0 | 0.096 | 968.0 | 941.5 | - | no_haft x6 |

### twin_fangs

| row | cells | body px | head/body | lowest ink | axis sole | collar-top | anatomy refusal |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IDLE | 6/6 | 796.0 | 0.199 | 968.0 | 968.0 | - | no_haft x6 |
| RUN | 8/8 | 623.0 | 0.134 | 968.0 | 805.0 | - | no_fist x6, no_haft x2 |
| BLOCK | 4/4 | 759.0 | 0.163 | 968.0 | 943.0 | - | no_haft x4 |

### doom_axe

| row | cells | body px | head/body | lowest ink | axis sole | collar-top | anatomy refusal |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IDLE | 6/6 | 792.0 | 0.213 | 968.0 | 959.0 | - | implausible_fist x5, no_fist x1 |
| WALK | 8/8 | 899.0 | 0.127 | 967.0 | 967.0 | - | no_haft x5, no_fist x3 |

## Where two instruments disagree, both numbers, and which is which

**The ground line.** The lowest ink in the cell sits at row 966 to 970 on 255 of 272 cells, which is the
declared 968. Every cell off it is a JUMP or FALL frame, where the figure is airborne: soul_reaper JUMP
reaches row 697 and FALL 906, shadow_blade JUMP 888, void_spear JUMP 929. Those are poses, not defects.
The axis sole disagrees with the lowest ink on rows where the feet are apart, because the axis column falls
in the gap between them: twin_fangs BLOCK reads 943 on the axis against 968 for the lowest ink, and
void_spear ATTACK_1 reads 835 against 968. Both are correct about what they measure. The lowest ink is the
ground contact; the axis sole is the gap.

**The head.** `figure_head.find` reads head width over body height at 0.190 on the master it was calibrated
against, and the family medians below sit near that on the standing rows. On the rows where the box widens
past the head the number is a box, not a head: shadow_blade RUN reads 0.578, soul_reaper HIT 0.517, RUN
0.494, JUMP 0.384 and GET_UP 0.362, void_spear RUN 0.404. Those rows are named here rather than averaged
in, because a row that reads 0.578 is telling you the ruler slipped, not that the head grew. It slips the
other way too: soul_reaper WALK and DEATH read 0.005 and void_spear HIT 0.023, where the box has collapsed
instead of widened. A 0.005 is no more a head than a 0.578 is.

**The weapon.** The two instruments that were supposed to answer this disagreed with each other and then
failed their own test: the extent read 142 px on shadow_blade BLOCK and 202 px on ATTACK_1 against 500 to
750 elsewhere in the same family, and the sweep at the end of this file shows why. Both are retired as
evidence. What survives is the exclusion success rate in the table above, which is a fact about whether the
finder can find a weapon at all on a given cell.

## What the instruments could not answer

**The collar-top measure does not work at library scale.** It answered on 4 cells of 272. The socket
finder refuses on the rest, mostly `no_haft`, because a haft that never crosses the body - a spear stood on
its butt, an axe at rest - gives it nothing to fit a rod to. The refusals by row are in the per-row tables
of the sweep data. So the answer to "is the weapon the same size across rows" is the extent, with the
caveat that it went through one resample, and not the collar-top measure.

**Body height is exposed to the weapon finder.** The exclusion succeeded on 126 of 272 cells; on the rest the
crown is read without it, so a weapon above the head can raise the body height. On this family set that
mostly cannot happen on the standing rows, where the weapon is carried low or to the side, but it can on
any row that raises the weapon overhead.

## Is the drawing method broken? What the numbers say plainly

Not broken in the ways the last verdict claimed, and not finished either.

- **Clipping is nearly clean.** 2 cells of 272 are clipped at the 2 px rule: soul_reaper JUMP frames 3 and
  4 reach the top edge. That is one row, two frames, and it is a real crop.

- **The ground line holds.** 255 of 272 cells stand on the declared 968, and every exception is an airborne
  pose in a JUMP or FALL row.

- **Character size is consistent where it can be read.** The tall rows within a family sit within 4.5 to
  10 per cent of each other on body height, and the head/body medians cluster near the 0.190 the master
  calibrates. Neither is a scale defect at the size the last pass claimed.

- **The weapon extent varies by pose**, from 1.18x on doom_axe to 5.24x on shadow_blade, and the wide ones
  are the finder's component choice as much as the pose. It stays a report.

- **Two rows carry a real drawing defect**: soul_reaper JUMP (two frames cropped at the top).

## Provenance: were these drawn from the current construction?

No family was. `prompt_provenance_2026-12-09.json` records every delivered row of every drawn family as
**pre-rebuild**, and every master in the tree as **pre-rebuild** too: the family weapon text was rewritten
from a region-by-region read of the reference *after* these rows were drawn (shadow_blade, twin_fangs and
void_spear at 2c045c7b, soul_reaper at 4b9947b1, doom_axe at a587d502), and `redrawn_rows` is empty.
Nothing in the library has been drawn from the rebuilt text.

That is a provenance fact, not a quality finding. A pre-rebuild row may be right or wrong on its own
numbers; what it cannot be is *current*. So re-judging these rows cannot certify them against the
construction the library now uses.

The old tier sprites are a separate set and are not the source of any animation sheet: `NERO/prompts/
tier_sprites` holds the 24 tier prompts, all 24 of whose sprites failed the 1:1 identity pass
(`d12635fef`). The animation sheets were drawn from each family's own master frame, and every one of those
masters is pre-rebuild.

**So the work is eight families, not three.** Five need redrawing from the rebuilt text before they can be
judged as current, and three have never been drawn. What the measurement buys is this: the redraw is not
repairing a broken method. The method holds on the ground line, on clipping and on character size. What
the redraw is buying is the rebuilt weapon text, and it should be ordered for that reason and no other.

## How to reproduce this

`NERO/manifests/library_state_2026-12-10.jsonl` holds one record per cell: every number above, the
instrument that produced it, and the refusal code where an instrument refused. `NERO/tools/library_state_sweep.py`
regenerates it, and skips cells already in the file, so a run that hits a wall clock resumes:

```
python3 NERO/tools/library_state_sweep.py --families shadow_blade,soul_reaper,void_spear,twin_fangs,doom_axe
```

Spot check, run on 2026-12-10: void_spear IDLE frame 3 recomputed from the sheet reproduces its record
exactly, body 773 px, sole 947, crown 174, lowest ink 968, head/body 0.098.


## The weapon-extent measure is retired, 2026-12-10 02:38

Run, as decided: the pinned reference case plus shadow_blade, the 17-scale sweep 0.9960 to 1.0040 in 0.0005
steps, on the tree at a4bc0b586. The standard the column had to meet to become evidence was 17 of 17 scales
on three frames per row. **No row reached it, and the reference case did not come close.**

| frame | scales passing the tool's own gate | what fails |
| --- | --- | --- |
| reference case frame 1 | 15 of 17 | 1.0025 and 1.0030: the component swaps to the whole figure, centroid 100 px away, area 64 per cent, extent 276 px |
| reference case frame 2 | 7 of 17 | ten scales swap to the whole figure, the same 100 px and 276 px |
| shadow_blade IDLE frame 1 | 1 of 17 | centroid drifts 10.5 to 12.9 px between adjacent scales, area 12 per cent, extent 18.7 to 21.8 px |

On the scales that do pass, the reference case holds well: centroid within 0.8 px and extent within 2.3 px on
a 367 px weapon. That is the honest good news and it is not enough, because a measure that is right at fifteen
scales and returns the whole character at two cannot tell you which answer you got on a new frame.

**Decision, by Main's rule of 02:33: the extent column is retired.** It comes out of this file as a measure.
The plain statement for the next person is this: **the library has no weapon-extent instrument.** The
consistency question - is the weapon the same weapon at the same size from frame to frame - is answered by a
visual verdict on each family, not by a number from this finder. The extent readings taken tonight remain in
`NERO/manifests/library_state_2026-12-10.jsonl` as an instrument record, and they are not evidence about any
drawing.

### What the retirement leaves unanswered, stated as a gap

**The library now has no instrument that answers whether the weapon is the same size across a family's rows.**
The visual verdict on a family's tier sprites does not answer it either: the tier sprites are a different asset
class from the animation rows, and a sprite that holds identity at 1:1 says nothing about a spear drawn at
two different lengths in two animation rows. So this is a real gap, not a covered one.

**Why it is accepted rather than fixed:** the instrument could not tell a right answer from a wrong one on the
pinned reference case, where the answer is known. Fifteen scales said one thing and two said another on the
same artwork, and frame 2 of the same case said something else again. A number from a ruler like that would
have been worse than no number, because it would have been quoted.

**What the retirement costs, so nobody rediscovers it as a surprise.** The other measures still work: the
ground line, the clip gate, the character size and the 1:1 identity pass are unaffected. A family can
therefore still be judged for everything except weapon scale across rows. If weapon scale across rows turns
out to matter for the game, the answer is a manual check on one family at the end, not a new instrument built
from scratch, and that check should be written down as a manual check with a named person, not dressed as a
measure.

What else changes: the redraw order, which was checked against the retirement and does not rest on extent
(see `REDRAW_ORDER_2026-12-10.md`).
