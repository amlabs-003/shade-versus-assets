# Validation report

Generated 2026-12-08 by `tools/validate.py` from the files on disk. Nothing here is asserted
without a measurement in the same run.

## Schema validation

| manifest | result |
|---|---|
| `asset_manifest` | valid |
| `rig_manifest` | valid |
| `armor_manifest` | valid |
| `weapon_manifest` | valid |
| `compatibility_matrix` | valid |

## Delivered asset audit

| asset | size | size ok | alpha ok | inside frame |
|---|---|---|---|---|
| `base_body` | 1024x1024 | pass | pass | pass |
| `base_head_face` | 1024x1024 | pass | pass | pass |
| `base_hair` | 1024x1024 | pass | pass | pass |
| `armor_shadow_hunter_t1` | 1024x1024 | pass | pass | pass |
| `armor_shadow_hunter_t2` | 1024x1024 | pass | pass | pass |
| `armor_shadow_hunter_t3` | 1024x1024 | pass | pass | pass |
| `armor_iron_reaper_t1` | 1024x1024 | pass | pass | pass |
| `armor_iron_reaper_t2` | 1024x1024 | pass | pass | pass |
| `armor_iron_reaper_t3` | 1024x1024 | pass | pass | pass |
| `armor_night_stalker_t1` | 1024x1024 | pass | pass | pass |
| `armor_night_stalker_t2` | 1024x1024 | pass | pass | pass |
| `armor_night_stalker_t3` | 1024x1024 | pass | pass | pass |
| `armor_infernal_t1` | 1024x1024 | pass | pass | pass |
| `armor_infernal_t2` | 1024x1024 | pass | pass | pass |
| `armor_infernal_t3` | 1024x1024 | pass | pass | pass |
| `armor_void_sovereign_t1` | 1024x1024 | pass | pass | pass |
| `armor_void_sovereign_t2` | 1024x1024 | pass | pass | pass |
| `armor_void_sovereign_t3` | 1024x1024 | pass | pass | pass |
| `weapon_shadow_blade_t1` | 1024x1024 | pass | pass | pass |
| `weapon_shadow_blade_t2` | 1024x1024 | pass | pass | pass |
| `weapon_shadow_blade_t3` | 1024x1024 | pass | pass | pass |
| `weapon_twin_fangs_t1` | 1024x1024 | pass | pass | pass |
| `weapon_twin_fangs_t2` | 1024x1024 | pass | pass | pass |
| `weapon_twin_fangs_t3` | 1024x1024 | pass | pass | pass |
| `weapon_void_spear_t1` | 1024x1024 | pass | pass | pass |
| `weapon_void_spear_t2` | 1024x1024 | pass | pass | pass |
| `weapon_void_spear_t3` | 1024x1024 | pass | pass | pass |
| `weapon_soul_reaper_t1` | 1024x1024 | pass | pass | pass |
| `weapon_soul_reaper_t2` | 1024x1024 | pass | pass | pass |
| `weapon_soul_reaper_t3` | 1024x1024 | pass | pass | pass |
| `weapon_war_hammer_t1` | 1024x1024 | pass | pass | pass |
| `weapon_war_hammer_t2` | 1024x1024 | pass | pass | pass |
| `weapon_war_hammer_t3` | 1024x1024 | pass | pass | pass |
| `weapon_doom_axe_t1` | 1024x1024 | pass | pass | pass |
| `weapon_doom_axe_t2` | 1024x1024 | pass | pass | pass |
| `weapon_doom_axe_t3` | 1024x1024 | pass | pass | pass |
| `weapon_war_claws_t1` | 1024x1024 | pass | pass | pass |
| `weapon_war_claws_t2` | 1024x1024 | pass | pass | pass |
| `weapon_war_claws_t3` | 1024x1024 | pass | pass | pass |
| `weapon_twinblade_t1` | 1024x1024 | pass | pass | pass |
| `weapon_twinblade_t2` | 1024x1024 | pass | pass | pass |
| `weapon_twinblade_t3` | 1024x1024 | pass | pass | pass |

Delivered assets audited: 42. Passing size, alpha and framing: 42.

`alpha ok` means the PNG has both fully transparent and fully opaque pixels and all four
corner pixels are transparent, which is what a real keyed cutout looks like. It does not prove
that the art itself is correct; that is a visual judgement recorded separately.

## Overview sheets

- `previews/armor_overview_5x3.png`: 15 cells at 1536x2560
- `previews/weapons_overview_8x3.png`: 24 cells at 1536x4096

## What this report does not cover

- Animation sheets: none exist yet, so no frame-count, spacing or duplicate-frame check could run.
- Grip and pivot fit: needs the painted layer set and the sheets.
- Identity drift: judged by eye against the reference, not by this script.
