# Armor library: modular component breakdown

Five families, three tiers each, fifteen sets. Every set is a set of independent component
layers fitted to one rig, not a redrawn character.

## Component contract

- Each component is its own transparent PNG on the full 1024x1024 frame.
- Each component pivots on the bone named in `rig_manifest.part_pivots`.
- Each component overlaps its neighbour by at least 24 px at the joint.
- No component enters the 40 px radius around `grip_near` / `grip_far`, or the 60 px box in
  front of the palm, so the grip stays clear for every weapon family.
- `head_face` and `hair` are never covered. `helmet` exists as an optional layer and is absent
  on all fifteen sets, so the head stays bare and the face stays in shadow in every set.

## Component slots

| slot | region | notes |
|---|---|---|
| `helmet` | head | helmet or headgear; absent on all 15 sets so the face stays visible, provided as an optional layer |
| `cuirass` | torso | one worn cuirass covering the chest, the throat, the near shoulder and the scarf at tier 1; the chest plate, the collar, the near pauldron and the scarf separate again at tiers 2 and 3 |
| `chest_plate` | torso | chest and back plate |
| `collar` | torso | collar, gorget, neck cloth |
| `back_attachment` | torso | back ornaments, sheathed weapon mount |
| `pauldron_near` | shoulders | near shoulder |
| `pauldron_far` | shoulders | far shoulder |
| `upper_arm_near` | arms | near upper arm |
| `forearm_guard_near` | arms | near forearm |
| `glove_near` | hands | near hand |
| `belt` | waist | belt and pouches |
| `skirt_front` | waist | front waist cloth |
| `skirt_back` | waist | rear waist cloth |
| `hip_tasset_near` | waist | near hip plate |
| `hip_tasset_far` | waist | far hip plate |
| `thigh_near` | legs | near thigh |
| `thigh_far` | legs | far thigh |
| `shin_near` | legs | near shin |
| `shin_far` | legs | far shin |
| `boot_near` | feet | near boot |
| `boot_far` | feet | far boot |
| `cape` | cloth | cape, secondary motion |
| `scarf` | cloth | long scarf, secondary motion |

## The fifteen sets

### Shadow Hunter (`shadow_hunter`)

agile hunter armor: layered dark leather over matte blackened steel, hooded shoulder mantle pulled back off the head, close-fitting segmented chest guard, leather forearm bracers, narrow belt with pouches, reinforced thigh guards, tall laced boots.

| tier | construction | fracture lines, in this family's own material | energy | extra cloth |
|---|---|---|---|---|
| 1 | practical and worn, minimal ornament, plainly cut plates, visible scuffs | none | faint red rim only | none |
| 2 | strapped plates on shoulders and thighs, a second leather layer over the chest | splits along the seams showing pale steel under the leather | stronger red rim | none |
| 3 | full layered plate over leather, articulated shoulders and thighs, short torn cloak on one shoulder | crisp splits across the chest and near forearm, steel bright in the split | red and violet rim | short torn cloak |

### Iron Reaper (`iron_reaper`)

dark-metal heavy plate: tall gorget, broad chest plate with a rib-cage reaper motif, heavy layered pauldrons, thick vambraces and plated gauntlets, wide segmented belt, heavy cuisses and greaves.

| tier | construction | fracture lines, in this family's own material | energy | extra cloth |
|---|---|---|---|---|
| 1 | blunt and heavy, thick unornamented plates, wide simple pauldrons, low collar | none | cold red rim only | none |
| 2 | raised gorget, second rib plate layer, ridged reaper ribs, heavier gauntlets | cracks along the rib motif, dull red heat inside the crack | red rim with dull heat in the cracks | none |
| 3 | tall spiked gorget, layered shoulder plates with a rising rib cage, segmented plate skirt | cracks across the chest, the ribs and both forearms, heat in the plate edges | red and violet rim, heat in the plate edges | none |

### Night Stalker (`night_stalker`)

low-profile agile armor: wrapped cloth, soft leather, thin dark plates, wrapped collar that leaves the face open, thin layered shoulder plates, wrapped forearms and hands, low belt, wrapped thighs, slim boots.

| tier | construction | fracture lines, in this family's own material | energy | extra cloth |
|---|---|---|---|---|
| 1 | mostly cloth and thin leather with a few small plates, matte and light-absorbing | none | faintest red edge light | none |
| 2 | overlapping cloth wraps, thin segmented plates down the spine and ribs, wrapped hands with claw-like fingertips | a split seam in the cloth, dark beneath it | restrained violet bleed | none |
| 3 | dense layered cloth with narrow articulated plates, long torn scarf from the collar, sharp plated points at elbows and knees | splits across the chest and near forearm, dark beneath the cloth | red and violet rim | long torn scarf |

### Infernal Armor (`infernal`)

blackened plate with infernal accents: heat vents and ember channels in the chest and forearms, heavy collar, broad pauldrons with cracked edges, ragged waist wrap, plated thighs, shins and boots.

| tier | construction | fracture lines, in this family's own material | energy | extra cloth |
|---|---|---|---|---|
| 1 | restrained infernal detail, a few narrow ember seams in the chest and one forearm | none | dull orange ember seams | none |
| 2 | wider ember channels branching across chest, pauldrons and thighs, cracked plate edges | ember-orange fractures merging with the channels | dull red cracked edges, faint heat shimmer | none |
| 3 | lattice of ember channels across chest, both forearms and both shins, heavy spiked collar, layered skirt plates | ember-orange fractures merged with the ember veins | controlled infernal glow, red and violet rim | none |

### Void Sovereign (`void_sovereign`)

black plate with void geometry: sharp angular plates, floating shard motifs at shoulders and back, high collar, layered chest plates with an eclipse sigil, long ragged skirt, plated thighs, shins and boots.

| tier | construction | fracture lines, in this family's own material | energy | extra cloth |
|---|---|---|---|---|
| 1 | angular plain plates with sharp edges, simple eclipse sigil, two floating shards at one shoulder | none | cold violet rim | none |
| 2 | layered angular plates with deep bevels, sigil ringed by fine lines, shard clusters at both shoulders | violet light in the splits along the bevels | violet light bleeding from seams | none |
| 3 | intricate angular platework, full eclipse ring behind the shoulders, floating shard crown at the back | violet light through the splits on the chest and both forearms | void light through every seam, dominant violet rim with red near side | none |

## Progression rules across tiers

The structure of the ladder is set-wide and the material of it is the family's own. Those are two
rules, and conflating them is how a gold line got into a matte cloth set.

- **What changes at a tier is set-wide.** Tier 1 is the plainest construction of the family: fewer
  plates, no fracture lines, weakest energy. Tier 2 adds reinforcement and the first fracture lines,
  without changing the family's silhouette identity. Tier 3 is the finished harness: full plate
  coverage, crisp fractures, both rim lights, and the family's signature cloth piece where it has one.
  That shape holds for every family and should.
- **What the change is made of is the family's own, and it is named in that family's language.** The
  fracture in shadow_hunter's leather shows pale steel beneath it; iron_reaper's crack carries dull
  red heat; night_stalker's cloth splits and something dark shows through; infernal's fractures are
  ember-orange because that family is ember heat; void_sovereign's splits carry violet light because
  that family is void geometry. None of the fifteen sets carries gold in its own description, so no
  set's fracture is gold.
- **Where a family has no material for a cell, the cell is a gap and says so.** A plausible filler
  borrowed from the nearest family is how violet got into a set that has no violet, and a gap in the
  ladder is a question for the next person, which a filler is not.
- **The red and violet rim at tier 3 is not a family material.** It is the character's own two-sided
  lighting, red rim light on the near side and violet on the far side, fixed in the character identity
  lock and the same in every family and every row. void_sovereign reads violet-dominant because violet
  is that family's material as well; the others keep the convention's rim and nothing more.
- A tier never adds height or changes the baseline. Shoulder width may grow by at most 6 percent
  from tier 1 to tier 3.

## Where the gold rule actually lives, and how far it travelled

Gold fracture lines are real in this set, and they belong to one thing: the character's own canonical
armour, which `NERO/docs/character_block.md` fixes as matte black plate carrying thin gold fracture
lines in a web across the chest, the pauldrons and the greaves, with the sentence that settles the
boundary, "the gold belongs to the armour and never to the weapon". That is the authority, and the
weapon blocks' paragraph about gold on the armour is correct because it is about that armour.

The fifteen modular sets are a different thing, and none of their own descriptions carries gold. So
the gold column in their tier tables was the character's armour rule copied into five sets whose
language does not carry it, and it landed worst where it fitted least, a thin gold thread on a matte
cloth seam. That is the same class of defect as the weapon negative that forbade gold on every weapon:
one sentence about the character's armour, applied to things it was not about.

## What the weapon negatives do to these sets

None of the fifteen sets carries a negative of its own: the negative vocabulary lives on the weapons,
and the check below asks what the weapon negatives would do if they were ever pointed at armour.

- `iron_reaper` is untouched by any weapon negative.
- `shadow_hunter` and `void_sovereign` match two weapon negatives on the nouns *plate* and *guard*,
  which are a chest plate and a shoulder guard here and a striking plate and a crossguard there. A
  shared noun is not a shared object, and the check names these as vocabulary collisions.
- `night_stalker`, `infernal` and `void_sovereign` each carry violet or red light that five weapon
  negatives would forbid if those negatives were applied set-wide. That is the gold defect in reverse:
  five families' ban on their own glow would delete three armour sets' own material. It is why those
  negatives stay weapon-scoped and are never applied to a set, and the check reports them rather than
  failing anything.

Instrument: `NERO/tools/armour_negative_check.py`, report at
`NERO/manifests/armour_vs_weapon_negatives_2026-12-10.json`. It reproduced no known answer first, so it
is a report and not a validated gate.

## Restrictions

- Sealed gauntlets (Iron Reaper 2-3, Void Sovereign 2-3) suppress `glove_far` on two-handed
  weapons; the weapon-hand variant is used instead.
- War Claws replace both gloves; the set keeps only its forearm guards.
- Infernal ember channels are recoloured to void violet on the Eclipse form.
- Long cloth (Night Stalker tier 3 scarf) moves to the far side for wide-arc weapons.
