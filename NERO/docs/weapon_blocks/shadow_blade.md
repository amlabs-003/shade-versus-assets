# Weapon prompt block, Shadow Blade

Written from the region-by-region read of `w_shadow_blade.jpg` in `NERO/docs/REFERENCE_READS.md` (section
"shadow_blade, read region by region"), not from a description. Every count below traces to a line in that read; a count the read
marks UNSETTLED is marked UNMEASURED here. Crops and method: `shadow_blade_ref_hilts_crop.png` and `shadow_blade_ref_blades_crop.png` in this folder, 2x, read by eye.

## The block

Construction:

> one greatsword, one hand on the hilt with the free hand balancing: one long broad straight blade narrowing to a point at its end away from the guard, leaving the guard on the side opposite the hilt rod, charcoal-violet steel with a black central fuller and glowing red through the blade body, no teeth or serration, the fuller ending near that point in a small diamond shape; a broad shield-shaped openwork guard with side wings, black with violet-grey highlights, carrying on its hilt side two long horns sweeping along the hilt rod and curving inward over it, with a dense crest of shorter curved spikes between them, of varying length and unevenly spaced, a red cross-shaped burst at its centre; a long slender near-black textured hilt rod set in the guard on the side away from the blade and passing between the two horns, about a quarter of the sword's total length, ending in a small spiked finial

Colour and glow:

> Charcoal and black steel with violet-grey highlights, and red as the only glow: the red through the blade body, the red cross burst at the guard centre and thin red lines through the guard. No gold, no violet or purple light, no teal, no white metal rim, no aura, no background, no sketch doodles, arrows or handwriting.

Ornament vocabulary, allowed: broad straight blade, black central fuller, small diamond shape near the tip, shield-shaped openwork guard with side wings, two long horns on the hilt side of the guard, curving inward over the rod, with shorter spikes between, red cross burst at the guard centre, long slender textured hilt rod, small spiked finial.

Ornament vocabulary, forbidden: **gold fracture veins or gold etching anywhere on the weapon**, gold, violet or purple light, a short stub grip, a serrated or toothed blade, a curved blade, a second blade, sketch doodles and handwriting from the sheet.

Tier progression (same core construction at every tier; tiers raise material, finish and restrained effect
only, and the tier wording below is unmeasured: the reference shows one tier):

- **stage 1 (tier 1)**: the sword in dull charcoal with no red through the blade, thin red crosshair lines through the guard, the two horns, the short spikes between. This is what the reference shows for stage 1.
- **stage 2 (tier 2)**: the blade filled with translucent glowing red, a red openwork crown of pierced voids of irregular size on the hilt side of the guard, two tall inward-curving horns, a red cross burst at the guard centre. Shown in the reference.
- **stage 3 (tier 3)**: the crown wider, the two horns become two large wing blades sweeping outward from the guard at about 45 degrees, diagonal red streaks across the blade face, UNMEASURED how many. Shown in the reference.

Identity test: one broad straight greatsword with an openwork winged guard, two horns or wings on the hilt side of the guard, a long slender hilt rod with a spiked finial and a black fuller is this weapon; a short stubby grip is not, and a curved blade is not.

## Counts and where each comes from

- Horns, two long ones (stage 1 and 2), becoming two wing blades in stage 3: read, "Crown or socket".
- Short spikes between the horns in stage 1: **irregular, no count** (class ruling 2026-12-09). The reference
  shows a dense crest of many short curved spikes of clearly varying length, unevenly spaced. Described in the
  block; the count is withdrawn..
- Openwork voids in the crown: **irregular, no count** (class ruling 2026-12-09). The reference shows pierced
  voids of varying size and shape, not four equal ovals. The one central diamond at the guard centre is a
  single object and stays..
- Fuller diamond near the tip, one or two, UNSETTLED which.
- Hilt rod: one, long and slender, about a quarter of the sword's total length. The delivered master reads 0.13 bare and
  0.19 with the finial, and that difference is a stated deviation, see the last section of this file. Measured 155 px of 690 on stage 1,
  0.225, and 400 px of 1543 on draw 2, 0.26, so a quarter, 0.25, sits inside both. Read, "Haft". The old block said "a short dark grip"; the measured rod is long and the old wording was wrong. A one-hand grip on that rod is the manifest's own holding rule, not read off the picture, and is UNMEASURED.
- Diagonal red streaks in stage 3, UNSETTLED how many.

## Why gold on the armour is not a contradiction

Gold fracture veins are the armour's identity in this set: thin glowing cracks that make a NERO suit read as
NERO. They are not this weapon's language, and this weapon already has a glowing-crack language of its own,
in red. So the armour block requires gold veins and this block forbids them on the weapon, and both blocks
say so in those terms so nobody "fixes" one of them.

## Side: none, and the absence is the declaration

This family's master prompt carries no handedness sentence, and that is a declaration rather than a missing
clause: the blade mirrors onto itself about its own axis at a score of 0.969, so it has no side to declare and a mirrored drawing is the same drawing.

A lane reading the prompt should not treat the missing sentence as an omission to be repaired. Adding one
would put a side into the prompt that the gate cannot measure on a weapon-alone sheet, which is the failure
these sheets exist to catch. The field is stated as unmeasurable here rather than left empty and silent
about why.

## Wording change: "mirror-identical", not "symmetric"

The crown prohibition used to read "never a symmetric pair of crests" in the construction and "a symmetric pair of
crests" in the Never list. Both now read "mirror-identical pair of crests", in `NERO/tools/weapon_model.py` and in the
regenerated prompt.

This is a wording change, not a fix: the drawing instruction was never wrong. The reason is that this file now opens
with a section saying the absent side clause is a declaration because the blade mirrors onto itself about its own axis,
and a prohibition three paragraphs later that says "never a symmetric" is the one sentence here that could teach a lane
the opposite of the section above it. The word meant the crests must not be a matched pair; it read as a statement
about the weapon's own symmetry. "Mirror-identical" says the crest fact exactly and cannot be read as a claim about the
blade's axis.

## Wording change: the hilt's sentence, and a reference drawn point down

The construction's hilt sentence used to read "a long slender near-black textured hilt rod rising straight from the
top of the guard". It now reads "set in the guard on the side away from the blade ... ending in a small spiked
finial", in this block, in `NERO/tools/weapon_model.py` and in the regenerated prompt.

This is a wording change, not a fix, and the reason is an orientation the reference and the master do not share.
`w_shadow_blade.jpg` draws its three tiers **point down**: hilt rod at the top with the crown's horns curving up
around it, the blade below. The master in the family slot is the other way up, blade up and hilt rod down, like the
doom_axe, soul_reaper and void_spear masters, and main took that as the library's convention on 2026-12-09: the
library is a set of assets that sit on a figure, and one member inverted against its own reference is the worse
outcome than a block sentence that reads backwards.

The sentence describes the guard's two sides rather than a top and a bottom, and that is deliberate: the same sentence
sits in the 80 frame prompts, where the sword is held at every angle, and "the side away from the blade" is true of a
held sword in any pose while "running down from the bottom of the guard" is true only of the upright master.

The delivered sheet was drawn from the previous text, prompt sha1 `65958a93`, and the read in `MASTER_READS.md` cites
that sha1, so the sheet's provenance is unchanged by this edit.

The master prompt's composition sentence used to say the weapon is "composed the way its reference sheet is
composed", which for this family pulls toward the point-down arrangement. `build_master_prompts.py` now carries a POSE
entry for shadow_blade that composes it point up, and the generic sentence no longer names the reference sheet at all,
so no family is pulled toward its reference's orientation by default. The same sentence stopped asking for "its
flame", which four of the eight families do not have: `FLAME` lists the three that do.

**The crown was on the wrong side of the guard on the first sheet, and the third sheet fixed it.** On draw 1 the crown
sat on the **blade** side, the blade rising between the two horns and the rod hanging clean below the guard, where the
reference puts the crown on the **hilt** side with the rod passing between the horns. The block's horn sentence still
described the reference's arrangement, and it was left as written rather than moved to follow the drawing: which side the
crown belongs on is a structural question, not a decorative count that follows the sheet, so it was main's to rule.

Main ruled redraw, once, on 2026-12-09 at 4:47 pm: a master defines the family and this block generates eighty frame
prompts and five effects, so a sheet the block contradicts would have every prompt fighting the drawing for good. A
stated deviation is available when the sheet is the only place the difference lives; a difference that reaches the
generated prompts is a redraw. The sentence was then written as geometry rather than as a direction on the page, the
horns rise from the guard on the hilt side and the hilt rod passes between them and the blade leaves on the opposite
side, and draw 3 carries exactly that. The delivered master is the first sheet of this family where the block, the
model, the prompts and the drawing all say the same thing about the guard.

## Wording change: the blade's point, the fuller's diamond, and the rod's length

The construction now says the blade narrows to a point at its end away from the guard and that the fuller ends near
that point in a small diamond. Both were in this block already, worded as "tapering to a fine point" and "the fuller
ending near the tip in a small diamond shape", and neither was in `NERO/tools/weapon_model.py`, so the generated prompt
never asked for either: it contained no "taper" at all. Draw 2 delivered what it was asked for and came back with a
flat-topped rectangle, a blade 118 px wide at its top edge and widening to 144 px at the guard, where draw 1 had tapered
to 4 px of ink in its top row.

This is the one direction of defect that hides itself: a missing clause does not produce a broken sheet, it produces a
confident one. The wording now names the end of the blade against the guard rather than against the page, so it stays
true in a held pose.

The rod's proportion changed in the same pass, from "about a fifth" to "about a quarter". The reference measures 0.225
(155 px of 690 on stage 1), draw 2 measured 0.26 (400 px of 1543), and a quarter sits inside both, so the number the
prompt carries is one the sheet can hit rather than one only the reference could.

The delivered master does not hit it: see the deviation section below. The number stays a quarter, because a quarter is
what the reference supports and a wording change does not move a drawing.

The same class was checked across the other seven families on 2026-12-09, by comparing each block's construction quote
against that family's finish text for the parts a sheet can lose: point, taper, tip, finial, spike, barb, tongue, notch,
hook, diamond, gem, cord, ribbon, chain, cluster, pendant, fuller, window, collar, ferrule, pommel, grip, guard, blade,
haft, hilt. Two passes ran that sweep and they found different halves of it.

The lane's pass found twin_fangs' lost blade point and its small flame tongues off the edge and the tip, and restored
them in the model, the block and the frame prompt. The foundation pass, run against the same word list, found four more:
twin_fangs' beast head carried "a small crest" in the block and the model never asked for it; war_claws' gauntlet had no
arm stated, so the prompt could not say which arm it is worn on, and its claw row did not say which fingers the three
long claws leave; and war_hammer's second flared flange, which turned out to be a stated deviation rather than a lost
part, ruled on the same afternoon. All four were in `weapon_model` and are in the rebuilt prompts.

What the sweep leaves open is recorded rather than changed. twinblade's model names neither the blade's point nor the
pointed pommel its block carries, and its model text is a deliberate compression whose delivered master reads as the
block describes. soul_reaper's "thin backward-swept barbs" are specified in the model as five measured teeth, which is
the class ruling of 2026-12-09 and not a loss, and the disagreement between the two is main's to settle. doom_axe and
void_spear lost nothing.

The class itself, why it hides, and the word list the sweep runs against are in `NERO/docs/MASTER_METHOD.md`, "The class
behind most redraws: a part the block states and the prompt never asks for". Main's count of it, 2026-12-09: the four
drawings that took two or three tries are the four whose blocks had a sentence the prompt did not carry.

## Stated deviation on the delivered master: the rod is short of a quarter

The block asks for a hilt rod of about a quarter of the sword's length. On the delivered master (`NERO/raws/shadow_blade/
MASTER/paste_a7e5cf47/`) the bare rod below the crest runs 130 px of the object's 975, **0.13**, and the rod plus the
spiked finial 193 px, **0.19**. Draw 2 read 0.09 and 0.18 by the same two measures, so the drawing did not move when the
number in the text did.

Main ruled on 2026-12-09 at 4:57 pm that the rod stays as a stated deviation: a wording change does not move the
drawing, and the rod was not what the third draw was for. So nothing in the text changed for it. The block and
`weapon_model` still ask for about a quarter, because a quarter is what the reference measures, 0.225, and the record
carries the difference in the same voice as the void_spear blooms and the war_hammer flange.

**The ground is not white, and prep is what makes that not matter.** The raw's corners read (248,248,248) with a faint
texture across the sheet, where draws 1 and 2 came back on plain white, and it is the first non-white ground in this
family. It arrived with 409 stray components against draw 1's 18 and draw 2's 11. None of it reached the delivered frame:
measured there, 0 pixels above alpha 24 sit outside the subject box, the resize took 409 components to 30, and the clean
path whitened the last four, all of them in the finial's shadow. Recorded because a later sheet in this family cannot
assume the ground comes back white, and because a ground that keys cleanly is a fact about prep rather than about the
drawing.
