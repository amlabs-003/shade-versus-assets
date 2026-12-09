# twin_fangs assembly scan, 2026-12-09

Written before building any twin_fangs row, as main asked. Nothing in this family has been built or
converted tonight. RUN was assembled earlier and is the only row with raws on disk.

## Row list, 12 rows to build (13 animations, RUN already assembled)

| animation | frames | class | raws on disk |
|---|---|---|---|
| IDLE | 6 | grounded | none |
| WALK | 8 | grounded | none |
| BLOCK | 4 | grounded | none |
| HIT | 3 | grounded | none |
| ATTACK_1 | 6 | grounded | none |
| ATTACK_2 | 8 | grounded | none |
| SPECIAL_ATTACK | 10 | grounded | none |
| JUMP | 6 | airborne | none |
| FALL | 4 | airborne | none |
| GET_UP | 5 | grounded | none |
| DEATH | 6 | grounded | none |
| VICTORY | 6 | grounded | none |

72 frames across the 12 rows. RUN (8 frames) is assembled at
`NERO/anim/twin_fangs/anim_twin_fangs_RUN_8x1024_v01.png`, PASS MARGINAL on the instrument, and its
raws sit at `NERO/weapons/twin_fangs/raw/twin_fangs_RUN_01..08.png`. Prompt files exist for every frame
of all 13 rows at `NERO/prompts/frames/twin_fangs/`. Muse's raw drops land at
`NERO/raws/twin_fangs/<ANIM>/NN_raw.png`, which does not exist yet.

## Scaffolding state

- Family scale 0.8138 and family figure height 988 raw px are both recorded: scale in the assembler's
  `FAMILY_SCALE`, height in `NERO/manifests/stance_manifest.json`. The assembler used to carry a
  hardcoded target height of 1150 with a comment saying it was shadow_blade's, so a twin_fangs row
  would have been converted 16 percent too large; it now reads the family height from stance_manifest
  and refuses when the family has no entry.
- Airborne class is derived per animation, not chosen per row: JUMP and FALL are airborne, the other
  eleven grounded.
- `twin_fangs_manifest.json` still lists all 13 animations as `planned` with the daily-image-cap
  reason, including RUN, which is drawn and assembled. That record is stale and should be reconciled
  when the family is built rather than left to disagree with the README.

## Blocker found in the scan: the weapon finder does not handle a pair

`band_motion.body_mask` removes the weapon by calling `hand_locator.weapon_component`, which returns a
single best-ranked component. Twin Fangs is two blades, one per hand, and only one can be returned.

Measured on the three RUN raws, with the removed pixels drawn in red:

| frame | figure px | body px | removed px | removed share of figure | what was removed |
|---|---|---|---|---|---|
| 01 | 376328 | 349493 | 26835 | 7.1% | the sash flap at the hip, not the blades |
| 02 | 380633 | 340836 | 39797 | 10.5% | both blades, partly |
| 03 | 377377 | 371794 | 5583 | 1.5% | the sash flap only |

So on this family the body mask is sometimes the body minus a blade and sometimes the body minus a sash,
frame by frame. Body height and the centroid series built on that mask are therefore not the body on
this family, and the one-factor-per-row conversion would inherit the error.

This is not a reason to stop: the clip and scale gates do not use the body mask, so a twin_fangs row
can be assembled and gated tonight. It does mean the body-height measure needs a paired-weapon variant
(remove every thin component above the size floor, not the best one) before any twin_fangs row carries
a conversion factor or a centroid number anyone should trust. That is the next piece of scaffolding,
and it belongs in the assembler or a family-local measure, not in `hand_locator`, which the instrument
shares with every other family's verdicts.

## Crown-to-sole from figure_head, tested on the RUN raws (main's instruction)

Main directed that the governing measure is crown-to-sole from `figure_head`, weapon-independent by
construction, and that it be proved on the RUN raws before it enters any record. It was tested and it
fails on this family.

`figure_head.find` returns `fig_h` = sole minus crown, with the weapon cut out before the crown is
read. On the eight RUN raws:

| frame | crown_to_sole | crown | sole | content height (weapon included) | head box ink fraction |
|---|---|---|---|---|---|
| 01 | 643 | 318 | 961 | 932 | 1.000 |
| 02 | 752 | 192 | 944 | 961 | 0.291 |
| 03 | 852 | 81 | 933 | 1064 | 0.291 |
| 04 | 645 | 302 | 947 | 938 | 0.986 |
| 05 | 788 | 193 | 981 | 948 | 0.301 |
| 06 | 846 | 130 | 976 | 1108 | 0.427 |
| 07 | 750 | 174 | 924 | 949 | 0.275 |
| 08 | 824 | 124 | 948 | 1026 | 0.197 |

Crown-to-sole spreads 643 to 852 across one run cycle, a ratio of 1.325. Drawn over the frames, the
head box lands on a raised dagger in six of the eight (frames 2, 3, 5, 6, 7, 8) and on the forearm in
frames 1 and 4, where the box is 100 percent ink, which no head box is.

The cause is the same one the body mask hit: `head_box.find` returns at most one weapon box, so on a
paired family only one blade is cut before the crown is read and the other blade becomes the crown.
Supporting numbers: the weapon box came back absent on four of the eight frames, and the remaining
thin component overlaps the returned head box by 3220 to 21168 px on four frames.

Control on a single-weapon family, shadow_blade GET_UP: crown-to-sole 1224, 1343, 1305, 1485, 1282
across five frames of a rising animation, which is the pose changing rather than the measure, and zero
blade overlap on every frame. The measure is sound where the figure carries one weapon; the pair is
what breaks it.

So crown-to-sole is not usable for twin_fangs until the head locator can be told about both blades.
That is a decision about the shared finder, not a measurement to invent, and it is with main.

## Second test, after figure_head was given the full weapon set

`figure_head.find` now accepts an optional set of weapon boxes (`weapon=`) and cuts every one of
them. Empty or "auto" leaves today's behaviour exactly as it was, so no recorded number moves; that
was checked against a shadow_blade frame before and after the change (same box, same fig_h).

The set is built by `figure_head.weapon_boxes(a, family, passes=2)`, which asks the same finder again
on the frame with the first weapon removed. On the eight RUN frames it returned one box on frames 1,
3 and 4 and none at all on frames 2, 5, 6, 7 and 8. No box it returned contains the raised blade, so
the head box still lands on a blade: checked at full size on frames 2, 3 and 6, the green box sits on
the dagger in all three.

Spread comparison, as asked:
- twin_fangs RUN: crown-to-sole 643 to 852, ratio 1.325
- shadow_blade RUN, single weapon, same animation class: 587 to 829, ratio 1.412

So the paired family's spread is not larger than the single-weapon control's, and the spread alone
would not have caught the defect. The full-size look caught it.

## The control fails the same test, which is the bigger finding

The shadow_blade control was checked by eye too, and the head box is not on the head there either: on
shadow_blade RUN frame 2 it sits on the shoulder spikes and on frame 5 on the plate beside the neck; on
the GET_UP raws it sits on a raised forearm (frame 1) and above the hair (frame 4).

On the rig canvas it lands where it should: IDLE cell 1 gives a 143x129 box at fig_h 756, GET_UP cell 1
a 125x113 box at fig_h 659, and the master gives a 167x150 box at fig_h 880, which matches the module's
own calibration note (171x154 on a 901 px figure). The measure locates the head on the 1024 rig canvas
and does not locate it on the Muse raws, in both families.

That is not the paired-weapon problem this file opened with, and it is not something to fix by tuning
the constants. It is with main.
