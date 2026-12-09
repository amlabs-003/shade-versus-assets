# Weapon prompt block, Twinblade

Written from `NERO/reference/weapons/w_twinblade_chained_blades.jpg` (primary) and
`NERO/reference/weapons/w_twinblade_ring_blade.jpg` (chain and ring construction only). Both are named in
`NERO/reference/README.md`; the second is a character from another franchise and is never a style source.

Status: draft for main's review. Not wired into `NERO/tools/nero_data.py` yet.

## The disagreement, and the honest answer

The manifest describes one object: `"construction": "one connected double-ended weapon, two identical
straight blades joined by a central wrapped grip"`, `"grip": "both hands on the central grip, both ends
connected and visible"`, `"hands": "two"`, `"class": "double-ended"`. The reference is not that object. It
is **two separate crescent blades, each on its own short wrapped grip, joined to each other by long
chains**. There is no central grip, no shared shaft and no straight blade anywhere.

Main's ruling, 2026-12-09: the reference wins, the blades travel on the chain, and the grip model adapts.

Whether the template can express it: not as it stands, and it should not be bent to fit. The frame
prompt's weapon lines come from one head position and one haft angle ("hands a forearm apart on the haft,
haft N degrees from vertical"), which describes a single rigid object held in two places. A chained pair
is two objects with two independent grips and two independent blade heads, joined by a connector whose
shape changes frame to frame. Writing "haft" language for it is the same invention that put violet in the
soul_reaper block.

So the honest options, for main to choose:
1. **A two-object weapon model**: two head positions, two grip axes, and a chain between them whose slack
   is a derived number per frame. This is a generator change in `limb_spec.py`, not a block change, and it
   is the only option that keeps the reference's construction.
2. **Declare the family outside the haft derivation**: the twinblade row is derived as a two-object row by
   its own small spec, and the shared haft lines are dropped for it, as they must be for war_claws.
3. **Do not deliver a twinblade tier ladder until (1) or (2) exists.** The current rows describe a
   straight bar, so re-deriving them from a correct block without the model would produce prompts that
   contradict their own numbers.

## What the reference shows, read off the image

- **Two blades**, one composition: each a deep crescent kama blade, black, with a bright blue-white
  cutting edge along the inner curve and a small hooked spur at the back of the blade.
- **Glyph**: a small blue rune sits on the flat of each blade near its base.
- **Grips**: each blade carries its own short wrapped grip, dark cord over a violet-blue metallic core,
  ending in a pointed pommel and a spiked ball counterweight at the butt.
- **Chains**: long dark link chains run between the two weapons and loop across the composition. Each
  chain is attached at a weapon, never floating.
- **Colour**: black blades, blue-white edge glow, deep blue and violet accents in the grips and runes. No
  gold, no red, no white metal rim.
- **Atmosphere on the sheet**: a faint blue arcane circle and a dark backdrop. Not part of the weapon; it
  does not enter a frame.

## The block

Construction:

> two matched crescent kama blades joined by long chains: each blade a deep black crescent with a bright
> blue-white cutting edge along the inner curve, a hooked spur at the back and a small blue rune on the
> flat near its base; each blade on its own short cord-wrapped grip over a violet-blue core, with a
> pointed pommel and a spiked ball counterweight at the butt; dark link chains running between the two
> weapons and attached at each weapon

Colour and glow:

> Black blades with a blue-white cutting edge and blue runes; grips of dark cord over violet-blue metal;
> chains dark iron. There is no gold, no red, no white metal rim, no aura, no arcane circle, no
> background and no cast light.

Ornament vocabulary, allowed: crescent blade with a rear spur, blue rune on the blade flat, cord wrap,
spiked ball counterweight, link chain, pointed pommel.

Ornament vocabulary, forbidden: a straight blade, a central grip or shaft, a shared handle, gold fracture
lines or etching, red edges, a detached blade, a chain that rests beside the figure instead of running
between the weapons, a second chain pattern that reads as a ring.

Tier progression, on the `w_shadow_blade.jpg` model:

- **tier 1**: two plain black crescent blades, plain cord grips, one chain between them, a single rune on
  each blade, no counterweight spikes.
- **tier 2**: longer chain, spiked ball counterweights, a fuller rune on each blade, a hooked spur, denser
  cord wrap.
- **tier 3**: heavy crescent blades with deep spurs, twin rune bands, spiked counterweights with a violet
  core, doubled chain, restrained blue motes at the edges and no aura.

Identity test: two black crescent kama joined by a chain are this weapon; one straight double-ended bar is
not, and a single blade is not.

## What has to change in the manifest

- `class` "double-ended" and `construction`/`grip` as quoted above are replaced by the block.
- `hands`: the hands each hold a grip, but not a shared one. The line has to say "one short grip per
  blade, the chain between them", not "both hands on the central grip".
- Choreography lines that assume one rigid object: IDLE "one end forward and low", ATTACK_1 "one leading
  end", VICTORY "both ends and the central grip displayed", BLOCK "one end braced". Each becomes a
  chain-led action.
- Effects `twinblade_spin_trail`, `twinblade_end_trails` and `twinblade_special_burst` assume a rotating
  rigid object and need replacing.
- The grip and haft lines in the generated prompt are a second authority on the weapon and have to be
  derived from the block, or dropped where the family has no haft. See
  `NERO/docs/weapon_blocks/README.md`.

## Why gold on the armour is not a contradiction

Gold fracture veins are the armour's identity in this set: they are what makes a NERO suit read as NERO.
They are not the weapon's language, and a weapon's language comes from its own reference. So the armour
block may require gold veins and this block forbids them on the weapon. That is two different objects with
two different rules, not one fact stated twice.
