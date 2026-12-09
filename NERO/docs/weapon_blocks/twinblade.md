# Weapon prompt block, Twinblade

Built from sheet A, `NERO/reference/weapons/w_twinblade_chained_blades.jpg`, the chained crescent kama.
Sheet B, `NERO/reference/weapons/w_twinblade_ring_blade.jpg`, is a construction reference for the chain and
the ring only: it is not a second design, not a second tier and never a style source, because it shows a
different weapon on a different character's figure rather than another view of this one.

Status: the design is settled by main's ruling of 2026-12-09 and the block is written; the family is not
wired into `NERO/tools/nero_data.py` yet because it needs the two-object route described below.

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

## Grip and stance: the open question, and the only section it changes

**State: OPEN.** The brief and the reference describe two different weapons, and the difference is entirely
in how the pair is held and how the figure stands with it. Everything else in this block holds either way,
so this section is the one place the answer lands.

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
