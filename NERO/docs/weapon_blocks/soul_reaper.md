# Weapon prompt block, Soul Reaper

Written from `NERO/reference/weapons/w_soul_reaper.jpg`, which `NERO/reference/README.md` names as the
authority for construction, plate shapes, glow colour and ornament. This is the block the frame prompts
should carry instead of the current text, which describes a different weapon: the frame prompts say "the
weapon's own glow is violet and purple" on one line and "dark metal with the thin bright edge, and nothing
else" on the next, and the tier summaries ask for gold fracture lines and a violet void slit. The
reference has no violet and no gold on the weapon at all.

Status: approved, and wired. The prompt text lives in `NERO/tools/weapon_model.py`, which is the only
place a generated prompt takes a weapon fact from; `build_family_prompts.py`, `build_prompts.py` and
`build_prompts_compact.py` all read it. This file is the specification: if the two disagree, this file
wins and the model is corrected, never the other way round.

Tested against a drawing on 2026-12-09: `NERO/docs/BLOCK_TEST_RESULT_soul_reaper.md`.

## The family's master

`NERO/weapons/soul_reaper/master_soul_reaper.png`, 760 x 1024, from `paste_637d6bc9` prepared by
`prep_weapon_master.py`: the weapon alone on white ground, canvas from the weapon's own box, 24 px margins, 976 px
of subject height. Gate: PASS, handedness on the right, the declared side. The numbers, the removed shard and the
two record notes are in `docs/MASTER_READS.md`, "Weapon-alone master: soul_reaper".

The accepted figure portrait that preceded it stays in the tree as `master_soul_reaper_figure_2026-12-09.png`,
non-conforming and not withdrawn. It is the sheet main ruled on at 15:55 on 2026-12-09: blade correct, haft wrong,
kept as the record of what twelve draws produced.

## What the reference shows, read off the image

- One scythe, whole, on a plain light ground, no figure and no aura.
- **Blade**: a single deep curve sweeping right and down to a fine point, black at the spine with red
  veining across the face, and a bright red to crimson gradient along the cutting edge.
- **Spine** (REFERENCE_READS.md, "soul_reaper spine, corrected 2026-12-09"; supersedes the "Spine" entry
  at 83022e54): sparse long thin backward-swept barbs of clearly varying length along the top edge, larger
  ones with smaller ones between them, unevenly spaced, with smooth stretches of bare edge between them.
  The largest sits at about **two thirds** of the way along, not near the root, and a group of thinner
  barbs sits around the white specular star flash at mid-blade. Counted on 2026-12-09: five barbs stand
  out at a 10 px threshold, with three smaller ones between them at 6 px. The tool and the numbers are in
  "The barb count, measured" below. The earlier "eighteen to twenty small teeth" was a summary of that variation and the fifth block
  test drew it as an even comb, which is the defect this block now forbids.
- **Crown** (read, "Crown or socket"): a four-pointed bright red star core at the blade root, the same star
  shape the pendants use; one very long thin spike sweeping up and away from it; two crescent
  counter-blades, both on the left of the socket, one large hook below and one smaller above it;
  several short spikes radiating around the core. Seen in the crop: the large lower hook is the red ring
  curve on the left. Count status: "several" short spikes is not counted, UNMEASURED.
- **Chains and pendants**: five thin dark chain strands hanging from the crown, left to right: a short
  strand from the left horn ending in a small spiked star; two long strands, left and centre, each
  ending in the large pendant; a right-hand strand carrying two small star ornaments along its length and
  ending in a point; and a lower right strand ending in a small star. Every pendant is one object: a
  four-pointed spiked star in red and black with a ring link above and one long tapering spike below.
  There is no dagger and no cross. All are attached and hang on the weapon.
- **Ribbons**: torn crimson cloth that begins at the crown, hangs from it behind the blade, and runs
  along and across the haft. Tattered, not clean cloth, and hanging rather than streaming: the shards at
  the crown are the upper ends of these ribbons, not a separate flourish.
- **Haft** (read, "Haft" and "Ferrule"): long, near-black, five spiked star clusters with glowing red
  cores roughly a hand apart, the lowest at the butt as the ferrule with a tapering point below it.
- **Light**: two small white specular star sparkles, one at the crown and one on the blade face. There is
  no rim light, no aura, no cast light and no background.

## What a count in a block needs behind it (learned on the clusters, 2026-12-09)

Count the regular, describe the irregular is still the rule, and this family sharpened it. A count on its
own is a suggestion. Five clusters were counted in this block and the drawing that cleared the gate came
back with four, while five chain strands came back as five. The difference is that the strands are five
because five pendants hang from them: the number is tied to a structure the drawing has to satisfy, and a
structure can be drawn wrong in a way a number cannot. The cluster count had nothing hanging off it.

So the fix is not a bigger number and not yet a negative. It is a structural anchor in the same breath as
the count: one torn crimson ribbon running between each pair of clusters down the whole shaft, so the
clusters are strung on that ribbon and five is what the ribbon has to make room for. Keep the count, add
the anchor. A negative ("five, not four") is the reserve for when the anchor has already been stated and
has not held.

Wording note: the anchor says running, not streaming, because this block already forbids the ribbons
"streaming or lifted as if in motion" and the two words would argue in the same prompt.

## Removal works and addition does not, in this family

The rule itself lives in `../MASTER_METHOD.md`, which owns it; this section keeps only what happened here,
because two copies of a rule is the same failure as stating a limit twice in a prompt.

- Deleting "radiating around the flash" stopped the hub with detached spikes. Deleting the hub reading once
  stopped it coming back.
- Adding the handedness sentence worked because it states a fact about the frame, not a constraint on the
  drawing.
- The generous margin clause, the 102 px quantity clause and the bare count of five did nothing. The word
  "long" in the spine survived three rewrites of the sentence around it and produced barbs two to three
  blade widths out; a cap three clauses later did not hold against it.

## The block

Construction:

> a long-handled scythe: one deep single-curved blade tapering to a fine point, black at the spine with
> red veining across the face; the blade has two edges and they are not the same edge, so they are stated
> apart: the back edge carries the barbs, and the inner curve is the cutting edge, a bright red edge
> running clean from socket to tip with no barb, no tooth and no notch anywhere on it; the back edge
> carries five thin backward-swept barbs of varying length, a third to a half of the blade's width at the
> station each one grows from, unevenly spaced with smooth stretches of bare edge between them, one barb
> at a third of the way along, a run of two around the middle of the blade, the longest at about two
> thirds, and one more inside the final quarter with the point itself bare, denser round the white
> specular star flash at mid-blade, every one of them continuous with the back edge and growing out of
> it, no barb growing out of the flash, and never an even comb of evenly spaced teeth of similar size; at the blade root a four-pointed bright red star core, the same star the pendants use, with one very
> long thin spike sweeping up and away from it, several short spikes round the core, and two crescent
> counter-blades both on the left of the socket, one large hook below and one smaller hook above it; five
> thin dark chain strands hanging from the crown, every pendant a four-pointed spiked star with a ring
> link above and a long tapering spike below, no dagger and no cross; torn crimson ribbons that begin at
> the crown and hang from it behind the blade as well as running along and across the haft, torn and
> still, never streaming or lifted as if in motion; five spiked star clusters on the haft, five and no
> fewer, one at the butt, spaced roughly a hand apart down its length with glowing red cores and a
> tapering point below the lowest as the ferrule, one torn crimson ribbon running between each pair of
> clusters down the whole shaft, so the five clusters are strung on that one ribbon and it shows in
> every gap between them; no gold, bronze or cream veining or etching anywhere on it

Provenance, each count to its line in REFERENCE_READS.md (83022e54): barbs (no count, irregular),
"soul_reaper spine, corrected 2026-12-09";
star core, long spike, crescents, short spikes, "Crown or socket"; five clusters and the lowest as ferrule,
"Haft" and "Ferrule"; five strands, "Chains"; star pendants, two large, no dagger or cross, "Charms and
pendants"; ribbons, "Ribbons". Soft: the number of short crown spikes and the strand count by one. The haft star
clusters are counted at five (four along the haft, one at the butt) in "soul_reaper haft star clusters,
fifth draw". The spine carries no count by design.

Colour and glow:

> The weapon is black and crimson red. The blade face is black with red veining, the cutting edge a
> bright red to crimson gradient, the ribbons crimson, the chains and haft near-black. White appears only
> as small specular star sparkles on the blade face and the crown.

**Handedness, and the evidence that the prompt fixes the drawing.** The block fixes which side the blade
sweeps: right and down, with the crescent counter-blades on the left of the socket. Three of the five older
soul_reaper masters on disk put the blade on the left, and the prompt said nothing about the side, so the flip
predates the attachment pair. The prompt now carries the side in frame terms ("the blade lies to the right of
the figure and its point ends low and to the right of the socket"), and `handedness_check.py` measures the side
from the raw: it compares the horizontal reach of the weapon's lit edge on each side of the body axis. On the
first draw made from that prompt (paste_e83924e5) the check passes, blade glow x 1035-1390 against a body axis
at 807.9, reach left -227.1 and right 582.1. The three older masters read exactly as they did before the check
was changed, so this is the prompt fixing the drawing, not the check being loosened to accept it. One draw is
not proof; it is the first evidence in the right direction.

**Every barb is continuous with the blade's back edge.** The barbs grow out of the back edge and are part of
the same object; the white specular star at mid-blade is a highlight lying on the blade surface. It is never a
burst, a hub or a starburst with spikes floating round it, and it never separates any part of the blade from
the blade. Written after the e83924e5 draw, where the model made the flash a hub with spikes detached round it
and its white bloom cut five barbs free of the blade: the alpha mask then held five separate objects, which
would hang in the air in a sprite. The one-component rule is right and it caught this; this sentence is here so
the wording stops inviting it. There is no violet, no purple, no
> gold, no white metal rim, no aura, no background and no cast light.

Ornament vocabulary, allowed: sparse backward-swept spine barbs of varying length, long thin crown spikes, two crescent
counter-blades at the crown, star-shaped gems at crown and butt, five hanging chains ending in four-pointed spiked star pendants, torn crimson ribbons that begin at the crown and wrap the haft, spiked star clusters with glowing red
centres along the haft.

Ornament vocabulary, forbidden: an even comb or a regular saw edge on the spine, evenly spaced teeth of
similar size, gold fracture lines on the weapon, gold etching, violet light or void slits, gems other than
the red star, clean symmetrical cloth, a second blade or a second weapon.

Tier progression, on the `w_shadow_blade.jpg` model (same core construction, growing mass and detail,
restrained effect escalation). The ladder escalates finish and ornament density only: at every tier it is
one scythe with the construction above, the same barb run, the same crown spikes and counter-blades and
the same five chain strands, and the plainer wording at tier 1 describes that same weapon carrying less ornament,
never a weapon with fewer parts:

- **tier 1**: the same haft clusters in plain dark metal, black blade with a thin red edge, the same five chain strands, short
  ribbons, no sparkle.
- **tier 2**: reinforced crown with a red core gem, barbs along the spine, five chain strands with the star pendants and
  longer crimson ribbons.
- **tier 3**: heavy spiked crown, the same sparse varying-length spine barbs, red veining across the blade face, ribbons wrapping
  the haft, spiked star ferrule, restrained red motes at the edge and no aura.

## Constraints that belong in the same block

- The head is bare on every set and the face is deep shadow with no readable features: no eyes, no nose,
  no mouth. That is identity, not lighting.
- Chains stay attached to the hand or the weapon. A chain resting beside the figure reads as a second
  component, and detached blades have already produced a two-weapon frame.
- The reference is the whole weapon, so the blade's own curve is not redrawn: one deep curve, no hook, no
  double curve, no socket notch.
- No aura, no background, no cast light. Effects belong to the effects blocks, not to the weapon block.
- The whole weapon is inside the frame, with clear space above the highest point of it and below the
  ferrule. A scythe reaches higher than the figure holding it, so the figure alone inside the frame is not
  the test, and a master whose weapon touches the canvas edge is not a master.
- The shards hanging from the crown are the ribbons' upper ends: torn cloth, hanging still, carrying no
  motion. They are in the block for that reason. Anything that would exist only to make a still image look
  good, an aura, a backdrop, a cast light, or a ribbon lifted as if streaming, stays out of the block and
  out of every frame.

## Why gold on the armour is not a contradiction

Gold fracture veins are the armour's identity in this set: they are what makes a NERO suit read as NERO.
They are not the weapon's language, and a weapon's language comes from its own reference. So the armour
block may require gold veins and this block forbids them on the weapon. That is two different objects with
two different rules, not one fact stated twice. The same paragraph belongs in the armour block so the next
person does not "fix" one of them.

## Haft clusters, counted from the reference (2026-12-09)

Counted by eye on `NERO/reference/weapons/w_soul_reaper.jpg` at 2x and on a crop of its lower 55 percent
(736x1065 source): one star cluster at the crown, then four on the haft below the chains, at about
0.52, 0.63, 0.84 and 0.91 of the image height, the last being the ferrule at the butt. Each is a small
knot of short thorn spikes round a glowing red centre. Earlier text here said the haft was plain with no
barbs or hooks; that contradicted the reference and is withdrawn.

Correction, same day, after a row-by-row glow profile over x 270-540 on the full sheet: the four-item list
above missed one. There are **five** clusters on the haft, at y 555, 670, 810, 895 and 975 of 1065, which
is 0.52, 0.63, 0.76, 0.84 and 0.92 of the image height. The read that found four skipped 0.76. The first
of the five sits at the socket where the haft meets the blade, in among the collar spikes, and the four
below it are clear of the collar, so a count of five written without that placement is a count with only
four stations a drawing can find. The block now states the placement. Crops: `NERO/docs/reference_crops/
ref_haft_3x.png` and `ref_full_50grid.png`.

## Chain strands and pendants, counted from the reference (2026-12-09)

Method: 3x crops of `w_soul_reaper.jpg` (the crown-to-upper-haft crop is saved beside this file as
`soul_reaper_chains_ref_crop.png`) and the lane's two 4x crops, read against each other. Five strands hang
from the crown. Left to right: a short strand from the left horn ending in a small spiked star; two long
strands, left (reference about x 200, y 337) and centre (about x 257, y 433), each ending in the large
pendant; a right-hand strand carrying two small star ornaments along its length and ending in a point; a
lower right strand ending in a small star. At 4x every pendant is the same shape: a four-pointed spiked
star with a ring link above and a long tapering spike below, red and black. The dagger and the cross
named in earlier versions of this block do not exist; they were how the two large pendants read at a
distance. Where two chain strands run as a V into one pendant the strand count is soft by one; five is
the number the crops support.

Confirmed the same day from the other side, which is the useful part. A second count at 4x over x 95-325,
y 235-530 found four **pendants** at x 255/y 285, x 200/y 340, x 265/y 425 and x 290/y 505, and read that
as four strands. It is not: the fifth strand carries two small star ornaments and ends in a point, so it
has no pendant to count, and a count of pendants is one short of a count of strands by construction. The
crops support five strands. Crop: `NERO/docs/reference_crops/ref_head_4x.png`.

## The side sentence, weapon-relative, with the measurement that backs it

Rewritten 2026-12-09 at main's ruling, and the reason is a number rather than a preference:

> with the haft upright and the head at the top, the blade lies to the right of the haft, and its point ends low
> and to the right of the socket while the two crescent counter-blades both sit on the left of the socket

The measurement: on `w_soul_reaper.jpg` the lit edge's centroid is **+142 px right of the haft** at that height,
with the haft fitted as the single narrow dark run per row, x = 0.3329y + 98.0 over 373 rows, median dark run
9 px. The declared side is right, so the measurement and the declaration agree.

The old sentence said "in the frame the blade lies to the right of the figure". That is figure-relative: it puts
the side in the frame's terms rather than the weapon's, and it cannot go into a weapon-alone master prompt, where
there is no figure to be to the right of. The rewritten form is the same shape as doom_axe's, so one rule now
covers both declared families: the side is stated against the haft.

## The accepted master is non-conforming, and stays in place for now

`NERO/raws/soul_reaper/MASTER/paste_f560e3d2/01_raw_rgba.png` has a figure in it, so under the convention ruled
2026-12-09 (a weapon master is the weapon alone on white ground) it is non-conforming for the same reason
`master_doom_axe.png` was withdrawn. Noted here, not withdrawn: it is the only soul_reaper sheet there is, it is
correct on its side, and pulling it before a replacement exists leaves the family with nothing to judge a frame
against. It is redrawn weapon-alone once the doom_axe master route has shown it works, and not before.

## The barb count, measured on the reference and on the master (2026-12-09)

Main's order was to settle the barbs-versus-five-teeth disagreement with a count rather than a preference, and to
write one sentence true of both if such a sentence exists. It does not, and the reason is not the number.

**The tool.** `NERO/tools/count_edge_bumps.py` reads one edge of a sheet as a height profile across a column range and
counts the runs where the edge stands at least `--min-prominence` pixels above its own local baseline. It is honest
about what it cannot do: it cannot tell a spine barb from a crown spike, and it undercounts on a curved edge, so the
column range and the threshold are the caller's statement and the marked output is there to be looked at.

**The reference's back edge**, `w_soul_reaper.jpg`, x 305 to 700, y 0 to 460, marked crop
`NERO/docs/reference_crops/soul_reaper_ref_back_edge_counted_2026-12-09.png`:

| threshold | count | stations along the edge |
|---|---|---|
| 10 px of prominence | **5** | 0.35, 0.44, 0.50, 0.67 (the longest, 30 px), 0.88 |
| 6 px of prominence | 8 | the same five, plus three smaller ones at 0.55, 0.77 and 0.81 standing 6 to 7.5 px |

So the reference's back edge shows **five barbs that stand out, with smaller ones between them**, which is what this
block has said in words since the corrected spine read: "sparse long thin backward-swept barbs of clearly varying
length ... larger ones with smaller ones between them". The count of five was never in conflict with that sentence; it
is that sentence, counted.

**The delivered master's back edge**, `NERO/weapons/soul_reaper/master_soul_reaper.png`, x 345 to 700, y 40 to 460:
**0 protrusions**. The one bump the measure finds at x 384, 0.11 of the edge, is the crown spike at the socket, which is
crown and not spine. The master's teeth are not on its back edge at all: they are on the **inner, cutting edge**, five
clear teeth in a run between the socket and mid-blade plus a small hook at the root, which is where the red cutting edge
runs.

**That is the conflict, and it is about the edge rather than the count.** This block and `weapon_model` both put the
barbs on the back edge; the master has a bare back edge and teeth on the cutting edge. Two numbers, same rule as the
crown on shadow_blade: reference 5, master 0.

**What produced it is a sentence with two jobs.** The model said "a solid crescent of black metal whose outer edge runs
unbroken from socket to tip, and along that edge ... five teeth". One edge cannot be unbroken and carry teeth unless the
sentence says how both are true. The drawing resolved it the cheap way: it kept the edge unbroken and moved the teeth to
the other edge. The wording that would not have allowed that is this block's own: every barb continuous with the back
edge and growing out of it, with smooth stretches of bare edge between them.

**The stations, measured against the model's.** The model asks for a bare first third, a run around the middle, the
longest tooth at three quarters, and the last quarter smooth. The reference's first barb is at 0.35, so the bare first
third is right; its run of three sits at 0.44 to 0.55, around the middle, which is right; its longest is at **0.67**,
two thirds rather than three quarters; and its last barb at **0.88** sits inside the quarter the model calls smooth. So
the model's shape is close and its two stations are off by about a twelfth of the edge each.

This goes to main with the two numbers before anything is drawn. The master is placed, the detail is on the back of a
blade, and the choice between a wording fix that accepts the sheet and a redraw is his.

## The barbs were on the wrong edge: main's ruling, and the sentence that allowed it

Main ruled on 2026-12-09 at 5:04 pm, after reading both marked crops: **redraw, one draw.** His words for why the
numbers alone were not enough: the reference carries its barbs on the outer, back edge and the blade's inner curve is
clean, while the delivered master has a smooth outer edge and five teeth on the inner one, which on a scythe is the
cutting edge. "That is not a detail on the back of a blade, it is a saw on the wrong side of the tool, and it is the
same class as the crown: structural, in the block, and about to be carried into eighty frames."

**The sentence that allowed it.** `weapon_model` said "a solid crescent of black metal whose outer edge runs unbroken
from socket to tip, and along that edge ... five teeth". One edge cannot be unbroken and carry teeth unless the
sentence says how both are true, so the drawing satisfied the half it could and moved the teeth to the other edge. The
rewrite states both edges and says which carries what: the back edge carries the barbs, each one continuous with it and
growing out of it, and the inner curve is the cutting edge, a bright red edge running clean from socket to tip with no
barb, no tooth and no notch on it. The inner edge is now said to be clean in as many words, because the failure mode was
a drawing that kept one edge unbroken and put the teeth on the other.

**The stations are the measured ones**, since four of the five agreed with the reference and only the disagreement was
worth touching: one barb at a third of the way along, a run of two around the middle, the longest at about two thirds,
and one more inside the final quarter with the point itself bare, five in all. What moved is the first barb, which the
model had at a tenth of the way along, and the longest, which it had at three quarters.

**What is still not measured: the heights.** The block says the barbs stand "a third to a half of the blade's width",
and the model says the longest is half a width and the others a tenth. Measuring the barbs against the blade's width at
their own stations was attempted on 2026-12-09 and **failed**: the barbs stand clear of the edge, so a column scan cannot
tell where the barb ends and the blade's face begins, and the ratios it returned were nonsense, 16.0 and 8.5. What the
same pass could measure is the barbs' relative prominence above the edge, which runs 17.5, 17.0, 12.5, 30.0 and 16.0 px,
so the longest stands about twice the others rather than the five times "half a width against a tenth" implies. Recorded
as an open question for main rather than changed, because a proportion nobody can measure is not a reason to rewrite a
sentence that agrees with the reference everywhere it can be checked.

**The class was swept.** A sentence that calls an edge unbroken while placing features along it is the class. Across all
eight families the only other instances of the words are doom_axe's "one continuous sheet of teal-cyan flame", which is
about a flame standing off a band rather than an edge carrying features, and void_spear's "edges mostly smooth with a few
small nicks on the upper left edge, uneven in size and spacing, never a regular saw edge", which is the form that avoids
the defect: it names both edges, says which one carries the nicks, and forbids the comb. soul_reaper was the only
instance, and void_spear is now the family to copy when an edge needs both a feature and a description of its
smoothness.

