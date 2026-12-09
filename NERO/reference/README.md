# NERO reference library

The approved images the armour and weapon art is built from, with the mapping the user confirmed
himself. Read a family's image before drawing its tiers: the images are the authority for
construction, plate shapes, glow colour and ornament, not the prose in the brief.

Every file here was supplied by the user. Names are content names, not upload order, and the
mapping below is the settled one.

## Armour, `armor/`

| File | Family / tier | Provenance |
| --- | --- | --- |
| `armor_ref_01_green_skulls.jpg` | Iron Reaper | referenced |
| `armor_ref_02_grey_gems.jpg` | Night Stalker | referenced |
| `armor_ref_05_red_flame_full.jpg` | Infernal, tier 1 | referenced |
| `armor_ref_03_red_gold_flame.jpg` | Infernal, tier 2 | referenced |
| `armor_ref_04_molten_cracks.jpg` | Infernal, tier 3 | referenced |
| `armor_ref_06_blue_wave.jpg` | Void Sovereign | referenced |
| `armor_ref_07_steel_sun.jpg` | spare look, held in reserve | referenced |
| `armor_ref_08_shadow_hunter.jpg` | Shadow Hunter | referenced |

Notes
- The three Infernal images are assigned to tiers by flame intensity and detail, not by file
  number: restrained red aura and a red diamond core (tier 1), bright orange-gold flame with heavy
  spiked pauldrons (tier 2), lava cracks and drifting embers (tier 3).
- `armor_ref_02_grey_gems.jpg` carries two variants on one sheet. The molten half belongs to the
  Infernal look; Night Stalker uses the gunmetal and amber gem half.
- Shadow Hunter speaks a different language from the other four: cold blue-silver etched plate
  under tattered black cloth, a full hood with the face in shadow, black smoke trailing off the
  cloth, and no flame, glow core or energy cracks anywhere. Its tiers escalate by how much plate
  replaces cloth, how ornate the etching gets and how far the smoke trails. Never give it a flame
  or a glowing chest: that makes it read as a fifth Infernal.
- Every family in both libraries is now anchored to a reference image. Nothing is authored from
  description alone.

## Weapons, `weapons/`

| File | Family | Provenance |
| --- | --- | --- |
| `w_shadow_blade.jpg` | Shadow Blade | referenced, drawn at three stages |
| `w_twin_fangs.jpg` | Twin Fangs | referenced |
| `w_void_spear.jpg` | Void Spear | referenced |
| `w_soul_reaper.jpg` | Soul Reaper | referenced |
| `w_war_hammer.jpg` | War Hammer | referenced |
| `w_doom_axe.jpg` | Doom Axe | referenced |
| `w_war_claws.jpg` | War Claws | referenced |
| `w_twinblade_chained_blades.jpg` | Twinblade, primary | referenced |
| `w_twinblade_ring_blade.jpg` | Twinblade, second reference | referenced, chain and ring construction |

Notes
- `w_shadow_blade.jpg` shows one greatsword at three stages, small to massive. It is the
  tier-progression model for every family: same core construction, growing mass and detail,
  restrained effect escalation.
- `w_twinblade_ring_blade.jpg` is a figure swinging a huge ringed blade on chains. Use it for
  chain and ring construction only.

## Prompt rules these references settle

- The head is bare on every set. The face is deep shadow with no readable features: no eyes, no
  nose, no mouth. That is the identity, not a lighting choice.
- Chains stay attached to the hand or the weapon in a prompt. A chain drawn resting beside the
  character reads as a separate component, and detached blades have already produced a
  two-weapon frame.
- Plate shape, glowing cores, and chained and spiked construction come from this set. Build
  nothing from a different visual language.

## Character, `character/`

| File | What it is | Provenance |
| --- | --- | --- |
| `character/canonical_base_form.png` | the canonical character reference: head, hair, both pauldrons and upper chest of the NERO Base Form, weapon out of frame | cut from the approved `war_hammer` master, `NERO/weapons/war_hammer/master_war_hammer.png`, on 2026-12-09; 340x276 px, alpha box x 10..323 y 8..275, no opaque pixel on the top, left or right border, bottom edge a deliberate cut through the upper chest below the last lame of both pauldrons |

This is the only canonical character image. It is a cutout on purpose: the armour showcase renders under
`armor/` are the five alternative armour sets, not this character, and they carry poses, backdrops and
effects that would leak into a master draw exactly the way an attached weapon reference leaked its
framing into the doom_axe draw. Attach this file, never a showcase render, and never a master with a
weapon in it.

## The full-body canonical, attempted and not produced

Main asked for a full-body canonical derived by masking the weapon out with `band_motion.body_mask`.
Attempted on 2026-12-09 on five approved masters and it does not work with this instrument: the mask
removed 0.9 % of the opaque pixels on war_hammer, 0.7 % on shadow_blade, 1.2 % on doom_axe, 1.5 % on
twin_fangs and 0.9 % on the first soul_reaper block test, and the rendered result still shows the whole
weapon, hammer head and haft included. That is the same weapon-finder defect recorded for the finish
gate: on this art the weapon is fused into the body, so a component-based finder returns fragments
rather than the weapon.

So the crop, `canonical_base_form.png`, is the canonical character image for now, as the fallback main
named. A full-body canonical needs a weapon mask someone stands behind, drawn by hand on one approved
master, not a finder's pick; that is its own piece of work.
