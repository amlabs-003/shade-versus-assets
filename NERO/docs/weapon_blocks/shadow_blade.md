# Weapon prompt block, Shadow Blade

Written from `NERO/reference/weapons/w_shadow_blade.jpg`, which `NERO/reference/README.md` names as the
authority for construction, plate shapes, glow colour and ornament. It also names this file as the tier
progression model for every family: one weapon drawn at three stages, same core construction, growing mass
and detail, restrained effect escalation. For this family the three stages are the three tiers.

Status: draft for main's review. Not wired into `NERO/tools/nero_data.py` yet.

## What the reference shows, read off the image

- **One greatsword**, drawn three times, small to massive. Not a pair.
- **Blade**: long, broad and straight, tapering to a fine point, with a diamond section and a central fuller
  running most of its length; diamond-shaped inlays sit along the fuller. In stage 2 and 3 the blade body
  carries **red glowing fissures**, like cracks lit from inside, and the fuller glows red.
- **Guard**: an elaborate swept guard, horned and winged, built of curved spikes that flare up and out on
  both sides, with a crown-like mass at the ricasso above it. Stage 1 is dark charcoal with black ornament;
  stages 2 and 3 go black-red with a red glow inside the guard's throat.
- **Grip and hilt**: a **short** dark grip for one hand, a **spiked** pommel, and a slender spiked finial
  rising above the guard.
- **Guard centre**: the guard carries a **red core** in its centre, the brightest point of the hilt in the
  later stages.
- **Colour**: charcoal and black steel, black ornament, and **red** as the only glow: red fissures in the
  blade, red inside the guard. There is no gold, no violet, no teal and no white metal rim.
- **Atmosphere on the sheet**: a grey backdrop, sketch arrows between the three stages, and small doodles in
  the corners. None of that enters a frame.

## The block

Construction:

> one greatsword: a long broad straight blade tapering to a fine point, diamond section with a central
> fuller running most of its length and diamond-shaped inlays along the fuller; an elaborate swept guard of
> curved horns and wings flaring up and out on both sides, with a crown-like mass at the ricasso above it;
> a short dark grip for one hand, a spiked pommel, and a slender spiked finial rising above the guard, with
> a red core in the centre of the guard

Colour and glow:

> Charcoal and black steel with black ornament on the guard. The only light is **red**: glowing red
> fissures through the blade body, a red-glowing fuller, and a red glow inside the guard's throat. There is
> no gold, no violet, no teal, no white metal rim, no aura, no background, no sketch marks and no cast
> light.

Ornament vocabulary, allowed: horned and winged swept guard with a red core in its centre, crown mass at the
ricasso, diamond inlays along the fuller, red glowing fissures in the blade, spiked hilt finial, spiked
pommel.

Ornament vocabulary, forbidden: **gold fracture veins or gold etching anywhere on the weapon** (that is the
armour's language and the model reaches for it by default), violet or teal light, a second glow colour
besides red, a second blade, a cross guard of straight bars, wrapped cord grips, chains, ribbons.

Tier progression, read straight off the reference's three stages:

- **tier 1**: the smallest stage: narrow blade, dark charcoal guard with black ornament and no glow, plain
  diamond inlays, a simple finial, a plain spiked pommel.
- **tier 2**: the middle stage: broader blade, horned guard with a red glow in its throat, red fissures
  beginning in the blade, fuller glowing red, diamond inlays.
- **tier 3**: the largest stage: broadest blade, dense horned and winged guard in black-red with the red
  core burning in its centre, red fissures across the whole blade body, red fuller, crown mass at the
  ricasso, full spiked finial.

Identity test: one broad straight greatsword with a horned winged guard and red fissures is this weapon; a
slender sabre is not, a pair is not, and a blade with gold veins is a different family's weapon.

## What has to change in the manifest

- `construction` says "straight slightly tapered blade, short crossguard, wrapped grip, plain pommel". The
  guard is not short and not a cross: it is a swept horned wing structure with a crown mass and a red core
  in its centre, the pommel is spiked with a finial, and the grip is short for one hand. Replace from the block.
- Tier summaries name "matte dark steel, plain iron fittings" for tier 1, which loses the guard, and later
  tiers need the red fissures named rather than left implicit.
- `class` and `hands` are right: one hand on the grip, sword class, reach 620.

## Why gold on the armour is not a contradiction

Gold fracture veins are the armour's identity in this set: thin glowing cracks that make a NERO suit read as
NERO. They are not this weapon's language, and this weapon already has a glowing-crack language of its own,
in red. So the armour block requires gold veins and this block forbids them on the weapon, and both blocks
say so in those terms so nobody "fixes" one of them.
