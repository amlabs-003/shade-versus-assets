# NERO forms: modular component breakdown

Five states of one character, not five designs. The rig never changes, so any form can wear any
armor set and carry any weapon. Progression is carried by detail, material and energy, never by
a new silhouette.

## Shared layer set

Every form is assembled from the same slots:

| slot | role | region |
|---|---|---|
| `head_face` | identity | head |
| `hair` | identity | head |
| `helmet` | optional | head |
| `torso_underlayer` | base | torso |
| `chest_plate` | armor | torso |
| `collar` | armor | torso |
| `back_attachment` | armor | torso |
| `pauldron_near` | armor | shoulders |
| `pauldron_far` | armor | shoulders |
| `upper_arm_near` | armor | arms |
| `upper_arm_far` | armor | arms |
| `forearm_guard_near` | armor | arms |
| `forearm_guard_far` | armor | arms |
| `glove_near` | armor | hands |
| `glove_far` | armor | hands |
| `belt` | armor | waist |
| `skirt_front` | cloth | waist |
| `skirt_back` | cloth | waist |
| `hip_tasset_near` | armor | waist |
| `hip_tasset_far` | armor | waist |
| `thigh_near` | armor | legs |
| `thigh_far` | armor | legs |
| `shin_near` | armor | legs |
| `shin_far` | armor | legs |
| `boot_near` | armor | feet |
| `boot_far` | armor | feet |
| `cape` | cloth | cloth |
| `scarf` | cloth | cloth |

## Per form

### Base Form (`base`)

- Progression: layered matte black plate, gold fracture lines, red near-side rim light, violet far-side rim light, ragged waist wrap and skirt, spiked pauldron on the right shoulder.
- Energy: none beyond rim light.
- Silhouette delta from Base: baseline silhouette.
- Reference anchor: matches the approved reference most closely; establishes the canonical rig.
- Identity checks that must pass in every frame: spiky black hair with violet edge, face in shadow with no readable features, torn skirt silhouette, gold fracture lines running gold to orange across the plate.

### Awakened (`awakened`)

- Progression: the gold fracture lines begin to carry a faint violet light, the pauldron gains one extra layered plate, the blade edge burns a little hotter.
- Energy: low, confined to the fracture lines.
- Silhouette delta from Base: plus one pauldron plate, no silhouette break.
- Reference anchor: same character, restrained awakening accents.
- Identity checks that must pass in every frame: same hair, same face shadow, same skirt silhouette.

### Ascended (`ascended`)

- Progression: articulated plate seams, gold inlay channels, a taller collar, segmented greaves, the skirt lengthened by one torn panel.
- Energy: medium, channeled through the inlay.
- Silhouette delta from Base: taller collar, longer skirt panel.
- Reference anchor: same character, refined advanced detail.
- Identity checks that must pass in every frame: same hair, same face shadow, same fracture-line web, now faintly lit.

### Elite (`elite`)

- Progression: full plate coverage with polished facets, reinforced joints, a two-layer skirt, a heavier pauldron with a second spike.
- Energy: medium-high, fracture lines fully lit.
- Silhouette delta from Base: broader shoulders, two-layer skirt.
- Reference anchor: same character, premium battle-ready finish.
- Identity checks that must pass in every frame: same hair, same face shadow, same pauldron spikes.

### Eclipse Form (`eclipse`)

- Progression: black-violet gradient plate, an eclipse ring motif behind the shoulders, void light bleeding from every seam, the ragged skirt kept as the identity signature.
- Energy: high, dominant violet with red on the near side.
- Silhouette delta from Base: eclipse ring behind the shoulders, otherwise the Base silhouette is preserved.
- Reference anchor: same character, most advanced state; cohesive eclipse and void language.
- Identity checks that must pass in every frame: same hair silhouette, same face shadow, torn skirt kept, red near-side rim kept as the constant identity mark.

## Build order for a form

1. `torso_underlayer` and the limb layers from the Base Form body, retinted only if the form's
   material changes.
2. `head_face` and `hair` layers: identical across all five forms. Identity is not a progression
   variable.
3. The form's plate layers, in `layer_order`.
4. The form's energy accents: `fx_aura_back` at z 80 and `fx_weapon_front` at z 92.

## What must not change between forms

- Head, face shadow, hair silhouette.
- Torn skirt silhouette (it may gain one panel at Ascended and Elite).
- Blade profile and red edge on the near-side weapon.
- Height, baseline, hip and shoulder width inside 3 percent.
