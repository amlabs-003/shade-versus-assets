# Weapon prompt block, War Claws

Written from the region-by-region read of `w_war_claws.jpg` in `NERO/docs/REFERENCE_READS.md` (section
"war_claws, read region by region"), not from a description. Every count below traces to a line in that read; a count the read
marks UNSETTLED is marked UNMEASURED here. Crops and method: `war_claws_ref_claws_crop.png` (source box 150,900 to 560,1196, 2.5x) and `war_claws_ref_elbow_crop.png` (source box 150,0 to 580,420, 2x) in this folder, read by eye.

## The block

Construction:

> one armoured forearm gauntlet, elbow to a closed knuckled hand, worn on the arm at the right of the image: dark navy-black plate with a cobalt-blue scale texture, crossed by long angular hexagonal outlines of glowing cyan seam with thin branching cracks running off them down the forearm; two curved horns at the elbow end, a tall one at the upper right curving up and inward and a smaller one at the upper left, both with glowing cyan edges; and at the fingertips four claws of glowing cyan-white crystal, three long ones sweeping down from the left and middle fingers at different lengths and one hooked claw on the right curving up and inward like a thumb

Colour and glow:

> Deep cobalt and near-black navy plate, cyan to teal glow in the seams, the horn edges and the claw crystal. The blue of the scale texture is surface colour, not glow. No gold, no red, no violet, no white metal rim, no aura, no smoke and no background.

Ornament vocabulary, allowed: cobalt scale plate, long angular hexagonal seam outlines with branching cracks, two curved elbow horns with lit edges, four crystal claws with one hooked like a thumb.

Ornament vocabulary, forbidden: **gold fracture veins or gold etching anywhere on the weapon**, a pincer of two claws, a row of three straight spikes, a wrist strap or buckle, a second matching gauntlet, a haft or handle of any kind, ink smoke or ground shadow from the sheet.

Tier progression (same core construction at every tier; tiers raise material, finish and restrained effect
only, and the tier wording below is unmeasured: the reference shows one tier):

- **tier 1**: the same gauntlet with the seams dim and the claws shorter. UNMEASURED: the reference shows one tier.
- **tier 2**: the same gauntlet with the seams lit. UNMEASURED.
- **tier 3**: the same gauntlet with the claws fully lit crystal. UNMEASURED.

Identity test: one forearm gauntlet with two elbow horns and four crystal claws, one of them hooked like a thumb, is this weapon; a pair of gauntlets is not, a two-claw pincer is not, and a row of three straight spikes is not.

## Counts and where each comes from

- Gauntlets: one, on the arm at the right of the image only: read, "Blade or head", and the ruling kept below.
- Horns at the elbow end: two, one taller at the upper right, one smaller at the upper left: read, "Crown or socket".
- Claws at the fingertips: four, three sweeping down at different lengths plus one hooked claw: read, "Ferrule or butt". The left cluster overlaps, so the three there are counted by their tips and that count is UNSETTLED. The old block called this a pincer of two claws; that was wrong.
- Seam pattern: long angular hexagonal outlines with thin branching cracks, UNSETTLED how many: read, "Blade or head".
- Arm and claw row, stated in one sentence (main's ruling, 2026-12-09): "the gauntlet is worn on the arm at the
  right of the image, and at its knuckle end four claws emerge, the hooked claw on the outer side away from the
  body and the three long claws on the inner side". The prompt carries it as one sentence, with the crystal
  colour folded in: four claws of glowing cyan-white crystal.

  One sentence because one sentence is the only form that has ever held the arm. The fourth draw, the only one
  of six with the arm on the right, carried a single sentence doing both jobs: the arm, then the hook away from
  the body, then the three long claws sweeping down from the knuckles. Every version since split those facts
  across sentences and the arm drifted every time. Splitting them was asked for and it was wrong.

  The knuckle-end anchor is load-bearing and this draw proved it. Replacing "sweep down from the knuckles" with
  "hanging from the inner side" moved the claws off the fist: the sixth draw hangs the three long claws from the
  shell's lower rim with the fist beside them carrying no claws, where the reference grows them out of the fist.
  Claws are anchored at the knuckle end of the gauntlet, never described relative to the hand.

  The knuckles-toward-the-viewer presentation clause is gone. It was written to explain the hook's side, it
  contradicted itself (knuckles toward the viewer puts a thumb on the inner side while the same sentence asked
  for the outer edge), it needed "rather than a thumb" to patch it, and it was never the thing being controlled.
- Frame: the prompt states only that the whole weapon is inside the picture with white on all four sides and
  nothing touching or crossing an edge. No fraction. Six draws delivered 99.94, 98.2, 96.9, 98.4, one clipped
  and 97.8 against asks of 85, 85, 85, 85, 85 and 65, so the offset grew when the number came down and the
  clause is not a lever. The evidence is in MASTER_METHOD, "A stated margin buys clearance from the floor".
- Horns on the sixth draw: three horn points where the block asks for two, so the count and the shape deviate
  even though the tall horn's place is right. Noted, not fixed in that pass.
- Far hand: carries no claw assembly. That is a ruling from main recorded below, not a fact read off the sheet, which shows one gauntlet on its own.

## The disagreement, and how it resolves

**Withdrawn 2026-12-09.** This section used to say the claw end is "a pincer of two claws, a long sweeping
upper claw and a shorter lower hook closing toward each other, plus a horn at the elbow end", and it was wrong.
It contradicted the construction, the ornament list, the identity test and the counts three lines above it,
which all say four claws with one hooked like a thumb, and it contradicted the reference. It is kept here,
marked withdrawn, because a block that quietly loses a paragraph leaves the next reader unable to tell whether
the question was settled or never asked.

What the reference shows, re-read at 1:1 with a 50 px grid on `w_war_claws.jpg` (736x1196): at the fingertip
end, three long crystal claws sweeping down from the left and middle fingers at different lengths, and one
hooked claw on the right curving up and inward like a thumb. Four claws, and the hook is a claw, not a second
jaw of a pincer. The class of defect was a stale paragraph surviving a correction elsewhere in the same file;
the correction had been applied to the construction, the counts and the identity test and not to this section.
Checked for the same class across the other blocks: this was the only block whose sections disagreed about the
same feature.

The manifest disagreement is separate and still stands as recorded below: `NERO/tools/nero_data.py` has
`"hands": "two"` and `"construction": "matched pair of hand-mounted claw assemblies"` with a grip of
"no handle: each assembly mounts to its hand and forearm, both hands move independently", and tier summaries
that count blades "per assembly" and "per hand". The reference shows **one** gauntlet: a single forearm shell
ending in a clawed hand, drawn on its own, with no second piece anywhere in the image.

Main's ruling, 2026-12-09: the reference wins. It is a single forearm gauntlet, and the manifest's pair
assumption changes to match the image.

So this block describes one assembly, worn on one arm. The other hand carries no claw assembly and is the
same black plated gauntlet the rest of the costume wears.

## Why gold on the armour is not a contradiction

Gold fracture veins are the armour's identity in this set: they are what makes a NERO suit read as NERO.
They are not the weapon's language, and a weapon's language comes from its own reference. So the armour
block requires gold veins and this block forbids them on the weapon. That is two different objects with
two different rules, not one fact stated twice. The same paragraph belongs in the armour block so the
next person does not "fix" one of them.
