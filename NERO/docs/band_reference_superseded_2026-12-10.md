# band_motion: numbers taken on the old ink reference, 2026-12-10

`band_motion` used to build its contact band from each frame's own lowest ink. On a row whose weapon hangs below the
soles that band is the blade tip, so the body's ground reference was the weapon. The reference is now the ground row the
cell declares, required with no default (`declared_ground_row`, `LEGACY_CELLS = {1024: 968}` for the delivered sheets).

Nothing here rewrites a delivered record. The numbers below are what the old instrument produced, kept so a reader can
tell a stale figure from a current one.

Counts are threshold-sensitive at the 1 px cut: a first scan reported 18 and this one 19, and the cell that crossed is
within 0.1 px of the threshold. The table is the record, not the headline number.

## Cells whose support column moves (19 of 272 delivered cells)

| sheet | cell | ink reference | declared reference | move |
|---|---|---|---|---|
| anim_doom_axe_WALK_8x1024_v01.png | 5 | 535.8 | 539.4 | +3.7 |
| anim_doom_axe_WALK_8x1024_v01.png | 6 | 493.7 | 498.8 | +5.1 |
| anim_doom_axe_WALK_8x1024_v01.png | 8 | 455.7 | 452.2 | -3.4 |
| anim_shadow_blade_FALL_4x1024_v01.png | 1 | 584.3 | 574.9 | -9.5 |
| anim_shadow_blade_FALL_4x1024_v01.png | 2 | 556.2 | 557.7 | +1.5 |
| anim_shadow_blade_JUMP_6x1024_v01.png | 3 | 640.3 | 648.9 | +8.6 |
| anim_shadow_blade_JUMP_6x1024_v01.png | 5 | 587.5 | 590.5 | +3.1 |
| anim_soul_reaper_DEATH_6x1024_v01.png | 1 | 296.0 | 276.7 | -19.2 |
| anim_soul_reaper_DEATH_6x1024_v01.png | 2 | 316.8 | 304.4 | -12.4 |
| anim_soul_reaper_FALL_4x1024_v01.png | 3 | 761.0 | 764.2 | +3.1 |
| anim_soul_reaper_IDLE_6x1024_v01.png | 2 | 366.5 | 362.3 | -4.2 |
| anim_soul_reaper_IDLE_6x1024_v01.png | 3 | 364.0 | 360.6 | -3.4 |
| anim_soul_reaper_IDLE_6x1024_v01.png | 4 | 362.9 | 358.1 | -4.8 |
| anim_soul_reaper_JUMP_6x1024_v01.png | 2 | 272.6 | 273.6 | +1.0 |
| anim_soul_reaper_JUMP_6x1024_v01.png | 6 | 295.3 | 254.5 | -40.9 |
| anim_soul_reaper_WALK_8x1024_v01.png | 1 | 436.0 | 434.2 | -1.8 |
| anim_soul_reaper_WALK_8x1024_v01.png | 2 | 552.4 | 554.6 | +2.2 |
| anim_void_spear_DEATH_6x1024_v01.png | 6 | 552.4 | 555.3 | +3.0 |
| anim_void_spear_JUMP_6x1024_v01.png | 4 | 326.6 | 327.7 | +1.1 |

## Cells that have no ground contact at all (9)

Every one is a JUMP or FALL cell: airborne, so there is no support column to report. The old instrument returned the
lowest ink group's column for these and printed it as a clean number.

| sheet | cell | old ink-anchored support_x |
|---|---|---|
| anim_shadow_blade_JUMP_6x1024_v01.png | 4 | 728.0 |
| anim_soul_reaper_FALL_4x1024_v01.png | 1 | 802.2 |
| anim_soul_reaper_FALL_4x1024_v01.png | 2 | 690.2 |
| anim_soul_reaper_JUMP_6x1024_v01.png | 1 | 257.9 |
| anim_soul_reaper_JUMP_6x1024_v01.png | 3 | 297.9 |
| anim_soul_reaper_JUMP_6x1024_v01.png | 4 | 317.5 |
| anim_soul_reaper_JUMP_6x1024_v01.png | 5 | 506.7 |
| anim_void_spear_JUMP_6x1024_v01.png | 3 | 358.9 |
| anim_void_spear_JUMP_6x1024_v01.png | 5 | 346.6 |

## Where old numbers are stored, and how to read them

These files carry `foot_slide` or `foot_slide_px` figures produced by the old reference. They are records of what was
measured then and are not edited; a comparison against new output must not mix them.

- `NERO/manifests/motion_verdicts_2026-12-09_aligned.json` - 46 foot_slide numbers over 23 rows
- `NERO/manifests/motion_verdicts_governing_2026-12-09.json` - the governing verdicts, same instrument
- `NERO/manifests/drafts/derived_rows.json` - 12
- `NERO/manifests/frame_counts_2026-12-09.json`, `NERO/manifests/triage_void_spear.json`, `NERO/manifests/redraw_void_spear.json`, `NERO/manifests/drafts/shadow_blade_BLOCK_derived_params.json` - one or two each
- `NERO/docs/MOTION_GATE.md` - describes the rule, one figure

None of the 9 airborne cells appears in those files: the verdict set records nine grounded animations only (ATTACK_1,
ATTACK_2, BLOCK, HIT, IDLE, RUN, SPECIAL_ATTACK, VICTORY, WALK) and has no JUMP or FALL row at all. So no stored number
describes an airborne cell's support column.

The 19 moved cells do fall inside the families and animations the verdicts cover, so a foot-slide figure recorded there
for those rows was taken on the ink reference and is 1.5 to 19.3 px out on the support column.
