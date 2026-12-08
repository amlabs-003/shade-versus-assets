# NERO skill tree and ability animations

The independent skill tree for SHADE VERSUS and NERO's two dedicated ability
animations, built to PROMPT 11 (archived verbatim at
`NERO/NERO_skill_tree_prompts.md` in `amlabs-003/shade-versus-prompts`). PROMPT 00
(`NERO_modular_asset_prompts.md`) remains the global contract: same 1024x1024
canvas, same rig, same baseline, same naming, same straight alpha.

The tree belongs to NERO, not to a weapon. Nothing here is weapon-specific, no
weapon attack animation is reused as an activation, and every ability frame is
authored with empty hands. A weapon is attached at runtime at the rig's grip
anchors as a separate layer.

## What is in the pack

```
NERO/skill_tree/
  skill_tree_manifest.json           branches, 15 skills, ranks, costs, notes, stacking rules
  asset_checksums.json               size + sha256 of every PNG in this pack
  docs/validation_report.md          PROMPT 11 section 7 walked item by item
  icons/<skill_id>/                  4 states x 15 skills = 60 PNGs, 256x256
    icon_<skill_id>_locked_v01.png
    icon_<skill_id>_available_v01.png
    icon_<skill_id>_purchased_v01.png
    icon_<skill_id>_max_rank_v01.png
  headers/branch_header_<branch>_v01.png        3 branch banners, 1024x512
  previews/skill_tree_overview_v01.png          the whole tree on one screen
  previews/skill_<skill_id>_ranks_v01.png       3-rank card for each skill

NERO/ability/
  anim/anim_ability_SECOND_WIND_TRIGGER_4x1024_v01.png    4 frames
  anim/anim_ability_SECOND_WIND_SURVIVE_6x1024_v01.png    6 frames
  anim/anim_ability_SECOND_WIND_RECOVERY_5x1024_v01.png   5 frames
  anim/anim_ability_AFTERIMAGE_DODGE_8x1024_v01.png       8 frames
  effects/fx_ability_second_wind_activation_v01.png
  effects/fx_ability_second_wind_aura_v01.png
  effects/fx_ability_second_wind_recovery_v01.png
  effects/fx_ability_afterimage_trail_v01.png
  effects/fx_ability_afterimage_flash_v01.png
  previews/second_wind_preview_no_weapon_v01.png
  previews/second_wind_preview_with_weapon_v01.png
  previews/afterimage_preview_no_weapon_v01.png
  previews/afterimage_preview_with_weapon_v01.png
```

23 ability frames, 5 effect layers, 60 icons, 3 headers, 15 rank cards, 1 tree
overview, 4 assembled previews.

## The tree

| Branch | Skills | Identity |
|---|---|---|
| ATTACK | SHARPENED EDGE, RELENTLESS, CRUSHING BLOW, ARMOR BREAKER, BLOODLUST | aggressive offensive |
| DEFENSE | IRON GUARD, THICK HIDE, STEADY FEET, SECOND WIND, EFFICIENT STANCE | protective |
| AGILITY | SWIFT STEP, SHADOW ROLL, NIMBLE, AFTERIMAGE, FREE RUNNER | fast, evasive |

Three ranks each. Thirteen skills are PASSIVE stat or timing upgrades and get no
invented activation animation, only an icon and, where useful, a separate effect
layer. Only SECOND WIND and AFTERIMAGE are TRIGGERED and carry full-body sheets.

## Icon states

One visual language, four states, so the UI reads at a glance:

| State | Plate | Rim | Mark |
|---|---|---|---|
| LOCKED | dark, drained | grey, no glow | padlock, art desaturated and dimmed |
| AVAILABLE | dark | branch colour, soft glow | none |
| PURCHASED | dark | bronze | gold check badge |
| MAX RANK | warm | bright gold, double rim | three gold rank pips |

Branch colour is the same in every state: crimson for ATTACK, steel blue for
DEFENSE, violet for AGILITY.

## Assembling an ability

```
1. Draw the effect layers that sit behind the body at z 80 (fx_aura_back).
2. Draw the ability frames at z 50, one sheet per animation, one frame at a time.
3. Attach the equipped weapon at z 84 (weapon_far) and z 88 (weapon_near).
4. Draw the front effect layers at z 92 (fx_weapon_front).
```

The character frames never change between weapons. `previews/*_with_weapon_v01.png`
shows the same frame with and without a weapon layer to make that checkable at a
glance.

SECOND WIND plays TRIGGER -> SURVIVE -> RECOVERY once and does not loop. The
protection window may outlast the animation; hold the aura effect while the
window is live. AFTERIMAGE's invulnerability is the opening of the dodge: frames
1-2, 1-3 or 1-4 of the 8-frame sheet by rank, never the whole roll.

## What needs a designer before ship

The manifest flags every one of these with `values_require_designer_approval`:

- **Upgrade costs.** No economy exists anywhere in the project, so costs are
  `PLACEHOLDER_CURRENCY` amounts 1 / 2 / 3. They rise at every rank because the
  brief requires that; they are not prices.
- **STEADY FEET** — 10 / 20 / 30% faster recovery after being hit. These are the
  agent's picks, not values from the brief; the manifest marks them
  `agent_pick` with `value_provenance`.
- **EFFICIENT STANCE** — 10 / 20 / 30% cheaper block stamina. Agent's picks, same
  flag. Uses the existing guard/stamina resource; no new resource may be added.
- **NIMBLE** — 8 / 16 / 24% faster recovery after a dodge. Agent's picks, same
  flag.
- **SECOND WIND** — protection window length after the 1 HP save.
- **AFTERIMAGE** — the frame counts (2 / 3 / 4 of 8 at 60 fps = 33 / 50 / 67 ms)
  are derived from the delivered sheet and must be confirmed against the runtime
  dodge length and frame rate.
- **RELENTLESS, BLOODLUST, FREE RUNNER** — the brief gives one value for three
  ranks, so every rank carries that value. Rank differentiation is a design
  decision, not an art decision.

## Stacking rules

Written out in `skill_tree_manifest.json` under `stacking_rules`, and worth
repeating because they are the easiest thing to get wrong in code:

- A rank replaces the rank below it. Rank 3 of SHARPENED EDGE is +12%, never 4+8+12.
- SHARPENED EDGE and CRUSHING BLOW add into one bucket: `base * (1 + sharpened + crushing)`.
- CRUSHING BLOW and ARMOR BREAKER are heavy-attack only. ARMOR BREAKER is defense
  penetration before mitigation, not a damage multiplier, and cannot push defense below zero.
- BLOODLUST multiplies once, on the third combo hit only, after the bucket above.
- ARMOR BREAKER replaces HONED STEEL, so the generic damage bonus is never awarded twice.
- IRON GUARD only while blocking, multiplied with THICK HIDE's flat reduction.
- SECOND WIND resolves before death handling, sets HP to exactly 1, and cannot
  trigger again for the rest of the fight.

## Regenerating

```
python3 NERO/tools/build_skill_tree.py        # manifest, icons, headers, rank cards, overview
python3 NERO/tools/build_ability_assets.py    # sheets + effect layers from keyed frames
python3 NERO/tools/build_previews.py          # assembled previews
python3 NERO/tools/validate_skill_tree.py     # section 7 audit -> docs/validation_report.md
```

The generators read the raw generated art from `/downloads/raw_*.png` and the
single source of truth for every value, `NERO/tools/skill_tree_data.py`, which is
copied from the brief. Nothing is retyped into the manifest by hand.

## Known limitations

- Frames are generated art on the shared rig, not hand-animated. Poses read
  correctly in sequence and no frame is duplicated, but the per-frame silhouette
  scale is set by a per-pose table (`FRAME_SPEC` in `build_ability_assets.py`),
  not by a fitted skeleton, so a future hand-polish pass should re-fit the pivot
  per frame.
- The face keeps the approved shadowed identity. A faint red rim glint falls on
  the face edge in some frames; it is rim light, not a readable feature.
- Bone pivots are still the declared canonical ones from `rig_manifest.json`; the
  ability sheets are placed on the baseline and centre line, not bound to bones.
