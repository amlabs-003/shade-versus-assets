# Weapon prompt blocks

One block per family, each written from that family's reference image in `NERO/reference/weapons/`, which
`NERO/reference/README.md` names as the authority for construction, plate shapes, glow colour and ornament.
The block is the only place a weapon's description lives. Every prompt line about a weapon is derived from
it, and a hand-written line that names a colour, a shape or an ornament is a defect.

## Rules

1. **One authority.** The block describes the weapon; the prompt derives from the block. The soul_reaper
   prompt asked for a violet glow on one line and forbade it on the next because the two lines were written
   in different places. Two sources of truth in one prompt is how a family ends up with a template palette
   instead of its own weapon.
2. **Anything that exists to make the reference sheet look good does not enter a frame.** Aura, arcane
   circles, backdrop, painted smoke and ink wisps, cast light, ground shadow. They are presentation on the
   reference, not the object. Strip them in the block and say so, so the next person reads a rule rather
   than a series of individual judgements.
3. **The reference wins over the manifest.** Where `NERO/tools/nero_data.py` describes a different object,
   the block follows the image and the manifest is corrected to match. War Claws is one gauntlet, not a
   pair; Twinblade is two crescent blades on a chain, not a straight double-ended bar.
4. **No invented detail.** Tiers subtract from the reference, they never add. A second charm type, a gem
   colour, a pattern the reference does not show, is an invention even when it looks consistent.
5. **The identity test is a sentence, and it goes in every block.** War Claws carries the shape: a single
   forearm gauntlet with crystal claws and elbow horns is the same weapon, a bare hand with claws is not,
   and a pair is not. That sentence is what a person reads when deciding whether a drawing is acceptable.
6. **The tier-1 test is recognition, not detail count.** The brief's rule is that the tiers preserve one
   recognizable weapon identity, so tier 1 asks "would he still recognise this as the same weapon", not
   "does it show less".
7. **Gold veins are the armour's identity, not the weapon's.** The armour block may require gold fracture
   veins and a weapon block forbids them. Two objects, two rules, and both blocks say so in those terms so
   nobody "fixes" one of them.

## The shared template is a second authority

The generated frame prompt carries its own weapon lines: `Grip: two-handed, ...`, and a LIMB SPEC line that
says "hands a forearm apart on the haft, haft N degrees from vertical". Those lines assume a hafted weapon
held in two hands. For a hand-mounted family they contradict the block (War Claws has no haft at all), and
for a chained family they cannot express the object (Twinblade is two independent grips and two blade
heads joined by a chain).

So the grip, haft and hand-count lines have to come from the block, and where a family has no haft the line
is dropped rather than defaulted. That belongs in the generator, once, not in eight blocks by hand: a ninth
family added later would otherwise inherit the same defect.

## Blocks written

| Family | Reference | State |
| --- | --- | --- |
| Soul Reaper | `w_soul_reaper.jpg` | draft for review |
| War Claws | `w_war_claws.jpg` | draft for review, approved by main 2026-12-09 |
| Twinblade | `w_twinblade_chained_blades.jpg`, `w_twinblade_ring_blade.jpg` | draft for review, two-object model needed |
| Twin Fangs | `w_twin_fangs.jpg` | not written |
| Shadow Blade | `w_shadow_blade.jpg` | not written |
| Void Spear | `w_void_spear.jpg` | not written |
| War Hammer | `w_war_hammer.jpg` | not written |
| Doom Axe | `w_doom_axe.jpg` | not written |

## The weapon model, and where it is going

Main's ruling, 2026-12-09: the model becomes a list of one or more weapon objects, each with its own head
position, grip axis and hand mount, plus an optional connector between objects that carries its own
per-frame slack. That one shape covers every family:

- one hafted object gripped in two places: the six hafted families, and what the template assumes today
- one hand-mounted object with no haft: War Claws
- two hand-mounted objects with no connector, if a paired family ever arrives
- two objects joined by a connector: Twinblade

So the grip and haft lines moving out of the template and the twinblade two-object case are one change, not
two, and it is done once as an object list so a ninth family cannot inherit the haft assumption.

A connector introduces a new way to be wrong, and it is a frame-gate failure rather than a style choice: a
chain that reads as a second component is a broken frame. The chain touches both weapons in every frame and
never trails off into empty space. That is the same reason the reference README's chain rule exists, and it
now applies to the generated spec and not only to a prompt sentence.
