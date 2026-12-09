# Weapon prompt block, Doom Axe

Written from `NERO/reference/weapons/w_doom_axe.jpg`, which `NERO/reference/README.md` names as the
authority for construction, plate shapes, glow colour and ornament.

Status: draft for main's review. Not wired into `NERO/tools/nero_data.py` yet.

## What the reference shows, read off the image

- **One single-bit crescent axe**: a broad crescent blade on one side only, deep blue-steel with pale
  teal-cyan filigree scrollwork etched across the face, and a pale cyan-white cutting edge.
- **Flame**: **teal-cyan flame** licks off the outer edge of the blade, curling off the top of the crescent
  and trailing around it. It is the blade's own fire, not an aura.
- **Centre piece**: where the blade meets the haft, an ornate dark blue collar carrying a **skull** on its
  outer face, with a spiked finial above it, and a second skull-and-filigree boss where the haft begins.
- **Haft**: thin, dark blue-black, with a ribbed wrapped grip section near the butt.
- **Butt**: a dark faceted cap holding a **diamond-shaped blue gem**.
- **Colour**: deep blue and teal-cyan throughout: blue-steel blade, teal flame, pale cyan edge, blue gems.
  There is no gold, no red and no violet on the weapon.
- **Atmosphere on the sheet**: a balcony, sky, distant castle and columns behind the weapon. None of it
  enters a frame.

## The block

Construction:

> one single-bit crescent axe: a broad crescent blade on one side only, deep blue-steel with pale teal-cyan
> filigree scrollwork etched across its face and a pale cyan-white cutting edge; teal-cyan flame licking off
> the outer edge of the blade and curling off the top of the crescent; an ornate dark blue collar where the
> blade meets the haft, carrying a skull on its outer face with a spiked finial above, and a second
> skull-and-filigree boss at the top of the haft; a thin dark blue-black haft with a ribbed wrapped grip
> near the butt; a dark faceted butt cap holding a diamond-shaped blue gem

Colour and glow:

> The weapon is deep blue and teal-cyan: blue-steel blade, teal flame off the outer edge, pale cyan-white
> cutting edge, blue gems. There is no gold, no red, no violet, no white metal rim, no aura, no background,
> no sky, no architecture and no cast light beyond the blade's own flame.

Ornament vocabulary, allowed: single crescent blade, teal-cyan filigree scrollwork on the blade face, teal
flame off the outer edge, skull on the collar, spiked finial, second skull-and-filigree boss, ribbed grip,
diamond-shaped blue gem in the butt cap.

Ornament vocabulary, forbidden: **gold fracture veins or gold etching anywhere on the weapon**, red or
violet glow, a double-bit head, a second blade, a plain undecorated collar, a spiked ball pommel, chains,
ribbons.

Tier progression, on the `w_shadow_blade.jpg` model (same core construction, growing mass and detail,
restrained effect escalation):

- **tier 1**: the same axe: a plain crescent blade in blue-steel with a pale edge, a short teal flame at the
  outer edge, a plain dark collar with one skull, a ribbed grip, a plain butt cap.
- **tier 2**: filigree scrollwork across the blade face, a longer teal flame curling off the top, the spiked
  finial above the skull, the second boss at the haft top, a blue gem in the butt cap.
- **tier 3**: dense scrollwork, a full teal flame curling off the crescent, both skulls detailed, the
  diamond gem set in a clawed cap, restrained teal motes at the edge and no aura.

Identity test: one single-bit crescent axe with a skull collar and teal flame off the outer edge is this
weapon; a double-bit axe is not, and a plain iron axe head is not.

## What has to change in the manifest

- `construction` is close on topology ("one heavy two-handed battle axe: a single thick dark haft, a broad
  single-bit crescent head at one end and a spike butt") and wrong on the butt: the reference's butt is a
  faceted cap with a diamond blue gem, not a spike. The skulls, the filigree and the teal flame are absent
  from every current line.
- Tier summaries name "plain iron head, rough ground edge" and later gold and violet. The blade is
  blue-steel with teal flame and there is no iron, no gold and no violet.
- `class`, `hands`, `reach_px` and the "butt is the end of the haft, not a second weapon" note are right and
  stay.

## Why gold on the armour is not a contradiction

Gold fracture veins are the armour's identity in this set: thin glowing cracks that make a NERO suit read as
NERO. They are not this weapon's language, which is blue and teal. So the armour block requires gold veins
and this block forbids them on the weapon, and both blocks say so in those terms so nobody "fixes" one of
them.
