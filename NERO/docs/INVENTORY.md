# NERO library inventory against the brief

Built from the record on 2026-12-09 07:45. The brief is `NERO/docs/NERO_modular_asset_prompts.md`: 8 weapon families x 13 animations = 104 rows, 640 frames.

Legend: **A-M** accepted final under the reference method (recorded as the standard drawing procedure at 2026-12-09 05:52:58); **A-P** accepted final before it; **R** rejected, on the redraw queue; **D** drawn or delivered with no acceptance in the record; **M** missing, never drawn; **?** ambiguous in the record.

| family | IDLE | WALK | RUN | BLOCK | HIT | ATTACK_1 | ATTACK_2 | SPECIAL_ATTACK | JUMP | FALL | GET_UP | DEATH | VICTORY |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shadow_blade | R | D | A-P | R | D | D | D | D | A-P | A-P | D | A-P | A-P |
| twin_fangs | M | M | A-P | M | M | M | M | M | M | M | M | M | M |
| void_spear | D | D | R | D | D | D | ? | ? | D | D | D | D | D |
| soul_reaper | D | D | A-P | A-M | D | D | D | D | D | D | D | D | R |
| war_hammer | M | M | M | M | M | M | M | M | M | M | M | M | M |
| doom_axe | ? | D | M | M | M | M | M | M | M | M | M | M | M |
| war_claws | M | M | M | M | M | M | M | M | M | M | M | M | M |
| twinblade | M | M | M | M | M | M | M | M | M | M | M | M | M |

## Totals

- cells: 104 (8 x 13)
- rows with a sheet on disk: 42
- frames on disk: 262 against the 640 the brief asks for
- accepted final: 8 rows, 50 frames. Under the reference method: 1. Before it: 7.
- rejected and on the redraw queue: 4 rows
- drawn or delivered with no acceptance recorded: 27 rows
- ambiguous: 3 rows
- missing, never drawn: 62 rows

## Cell by cell, for every row that is not missing

- **shadow_blade/IDLE** (6f) R: drawn 2026-12-09, provisional fail at hips 21.7 against 4.82; on the redraw queue
- **shadow_blade/WALK** (8f) D: re-pasted 2026-12-09, clip gate zero; unjudged for repetition, acceptance not recorded
- **shadow_blade/RUN** (8f) A-P: accepted by the user as drawn 04:14; main ruled pass on the loop check 05:32
- **shadow_blade/BLOCK** (4f) R: rejected by main on his read of the strip and base crop, afe37ff7; on the redraw queue
- **shadow_blade/HIT** (3f) D: sheet built 2026-12-09, unjudged on the instrument and for repetition; acceptance not recorded
- **shadow_blade/ATTACK_1** (6f) D: sheet built 2026-12-09, unjudged on the instrument and for repetition; acceptance not recorded
- **shadow_blade/ATTACK_2** (8f) D: sheet built 2026-12-09, unjudged on the instrument and for repetition; acceptance not recorded
- **shadow_blade/SPECIAL_ATTACK** (10f) D: sheet built 2026-12-09, verdict provisional pending the re-paste; acceptance not recorded
- **shadow_blade/JUMP** (6f) A-P: final on main acceptance 2026-12-09 05:25, clause 3 waived on his read
- **shadow_blade/FALL** (4f) A-P: final on main acceptance 2026-12-09 05:25
- **shadow_blade/GET_UP** (5f) D: sheet built 2026-12-09, unjudged on the instrument and for repetition; acceptance not recorded
- **shadow_blade/DEATH** (6f) A-P: FINAL: passed by main 2026-12-09 (family README)
- **shadow_blade/VICTORY** (6f) A-P: final on main acceptance 2026-12-09 05:40
- **twin_fangs/RUN** (8f) A-P: accepted by the user as drawn 2026-12-09 04:14; main ruled it pass on the loop check 05:32
- **void_spear/IDLE** (6f) D: delivered 2026-12-08; unjudged on the instrument because the spear is planted; acceptance not recorded
- **void_spear/WALK** (8f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **void_spear/RUN** (8f) R: user acceptance withdrawn; loop does not close, 152.8 against 74.0; on the redraw queue
- **void_spear/BLOCK** (4f) D: delivered 2026-12-08; unjudged on the instrument because the spear is planted; acceptance not recorded
- **void_spear/HIT** (3f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **void_spear/ATTACK_1** (6f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **void_spear/ATTACK_2** (8f) ?: sheet exists and passes the instrument, but there is no pack record in rows.jsonl and no acceptance record
- **void_spear/SPECIAL_ATTACK** (10f) ?: sheet exists and passes the instrument, but there is no pack record in rows.jsonl and no acceptance record
- **void_spear/JUMP** (6f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **void_spear/FALL** (4f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **void_spear/GET_UP** (5f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **void_spear/DEATH** (6f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **void_spear/VICTORY** (6f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **soul_reaper/IDLE** (6f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **soul_reaper/WALK** (8f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **soul_reaper/RUN** (8f) A-P: accepted by the user as drawn 2026-12-09 04:14
- **soul_reaper/BLOCK** (4f) A-M: derived row, main accepted the strip 2026-12-09 06:2x after the reference method
- **soul_reaper/HIT** (3f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **soul_reaper/ATTACK_1** (6f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **soul_reaper/ATTACK_2** (8f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **soul_reaper/SPECIAL_ATTACK** (10f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **soul_reaper/JUMP** (6f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **soul_reaper/FALL** (4f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **soul_reaper/GET_UP** (5f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **soul_reaper/DEATH** (6f) D: delivered 2026-12-08 with a pack record; acceptance not recorded
- **soul_reaper/VICTORY** (6f) R: rejected by eye for turning into a guard stance; redraw c826e172 also rejected; on the redraw queue
- **doom_axe/IDLE** (6f) ?: v01 is on the redraw queue for the weapon-arm gesture, v02 and v03 exist and pass the instrument, and no acceptance is recorded for either, so the record does not say which version is the row
- **doom_axe/WALK** (8f) D: delivered 2026-12-09 00:30, passes the instrument; acceptance not recorded

## The ambiguous cells, named

- **void_spear/ATTACK_2**: sheet exists and passes the instrument, but there is no pack record in rows.jsonl and no acceptance record
- **void_spear/SPECIAL_ATTACK**: sheet exists and passes the instrument, but there is no pack record in rows.jsonl and no acceptance record
- **doom_axe/IDLE**: v01 is on the redraw queue for the weapon-arm gesture, v02 and v03 exist and pass the instrument, and no acceptance is recorded for either, so the record does not say which version is the row


## One defect found while building this inventory

The governing manifest carried `no_frames` for shadow_blade DEATH and shadow_blade VICTORY while both sheets
were on disk, because a row the brief requires and no sheet exists for is written once as a filler and the
judge then treats it as already measured, so a sheet that lands later is never judged. Fixed in
verdict_governing.py: a `no_frames` row whose sheet now exists is judged rather than skipped. Both rows are
judged now and both pass the instrument: DEATH hips 79.4 px against 116.2 and legs 93.1 against 116.2,
VICTORY hips 19.6 and legs 55.3. Totals after that: 35 pass, 6 fail, 3 unjudged, 62 unmeasurable.
