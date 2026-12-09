# Weapon prompt block, Soul Reaper

Written from `NERO/reference/weapons/w_soul_reaper.jpg`, which `NERO/reference/README.md` names as the
authority for construction, plate shapes, glow colour and ornament. This is the block the frame prompts
should carry instead of the current text, which describes a different weapon: the frame prompts say "the
weapon's own glow is violet and purple" on one line and "dark metal with the thin bright edge, and nothing
else" on the next, and the tier summaries ask for gold fracture lines and a violet void slit. The
reference has no violet and no gold on the weapon at all.

Status: draft for main's review. Not wired into `NERO/tools/nero_data.py` yet.

## What the reference shows, read off the image

- One scythe, whole, on a plain light ground, no figure and no aura.
- **Blade**: a single deep curve sweeping right and down to a fine point, black at the spine with red
  veining across the face, and a bright red to crimson gradient along the cutting edge.
- **Spine barbs**: a row of backward-swept angular barbs along the outer spine, from the crown to about
  two thirds of the way along the blade, black with red edges.
- **Crown**: a jagged black spiked mass where the blade meets the haft, star-shaped, with a red core.
- **Chains**: two thin dark chains hanging from the crown along the haft, carrying a four-point star
  charm and a cross charm. They are attached at the crown and hang on the weapon; nothing is detached.
- **Ribbons**: torn crimson cloth or energy streamers running along the haft, crossing it, trailing off
  it. Tattered, not clean cloth.
- **Haft**: long, thin, near-black, with small red thorn nodes at intervals and a spiked star ferrule with
  a red core at the butt.
- **Light**: two small white specular star sparkles, one at the crown and one on the blade face. There is
  no rim light, no aura, no cast light and no background.

## The block

Construction:

> a long-handled scythe: one deep single-curved blade tapering to a fine point, black at the spine with
> red veining across the face and a bright red cutting edge; a row of backward-swept barbs along the
> spine from the crown to two thirds along the blade; a jagged black spiked crown at the head with a red
> core; two thin dark chains hanging from the crown along the haft, carrying a four-point star charm and
> a cross charm; torn crimson ribbons streaming along and across the haft; a thin near-black haft with
> small red thorn nodes and a spiked star ferrule at the butt

Colour and glow:

> The weapon is black and crimson red. The blade face is black with red veining, the cutting edge a
> bright red to crimson gradient, the ribbons crimson, the chains and haft near-black. White appears only
> as small specular star sparkles on the blade face and the crown. There is no violet, no purple, no
> gold, no white metal rim, no aura, no background and no cast light.

Ornament vocabulary, allowed: backward-swept spine barbs, star-shaped gems at crown and butt, hanging
chains with a star charm and a cross charm, torn crimson ribbons, small red thorn nodes along the haft.

Ornament vocabulary, forbidden: gold fracture lines on the weapon, gold etching, violet light or void
slits, gems other than the red star, clean symmetrical cloth, a second blade or a second weapon.

Tier progression, on the `w_shadow_blade.jpg` model (same core construction, growing mass and detail,
restrained effect escalation):

- **tier 1**: plain dark haft, black blade with a thin red edge, one chain with the star charm, short
  ribbons, no sparkle.
- **tier 2**: reinforced crown with a red core gem, barbs along the spine, two chains with the star and
  the cross charm, longer crimson ribbons.
- **tier 3**: heavy spiked crown, dense spine barbs, red veining across the blade face, ribbons wrapping
  the haft, spiked star ferrule, restrained red motes at the edge and no aura.

## Constraints that belong in the same block

- The head is bare on every set and the face is deep shadow with no readable features: no eyes, no nose,
  no mouth. That is identity, not lighting.
- Chains stay attached to the hand or the weapon. A chain resting beside the figure reads as a second
  component, and detached blades have already produced a two-weapon frame.
- The reference is the whole weapon, so the blade's own curve is not redrawn: one deep curve, no hook, no
  double curve, no socket notch.
- No aura, no background, no cast light. Effects belong to the effects blocks, not to the weapon block.

## Why gold on the armour is not a contradiction

Gold fracture veins are the armour's identity in this set: they are what makes a NERO suit read as NERO.
They are not the weapon's language, and a weapon's language comes from its own reference. So the armour
block may require gold veins and this block forbids them on the weapon. That is two different objects with
two different rules, not one fact stated twice. The same paragraph belongs in the armour block so the next
person does not "fix" one of them.
