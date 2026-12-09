# SHADE VERSUS — NERO Modular Asset Production Prompts

Give the agent PROMPT 00 first, attach the approved NERO reference image, then send the relevant production prompts. Finish with the validation prompt.

---

# PROMPT 00 — GLOBAL PRODUCTION CONTRACT

You are the art and technical-art agent for SHADE VERSUS, an original 2D side-view fighting game. Build a modular, production-ready asset library for NERO.

## Identity and art direction
The supplied NERO reference image is the primary and only authority for NERO's identity: face, hair, proportions, silhouette, and recognizable design details. Do not redesign him or replace him with a generic warrior. Preserve identity across every progression state, armor set, and weapon. Create original assets; do not copy another game's exact characters, sprites, animations, or UI. Use a coherent premium dark-fantasy 2D fighting-game style with readable silhouettes and clean edges.

## Modular architecture
Do NOT draw a separate complete character for every equipment combination. Build shared, independently layerable assets:
- NERO base body and progression variants.
- Armor components and upgrade tiers.
- Weapons and weapon-specific animation sets.
- Separate weapon/impact effects.
- Rig metadata, pivots, attachment points, and compatibility data.

Never fuse a weapon into the hand or body. Keep armor parts separate wherever practical. All compatible parts must share a 1024×1024 frame canvas, common origin, character scale, ground baseline, pivot convention, and camera. Document layer order, attachment points, and pivots. Supply assembled previews.

## NERO progression — exactly five forms
1. Base Form
2. Awakened
3. Ascended
4. Elite
5. Eclipse Form

These are five states of the same character, not five unrelated designs. Progress through controlled changes in armor detail, materials, and energy accents.

## Armor library
Five families, each with three tiers:
- Shadow Hunter — Tier 1, 2, 3
- Iron Reaper — Tier 1, 2, 3
- Night Stalker — Tier 1, 2, 3
- Infernal Armor — Tier 1, 2, 3
- Void Sovereign — Tier 1, 2, 3

## Weapon library
Eight families, each with three visual tiers:
1. Shadow Blade
2. Twin Fangs
3. Void Spear
4. Soul Reaper
5. War Hammer
6. Doom Axe
7. War Claws
8. Twinblade

Each weapon family MUST have its own grip, idle, block, attack choreography, special attack, and victory pose. Do not paste a new weapon image over a generic sword animation. The choreography must reflect the weapon's reach, mass, balance, grip, and mechanics.

## Required animation set for EACH weapon family
| Animation | Frames |
|---|---:|
| IDLE | 6 |
| WALK | 8 |
| RUN | 8 |
| BLOCK | 4 |
| HIT | 3 |
| ATTACK_1 | 6 |
| ATTACK_2 | 8 |
| SPECIAL_ATTACK | 10 |
| JUMP | 6 |
| FALL | 4 |
| GET_UP | 5 |
| DEATH | 6 |
| VICTORY | 6 |

Total: 80 frames per weapon family. Every frame must be a meaningful point in motion; never duplicate frames as filler.

## Sprite-sheet rules
- Each animation is a separate horizontal sprite sheet, one row.
- Each frame is exactly 1024×1024.
- Gameplay view is 2D side view, NERO facing RIGHT.
- Genuine transparent alpha; no fake checkerboard, white, black, or colored background.
- No clipping, cropping, frame overlap, inconsistent scale, or off-canvas weapon/effects.
- Export individual transparent PNG sheets and retain editable source files when supported.
- Provide frame order and count in filenames or manifests.

## Showcase poses
Create separate front-facing, full-body showcase poses for NERO, each armor tier, and each weapon tier. Character looks toward the viewer; the full armor and weapon remain visible. These are for selection, inventory, shop, upgrade, and victory screens—not substitutes for gameplay sprites.

## Required manifests
- `asset_manifest.json`: asset paths, categories, dimensions, frame counts.
- `rig_manifest.json`: bones, pivots, attachment points, origin, baseline, scale.
- `armor_manifest.json`: family, tier, components, covered regions, compatibility.
- `weapon_manifest.json`: family, tier, grip, hand attachment points, dimensions, animation paths.
- `compatibility_matrix.json`: supported NERO form + armor + weapon combinations.
Also provide a README for naming, layer order, import settings, and assembly.

## Scope logic
The combinations are assembled at runtime from shared assets. Do not create a separately redrawn full character for every combination. Produce one weapon-specific animation set per weapon family, with tier-specific weapon art as needed—not a unique full-body animation set for every armor/progression/weapon combination.

## Completion gate
Do not mark an asset complete if identity has drifted, grips are physically impossible, weapons are fused when they should be modular, pivots/baselines differ, transparency is fake, frames are clipped or duplicated, or weapon animations are generic. Report ambiguity instead of silently inventing decisions.

---

# PROMPT 01 — NERO CHARACTER PROGRESSION AND MODULAR BASE

Using the attached approved NERO reference image, build the modular base character library. The reference is the authority for his identity, face, hair, proportions, and silhouette. Do not redesign him.

Create exactly five forms: Base Form, Awakened, Ascended, Elite, Eclipse Form. Each must be recognizably the same NERO, with controlled progression in detailing, materials, armor accents, and energy intensity.

Create modular layers where practical: base body, head/hair, torso, left/right arms, left/right hands, left/right legs, feet/boots, and any additional silhouette-critical parts. Define clean overlap regions and layer order; do not create arbitrary splits that expose seams.

Base Form must stay closest to the reference and establish the canonical rig. Awakened adds restrained awakening accents. Ascended adds refined advanced details. Elite has a premium battle-ready finish. Eclipse Form is the most advanced, using a cohesive eclipse/void visual language without hiding NERO's identity.

Gameplay assets: side view facing RIGHT. Showcase assets: front-facing, full-body, looking toward viewer. All parts use 1024×1024 frames, shared origin/baseline/scale/pivots, and genuine transparent PNG. Deliver assembled previews for all five forms, a same-scale comparison preview, and rig metadata in `rig_manifest.json`.

---

# PROMPT 02 — COMPLETE ARMOR LIBRARY

Create the modular armor library for NERO, fitted to the approved base rig. Build exactly five families with three tiers each:

- Shadow Hunter: agile hunter armor; tiers 1–3 progressively refine protection and signature details.
- Iron Reaper: dark-metal armor; tiers 1–3 add reinforcement and increasingly imposing reaper details.
- Night Stalker: low-profile agile armor; tiers 1–3 enhance stealth silhouette and layered materials.
- Infernal Armor: restrained infernal accents at tier 1, stronger ember/heat language at tier 2, advanced controlled infernal details at tier 3.
- Void Sovereign: foundational void armor at tier 1, richer void geometry at tier 2, sovereign-level finish at tier 3.

Keep NERO's anatomy, proportions, and identity intact. Modularize helmet/headgear, shoulders, chest, back attachments, forearm guards, gloves, waist, thighs, shins, and boots where appropriate. Keep capes, cloth, chains, and energy ornaments separate when secondary motion is needed. Do not hide essential facial identity; provide a face-visible/headgear-toggle option when practical.

All parts must share the canonical 1024×1024 canvas, origin, baseline, scale, pivots, and rig. Avoid gaps at joints and armor intersections. Do not interfere with weapon grips or block hand placement. Provide transparent component PNGs, front-facing showcase pose for every tier, side-view assembled previews, a 5-family × 3-tier overview, and `armor_manifest.json` with component paths, covered regions, compatibility, and restrictions. Do not create 15 unrelated complete characters.

---

# PROMPT 03 — SHADOW BLADE

Create this weapon family for NERO in SHADE VERSUS, with **three visual upgrade tiers**. Preserve one recognizable weapon identity across tiers; upgrade materials, finish, and restrained effects without changing its core construction.

## Grip, stance, and choreography
A fast, controlled one-handed sword with a clean dark silhouette. One hand grips the handle naturally; the free hand balances and defends. Idle: balanced ready stance with blade at a readable diagonal/guard angle. Block: believable sword guard. ATTACK_1: quick diagonal or horizontal cut. ATTACK_2: committed follow-up with distinct body rotation and footwork. SPECIAL_ATTACK: shadow-charged sequence with clear charge, blade path, and finishing impact. VICTORY: confident sword presentation. Keep weapon separate from hand/body.

## Required animation sheets
Create separate, weapon-specific sheets with exactly these frame counts:
- `IDLE` 6
- `WALK` 8
- `RUN` 8
- `BLOCK` 4
- `HIT` 3
- `ATTACK_1` 6
- `ATTACK_2` 8
- `SPECIAL_ATTACK` 10
- `JUMP` 6
- `FALL` 4
- `GET_UP` 5
- `DEATH` 6
- `VICTORY` 6

Gameplay view is side view facing RIGHT. Each frame is 1024×1024, sheets are one horizontal row, and every frame has genuine transparent alpha. Keep character scale, origin, baseline, and pivots consistent. No cropping, filler duplicates, or off-canvas weapon/effects.

## Separate effects
- `shadow_blade_trail`
- `shadow_blade_charge`
- `shadow_blade_impact`
- `shadow_blade_block`
- `shadow_blade_special_burst`

Effects are independent transparent layers aligned to the weapon's actual motion; they must not replace or obscure the weapon geometry.

## Deliverables
Three weapon tiers, separate weapon sprites, all 13 animation sheets, separate effects, front-facing showcase pose for each tier, assembled previews, and updated `weapon_manifest.json`. The animation must remain specific to this weapon and must not be a generic sword set with a weapon swap.

---

# PROMPT 04 — TWIN FANGS

Create this weapon family for NERO in SHADE VERSUS, with **three visual upgrade tiers**. Preserve one recognizable weapon identity across tiers; upgrade materials, finish, and restrained effects without changing its core construction.

## Grip, stance, and choreography
A pair of compact daggers, one in each hand. Both hands and blades move independently; label left/right assets. Idle: agile guarded pose with both blades visible. Block: crossed-dagger defense. ATTACK_1: alternating left/right strikes. ATTACK_2: flowing combination with changed footwork and blade paths. SPECIAL_ATTACK: rapid twin-dagger sequence ending in a readable crossed or outward finish. VICTORY: display both daggers. Never animate this as one sword.

## Required animation sheets
Create separate, weapon-specific sheets with exactly these frame counts:
- `IDLE` 6
- `WALK` 8
- `RUN` 8
- `BLOCK` 4
- `HIT` 3
- `ATTACK_1` 6
- `ATTACK_2` 8
- `SPECIAL_ATTACK` 10
- `JUMP` 6
- `FALL` 4
- `GET_UP` 5
- `DEATH` 6
- `VICTORY` 6

Gameplay view is side view facing RIGHT. Each frame is 1024×1024, sheets are one horizontal row, and every frame has genuine transparent alpha. Keep character scale, origin, baseline, and pivots consistent. No cropping, filler duplicates, or off-canvas weapon/effects.

## Separate effects
- `twin_fangs_left_trail`
- `twin_fangs_right_trail`
- `twin_fangs_cross_slash`
- `twin_fangs_special_burst`
- `twin_fangs_block`

Effects are independent transparent layers aligned to the weapon's actual motion; they must not replace or obscure the weapon geometry.

## Deliverables
Three weapon tiers, separate weapon sprites, all 13 animation sheets, separate effects, front-facing showcase pose for each tier, assembled previews, and updated `weapon_manifest.json`. The animation must remain specific to this weapon and must not be a generic sword set with a weapon swap.

---

# PROMPT 05 — VOID SPEAR

Create this weapon family for NERO in SHADE VERSUS, with **three visual upgrade tiers**. Preserve one recognizable weapon identity across tiers; upgrade materials, finish, and restrained effects without changing its core construction.

## Grip, stance, and choreography
A long-reach spear. Both hands grip the shaft at spaced positions; preserve full length and keep tip/butt visible. Idle: balanced spear-ready stance. Block: plausible shaft/spear guard. ATTACK_1: direct thrust with extension/contact/recovery. ATTACK_2: sweep or thrust-to-sweep. SPECIAL_ATTACK: void-charged thrust/rotation with clear final impact. VICTORY: stable two-handed display. Do not use short-sword timing or one-handed poses.

## Required animation sheets
Create separate, weapon-specific sheets with exactly these frame counts:
- `IDLE` 6
- `WALK` 8
- `RUN` 8
- `BLOCK` 4
- `HIT` 3
- `ATTACK_1` 6
- `ATTACK_2` 8
- `SPECIAL_ATTACK` 10
- `JUMP` 6
- `FALL` 4
- `GET_UP` 5
- `DEATH` 6
- `VICTORY` 6

Gameplay view is side view facing RIGHT. Each frame is 1024×1024, sheets are one horizontal row, and every frame has genuine transparent alpha. Keep character scale, origin, baseline, and pivots consistent. No cropping, filler duplicates, or off-canvas weapon/effects.

## Separate effects
- `void_spear_thrust_trail`
- `void_spear_sweep_trail`
- `void_spear_charge`
- `void_spear_impact`
- `void_spear_special_burst`
- `void_spear_block`

Effects are independent transparent layers aligned to the weapon's actual motion; they must not replace or obscure the weapon geometry.

## Deliverables
Three weapon tiers, separate weapon sprites, all 13 animation sheets, separate effects, front-facing showcase pose for each tier, assembled previews, and updated `weapon_manifest.json`. The animation must remain specific to this weapon and must not be a generic sword set with a weapon swap.

---

# PROMPT 06 — SOUL REAPER

Create this weapon family for NERO in SHADE VERSUS, with **three visual upgrade tiers**. Preserve one recognizable weapon identity across tiers; upgrade materials, finish, and restrained effects without changing its core construction.

## Grip, stance, and choreography
A long-handled scythe with a clearly readable curved blade. Two-handed grip with proper hand spacing. Idle: controlled grounded stance. Block: plausible shaft/blade defensive angle. ATTACK_1: broad horizontal/diagonal sweep. ATTACK_2: hook-like or rising cut with a different path. SPECIAL_ATTACK: circular/sweeping reaper sequence with wind-up and finishing arc. VICTORY: stable display of full scythe. Do not animate it like a straight sword or spear.

## Required animation sheets
Create separate, weapon-specific sheets with exactly these frame counts:
- `IDLE` 6
- `WALK` 8
- `RUN` 8
- `BLOCK` 4
- `HIT` 3
- `ATTACK_1` 6
- `ATTACK_2` 8
- `SPECIAL_ATTACK` 10
- `JUMP` 6
- `FALL` 4
- `GET_UP` 5
- `DEATH` 6
- `VICTORY` 6

Gameplay view is side view facing RIGHT. Each frame is 1024×1024, sheets are one horizontal row, and every frame has genuine transparent alpha. Keep character scale, origin, baseline, and pivots consistent. No cropping, filler duplicates, or off-canvas weapon/effects.

## Separate effects
- `soul_reaper_trail`
- `soul_reaper_charge`
- `soul_reaper_arc`
- `soul_reaper_impact`
- `soul_reaper_special_burst`
- `soul_reaper_block`

Effects are independent transparent layers aligned to the weapon's actual motion; they must not replace or obscure the weapon geometry.

## Deliverables
Three weapon tiers, separate weapon sprites, all 13 animation sheets, separate effects, front-facing showcase pose for each tier, assembled previews, and updated `weapon_manifest.json`. The animation must remain specific to this weapon and must not be a generic sword set with a weapon swap.

---

# PROMPT 07 — WAR HAMMER

Create this weapon family for NERO in SHADE VERSUS, with **three visual upgrade tiers**. Preserve one recognizable weapon identity across tiers; upgrade materials, finish, and restrained effects without changing its core construction.

## Grip, stance, and choreography
A heavy two-handed hammer. Both hands grip the handle with leverage-appropriate spacing. Idle: grounded, heavy, balanced stance. Block: defensive brace using head and/or shaft. ATTACK_1: overhead slam with anticipation, acceleration, impact, recovery. ATTACK_2: heavy horizontal swing. SPECIAL_ATTACK: charged heavy strike with ground impact and shockwave. VICTORY: grounded two-handed display. Show counterbalance and weight; do not animate like a fast sword.

## Required animation sheets
Create separate, weapon-specific sheets with exactly these frame counts:
- `IDLE` 6
- `WALK` 8
- `RUN` 8
- `BLOCK` 4
- `HIT` 3
- `ATTACK_1` 6
- `ATTACK_2` 8
- `SPECIAL_ATTACK` 10
- `JUMP` 6
- `FALL` 4
- `GET_UP` 5
- `DEATH` 6
- `VICTORY` 6

Gameplay view is side view facing RIGHT. Each frame is 1024×1024, sheets are one horizontal row, and every frame has genuine transparent alpha. Keep character scale, origin, baseline, and pivots consistent. No cropping, filler duplicates, or off-canvas weapon/effects.

## Separate effects
- `war_hammer_charge`
- `war_hammer_swing_trail`
- `war_hammer_impact`
- `war_hammer_ground_shockwave`
- `war_hammer_special_burst`
- `war_hammer_block`

Effects are independent transparent layers aligned to the weapon's actual motion; they must not replace or obscure the weapon geometry.

## Deliverables
Three weapon tiers, separate weapon sprites, all 13 animation sheets, separate effects, front-facing showcase pose for each tier, assembled previews, and updated `weapon_manifest.json`. The animation must remain specific to this weapon and must not be a generic sword set with a weapon swap.

---

# PROMPT 08 — DOOM AXE

Create this weapon family for NERO in SHADE VERSUS, with **three visual upgrade tiers**. Preserve one recognizable weapon identity across tiers; upgrade materials, finish, and restrained effects without changing its core construction.

## Grip, stance, and choreography
A heavy two-handed battle axe. Both hands grip the handle for leverage. Idle: strong balanced stance. Block: plausible shaft/axe-head guard. ATTACK_1: powerful diagonal chop. ATTACK_2: horizontal cleave with a distinct arc and body movement. SPECIAL_ATTACK: charged cleaving attack with strong finishing arc and impact. VICTORY: display full axe. Do not reuse hammer slam or sword slash unchanged; preserve axe-edge orientation and leverage.

## Required animation sheets
Create separate, weapon-specific sheets with exactly these frame counts:
- `IDLE` 6
- `WALK` 8
- `RUN` 8
- `BLOCK` 4
- `HIT` 3
- `ATTACK_1` 6
- `ATTACK_2` 8
- `SPECIAL_ATTACK` 10
- `JUMP` 6
- `FALL` 4
- `GET_UP` 5
- `DEATH` 6
- `VICTORY` 6

Gameplay view is side view facing RIGHT. Each frame is 1024×1024, sheets are one horizontal row, and every frame has genuine transparent alpha. Keep character scale, origin, baseline, and pivots consistent. No cropping, filler duplicates, or off-canvas weapon/effects.

## Separate effects
- `doom_axe_trail`
- `doom_axe_charge`
- `doom_axe_impact`
- `doom_axe_cleave_arc`
- `doom_axe_special_burst`
- `doom_axe_block`

Effects are independent transparent layers aligned to the weapon's actual motion; they must not replace or obscure the weapon geometry.

## Deliverables
Three weapon tiers, separate weapon sprites, all 13 animation sheets, separate effects, front-facing showcase pose for each tier, assembled previews, and updated `weapon_manifest.json`. The animation must remain specific to this weapon and must not be a generic sword set with a weapon swap.

---

# PROMPT 09 — WAR CLAWS

Create this weapon family for NERO in SHADE VERSUS, with **three visual upgrade tiers**. Preserve one recognizable weapon identity across tiers; upgrade materials, finish, and restrained effects without changing its core construction.

## Grip, stance, and choreography
Hand-mounted claw assemblies, not conventional handled weapons. Each assembly attaches to its corresponding hand/forearm; both hands move independently. Idle: close-range guarded pose with both claws visible. Block: crossed-forearm/claw guard. ATTACK_1: rapid rake with one hand then the other. ATTACK_2: crossing slash with distinct left/right paths. SPECIAL_ATTACK: alternating dual-claw sequence and strong finish. VICTORY: show both claws with natural hands. Never draw a sword handle.

## Required animation sheets
Create separate, weapon-specific sheets with exactly these frame counts:
- `IDLE` 6
- `WALK` 8
- `RUN` 8
- `BLOCK` 4
- `HIT` 3
- `ATTACK_1` 6
- `ATTACK_2` 8
- `SPECIAL_ATTACK` 10
- `JUMP` 6
- `FALL` 4
- `GET_UP` 5
- `DEATH` 6
- `VICTORY` 6

Gameplay view is side view facing RIGHT. Each frame is 1024×1024, sheets are one horizontal row, and every frame has genuine transparent alpha. Keep character scale, origin, baseline, and pivots consistent. No cropping, filler duplicates, or off-canvas weapon/effects.

## Separate effects
- `war_claws_left_trail`
- `war_claws_right_trail`
- `war_claws_cross_slash`
- `war_claws_special_burst`
- `war_claws_impact`
- `war_claws_block`

Effects are independent transparent layers aligned to the weapon's actual motion; they must not replace or obscure the weapon geometry.

## Deliverables
Three weapon tiers, separate weapon sprites, all 13 animation sheets, separate effects, front-facing showcase pose for each tier, assembled previews, and updated `weapon_manifest.json`. The animation must remain specific to this weapon and must not be a generic sword set with a weapon swap.

---

# PROMPT 10 — TWINBLADE

Create this weapon family for NERO in SHADE VERSUS, with **three visual upgrade tiers**. Preserve one recognizable weapon identity across tiers; upgrade materials, finish, and restrained effects without changing its core construction.

## Grip, stance, and choreography
Two curved blades, each on its own short wrapped grip, one blade in each hand, joined to each other by a long chain that stays attached at both ends and is always visible. Idle: ready stance with one blade leading and the other trailing. Block: guard made with the chain between the two blades. ATTACK_1: the lead blade drives, the far blade trailing on the chain. ATTACK_2: alternating-blade combination through the chain. SPECIAL_ATTACK: signature chain spin with readable acceleration and final pose. VICTORY: both blades and the chain displayed. Never treat them as two independent swords: the chain is the weapon.

> **Correction, 2026-12-09, on the user's own word.** This paragraph read: "One connected double-ended weapon with two blades and a central grip. Both hands hold the central grip; both ends remain connected and visible." He answered the construction question directly on 2026-12-09 and sent two pictures showing the construction and how the pair is held, both agreeing with `NERO/reference/weapons/w_twinblade_chained_blades.jpg`. The one-object shaft was the brief's deviation, not the reference's: the reference is authoritative and the brief is corrected to it rather than the drawing following the brief. Records: `NERO/manifests/weapon_conflicts.json` and `NERO/docs/weapon_blocks/twinblade.md`.

## Required animation sheets
Create separate, weapon-specific sheets with exactly these frame counts:
- `IDLE` 6
- `WALK` 8
- `RUN` 8
- `BLOCK` 4
- `HIT` 3
- `ATTACK_1` 6
- `ATTACK_2` 8
- `SPECIAL_ATTACK` 10
- `JUMP` 6
- `FALL` 4
- `GET_UP` 5
- `DEATH` 6
- `VICTORY` 6

Gameplay view is side view facing RIGHT. Each frame is 1024×1024, sheets are one horizontal row, and every frame has genuine transparent alpha. Keep character scale, origin, baseline, and pivots consistent. No cropping, filler duplicates, or off-canvas weapon/effects.

## Separate effects
- `twinblade_spin_trail`
- `twinblade_end_trails`
- `twinblade_charge`
- `twinblade_impact`
- `twinblade_special_burst`
- `twinblade_block`

Effects are independent transparent layers aligned to the weapon's actual motion; they must not replace or obscure the weapon geometry.

## Deliverables
Three weapon tiers, separate weapon sprites, all 13 animation sheets, separate effects, front-facing showcase pose for each tier, assembled previews, and updated `weapon_manifest.json`. The animation must remain specific to this weapon and must not be a generic sword set with a weapon swap.

---

# FINAL DELIVERY AND VALIDATION PROMPT

Perform a strict visual and technical audit before claiming completion.

## Inventory
Confirm: 5 NERO forms; 5 armor families × 3 tiers; 8 weapon families × 3 tiers; all 13 animation types for every weapon family with exact frame counts; separate weapon art and effects; showcase poses; assembled previews; five JSON manifests; README.

## Sprite-sheet validation
For every sheet, verify:
- Each frame is exactly 1024×1024.
- Frame count matches specification.
- Genuine alpha transparency.
- No clipping, crop, overlap, off-canvas parts, or duplicated filler frames.
- Consistent scale, baseline, origin, and spacing.
- Gameplay character faces RIGHT.
For a horizontal one-row sheet, dimensions must be `(frame_count × 1024) × 1024`.

## Rig and modularity validation
Verify shared coordinate system, documented pivots/attachment points, correct layer order, no fused weapons, armor alignment, unambiguous left/right naming, and assembled previews that accurately match exported components.

## Animation validation
For each weapon, verify correct grip and hand placement in every frame; weapon-specific idle and block; distinct ATTACK_1, ATTACK_2, and SPECIAL_ATTACK; coherent anticipation/action/impact/recovery; consistent weapon dimensions; believable weight/reach/balance; and a victory pose displaying the weapon. Reject generic sword animations reused unchanged.

## Compatibility validation
Test representative combinations across all NERO forms, armor families/tiers, and weapon families/tiers. Record supported and unsupported combinations in `compatibility_matrix.json`; never silently omit incompatibilities.

## Final report
Deliver the folder tree, inventory/counts, completed and missing file list, validation results for dimensions/frame counts/alpha/pivots/compatibility, known limitations, and assembled previews.

Do not claim full completion if any required asset or validation step is missing. Report exactly what remains.
