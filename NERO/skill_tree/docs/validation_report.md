# Skill tree validation report

PROMPT 11 section 7, walked item by item against the delivered files.

| # | check | result | detail |
|---|---|---|---|
| 1 | Exactly 3 branches exist | PASS | 3 branches: ATTACK, DEFENSE, AGILITY |
| 2 | Exactly 15 skills exist | PASS | 15 skills |
| 3 | Every skill has exactly 3 ranks | PASS |  |
| 4 | Upgrade costs increase at every rank | PASS | placeholder currency PLACEHOLDER_CURRENCY, amounts [1, 2, 3] |
| 5 | All numerical effects match the prompt | PASS | 10 skills carry prompt-defined numbers; 5 carry designer placeholders (see report) |
| 6 | SECOND WIND: once per fight, leaves NERO at 1 HP | PASS | all three ranks: 1 HP, 1 activation per fight |
| 7 | AFTERIMAGE: invulnerability only at the start of the dodge | PASS | frames 1-2 / 1-3 / 1-4 of an 8-frame dodge, always opening the animation |
| 8 | Only SECOND WIND and AFTERIMAGE have dedicated animation | PASS | triggered: ['second_wind', 'afterimage']; passives: 13 |
| 9 | No passive skill claims an activation animation | PASS |  |
| 10 | All 15 icons have the four UI states | PASS | 60 icon PNGs at 256x256 RGBA |
| 11 | Three branch header illustrations | PASS | branch_header_attack_v01.png, branch_header_defense_v01.png, branch_header_agility_v01.png |
| 12 | Three-rank preview for every skill | PASS | 15 rank preview cards |
| 13 | Skill tree overview preview | PASS |  |
| 14 | All required character animation sheets exist | PASS | SECOND_WIND_TRIGGER 4x1024 alpha 18.2%; SECOND_WIND_SURVIVE 6x1024 alpha 12.4%; SECOND_WIND_RECOVERY 5x1024 alpha 13.8%; AFTERIMAGE_DODGE 8x1024 alpha 14.0% |
| 15 | All required separate effects exist | PASS | 5 effect layers, 1024x1024 RGBA |
| 16 | Assembled previews exist for both abilities, with and without a weapon | PASS | 4 preview images |
| 17 | Skill animations are weapon-independent | PASS | ability frames authored with empty hands; weapons attach at the rig grip anchors as separate layers |
| 18 | skill_tree_manifest.json is valid and complete | PASS | schema shade_versus.skill_tree_manifest/v1, 15 skills, stacking rules for 4 skills, costs, tuning notes and weapon-independence block |

## Values that need designer approval

These are flagged in the manifest with `values_require_designer_approval: true`:

- **RELENTLESS** — the brief gives one value for three ranks; rank differentiation is a design decision
- **BLOODLUST** — the brief gives one value for three ranks; rank differentiation is a design decision
- **STEADY FEET** — NERO HIT animation sheet is 3 frames in the weapon animation contract (PROMPT 00), so any reduction must stay inside those 3 frames.
- **SECOND WIND** — Brief says to tune the protection duration against the actual combat system and not to invent it.
- **EFFICIENT STANCE** — No stamina or guard economy is defined anywhere in the library, so the per-rank reduction needs designer sign-off.
- **NIMBLE** — AFTERIMAGE_DODGE is an 8-frame sheet at 1024x1024 in this pack; any frame reduction has to be measured against it.
- **AFTERIMAGE** — Frame counts are derived from the delivered 8-frame sheet and must be confirmed against the runtime dodge length and frame rate.
- **FREE RUNNER** — the brief gives one value for three ranks; rank differentiation is a design decision
