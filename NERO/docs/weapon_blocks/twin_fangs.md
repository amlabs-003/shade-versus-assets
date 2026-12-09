# Weapon prompt block, Twin Fangs

Written from `NERO/reference/weapons/w_twin_fangs.jpg`, which `NERO/reference/README.md` names as the
authority for construction, plate shapes, glow colour and ornament.

Status: draft for main's review. Not wired into `NERO/tools/nero_data.py` yet.

## What the reference shows, read off the image

- **Two matched daggers**, mirrored, one for each hand. Not one object.
- **Blades**: single-edged with a deep belly curve and a hooked tip, and they are **fire**: white-hot at the
  core, with an orange flame edge and flames licking off the spine and the tip.
- **Fittings**: ornate bright **gold** filigree over the grip and the guard: scrollwork, vine-like curls, a
  flared guard sweeping up beside the blade base with a small rear spur, and a **beast head** at the top end of the handle.
- **Gem**: a large round **deep blue** cabochon set in a round gold boss at the pommel of each dagger.
- **Blade base**: gold scrollwork creeps a short way onto the blade from the bolster.
- **Colour**: molten white-orange-yellow blade, warm bright gold fittings, deep blue gem. There is no red,
  no violet, no teal, no dark steel and no white metal.
- **Atmosphere on the sheet**: a neutral grey backdrop and the flames' own glow. The backdrop does not enter
  a frame; the flames are the blade, so they stay.

## The block

Construction:

> two matched single-edged daggers, mirrored: each blade deep-bellied with a hooked tip, single-edged, and
> burning as a flame blade, white-hot at the core with an orange flame edge and flames licking off the
> spine and the tip; each handle in gilt scrollwork over the grip with a beast head at the top end, a flared
> gold guard sweeping up beside the blade base with a small rear spur; a large round deep blue cabochon set
> in a round gold boss at the pommel of each dagger; a short run of gold scrollwork creeping from the
> bolster onto the blade base

Colour and glow:

> The blades are fire: white-hot core, orange flame edge, flames off the spine and the tip. The fittings
> are warm bright gilt. The gem is deep blue. There is no red, no violet, no teal, no dark steel,
> no white metal rim, no aura, no background and no cast light beyond the blades' own flame.

Ornament vocabulary, allowed: gilt scrollwork over the grip, a beast head at the top end of the handle,
flared guard with a rear spur, deep blue cabochon in a round gold boss at the pommel, white-hot core with an
orange flame edge, flame along the spine and tip, scrollwork on the blade base.

Ornament vocabulary, forbidden: **gold fracture veins or glowing cracks on the blade** (that is the armour's
language, not this weapon's; the gold here is filigree metal, not a glowing vein), red or violet light, a
second gem colour, wrapped cord or leather grips, a round plain pommel, a straight blade, a third blade, a
chain.

Tier progression, on the `w_shadow_blade.jpg` model (same core construction, growing mass and detail,
restrained effect escalation):

- **tier 1**: two mirrored flame daggers, plain gilt fittings with a few scrolls, one blue cabochon in a
  round boss each, a short orange flame edge, a simple beast head at the top end.
- **tier 2**: fuller scrollwork over grip and guard, a defined beast head, flame licking off the spine, the
  rear spur on the guard.
- **tier 3**: dense scrollwork with vine curls, a beast head with an open jaw, flame along the spine and
  past the tip, the cabochon in a clawed gold boss, restrained embers at the tip and no aura.

Identity test: two mirrored flame daggers with gilt scrollwork, a beast head and a blue cabochon are this
weapon;
a pair of dark steel daggers with plain grips is not, and one dagger is not.

## What has to change in the manifest

- `construction` says "curved single-edged blades, short wrapped grips, small round pommels". The grips are
  ornate gold filigree, not wrapped, and the pommels are dragon heads, not round. Replace from the block.
- Tier summaries name "matte dark steel, plain grips" and later gold fracture lines and a violet joint
  light. All three are the wrong palette: the blade is fire and the fittings are gold filigree, and the
  violet light is not on the reference at all.
- `effects` carry `twin_fangs_left_trail`, `right_trail` and `cross_slash`, which are pair-shaped but
  correct for this family, since it really is a pair. No change needed there.

## Why gold on the armour is not a contradiction, and why "no gold" is not the whole rule here

Gold fracture veins are the armour's identity in this set: thin glowing cracks that make a NERO suit read as
NERO. That is not this weapon's gold. This weapon's gold is filigree metal: solid, warm, ornamental, not
glowing and not cracked. So the armour block requires glowing gold veins and this block forbids them on the
blade, while allowing gold filigree fittings, which the reference plainly shows. A blanket "no gold on the
weapon" would delete this family's actual ornament, so the negative sentence has to name the veins and not
the metal.
