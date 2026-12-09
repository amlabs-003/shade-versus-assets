# Weapon prompt block, Twinblade

Built from sheet A, `NERO/reference/weapons/w_twinblade_chained_blades.jpg`, the chained crescent kama.
Sheet B, `NERO/reference/weapons/w_twinblade_ring_blade.jpg`, is a construction reference for the chain and
the ring only: it is not a second design, not a second tier and never a style source, because it shows a
different weapon on a different character's figure rather than another view of this one.

Status: the construction is decided by the user's own word on 2026-12-09 (below), the block is written, and the
family is wired into `NERO/tools/nero_data.py` on the two-object route at `68dea9af`: grip, class, balance,
choreography and tiers corrected, per-family POSE and CANVAS for this family, and all 80 frame prompts rewritten to
the two-grip spec with no haft line. The master is delivered at `NERO/weapons/twinblade/master_twinblade.png`
(1024 x 512, aspect 2.0, 24 px margins, sha256 f3ce6770b76d828e), with its record in `master_twinblade.json` and its
fit in `master_twinblade.fit.json`.

## What the manifest said, and what main ruled

The manifest described one object: `"construction": "one connected double-ended weapon, two identical
straight blades joined by a central wrapped grip"`, `"grip": "both hands on the central grip, both ends
connected and visible"`, `"hands": "two"`, `"class": "double-ended"`. The reference is not that object. It
is **two separate crescent kama, each on its own short wrapped grip, joined to each other by a long chain**.
There is no central grip, no shared shaft and no straight blade anywhere on either sheet.

Main's ruling, 2026-12-09: build the family from sheet A, the chained crescent kama; sheet B stays a reading
reference for chain and ring construction. The reference wins and the grip model adapts to it.

The route this family takes, per the same ruling: it is derived as a **two-object row** with its own small
spec rather than through the shared haft derivation, because the frame prompt's haft line ("hands a forearm
apart on the haft, haft N degrees from vertical") describes a single rigid object held in two places. A
chained pair is two objects with two independent grips and two independent blade heads joined by a
connector whose shape changes frame to frame. Writing haft language for it would be the same invention
that put violet light in the soul_reaper block. Every row of this family that is already in the tree was
generated from the old one-object text and describes a straight bar; those rows are not delivered and are
rebuilt on the two-object route.

## Grip and stance: decided by the user, 2026-12-09

**State: DECIDED, on the user's own word, 2026-12-09.** Two chained blades, one grip each, one blade in each
hand, joined by a chain. That is the family's construction. The brief's one-object double-ended shaft was the
deviation, so the brief was corrected to the reference rather than the drawing following the brief; the
correction is recorded in `NERO/docs/NERO_modular_asset_prompts.md` under PROMPT 10, in
`NERO/manifests/weapon_conflicts.json` and here. He sent two pictures showing the construction and how the pair
is held, and both agree with `NERO/reference/weapons/w_twinblade_chained_blades.jpg`.

**What a master of this family has to be.** The pair plus the chain is one object in one frame: weapon alone on
white ground like the other two masters, through `prep_weapon_master.py`, and it must read as **one connected
component**, because the chain joins them. It is also a **dynamic pose**: the user corrected "static and clear" on
2026-12-09, because the weapon has a chain and strikes at a distance, so the master reads as in motion with the
chain extended and the two blades out in the air, not as two blades standing still. What has to hold is that the
whole object is inside the frame: both blades and the entire chain, nothing cut. A master composed like its
reference means the whole object visible and readable, not motionless. The hero is not on it: the spin, the throw
and the catch belong to the animation rows and the showcase frames, which is where the figure appears, not the master.
Main settled the composition on 2026-12-09: weapon alone like the other two masters, dynamic pose, chain extended,
wide canvas.

**The canvas will be wide, and that case is tested.** A chain extended sideways makes this the first object in the
pipeline that is wider than it is tall. `prep_weapon_master.py` derives the canvas from the object's own box and
sets the scale from the margin floor, so nothing in it assumes a tall sheet; tested before the draw rather than
after, on a synthetic sheet 1600 x 900 with two blade masses joined by a continuous chain: canvas 1024 x 225, long
edge 1024, margins 24/24/24/24, one component, and the gate passes it. The same sheet with the chain links drawn
apart, so the links do not touch, fails the gate on two components over 0.5 percent of the canvas and on a second
object of 12,000 px, which is the failure class to look for first on the real sheet. If the chain comes out broken into separate pieces the sheet is
wrong the same way soul_reaper's detached shard was, and that is the first thing to look at on the first draw,
before the margins. A chain that stops short, fades out, or passes behind a blade and does not reappear on the
other side is the same failure. Main's ruling: no twinblade draw lane starts before he looks at the first
sheet, because this is the first family whose object is two things joined.

**The master is held, not final: the chain is being redrawn.** The 2026-12-09 master passed every gate and the user
looked at it and said the chain is too long: it should span about one blade length rather than the roughly 1.7 it
spans, and it should hang slack rather than taut. That also pulls the canvas back toward the square shape the other
masters have, which was only wide because the chain was. So the sheet is superseded on his eye rather than on a
check, the record says it in those terms, and this block owes a **chain length clause with a number in it** before
the redraw. That number is the user's decision and is attributed to him; the reference's own measures sit beside it
as context and not as its source, because the reference and the sheet disagree in direction: the reference hangs at
least 11 blade lengths of chain in loops with a sag of 1.24 of its chord, and the sheet pulled under one blade
length almost straight at 0.28. Main has asked him which he means, and until he answers this block does not say
"more chain" or "less chain", and a lane should not draw this family's master from the current chain text. The four
measures and the reference's numbers: `MASTER_METHOD.md`, "Four measures for a chain"; the measurement itself:
`NERO/manifests/twinblade_chain_proportion_2026-12-09.json`.

**Both ends alike, the rule this family earned.** The delivered master carries its two star end weights at
different points: the left sits on the butt of its grip, the right is threaded out on the chain past the grip. Main's
ruling of 2026-12-09 is that this is a stated deviation and not a redraw, because the weapon is attached, inside the
frame and reads correctly. The text is the thing that changes: `both_ends_rule` on this family's `weapon_model` entry
now says the spiked star end weight with its blue tassel sits at the butt of the grip on both blades, at the same
point on each, so neither end weight is threaded out on the chain, and every frame prompt rebuilt after 2026-12-09
carries that sentence. The master prompt does not carry it, because a master prompt carries no grip or mounting text
at all, which is why the delivered master is older than the rule. General form and the reason:
`MASTER_METHOD.md`, "A part that exists at both ends attaches at the same point on both".

The two readings are kept below, because the record of what was uncertain is worth more than a clean page:

- **Reading R, the reference.** Two curved blades, each on its own short wrapped grip, one hand on each
  grip, joined by a long chain. The chain is always attached at both ends, always visible, taut enough to
  read as one weapon and never drawn as a straight bar between them, and the two arms work independently:
  the lead blade drives and the far blade trails. Never two independent swords: the chain is the weapon.
  Source: `NERO/reference/weapons/w_twinblade_chained_blades.jpg` read at full size, and
  `NERO/docs/REFERENCE_READS.md`, "twinblade, read region by region".
- **Reading B, the brief.** One connected double-ended weapon with both hands on a central grip, both ends
  connected and visible, never two independent swords. Source: the user's brief,
  `NERO/docs/NERO_modular_asset_prompts.md`, the twinblade entry, carried in `NERO/tools/nero_data.py` since
  `e06e7110`.

The conflict is recorded in `NERO/manifests/weapon_conflicts.json` and the decision is the user's. Main put
it to him on 2026-12-09. Until he answers:

- No prompt carries either reading. The 80 frame prompts and the 80 compact prompts on disk were written
  under reading B and are marked void in `NERO/manifests/void_rows_2026-12-09.json`, with the commit their
  text came from (`d853b773`). They are not deleted, so the record reads as a correction.
- `build_family_prompts.py` refuses to write this family and `build_prompts_compact.py` refuses to write it,
  both naming the conflict, so no rebuild can quietly pick a side.
- Nothing draws twinblade.

**What changes if the answer is R:** the construction quote below, the grip sentence, the stance in every
row (independent arms, chain-led), and the two-object route in `NERO/tools/two_object.py`, which already
derives two grips, two blade heads and a chain with a stated sag and refuses a frame whose chain would reach
the ground.

**What changes if the answer is B:** the construction quote below, the grip sentence and the stance revert
to one shaft held in two hands, the two-object route is not used for this family, and `nero_data`'s
`construction`/`grip`/`balance` stay as they are.

**What holds either way:** the two crescent blades, the blue-white inner edge, the hooked rear spur, the
rune on each flat, the cord-wrapped grips over a violet-blue core, the spiked star heads with blue tassels,
the chain's existence, the black-and-blue palette, the no-gold rule, the tiers and the identity test.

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

Construction. **This quote is written for reading R and is not generated while the conflict is open.** The
one line to change if the answer is B is the grip clause in the second sentence.

> two matched crescent kama blades joined by long chains: each blade a deep black crescent with a bright
> blue-white cutting edge along the inner curve, a hooked spur at the back and a small blue rune on the
> flat near its base; each blade on its own short cord-wrapped grip over a violet-blue core, with a
> pointed pommel and, at the butt, a spiked star head on a short stem, its long faceted spikes radiating in
> a star around a small glowing blue core, the spikes of slightly varying length with short ones between the
> long ones and the position where the stem enters carrying no spike, one blue tassel hanging from it; dark
> link chains running between the two weapons and attached at each weapon, never a fixed number of identical
> spikes on the star head and never a plain ball

Colour and glow:

> Black blades with a blue-white cutting edge and blue runes; grips of dark cord over violet-blue metal;
> chains dark iron. There is no gold, no red, no white metal rim, no aura, no arcane circle, no
> background and no cast light.

Ornament vocabulary, allowed: crescent blade with a rear spur, blue rune on the blade flat, cord wrap,
spiked star head of varying spikes around a glowing blue core, blue tassel, link chain, pointed pommel.

Ornament vocabulary, forbidden: a straight blade, a central grip or shaft, a shared handle, a plain ball
counterweight, a fixed number of identical spikes on the star head, gold fracture lines or etching, red
edges, a detached blade, a chain that rests beside the figure instead of running between the weapons, a
second chain pattern that reads as a ring.

Tier progression, on the `w_shadow_blade.jpg` model:

- **tier 1**: two plain black crescent blades, plain cord grips, one chain between them, a single rune on
  each blade, the star head at each butt with fewer, shorter spikes but still uneven.
- **tier 2**: longer chain, spiked ball counterweights, a fuller rune on each blade, a hooked spur, denser
  cord wrap.
- **tier 3**: heavy crescent blades with deep spurs, twin rune bands, spiked counterweights with a violet
  core, doubled chain, restrained blue motes at the edges and no aura.

Identity test: two black crescent kama joined by a chain are this weapon; one straight double-ended bar is
not, and a single blade is not.

## Counts and where each comes from

| feature | value | source |
| --- | --- | --- |
| crescent blades | two, one per kama | read, "Blade or head" |
| rune on each blade flat | one per blade | read, "Blade or head" |
| hooked rear spur | one per blade | read, "Blade or head" |
| grips | one short wrapped grip per blade | read, "Haft, top to bottom" |
| chain | one long chain between the two weapons | read, "Chains" |
| blue tassels | one per star head, two in the composition | read, "Pendants" |
| star head spikes | **no count** | see below |
| chain link count | **no count**, it is a length not a feature | read, "Chains" |
| floral engraving on the upper flat | present, depicted subject UNSETTLED | read, "Blade or head" |

The star head is the one feature main asked to have counted before the draw, and the honest answer is that
it cannot be counted off these sheets. I counted it twice at 6x, once per head, on
`twinblade_ref_star_head_crop.png` (source 60,590 to 280,800, 4x, re-cut to 100,650 to 240,790 at 6x) and on
`twinblade_ref_star_crop.png` (source 430,90 to 700,300, 3x). On the first head I can see six long faceted
spikes clearly; on the second, seven. On both, one or two spike positions are behind the stem where the
chain enters, and short spikes sit between the long ones, so the total is somewhere between six and eight
and I cannot say which. An earlier note of mine recorded eight; on re-counting I could not see eight on
either head, so eight is withdrawn rather than repeated.

What the block therefore says, and what it forbids: long faceted spikes radiating in a star around a small
glowing blue core, of slightly varying length, short ones between the long ones, with the position where
the stem enters carrying no spike; never a fixed number of identical spikes and never a plain ball.
A count here would turn a star of varying spikes into a wheel of equal ones, which is the soul_reaper spine
defect again.

## Stance, row by row, under reading R

Every row keeps its own body numbers from `limb_spec`; what changes is that the arms are independent and the
chain leads the action rather than a rigid bar:

- **IDLE**: weight even, one blade held low and forward, the far blade hanging back on the chain.
- **WALK / RUN**: the pair carried so the chain swings but never crosses the face or the legs.
- **BLOCK**: the lead blade braced, the far blade trailing on a taut chain.
- **ATTACK_1 / ATTACK_2**: one blade drives, the other follows the chain; the arc is the chain's arc.
- **SPECIAL_ATTACK**: both blades thrown in turn, the chain reading as one continuous path.
- **VICTORY**: both blades presented, the chain visible between them, never hidden behind the figure.

## Chain and stem: what is measured, what is inferred

**A correction first.** The first stem measurement in this block gave a 44 px grip, a 96 px stem and a ratio
of 2.2, and main accepted it. It was wrong: at that zoom the feature I read as the grip was a run of chain
leading into the star head, not the wrapped grip. Read again on the whole kama at 1:1, the grip is a
separate wrapped section on the other side of the star head and the ratio is 1.7. The 2.2 is withdrawn and
the grids beside this block show why.

**Measured**, on the full-resolution sheet `w_twinblade_chained_blades.jpg`, sheet A, the lower kama, at 1:1
with a 10 px grid drawn on the crop, so every number is an original sheet pixel. Brightness raised for
viewing only, which moves no pixel; no crop was scaled down before reading; precision about 3 px.

| quantity | value | where |
| --- | --- | --- |
| wrapped grip, end to end | 86 px | (250, 615) to (320, 565) |
| grip centre, where the hand sits | about (285, 590) | middle of the wrapped section |
| chain eye, inside the star head mass | about (170, 680) | last link meets the star head |
| stem, grip centre to chain eye | 146 px | the two above |
| stem per grip | 1.7 | 146 / 86 |
| blade chord, tip to tip | 345 px | (560, 510) to (380, 805) |
| grip per blade chord | 0.25 | 86 / 345 |

The upper kama is UNSETTLED: its star head sits in a chain mass and the eye cannot be separated, so it
neither confirms nor contradicts the lower one. Sheet B cannot supply a stem or a grip at all, since it
shows a disc with a chain running straight from the hand.

**Where the frame-side number comes from, and what it is not.** An earlier draft of this section converted the
grip through the family's declared reach, treating the 700 px as the drawn blade chord, and got a 175 px grip
at 0.19 of body height. That is withdrawn: read in our own code, `limb_spec.py` states that the weapon head's
x and y scale with `reach_px` against a 600 px reference, so reach is a scale for where the head is carried,
not the length of any part of the weapon. It cannot convert a grip measurement, and the number it produced was
a position scale read as a size.

The drawn grip length has its own home: `stance_manifest.json` records `haft_px` per family with the derivation
written beside it, 946 px for void_spear off a delivered sheet, and 509 px for war_hammer and 999 px for
soul_reaper off masters and marked provisional for it. doom_axe's 412 px has no derivation recorded beside it,
so it is not the example to copy. Twinblade has no delivered sheet, so it has no `haft_px`.

**`haft_px` is a refinement, not a precondition.** The first draw runs on the grip anchor, and that is not
wrong: it puts the chain's attach point at the hand instead of at the star head, which is a small offset in a
long chain and is what the sag and the ground clearance are judged against anyway. Once a master is accepted,
its `haft_px` is measured the way void_spear's was, the anchor moves to the chain eye by 1.7 x
`haft_px` with no new assumption, and the prompts are rebuilt. Nothing waits on it.

**The chain does not run hand to hand.** It attaches past the butt at the star head and drapes well outside the
pair, which is why it fills so much of sheet A, so a chain eye far from the hand is normal for this weapon and
not a contradiction to be explained away. The two questions that actually matter are whether the eye lands on
the canvas and whether the sag clears the ground, and the route refuses on both by name with the number that
failed.

**Inferred, not measured**, named as inference wherever the route uses it: the chain sags 8 percent of the
anchor separation, with a 12 px floor; the far blade trails the near one by one frame of travel; the far
blade's head is the near head mirrored about the body centre line; and the chain is refused if it comes
within 30 px of the ground line. The refusals are what keep them visible.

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

## The colour clause, settled 2026-12-09

The positive clause asked for "purple-wrapped grips over a violet-blue core" while the negative list forbids "red or
violet glow". A prompt that asks for a thing and forbids it in the same breath produces whichever line the model
weights more, differently on every draw. Settled against the reference, which says it plainly: the grip is **lilac
cord wrapped over a dark core**, the glow is **blue-white on the inner edge and blue on the engraving and the
tassels**, and there is no violet on the weapon at all. The negative line was right and the positive clause was wrong
in two places, both corrected in `weapon_model`:

- the core is dark, not violet-blue, and it does not glow;
- the engraving is a faint blue floral engraving, not a glowing rune, which also matches the reference read's "reads
  as floral, not as a rune: UNSETTLED what it depicts".

The glow line now states the colours and then states the exclusion, so the two cannot disagree again: blue-white on
the inner edge, blue on the engraving and the tassels, a small blue light in each star head, no violet and no red.
The draw lane found this by reading the two clauses against each other rather than drawing around it.

## Side: none, and the absence is the declaration

This family's master prompt carries no handedness sentence, and that is a declaration rather than a missing
clause: the two heads are mirror images of each other, so the object has no single side. This is also why `handedness_check` skips it: a chain-and-pair weapon cannot be mirrored.

A lane reading the prompt should not treat the missing sentence as an omission to be repaired. Adding one
would put a side into the prompt that the gate cannot measure on a weapon-alone sheet, which is the failure
these sheets exist to catch. The field is stated as unmeasurable here rather than left empty and silent
about why.

## Chain length: held, with the rejected sheet's numbers beside it

The delivered master came back with the two blades held far apart and the chain taut across the gap, and the
user's note on it was that the chain is too long, about one blade length rather than the span it covers, and
that it should hang slack rather than taut. His note and the reference point opposite ways: the reference's
own chain measures long and slack (`NERO/manifests/twinblade_chain_proportion_2026-12-09.json`), and main's
reading of that is that a chain pulled tight reads long while a chain hanging in loops reads short at the same
length. Main asked him which he means, so **no chain-length requirement is live in this block, in
`weapon_model` or in the prompt**, and the direction is his.

A numeric clause did stand in the live text for about a quarter of an hour on 2026-12-09: commit `83c6b188`
added "a gap under half a blade width and a chain arc between 0.8 and 1.2 blade widths" to this block, to the
family's connector rule and to the master prompt's pose. It is taken back out, because a number is a direction
and the direction is the open question. What is kept is the measurement of the rejected sheet, so the next
lane checks rather than guesses once the answer comes:

- **blade width** is the width of one kama's blade box, the tip-to-spine extent of a single blade, averaged
  over the two blades.
- **the gap** is the horizontal distance between the two blades' boxes, the nearest facing edge of one to the
  nearest facing edge of the other.
- **the chain's arc** is the path from one blade to the other through the chain's lowest point, taken as the
  two straight segments of that path. A chain pulled taut has an arc equal to the gap; a slack chain has an
  arc longer than the gap, which is why both numbers are stated.

The rejected sheet, `paste_248ea815`, 1920x1280: blade boxes 530 px and 550 px wide, so blade width 540 px.
Gap 611 px, which is **1.13 blade widths**. Chain arc 856 px, which is **1.59 blade widths**. That is the
sheet the user called too long. Note that this is not the measure main asked for: his endpoints are the two
grip attachment points and his blade length is the kama's own longest extent, and on the reference those give
a path of 3,290 px, about 27 blade lengths, with a sag of 1.24 chords. Both sets of numbers are in the tree
and neither is a clause.

One caveat about the 1.7 that was quoted to the draw lane: no measure of the rejected sheet reproduces it.
Arc over blade width gives 1.59, gap over blade width 1.13, arc over the blade box diagonal 0.95, gap over the
diagonal 0.54. That is a fact about four measures disagreeing, not a correction to the sheet.

A second sheet, `paste_c0cf7bb7`, was drawn at 16:45 while the numeric clause stood, and it is the candidate
main sent to the user. The chain came back slack in a U with the blades close, and the frame came back at
1024x789 against the rejected sheet's 1024x512. It is **not placed**: it was drawn before the user answered,
and main's order is that the placement waits for him. Two defects are recorded against it, and the cord one
rides with whatever redraw his answer produces:

- the blades overlap, the left blade's tip crossing the right blade's body, so the pair reads as interlocked
  rather than as two blades near each other;
- the grip cord reads pale blue-grey, mean RGB (99,124,145) left and (99,123,143) right, where the colour
  clause settled above asks for lilac cord over a dark core.

Recorded in `NERO/weapons/twinblade/master_twinblade.json` under `candidates`, with the as-drawn prompt text
kept beside the live one as `NERO/prompts/masters/master_twinblade_as_drawn_short_chain_c0cf7bb7.txt`.

**2026-12-09, later the same evening: the user picked the medium chain, so this candidate is closed.** He was given the
choice in metres and chose about 1.0 m of chain with the blades about 0.7 m apart, which is the delivered slot file's
own proportion. The candidate stays unplaced and will not be placed; the two defects above are recorded against it and
do not exist on the delivered sheet. The full record is in `CHAIN_CLAUSE_twinblade.md`.

**2026-12-09, 23:00: he changed his mind again, to the long slack chain, and the master is redrawn on it.** At least 7 m
of chain hanging in loops, blades about 0.6 m apart, accepted with the cost named: the figure sits smaller in frame and
the loops have to be redrawn consistently in every drawing. The redraw is `paste_2f5c213f`, and it is the first sheet of
this family whose chain measures like the reference: 12.1 blade widths of path against the reference's 11.0 floor and
the delivered sheet's 0.71, sag 1.26 blade widths against 0.10, canvas 984x1024, margins 24/24/24/24, one component at
99.99 percent of the ink. It is **not placed**: main owns the close, and the sheet's blades came back nested (boxes
overlapping 0.10 blade widths, no tip crossing) where he asked for about one blade width of gap. Numbers and the
correction to the section above: `CHAIN_CLAUSE_twinblade.md`.

## SPECIAL_ATTACK, the chain spin: the clause the 7 m length is for (2026-12-09, Main's word)

Main's reasoning, in his words: "SPECIAL_ATTACK's chain spin has to read as a real spin now, because that is the whole
reason this length wins." So the row cannot keep the line it has, which was written for a short chain:

> "signature chain spin, the far blade thrown out and reeled back, with readable acceleration and a final pose"

On a short chain that is a blade doing the work and a length of chain following it. On 7 m the chain is the larger object
in the frame and the thing the eye reads, so the row has to make the chain the arc of the spin. Two failures to design
against, both of which would waste the length: the chain still hanging in a bundle while the body turns (that is the
IDLE and WALK shape, and it reads as carrying a coil rather than swinging one), and the chain drawn as a clean ring or
hoop around the figure, which is what a model does with "chain spinning round the body" when nobody forbids it.

**How much wrap 7 m makes, so the number in the text is measured rather than picked.** A loop of 0.6 m radius round a
2 m figure has a circumference of 3.77 m, so 7 m is 1.86 turns. The clause asks for about one and a half turns, which
is 5.6 m of the 7 m thrown out on the arc with the rest in the last loop and the run back to the blades.

**The still-frame clause, for a frame prompt:**

> SPECIAL_ATTACK, the chain spin: the chain is caught mid-sweep, thrown out into the arc of the turn rather than hanging
> in loops and rather than drawn as a ring. It runs as one continuous curve around the figure, about one and a half
> turns, each loop a step behind the one ahead of it so the gaps between the loops widen toward the leading edge and
> tighten toward the trailing end, with both blades leading at the outer end of the arc and the chain coming back round
> to them. The blue tassels fly out along the arc. The whole chain inside the frame and the lowest loop clear of the
> ground line.

**The motion clause, for a video or motion prompt:**

> the chain sweeps as the arc of the spin: the loops travel round the body a beat behind the blades, opening as they go
> and closing again as the blades come back, so the chain reads as one continuous path through the air and never as a
> bundle being carried.

**What this changes in the tree, and who owns it.** `NERO/tools/nero_data.py` carries the old line in this family's
`SPECIAL_ATTACK` choreography entry. That file is foundation's, so the draw lane hands the replacement over rather than
editing it. The replacement line, ready to paste in place of the quote above:

> "SPECIAL_ATTACK": "chain spin, the chain thrown out as the arc of the turn: about one and a half turns around the body, each loop a step behind the one ahead, the two blades leading at the outer end and the chain coming back round to them, the whole chain inside the frame and the lowest loop clear of the ground"

Nothing else in that entry changes: the tier line, the grip line and the two-object route stay as they are. The clause
holds whatever route the frames end up on, because it describes the shape and the motion rather than a drawing method.
