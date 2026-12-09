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
