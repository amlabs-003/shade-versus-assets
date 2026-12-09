# Weapon prompt block, Void Spear

Written from `NERO/reference/weapons/w_void_spear.jpg`, which `NERO/reference/README.md` names as the
authority for construction, plate shapes, glow colour and ornament.

Status: draft for main's review. Not wired into `NERO/tools/nero_data.py` yet.

## What the reference shows, read off the image

- **Spearhead**: a long slender double-edged blade with a diamond section, pale lavender-violet metal, with
  an **openwork lattice** through the lower part of the head and two small swept barbs at its base.
- **Core**: a **glowing pink-red core** runs down the centre of the socket and shows through the lattice. It
  is the brightest thing on the weapon.
- **Ravens**: **two ravens** perch on the collar below the head, facing outward, wings half-spread, black
  with violet feather edges.
- **Socket**: an ornate filigree cage in dark violet metal around the core, with swept scroll terminals.
- **Shaft**: a thin dark violet haft wrapped in **thorned vines**, with four or five **purple lotus-like
  blooms** growing off the vines along the upper shaft.
- **Butt**: the haft ends in a **violet flame coil**, a spiralling column of violet flame rather than more
  vine or a metal cap, with a small bloom beside it.
- **Colour**: violet and purple throughout, pale lavender blade, pink-red core glow, purple blooms, violet
  flame. There is no gold, no red-orange, no teal and no white metal rim.
- **Atmosphere on the sheet**: a near-black backdrop with a faint vignette. It does not enter a frame.

## The block

Construction:

> a long two-handed spear: a slender double-edged head with a diamond section, an openwork lattice through
> the lower head and two small swept barbs at its base; an ornate filigree collar socket in dark violet
> metal; two ravens perched on the collar facing outward with their wings half-spread; a thin dark violet
> haft wrapped in thorned vines carrying four or five purple lotus-like blooms; the haft ending in a
> spiralling violet flame coil at the butt

Colour and glow:

> The weapon is violet and purple: pale lavender-violet blade, dark violet filigree and haft, purple blooms,
> a violet flame coil at the butt. The only bright light is a **glowing pink-red core** in the centre of the
> socket, seen through the head's lattice. There is no gold, no orange, no teal, no white metal rim, no
> aura, no background, no vignette and no cast light.

Ornament vocabulary, allowed: openwork lattice in the head, swept barbs at the head's base, filigree collar
socket, two ravens, thorned vines along the haft, purple lotus-like blooms, violet flame coil at the butt,
pink-red socket core.

Ornament vocabulary, forbidden: **gold fracture veins or gold etching anywhere on the weapon**, orange or
red-orange flame, teal light, a plain metal butt cap, a second glow colour besides the pink-red core and the
violet flame, a straight unadorned shaft, chains, ribbons, a second blade.

Tier progression, on the `w_shadow_blade.jpg` model (same core construction, growing mass and detail,
restrained effect escalation):

- **tier 1**: the same spear: lavender blade with a plain lattice, one raven or none, a vine wrap with one
  bloom, a short violet flame coil at the butt, a dim pink-red core.
- **tier 2**: fuller lattice, two ravens, thorned vines with three blooms, a longer flame coil, a bright
  pink-red core, swept barbs at the head's base.
- **tier 3**: dense lattice, two ravens with spread wings, five blooms along the vines, an ornate filigree
  collar, a tall violet flame coil with restrained motes and no aura.

Identity test: a violet spear with a pink-red socket core, ravens on the collar and lotus blooms on vine-wrapped
haft is this weapon; a plain metal spear is not, and a spear with a metal butt cap is not.

## What has to change in the manifest

- `construction` says "straight tapered head with a central ridge, long dark shaft with two wrapped grip
  sections, spiked butt cap". The head is latticed, the shaft is vine-wrapped rather than grip-wrapped, and
  the butt is a violet flame coil, not a spike cap. Replace from the block.
- Tier summaries name "matte iron head, single thin red edge" and later gold and violet mixes. The head is
  lavender-violet with a pink-red core and there is no iron, no red edge and no gold.
- The ravens and the vines are the family's identity and are missing from every current line. They are
  named here, twice, because a single mention in a construction sentence has not survived the character's
  palette.

## Why gold on the armour is not a contradiction

Gold fracture veins are the armour's identity in this set: thin glowing cracks that make a NERO suit read as
NERO. They are not this weapon's language, which is violet with a pink-red core. So the armour block
requires gold veins and this block forbids them on the weapon, and both blocks say so in those terms so
nobody "fixes" one of them.
