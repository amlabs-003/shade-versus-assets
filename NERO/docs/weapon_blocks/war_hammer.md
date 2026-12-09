# Weapon prompt block, War Hammer

Written from `NERO/reference/weapons/w_war_hammer.jpg`, which `NERO/reference/README.md` names as the
authority for construction, plate shapes, glow colour and ornament.

Status: draft for main's review. Not wired into `NERO/tools/nero_data.py` yet.

## What the reference shows, read off the image

- **Head**: one massive blocky head in dark plum-charcoal metal. On one side a **large blunt octagonal
  striking face** with a red rim; on the other a **cluster of dark spikes** forming a crown on the poll end;
  on the cheek, **outward-flaring plated flanges** carrying their own spikes. The three are joined by an
  ornate centre block.
- **Centre**: a **glowing red core** behind dark filigree in the middle of the head, with a snarling beast
  or face motif worked into the metal around it. It is the brightest point of the weapon.
- **Cracks**: red glowing fissures run across the head's plates and around the striking face.
- **Haft**: thick, with a **crimson cord-wrapped grip section** at the middle, dark metal collars above and
  below it, and a lower shaft in a dark diamond-pattern wrap.
- **Butt**: a faceted dark metal pommel carrying **short dark spikes**.
- **Colour**: dark plum and charcoal metal, crimson wrap, red glow in the cracks and the core. There is no
  gold, no violet, no teal and no white metal rim.
- **Atmosphere on the sheet**: a white backdrop and red splinter shards flying around the head. The shards
  are effect, not weapon; neither enters a frame.

## The block

Construction:

> one heavy two-handed hammer: a massive blocky head in dark plum-charcoal metal, a large blunt octagonal
> striking face on one side with a red rim, a cluster of dark spikes forming a crown on the poll end, and
> outward-flaring plated flanges on the cheek carrying their own spikes; an ornate centre block between them
> with a snarling beast motif worked into the metal and a red core behind filigree; a thick haft with a
> crimson cord-wrapped grip section at its middle, dark metal collars above and below, and a lower shaft in
> a dark diamond-pattern wrap; a faceted dark metal pommel with short dark spikes at the butt

Colour and glow:

> Dark plum and charcoal metal, a crimson cord wrap, and **red** as the only glow: red fissures across the
> head's plates and a red core burning behind the filigree in the centre of the head. There is no gold, no
> violet, no teal, no white metal rim, no aura, no background, no flying shards and no cast light.

Ornament vocabulary, allowed: octagonal striking face with a red rim, spiked crown on the poll,
outward-flaring plated cheek flanges carrying spikes, ornate centre block, beast motif in the head, red core
behind filigree, red fissures in the plates, crimson cord wrap, metal collars, diamond-pattern lower wrap,
spiked faceted pommel.

All three head nouns are named on purpose. The face and the poll are what a drawing keys on, and the cheek
flanges are what make the head wide and asymmetric rather than a lump; a block that names only one angle of
this head draws a slab.

Ornament vocabulary, forbidden: **gold fracture veins or gold etching anywhere on the weapon**, violet or
teal light, a second glow colour besides red, a smooth undecorated head, a plain cylindrical pommel, chains,
ribbons, a second striking face.

Tier progression, on the `w_shadow_blade.jpg` model (same core construction, growing mass and detail,
restrained effect escalation):

- **tier 1**: the same hammer: plain dark head with a blunt face and a few poll spikes, a plain dark haft
  with one collar, a plain faceted pommel, no glow.
- **tier 2**: the beast motif in the centre block, a dim red core, red fissures starting across the head, a
  crimson cord wrap, collars above and below, spiked pommel.
- **tier 3**: a dense spiked crown on the poll, a bright red core behind the filigree, red fissures over the
  whole head, a crimson wrap and a diamond-pattern lower shaft, restrained red embers at the face and no
  aura.

Identity test: one heavy hammer with a blocky head, a blunt octagonal face, a spiked poll and a red core is
this weapon; a slab with no face and no poll is not, and a maul with two faces is not.

## What has to change in the manifest

- `construction` says "massive rectangular head with a blunt face and a short reverse spike, thick dark haft
  with two wrapped grip sections". The reverse is a **cluster** of spikes, not one spike; the head carries a
  beast motif and a red core; the haft has one crimson wrap plus a diamond-pattern lower section, not two
  grip wraps; and the butt has a spiked pommel. Replace from the block.
- Tier summaries name "plain iron head with chipped edges" and later gold and violet. The head is plum
  charcoal with red fissures, and there is no gold and no violet on it.
- `class`, `hands` and `reach_px` are right: heavy bludgeon, two hands, 560.

## Why gold on the armour is not a contradiction

Gold fracture veins are the armour's identity in this set: thin glowing cracks that make a NERO suit read as
NERO. They are not this weapon's language, which is red on plum charcoal. So the armour block requires gold
veins and this block forbids them on the weapon, and both blocks say so in those terms so nobody "fixes" one
of them.
