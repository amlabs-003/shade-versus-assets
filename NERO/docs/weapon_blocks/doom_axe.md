# Weapon prompt block, Doom Axe

Written from the region-by-region read of `w_doom_axe.jpg` in `NERO/docs/REFERENCE_READS.md` (section
"doom_axe, read region by region"), not from a description. Every count below traces to a line in that read; a count the read
marks UNSETTLED is marked UNMEASURED here. Crops and method: `doom_axe_ref_head_crop.png` and `doom_axe_ref_haft_crop.png` in this folder, 1.6x and 1.3x, read by eye.

## The block

Construction:

> one two-handed crescent axe: a very large deep blue crescent filled with pale blue scrollwork, opening to the right, its outer convex edge a glowing cream-white-cyan band running the whole outer arc from the head's lower tip round the top to where the edge meets the winged head, and a single continuous sheet of teal-cyan flame standing off that band along the same arc, touching it and reaching out about half the head's height beyond it, the upper tip running out into a long flame; the crescent set in a winged gothic dark blue head with one three-lobed cut-out on the blade side, one arched keyhole notch below the centre, and on the right a pointed back wing carrying a pedestal with one skull and one spiked finial on top, the back wing with one continuous plume of teal flame curling off it and staying attached to the wing, with no free-floating wisp anywhere off the weapon; below the head a spiked collar boss holding a second skull; a long thin plain dark blue-black shaft with a section of spiral wire wrap and ribbed rings in its lower half; a dark winged cap at the butt holding one diamond-shaped bright cyan gem pointing down like an arrowhead

Colour and glow:

> The weapon is deep blue and teal-cyan: the blue crescent with pale scrollwork, the pale cream-white-cyan edge band, teal-cyan flame off the outer edge and off the right wing, and the bright cyan butt gem. No gold, no red, no violet, no white metal rim, no aura, no background, no sky, no architecture and no cast light beyond the weapon's own flame.

Ornament vocabulary, allowed: crescent with scrollwork, glowing outer edge band, flame tongues, winged head, three-lobed cut-out, keyhole notch, back wing with its own flame, skull on a pedestal with a spiked finial, second skull in a spiked collar boss, spiral wire wrap, ribbed rings, winged butt cap with a diamond cyan gem.

Ornament vocabulary, forbidden: **gold fracture veins or gold etching anywhere on the weapon**, red or violet glow, a double-bit head, a second blade, a plain undecorated head, a spiked ball pommel, chains, ribbons, a plain iron head.

Tier progression (same core construction at every tier; tiers raise material, finish and restrained effect
only, and the tier wording below is unmeasured: the reference shows one tier):

- **tier 1**: the same axe with less flame and plainer scrollwork. UNMEASURED.
- **tier 2**: the same axe with fuller flame and clear skulls. UNMEASURED.
- **tier 3**: the same axe with full flame on the edge and the right wing. UNMEASURED.

Identity test: one very large crescent axe in a winged gothic head with two skulls and teal flame off the outer edge and the right wing is this weapon; a double-bit axe is not, and a plain axe head is not.

## Counts and where each comes from

- Skulls, two: one on the right-wing pedestal under a spiked finial, one in the collar boss under the head. Read, "Crown or socket" and "Haft". The old block put the first skull on the collar; the read puts it on the right wing.
- Cut-outs, one three-lobed on the blade side and one arched keyhole notch below the centre: read, "Crown or socket".
- Spiked finial, one, on top of the pedestal skull: read, "Crown or socket".
- Flame tongues on the outer edge, about eight to ten, UNSETTLED; the right-wing flame and the long flame from the upper tip: read, "Spine or edge" and "Crown or socket". The right-wing flame is new; the old block did not record it.
- Spiral wire wrap with ribbed rings, lower half of the shaft: read, "Haft". Its length is UNMEASURED.
- Butt: a winged dark cap with one cyan diamond gem pointing down like an arrowhead: read, "Ferrule or butt". The old block said "faceted butt cap"; the wings are new.

## Why gold on the armour is not a contradiction

Gold fracture veins are the armour's identity in this set: thin glowing cracks that make a NERO suit read as
NERO. They are not this weapon's language, which is blue and teal. So the armour block requires gold veins
and this block forbids them on the weapon, and both blocks say so in those terms so nobody "fixes" one of
them.

## Where the edge band and the flame are, measured on the reference

Read 2026-12-09 on `NERO/reference/weapons/w_doom_axe.jpg` (736x1308), because the block names the band and the
flame and the master carries neither, and a prompt written from "outer convex edge" is a sentence with no place in
it. Coordinates are source px. Crops: `qa_doomaxe_head_2x.png` and `qa_doomaxe_band_3x.png`.

**The band is the blade's own outer edge, and it runs the whole outer arc.** Measured as the pale cream-white family
(value above 0.86, saturation below 0.30): 11,426 px, bbox x 140-447 by y 161-633, centroid (236,335), and 18 px
thick at its widest. Its extremes are the places a prompt can name: the head's lower tip at (260,633), the leftmost
point of the arc at (140,409), the top of the arc at (356,161), and the top right at (447,184) where the blade's edge
meets the winged head. So the edge is a band about 18 px wide running that whole outer arc, not a highlight at one
point.

**The flame is one connected mass attached to that band, not a set of tongues.** Measured as the teal-cyan family
(saturation above 0.5, hue 140-185, value above 0.5): the largest component is 22,426 px, spans x 105-681 by
y 71-468, touches the band at 2 px, and its farthest tip is at (681,290), 256 px out from the band. Because it is
one connected shape at this threshold, the count of tongues is not measurable, so the block's "about eight to ten"
stays a read and does not become a requirement, the same way the war_claws horn count did.

**There is a second flame, and it is not on the outer edge.** A plume at x 511-623 by y 475-671 has its nearest
point 267 px from the band: it rises beside the socket and the haft, which is the block's "back wing with its own
teal flame curling off it". Two smaller wisps sit further down the haft, at x 266-319 by y 822-907 and x 300-401 by
y 908-1004.

What this says about the sentence the master dropped: the block named the edge and never said the band runs the whole
outer arc, how wide it is, or that the flame touches it. Those three are the numbers above, and they are what a
prompt needs if the feature is to be drawn rather than described.

## Which side of the haft the blade lies on, measured

Ruled 2026-12-09, after a draw came back as the reference mirrored and the handedness check passed it. The block
line "opening to the right" is a true statement about the reference and it was read as "the cutting edge faces
right", which is its opposite: a crescent that opens to the right carries its mass and its cutting edge on the
left of the haft. Measured on `w_doom_axe.jpg` (736x1308), image terms:

- The band's outer extreme is x 135 at y 409. The haft runs x 412 at y 560, 364 at y 700, 340 at y 800,
  317 at y 900, 297 at y 980, which puts it at about 428 at y 409. So the outer extreme is **293 px left** of the
  haft at its own height, and the band's centroid (236.8, 335.7) is **207 px left**.
- The crescent's tips are at (420,170) and (262,635) with the bulge to x 135, so it **opens right**.
- The pedestal skull sits at x 478-562, **right** of the haft.

Mass and cutting edge left, opening right, back wing and skull right. The declaration in `weapon_model.py` now reads
`"left"`, and the prompt sentence states it as a fact about the weapon rather than as a consequence of the opening.

## Known gap: the master does not carry the edge band

The block asks for a broad glowing cream-white-cyan band along the outer convex edge with teal-cyan flame
tongues standing off it, and the family's master has neither: the head is dark steel with one short pale
highlight, the largest pale run 53 px long and desaturated. The handedness test refuses on it for that
reason, which is the feature's absence showing up as a measurement and not a threshold to move. Recorded
with the crop and the numbers in `NERO/docs/MASTER_READS.md`, "Known gaps against a family".


## The minimum head size, derived from the band requirement

The band requirement says the glowing edge band runs the whole outer arc of the head. The band measure asks
that arc to run 19 percent of the frame height, 194 px on a 1024 sheet. If the band runs the head's whole
outer arc then the head's own extent cannot be smaller than the band's, so:

> the weapon's head must run at least 19 percent of the frame height, 194 px on a 1024 sheet.

That is not a second requirement with its own number: it is the band requirement read as a size, and it is
what refuses a master on composition with one number instead of failing three measures for three
different-looking reasons.

## master_doom_axe.png is withdrawn as a weapon master, 2026-12-09

Withdrawn at main's ruling, not deleted and not hidden. The three numbers that did it:

1. **The band runs 11 px, 1 percent of the frame height, against a floor of 19 percent (194 px).** Station:
   the largest pale component, 19 px, x 502-513 y 350-351, 2 px thick.
2. **The whole head is 199 px on a 1024 frame**, which is 19 percent of the frame and one pixel under the
   200 px floor the chord measure needs. The band cannot be 194 px inside a 199 px head, so the sheet fails
   the composition before any measure can read it.
3. **The head is the reference mirrored.** The reference's band centroid is 209 px left of its haft at the
   band's own height (fit x = -0.1056y + 481.7 over 36 strict rows); the master's flat steel face sits 70 to
   85 px right of its haft with the pointed back wing on the left, and the reference's back wing is on the
   right. The accepted declaration is left. Crops: the audit pair sent to main, 2026-12-09.

What this sheet is instead: a character portrait that contains the weapon. When this was written the accepted
soul_reaper master was also a full figure holding its weapon, so a figure in a weapon master was normal; the
difference was scale. That has since been superseded: soul_reaper's master is now a weapon-alone sheet
(`docs/MASTER_READS.md`, "Weapon-alone master: soul_reaper"), and the figure portrait it replaced is kept in the
tree as `master_soul_reaper_figure_2026-12-09.png`.
There the blade runs most of the right half and the weapon is the subject; here the head is a fifth of the
frame with the figure as the subject. A weapon master at this size cannot carry a band at 19 percent.

The file is renamed in place, `NERO/weapons/doom_axe/withdrawn_master_doom_axe.png`, so it is not deleted and
not hidden and the family's master glob no longer picks it up; gated directly it still fails on both numbers
above. `manifests/stance_manifest.json` and `manifests/prompt_provenance_2026-12-09.json` still name the old
path because they record what was measured and when, and history is not rewritten.

The family's master is whatever the draw lane lands next. It will carry a pale band because the block asks
for one, so the pale-band chord reads it and the steel mask in `handedness_check.steel_mask` has nothing to
do. That mask stays in the tree, validated and unused, with its numbers in its docstring.

## What a master of this weapon is

A weapon master is the weapon alone on a clean white ground, composed the way `w_doom_axe.jpg` is composed: the
axe centred, the whole head and the whole haft and the flame inside the frame with clear margin, and no figure, no
hands, no arm holding it. Ruled 2026-12-09 for every family, after four doom_axe draws failed four different ways
and every one of them was where the weapon met the body.

The master is drawn from its own prompt, `NERO/prompts/masters/master_doom_axe.txt`, written by
`build_master_prompts.py` from this same block: the weapon's own clauses only, no grip sentence, no hands, no arm,
and a canvas clause written for one object. The showcase prompts keep their figure, because a showcase frame is a
figure holding the weapon; what went wrong was one prompt doing both jobs.

A prompt that asks for a figure for this master is a prompt error, not a judgement call. The gameplay frames carry
the figure and are judged against this master for the weapon, which is the only sheet where the weapon is the
subject.
