# Gap audit: every row in the pack, and the order to spend the pool in

Written 2026-12-08 at 20:40 EET, before the midnight reset. It answers one question: of the 104 rows the
brief asks for, which are delivered, which are missing, and where do the 210 image calls go first.

## How each line was measured

- Frame counts per animation come from `NERO/manifests/rig_manifest.json`, not from the sheets.
- Every delivered sheet was run through `NERO/tools/weapon_gate.py` tonight, in one sweep, and the fail
  count and the dominant failing measure are recorded per row.
- Repair and matte history comes from the git log, not from memory: the alpha-only re-matte (0ab12ff),
  the edge colour pass (5b33da5), and the one frame-level fix (5d35e8c).
- The three undelivered void_spear attack rows were rebuilt tonight from the raw takes in `/downloads`
  with `build_anim_sheets.py` and compared byte for byte against the previews that were committed and
  then removed at 07:24.

## The pack in numbers

| | rows | frames |
| --- | --- | --- |
| the brief | 104 | 640 |
| delivered | 27 | 162 |
| drawn, not delivered | 2 | 18 |
| not drawn | 75 | 460 |

The gate passes 3 of the 27 delivered rows: doom_axe IDLE, void_spear DEATH, void_spear FALL. The other
23 fail, and every one of them fails on the blade-class measures (head overlap, head area, blade length,
blade width, haft angle). `NERO/docs/generation_routes.md` already records that those measures are pose
contaminated on a long blade and that a delivered row failing them is a question about the gate. So the
23 fails are not a defect list, and they are not a pass rate either. Those rows stand on the sheet and
the eye, which is a weaker basis than a measure, and the table says so row by row.

Repair history, in full: no delivered row carries an executed weapon repair. One frame was redrawn and
spliced into soul_reaper SPECIAL_ATTACK before it was delivered (5d35e8c). Twelve rows were re-matted
alpha-only (0ab12ff) and 25 got the edge colour pass (5b33da5). The doom_axe IDLE row needed neither
repair nor re-matte after its own matte.

## The table

Columns: state is delivered, drawn but not delivered, or missing. Gate is the weapon gate run tonight.
Basis says what the row rests on: a measure, the sheet and the eye, or nothing yet.

### doom_axe (heavy axe): 1 of 13 rows, 6 of 80 frames

Frame prompts for all 13 rows are in `NERO/prompts/frames/doom_axe`, and the IDLE row is the master a new row is measured against.

| row | frames | state | gate | basis | repair | open in the record |
| --- | --- | --- | --- | --- | --- | --- |
| IDLE | 6 | delivered | pass, 0 fails | measured | none recorded | the reference row: gate passes all six frames, alpha-only matte, no repair. The only row in the pack with a measure behind it. |
| WALK | 8 | missing | - | not drawn | n/a | nothing drawn; the reference row is what it draws against. |
| RUN | 8 | missing | - | not drawn | n/a | nothing drawn; the reference row is what it draws against. |
| BLOCK | 4 | missing | - | not drawn | n/a | nothing drawn; the reference row is what it draws against. |
| HIT | 3 | missing | - | not drawn | n/a | nothing drawn; the reference row is what it draws against. |
| ATTACK_1 | 6 | missing | - | not drawn | n/a | nothing drawn; the reference row is what it draws against. |
| ATTACK_2 | 8 | missing | - | not drawn | n/a | nothing drawn; the reference row is what it draws against. |
| SPECIAL_ATTACK | 10 | missing | - | not drawn | n/a | nothing drawn; the reference row is what it draws against. |
| JUMP | 6 | missing | - | not drawn | n/a | nothing drawn; the reference row is what it draws against. |
| FALL | 4 | missing | - | not drawn | n/a | nothing drawn; the reference row is what it draws against. |
| GET_UP | 5 | missing | - | not drawn | n/a | nothing drawn; the reference row is what it draws against. |
| DEATH | 6 | missing | - | not drawn | n/a | nothing drawn; the reference row is what it draws against. |
| VICTORY | 6 | missing | - | not drawn | n/a | nothing drawn; the reference row is what it draws against. |

### shadow_blade (sword): 2 of 13 rows, 14 of 80 frames

The drawing lane holds the prompts and the row order for this family.

| row | frames | state | gate | basis | repair | open in the record |
| --- | --- | --- | --- | --- | --- | --- |
| IDLE | 6 | delivered | 29 fails, blade length | sheet and eye, named exception | none recorded | delivered on the sheet and the eye. Named exception: 0.75 neutral light pixels on the silhouette boundary against 0.20 on the reference row, same two matte passes. The blade class has no working measure, so the gate's 29 fails are a question about the gate, not a defect list. |
| WALK | 8 | delivered | 23 fails, blade length | sheet and eye, named exception | none recorded | delivered on the sheet and the eye. Named exception: 0.65 neutral light pixels on the silhouette boundary against 0.20 on the reference row, same two matte passes. The blade class has no working measure, so the gate's 23 fails are a question about the gate, not a defect list. |
| RUN | 8 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| BLOCK | 4 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| HIT | 3 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| ATTACK_1 | 6 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| ATTACK_2 | 8 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| SPECIAL_ATTACK | 10 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| JUMP | 6 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| FALL | 4 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| GET_UP | 5 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| DEATH | 6 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| VICTORY | 6 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |

### void_spear (polearm): 11 of 13 rows, 62 of 80 frames


| row | frames | state | gate | basis | repair | open in the record |
| --- | --- | --- | --- | --- | --- | --- |
| IDLE | 6 | delivered | 20 fails, blade length | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 20 times across 6 frames, dominated by blade length. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| WALK | 8 | delivered | 30 fails, blade length | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 30 times across 8 frames, dominated by blade length. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| RUN | 8 | delivered | 36 fails, haft angle | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 36 times across 8 frames, dominated by haft angle. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| BLOCK | 4 | delivered | 15 fails, blade length | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 15 times across 4 frames, dominated by blade length. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| HIT | 3 | delivered | 5 fails, blade length | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 5 times across 3 frames, dominated by blade length. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| ATTACK_1 | 6 | delivered | 20 fails, blade length | sheet and eye, named exception | none recorded | delivered on the sheet and the eye, built from the full-strip take attack_1_v3 cut per connected component. Named exception: the weapon runs off the frame edge on f3, f4 and f5, because the rig normalises the character to 900 px on a 1024 canvas and a spear at full thrust does not fit inside that at the family scale. Delivered void_spear HIT f3 and BLOCK f1 to f4 carry the same condition. Gate fails 20 times on the blade class, which is not a verdict. |
| ATTACK_2 | 8 | drawn, not delivered | not run on a committed sheet | built and dropped | none recorded | the a/b v3 takes hold all eight. Rebuilding from them reproduces the 07:23 preview byte for byte (md5 da09b330), so this exact row was built and dropped. Frame 4 carries a curved scythe blade instead of the spear head, and several frames carry a second head at the butt. |
| SPECIAL_ATTACK | 10 | drawn, not delivered | not run on a committed sheet | built and dropped | none recorded | the a/b v3 takes hold all ten. Rebuilding reproduces the dropped 07:23 preview byte for byte (md5 38d8cdc9). Six of ten frames carry a chunk of the neighbouring figure because the strip has no column gaps for the builder to cut on, and frame 7 carries the scythe crescent. The cut is the first thing to fix, and it costs no calls. |
| JUMP | 6 | delivered | 25 fails, blade width | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 25 times across 6 frames, dominated by blade width. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| FALL | 4 | delivered | pass, 0 fails | measured | none recorded | gate passes all 4 frames as well as the eye. No per-row exception recorded. |
| GET_UP | 5 | delivered | 9 fails, blade length | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 9 times across 5 frames, dominated by blade length. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| DEATH | 6 | delivered | pass, 0 fails | measured | none recorded | gate passes all 6 frames as well as the eye. No per-row exception recorded. |
| VICTORY | 6 | delivered | 24 fails, blade width | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 24 times across 6 frames, dominated by blade width. The blade class has no working measure, so this is not a pass rate and not a defect list. |

### soul_reaper (polearm): 13 of 13 rows, 80 of 80 frames


| row | frames | state | gate | basis | repair | open in the record |
| --- | --- | --- | --- | --- | --- | --- |
| IDLE | 6 | delivered | 5 fails, haft angle | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 5 times across 6 frames, dominated by haft angle. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| WALK | 8 | delivered | 24 fails, blade length | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 24 times across 8 frames, dominated by blade length. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| RUN | 8 | delivered | 32 fails, blade length | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 32 times across 8 frames, dominated by blade length. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| BLOCK | 4 | delivered | 14 fails, haft angle | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 14 times across 4 frames, dominated by haft angle. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| HIT | 3 | delivered | 6 fails, blade length | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 6 times across 3 frames, dominated by blade length. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| ATTACK_1 | 6 | delivered | 27 fails, blade length | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 27 times across 6 frames, dominated by blade length. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| ATTACK_2 | 8 | delivered | 34 fails, blade width | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 34 times across 8 frames, dominated by blade width. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| SPECIAL_ATTACK | 10 | delivered | 41 fails, haft angle | sheet and eye | one frame redrawn and spliced (5d35e8c) | delivered on the sheet and the eye. Gate fails 41 times across 10 frames, dominated by haft angle. The blade class has no working measure, so this is not a pass rate and not a defect list. One frame was redrawn and spliced before delivery. |
| JUMP | 6 | delivered | 25 fails, blade length | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 25 times across 6 frames, dominated by blade length. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| FALL | 4 | delivered | 10 fails, blade length | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 10 times across 4 frames, dominated by blade length. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| GET_UP | 5 | delivered | 13 fails, head overlap | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 13 times across 5 frames, dominated by head overlap. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| DEATH | 6 | delivered | 24 fails, blade length | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 24 times across 6 frames, dominated by blade length. The blade class has no working measure, so this is not a pass rate and not a defect list. |
| VICTORY | 6 | delivered | 27 fails, blade length | sheet and eye | none recorded | delivered on the sheet and the eye. Gate fails 27 times across 6 frames, dominated by blade length. The blade class has no working measure, so this is not a pass rate and not a defect list. |

### war_hammer (heavy bludgeon): 0 of 13 rows, 0 of 80 frames

Frame prompts for all 13 rows are in `NERO/prompts/frames/war_hammer`. Nothing is drawn.

| row | frames | state | gate | basis | repair | open in the record |
| --- | --- | --- | --- | --- | --- | --- |
| IDLE | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| WALK | 8 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| RUN | 8 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| BLOCK | 4 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| HIT | 3 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| ATTACK_1 | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| ATTACK_2 | 8 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| SPECIAL_ATTACK | 10 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| JUMP | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| FALL | 4 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| GET_UP | 5 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| DEATH | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| VICTORY | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |

### war_claws (hand-mounted): 0 of 13 rows, 0 of 80 frames

Frame prompts for all 13 rows are in `NERO/prompts/frames/war_claws`. Nothing is drawn.

| row | frames | state | gate | basis | repair | open in the record |
| --- | --- | --- | --- | --- | --- | --- |
| IDLE | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| WALK | 8 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| RUN | 8 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| BLOCK | 4 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| HIT | 3 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| ATTACK_1 | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| ATTACK_2 | 8 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| SPECIAL_ATTACK | 10 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| JUMP | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| FALL | 4 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| GET_UP | 5 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| DEATH | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| VICTORY | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |

### twinblade (double-ended): 0 of 13 rows, 0 of 80 frames

Frame prompts for all 13 rows are in `NERO/prompts/frames/twinblade`. Nothing is drawn.

| row | frames | state | gate | basis | repair | open in the record |
| --- | --- | --- | --- | --- | --- | --- |
| IDLE | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| WALK | 8 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| RUN | 8 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| BLOCK | 4 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| HIT | 3 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| ATTACK_1 | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| ATTACK_2 | 8 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| SPECIAL_ATTACK | 10 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| JUMP | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| FALL | 4 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| GET_UP | 5 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| DEATH | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |
| VICTORY | 6 | missing | - | not drawn | n/a | nothing drawn; prompts ready. |

### twin_fangs (paired daggers): 0 of 13 rows, 0 of 80 frames

The drawing lane holds the prompts and the row order for this family.

| row | frames | state | gate | basis | repair | open in the record |
| --- | --- | --- | --- | --- | --- | --- |
| IDLE | 6 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| WALK | 8 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| RUN | 8 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| BLOCK | 4 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| HIT | 3 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| ATTACK_1 | 6 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| ATTACK_2 | 8 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| SPECIAL_ATTACK | 10 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| JUMP | 6 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| FALL | 4 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| GET_UP | 5 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| DEATH | 6 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |
| VICTORY | 6 | missing | - | not drawn | n/a | nothing drawn; prompts held by the drawing lane. |

## What we believe and what we hope about

Measured, gate and eye agree (3 rows): doom_axe IDLE, void_spear DEATH, void_spear FALL.

Believed on the sheet and the eye, no measure behind them (21 rows): the 13 soul_reaper rows and eight
void_spear rows. For these the gate fails and nothing in the repo can say whether the row or the measure
is wrong, so the row stands on the sheet and the eye and the table labels it that way.

Believed on the sheet and the eye with a named exception (2 rows): shadow_blade IDLE and WALK carry
0.75 and 0.65 neutral light pixels on the silhouette boundary against 0.20 on the reference row,
measured the same way. Same two matte passes, so the residue is in the source art.

Hoped about (3 rows): the void_spear attack rows. The frames exist and two of the three rebuild byte for
byte to the builds that were dropped at 07:24. They were not dropped for nothing: ATTACK_2 has a curved
scythe blade where the spear head should be on one frame, and SPECIAL_ATTACK has a chunk of the next
figure inside six of its ten frames. ATTACK_1 is the one that reads clean in a fresh build.

Nothing at all (75 rows): no frame, no master, no gate class measured for four families.

## The order to spend the 210 in

Finishing beats starting, so the pool goes in this order and it stops where the night stops. Numbers in
calls assume the rate measured on the Muse route tonight, two to three calls per usable frame, 2.5 for
the arithmetic. The platform route has no rate yet: its trial log is empty until the first call after
midnight, and the rate it produces replaces this assumption rather than being fitted to it.

**1. void_spear ATTACK_1, 6 frames, about 0 calls.** Six of six frames are drawn. A build from the a/b
v3 takes splits on whole figures and reads as a thrust row with the weapon in hand in every frame. The
work is a repair pass if the gate names a head, then the matte, then the record. Cheapest row in the
pack and it moves void_spear to 11 of 13.

**2. void_spear ATTACK_2, 8 frames, a re-draw.** Eight of eight frames are drawn but frame 4 carries the
scythe head, and the compositor cannot replace it: the polearm socket was tried four ways tonight and none
holds, so `axe_repair` has no socket to pin a head on and stays a doom_axe-class tool. The row is a re-draw
rather than a repair, which costs calls rather than none. Moves void_spear to 12 of 13.

**3. void_spear SPECIAL_ATTACK, 10 frames, a re-draw.** The cut is fixed and free, but the row does not
assemble: the two halves were drawn at two source scales, and mixed they put the a-half figures past the
top and bottom of the frame. Reconciling them by resampling is the defect refused on ATTACK_1, so the row
is re-drawn. It completes void_spear at 13 of 13, the second family closed after soul_reaper.

**4. doom_axe, 12 rows, 74 frames, about 185 calls.** Smallest rows first, because a row finished is worth
more than a row started: HIT 3, BLOCK 4, FALL 4, GET_UP 5, then ATTACK_1 6, JUMP 6, DEATH 6, VICTORY 6,
then ATTACK_2 8, RUN 8, WALK 8, SPECIAL_ATTACK 10. This is the only family whose gate class works: the
heavy axe measures pass on the reference row, so the gate can actually judge these rows as they land,
and the reference row and 78 frame prompts already exist. It is also the only family where a new row has
something to be measured against on the first frame.

Tiers 1 to 3 close a family; the two re-draws are about 18 calls between them. Tier 4 costs about 185 and closes a second. Together
that is 98 frames and 15 rows for one night of 210 calls, taking the pack from 26 rows and 156 frames to
41 rows and 254 frames.

**5. shadow_blade, 11 rows, 66 frames.** The drawing lane holds these. Both delivered rows fail the gate
on the blade class, so this family needs the blade measure before its rows can be judged by anything but
the eye. Not pool work tonight; it is finish work when frames land.

**6. war_hammer, war_claws, twinblade, twin_fangs, 52 rows, 320 frames.** Nothing drawn, no master, no
gate class measured, and twin_fangs has no frame prompts in this repo. Starting here spends the pool on
first frames of rows that cannot be judged, and it is the order that produced the pose-contaminated rows
in the first place.

## Five days or fifteen

484 frames are missing. At 2.5 calls per usable frame that is 1,210 calls, or 5.8 nights at 210 a night.
At 3 calls per frame it is 6.9 nights. A five-day pack needs 97 frames a night, which is 242 calls a
night, above the cap at the measured rate. So the pack is six nights, not five, and the only lever that
moves it is the re-roll rate: at 1.5 calls per usable frame the same 484 frames cost 726 calls, or 3.5
nights. That is why the trial record matters more than the cap.

## What this audit does not claim

- It does not claim the 23 gate-failing rows are good. It claims they were delivered on the sheet and the
  eye, and that no measure in the repo can currently tell a good long-blade row from a bad one.
- It does not claim the three void_spear attack rows are nearly done. Two of them were built and dropped
  for visible reasons, and the reasons are written above so they are not rediscovered at midnight.
- It does not claim the 2.5 calls per frame holds on the platform route. It has not been measured there.


## Delivered after this audit

void_spear ATTACK_1, six frames, committed on its own after the audit with one named exception. The row was
built from the full-strip take `attack_1_v3`, which separates into six figures, and cut per connected
component rather than by even split: the a/b halves fuse two figures into one component of 71,000 to
75,000 px, and an even split through a fused pair keeps a piece of the neighbour in every frame, which is
what moved the ground line and the scale on the first build. The structural audit passes on the figure and
fails only on the frame edge: f3 and f4 span x 0 to 1023 and f5 touches the left edge, so the spear is cut
at the frame boundary. The rig normalises the character to 900 px on a 1024 canvas and a spear at full
thrust does not fit inside that at the family scale, which is a fact about the rig rather than a licence:
the polearm frame prompts now carry the constraint that the weapon stays inside the frame at full thrust,
and a pose that clips is a pose drawn too long for the canvas. Delivered void_spear HIT f3 and BLOCK f1 to
f4 carry the same condition, so the exception is recorded rather than treated as new.

## What the structural audit found in the delivered rows

The row record written after this audit needed the rig contract checked on every delivered sheet, not just
the gate, and six of the 27 rows fail it. This is new information about rows that were already delivered,
so it is written here rather than left in the record file.

| row | frames | what the audit says |
| --- | --- | --- |
| void_spear BLOCK | 4 | f1 to f4 touch the frame edge, the spear runs off both sides |
| void_spear HIT | 3 | f3 touches the frame edge, the spear runs off both sides |
| void_spear JUMP | 6 | f3 crown clipped at the top of the frame |
| soul_reaper JUMP | 6 | f3 and f4 crown clipped at the top of the frame |
| void_spear ATTACK_1 | 6 | f3 and f4 touch the frame edge, f5 touches the left edge, the exception recorded above |
| void_spear VICTORY | 6 | f5 and f6 are the same pose, silhouettes differing by 0.63 percent |

Five of the six are the same clipping: a weapon longer than the frame at the family's shared scale, or a
crown above the top of the canvas on a jump. That is the rig limit recorded in the polearm prompt
constraint, and it is the reason the constraint exists.

The sixth is different and it is not a rig limit. void_spear VICTORY holds the same pose twice, so the row
plays as a stutter on the last two frames. Nothing in the gate or the sheet review would catch that, which
is why it is worth naming: a duplicated frame is a drawing defect in a delivered row, and it was delivered
on the sheet and the eye like everything else in this family.

## Adjacent-frame step: every delivered row, worst stutter first

Added 2026-12-08 after void_spear VICTORY was found holding the same pose on its last two frames. The
measure is the one `audit_row.py` already used for duplicate poses, the XOR of two frames' alpha masks
as a fraction of the frame, applied to neighbours only, so a number here and a number in the audit mean
the same thing. `NERO/tools/frame_step.py` produces this table. It needs no weapon, no socket, no pose
model and no image call, and it works on every family.

`min` is the tightest step in the row and the pair that owns it, `max` the widest, and `min/median` is
the tightest step against the row's own median step.

| row | min % | pair | max % | pair | min/median |
| --- | --- | --- | --- | --- | --- |
| void_spear/VICTORY | 0.63 | f5-f6 | 8.46 | f3-f4 | 0.11 |
| void_spear/IDLE | 2.81 | f5-f6 | 7.87 | f2-f3 | 0.56 |
| soul_reaper/IDLE | 3.04 | f5-f6 | 5.48 | f2-f3 | 0.64 |
| soul_reaper/WALK | 3.13 | f4-f5 | 8.10 | f7-f8 | 0.58 |
| void_spear/WALK | 3.96 | f6-f7 | 6.44 | f5-f6 | 0.76 |
| soul_reaper/VICTORY | 4.00 | f5-f6 | 11.01 | f1-f2 | 0.62 |
| void_spear/GET_UP | 4.07 | f4-f5 | 10.03 | f2-f3 | 0.70 |
| doom_axe/IDLE | 4.47 | f5-f6 | 7.45 | f1-f2 | 0.69 |
| void_spear/ATTACK_1 | 4.72 | f3-f4 | 17.61 | f2-f3 | 0.28 |
| void_spear/DEATH | 5.89 | f5-f6 | 14.67 | f1-f2 | 0.69 |
| soul_reaper/GET_UP | 6.24 | f1-f2 | 12.98 | f4-f5 | 0.54 |
| soul_reaper/SPECIAL_ATTACK | 6.33 | f2-f3 | 22.28 | f8-f9 | 0.39 |
| soul_reaper/ATTACK_2 | 7.21 | f1-f2 | 18.84 | f5-f6 | 0.53 |
| shadow_blade/IDLE | 7.90 | f3-f4 | 16.28 | f5-f6 | 0.79 |
| soul_reaper/BLOCK | 8.20 | f3-f4 | 18.50 | f2-f3 | 0.58 |
| void_spear/FALL | 9.01 | f1-f2 | 11.56 | f3-f4 | 0.82 |
| soul_reaper/ATTACK_1 | 9.18 | f3-f4 | 21.66 | f2-f3 | 0.50 |
| shadow_blade/WALK | 9.40 | f3-f4 | 20.05 | f6-f7 | 0.86 |
| soul_reaper/JUMP | 10.09 | f3-f4 | 18.35 | f5-f6 | 0.66 |
| void_spear/BLOCK | 10.35 | f2-f3 | 23.29 | f1-f2 | 0.72 |
| soul_reaper/RUN | 10.80 | f6-f7 | 14.79 | f3-f4 | 0.81 |
| soul_reaper/DEATH | 10.92 | f5-f6 | 15.79 | f2-f3 | 0.82 |
| void_spear/JUMP | 12.82 | f2-f3 | 19.80 | f5-f6 | 0.72 |
| void_spear/RUN | 13.71 | f7-f8 | 17.34 | f2-f3 | 0.95 |
| soul_reaper/FALL | 14.45 | f3-f4 | 16.26 | f1-f2 | 0.92 |
| soul_reaper/HIT | 15.92 | f2-f3 | 16.32 | f1-f2 | 0.99 |
| void_spear/HIT | 15.94 | f2-f3 | 16.63 | f1-f2 | 0.98 |

Where the line sits, from the data rather than from taste. The tightest delivered pair is void_spear
VICTORY f5-f6 at 0.63 percent of the frame. The next tightest is 2.81 percent, on void_spear IDLE, and
nothing in the pack falls between them. So the natural line is anywhere inside that gap, and the audit
now uses 1.5 percent, which sits below the gap and clear of the quietest row that is not a stutter.

The row-relative number agrees independently: VICTORY reads 0.11 of its own median step and every other
row reads 0.28 or more, so the same single row is outside on both reads, which is the only reason to
trust either of them.

What the quiet and loud ends mean. The idle rows sit between 2.8 and 4.5 percent, which is a breathing
band, and the polearm HIT rows sit near 16 percent, which is a pose change; so the measure separates a
hold from a change without a pose model. At the loud end, void_spear BLOCK steps 23.29 percent between
f1 and f2, soul_reaper SPECIAL_ATTACK 22.28 between f8 and f9, and soul_reaper ATTACK_1 21.66 between f2
and f3. A lunge is supposed to step hard, so an attack row at the loud end is expected. A guard row
stepping 23 percent on its first pair is the one that wants an eye, and it is named here rather than
called a defect, because no measure in this repo knows what a guard should do.

One limit worth writing down: a tight step is not a fault by itself. void_spear ATTACK_1 reads 4.72
percent on f3-f4 against a row median four times that, which is a hold at the end of a thrust and is
correct. The absolute number is what flags a repeat; the ratio is what shows a hold.

### void_spear BLOCK f1 to f2, looked at on the sheet, 2026-12-08

The loudest first step in the pack, 23.29 percent, is not a defect. The four frames read as raise into
guard and hold: the shaft comes up angled in f1, then sits horizontal in f2 to f4. Pose, weapon, scale,
ground line and both hands are consistent across all four, and the character is the same figure in the
same stance. The step is large because the shaft is the longest object in the frame and a rotation of it
moves a great many pixels; the steps that follow, 10.35 and 14.32, are the same row still settling.

That is the limit worth carrying with this measure: the step is not comparable across families, because
weapon length scales it. Twenty percent on a polearm can be a shaft rotating fifteen degrees, while twenty
percent on a dagger is the whole figure moving. Read a row against its own family and its own median, and
read the absolute number as the repeat detector it is.

One observation from the same look, recorded and not sent back: the choreography asks for the head angled
to deflect, and only f1 shows it angled. f2 to f4 hold the shaft flat. If the row is ever revisited, the
weaker part is the hold, not the entry.
