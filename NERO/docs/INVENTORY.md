# NERO library inventory against the brief

Built from the record on 2026-12-09 07:45. The brief is `NERO/docs/NERO_modular_asset_prompts.md`: 8 weapon families x 13 animations = 104 rows, 640 frames.

Legend: **A-M** accepted final under the reference method (recorded as the standard drawing procedure at 2026-12-09 05:52:58); **A-P** accepted final before it; **R** rejected, on the redraw queue; **D** drawn or delivered with no acceptance in the record; **M** missing, never drawn; **?** ambiguous in the record.

**This table is a dated reading of 2026-12-09 07:45, not the authority.** The authority for a row's state is
`NERO/manifests/motion_verdicts_governing_2026-12-09.json`; this table is a copy and is regenerated, never
hand-patched. See `NERO/README.md`, "One authority per fact".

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


## Capacity and the derived method, 2026-12-09 07:50

MEASURED THROUGHPUT. One logged run on 2026-12-09 (`NERO/manifests/prompt_trials.jsonl`): 31 calls, 15 usable
frames, 16 rejected. That is 2.07 calls per usable frame and 15 usable frames in a run. The pool documented in
`NERO/docs/gap_audit.md` on 2026-12-08 is 210 calls a night, which is 6 to 7 runs of that size, about 100 usable
frames a night. The frames logged on disk that day, `NERO/manifests/drawn_frames_2026-12-09.jsonl`, are 95, which
is consistent with that figure and includes redraws. Both numbers are one night's evidence plus one documented
pool size, not a long-run average, and the 52 percent rejection rate is the dominant risk in them.

WHAT THE WORK IS. 62 never-drawn rows are 378 frames. 27 unaccepted rows are 164 frames. Together 542 frames,
which is 5.4 nights at 100 usable frames a night: 3.7 for the missing rows and 1.6 for the unaccepted ones.

WHAT THE DERIVED METHOD COLLAPSES. Demonstrated: BLOCK only, on one row of one family, soul_reaper, where one
drawn frame plus three resampled cells was accepted by main. Specified but NOT built and not demonstrated: IDLE
(`NERO/docs/DERIVED_HOLD_SPEC.md`, which needs `NERO/weapons/<family>/master_<family>.png`; masters exist for
shadow_blade and twin_fangs only) and the held portion of VICTORY. Not derivable by design, because they carry a
force: ATTACK_1, ATTACK_2, SPECIAL_ATTACK, WALK, RUN, JUMP, FALL, DEATH, GET_UP, HIT.

So of the 13 classes, one is shown to work, two are designed but unproven, and ten are out of scope. Of the 62
missing rows, 14 are IDLE, BLOCK or VICTORY: 74 frames that would become 14 drawings, taking 378 frames to 318
frame-equivalents, or 3.7 nights to 3.1. The saving is real and small, because most of what is missing is force
work that cannot be derived.

## State and queue, 2026-12-09 09:30

The per-cell table above was written when 42 rows had a sheet. It is now 47 rows holding 290 of the 640
frames, and several cells have moved, so **the authority for a row's state is the governing artifact**
(`NERO/manifests/motion_verdicts_governing_2026-12-09.json`), not this table. The table is kept because it
shows the shape of what is missing by class, and it should be regenerated rather than hand-patched when the
next batch of sheets lands.

Measured from the artifact: 107 rows, 41 pass, 3 fail, 3 unjudged, 60 unmeasurable. Hold classes: shadow_blade
IDLE, BLOCK and VICTORY all pass, so that family is closed at thirteen rows; twin_fangs IDLE and BLOCK pass,
VICTORY to draw; doom_axe IDLE passes, BLOCK and VICTORY to draw; soul_reaper and void_spear have VICTORY and
BLOCK respectively, with their other hold classes unjudged or failed; the remaining four families have none.

**Queue, main's ruling 2026-12-09.** Five character masters first, because a master closes a family's three
hold classes for one pool frame and because the reference method needs it as reference image two for every
other row in that family: soul_reaper, doom_axe, war_hammer, war_claws, twinblade. Then the two committed
redraws, soul_reaper ATTACK_1 at six frames and shadow_blade SPECIAL_ATTACK at ten. Then the victories, then
the rest family by family, finishing a family before starting one. The arithmetic and the reason are in
`NERO/docs/MOTION_GATE.md` at 09:30.

**Capacity correction, 2026-12-09.** The earlier note here cited 95 frames drawn in a day as corroboration for
about 100 usable frames a night. That citation is withdrawn: only 6 of the log's 95 records carry a timestamp,
so the log cannot say when those frames were drawn. The figure now rests on the 210-image day divided by a
31-call run and the 15 usable frames a run measured, which is still about 100 and is one leg rather than two.

## Census of 2026-12-10 04:34, counted from the tree

The numbers below are file counts read from the tree at that time, not from an earlier inventory. The brief's
scope is `NERO/docs/NERO_modular_asset_prompts.md`: 8 weapon families x 13 animations = 104 rows at 80 frames per
family, 640 frames; 5 armour families x 3 tiers = 15 pieces, with no animation set asked for on armour.

| weapon family | gameplay rows (1536) | frames in rows | per-frame provenance | 1024 record frames |
|---|---|---|---|---|
| shadow_blade | 13 delivered, plus 13 pre-rebuild | 80 | yes, all 13 rows | 80 (13 animations) |
| doom_axe | 0 | 0 | no | 14 (IDLE 6, WALK 8) |
| soul_reaper | 0 | 0 | no | 80 (13 animations) |
| void_spear | 0 | 0 | no | 80 (13 animations) |
| twin_fangs | 0 | 0 | no | 18 (BLOCK 4, IDLE 6, RUN 8) |
| twinblade | 0 | 0 | no | 0 |
| war_claws | 0 | 0 | no | 0 |
| war_hammer | 0 | 0 | no | 0 |
| **total** | **13** | **80** | **1 family of 8** | **272** |

Armour: five families, one image per tier, three per family, 15 images in total. No gameplay rows, no frames, no
provenance. The armour families are shadow_hunter, iron_reaper, night_stalker, infernal and void_sovereign.

So: 272 of the brief's 640 weapon frames exist as 1024 records, three of the eight weapon families have never been
drawn, and 80 of the 640 exist as gameplay rows, all of them in one family. The 272 reproduces the 272 cells this file
and `LIBRARY_STATE_2026-12-10.md` recorded earlier, which is the check that the counting method answers a known number
before its new one is believed.

