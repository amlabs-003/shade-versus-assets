# Weapon prompt block, War Hammer

Written from the region-by-region read of `w_war_hammer.jpg` in `NERO/docs/REFERENCE_READS.md` (section
"war_hammer, read region by region"), not from a description. Every count below traces to a line in that read; a count the read
marks UNSETTLED is marked UNMEASURED here. Crops and method: `war_hammer_ref_head_crop.png` and `war_hammer_ref_haft_crop.png` in this folder, 2.4x, read by eye.

## The block

Construction:

> one heavy two-handed hammer: a dark plum-charcoal head lying across the top of the haft, its long axis at right angles to the haft, the haft meeting the head at the centre block, and the cap and the striking plate pointing to opposite sides with both of them horizontal, with a red rim light on every edge, in three zones: at the outer end a stacked angular armoured cap carrying four spikes (one large up and out, two small close together on top, one pointing outward at the lower end); in the centre a carved block of dark relief faces and filigree over a glowing red-orange panel, with one small spike on top; at the other end a large flat striking plate with a curved flange standing behind it, its outer edge cut into visible notches rather than drawn as surface lines, its lower lobe flaring a little at the bottom edge and then ending, and a large cone spike projecting from the end of the face. The haft: a wide flared disc collar at the head, a short dark band set with one red rectangular gem, a ring collar, one crimson cord-wrapped grip, a flared disc collar below it, a lower shaft in a dark diamond lattice with thin red lines, a ring collar and a faceted conical block, and a faceted pommel carrying small spikes and one large arrowhead point at the very end

Colour and glow:

> Dark plum and charcoal metal, a crimson cord wrap, and red as the only glow: the red-orange panel in the centre of the head, the red rim light on every edge of the head and the red-lit cone spike. No gold, no violet, no teal, no white metal rim, no aura, no background, no flying red splinters and no cast light.

Ornament vocabulary, allowed: cap spikes, carved relief centre block, red-orange panel, flat striking plate, notched flange, cone spike from the face, disc collars, ring collars, red rectangular gem, crimson cord grip, diamond lattice shaft with thin red lines, faceted spiked pommel with an arrowhead point.

Ornament vocabulary, forbidden: **gold fracture veins or gold etching anywhere on the weapon**, violet or teal light, a second glow colour besides red, a smooth undecorated head, a plain cylindrical pommel, chains, ribbons, a second striking plate, flying red splinters as part of the weapon.

Tier progression (same core construction at every tier; tiers raise material, finish and restrained effect
only, and the tier wording below is unmeasured: the reference shows one tier):

- **tier 1**: the same hammer in plainer metal, the same three zones and haft parts, a dim red panel. UNMEASURED.
- **tier 2**: the same hammer with the relief faces clear in the centre block and a brighter panel. UNMEASURED.
- **tier 3**: the same hammer with the full red panel and rim light. UNMEASURED.

Identity test: one heavy hammer whose head lies across the top of the haft, cap at one end, flat striking plate at the other and a red-glowing centre between them, is this weapon; a slab with no flanges is not, a two-faced maul is not, and a head stacked in a column above the plate, with the haft leaving from under the plate, is not.

## Counts and where each comes from

- Cap spikes, four: read, "Crown or socket". Four is what I could see; the far side is hidden, so more than four is possible. UNMEASURED beyond four.
- Centre block spike, one: read, "Crown or socket".
- Haft elements, in order, seven: read, "Haft, top to bottom". Five to six disc, ring and cone collar elements, UNSETTLED because two overlap near the head.
- Red rectangular gem, one, on the band under the head collar: read, "Pendants".
- Grip, one crimson cord section: read, "Haft".
- Pommel spikes, about three on the upper left and two on the right, UNSETTLED; one large arrowhead point: read, "Ferrule or butt".
- Not in the read and removed from the old block: "octagonal striking face" (the plate is a flat blunt plate, the octagon was a guess), "cluster of spikes crowning the poll" (the spikes are on a cap at the other end, four, not a cluster on the poll) and "snarling beast motif" (the centre carries dark relief faces, not a measured beast).

## Why gold on the armour is not a contradiction

Gold fracture veins are the armour's identity in this set: thin glowing cracks that make a NERO suit read as
NERO. They are not this weapon's language, which is red on plum charcoal. So the armour block requires gold
veins and this block forbids them on the weapon, and both blocks say so in those terms so nobody "fixes" one
of them.

## Side: none, and the absence is the declaration

This family's master prompt carries no handedness sentence, and that is a declaration rather than a missing
clause: the head is symmetric about the body's own axis, so a mirrored drawing of it is the same drawing and the sheet cannot state a side.

A lane reading the prompt should not treat the missing sentence as an omission to be repaired. Adding one
would put a side into the prompt that the gate cannot measure on a weapon-alone sheet, which is the failure
these sheets exist to catch. The field is stated as unmeasurable here rather than left empty and silent
about why.

## Wording change: the head lies across the haft, and the notches are cut into the edge

Two sentences in the construction now say what the reference read has said since it was written, and what the first
draw missed.

The first names the arrangement geometrically: the head's long axis at right angles to the haft, the haft meeting the
head at the centre block, and the cap and the striking plate pointing to opposite sides with both of them horizontal.
The old first sentence said the head "lying across the top of the haft" and left the geometry to be inferred from three
zones listed in order. Draw 1 (`NERO/raws/war_hammer/MASTER/paste_e9ce87b4/`, read in `MASTER_READS.md`) inferred a
column instead: cap y 16-350, centre block y 350-500, plate y 650-800, the haft leaving from under the plate, and the
head's own box 784 tall by 479 wide. That reads as a tower mace, so the identity test now names the stacked head as a
fail, where before it passed one because every part was present somewhere.

The second says the flange behind the plate has notches cut into its outer edge rather than drawn as surface lines.
Draw 1's flanges came back smooth at 2x, and that is recorded in its read rather than folded in here silently.

Neither is a fix to the reference read: it says "one heavy head lying across the top" and "a curved flared flange
standing behind it (notched on its outer edge)". Both are wording changes that put a sentence a lane can act on where
the old wording left an inference, and both went into `NERO/tools/weapon_model.py` and the regenerated prompt in the
same pass, so the block and the prompt say the same thing.

## Stated deviation on the delivered master: one flange, not two

The block listed "a second flared flange below it" under the striking plate. The delivered master
(`NERO/raws/war_hammer/MASTER/paste_ac123a23/`) has one flange: the plate's lower lobe flares a little at its bottom
edge and then ends, and there is no second flange standing below the plate as a distinct element. Everything else in
the head is present, and the read of the sheet records the absence rather than passing over it.

Main ruled on 2026-12-09 that this is a stated deviation and the block follows the sheet, in the same voice as the
void_spear blooms: the plate does flare and end, the object reads as the reference's crosswise hammer, and a redraw
would buy a flange at the risk of the arrangement, the notching and the crimson cord that all arrived on this sheet.
So the construction above now describes the flare and the ending instead of a second flange, `weapon_model` carries the
same words, and the 80 frame prompts were rebuilt from them.

The one thing this is not: a licence to drop parts the sheet failed to draw. The flange is a piece of the plate's own
silhouette, and the sheet has that silhouette; the difference is whether the flare is a second element or the plate's
own lower edge. A part that is simply absent from the drawing is a redraw, which is the rule the shadow_blade crown
was held to the same afternoon.

