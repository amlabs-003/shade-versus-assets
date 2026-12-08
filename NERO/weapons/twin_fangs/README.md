# TWIN FANGS (twin_fangs)

Weapon family for NERO in SHADE VERSUS. Three visual tiers, one weapon identity, one animation
set of 80 frames across 13 sheets. Contract: PROMPT 03/04 of NERO_modular_asset_prompts.md in
amlabs-003/shade-versus-prompts.

13 sheets, 80 frames, one animation set shared by all three tiers.

## Grip and attachment

One compact dagger in each hand: grip_far for the character's left, grip_near for the right, z 84 and 88. Both hands and both blades move independently. Two blades, never one sword, and neither dagger is ever fused into the hand.

## Tiers

| tier | construction | material | fitting | edge |
|---|---|---|---|---|
| t1 | matched pair of compact curved single-edged daggers, short wrapped grips, small round pommels | matte dark steel | plain iron | thin red edge line |
| t2 | same pair, hooked tips, gold fracture lines | dark steel with gold fracture lines | iron with gold inlay | red edge glow |
| t3 | same pair, black steel with gold-etched spines, sharp hooks, violet thread grips | black steel | blackened gold | bright red edges |

Tiers change material, finish and restrained effects only. The construction is the same at every
tier, which is what keeps the family recognisable.

## Frame inventory

| animation | frames | status | gate set |
|---|---|---|---|
| `IDLE` | 6 | planned |  |
| `WALK` | 8 | planned |  |
| `RUN` | 8 | planned |  |
| `BLOCK` | 4 | planned |  |
| `HIT` | 3 | planned |  |
| `ATTACK_1` | 6 | planned |  |
| `ATTACK_2` | 8 | planned |  |
| `SPECIAL_ATTACK` | 10 | planned |  |
| `JUMP` | 6 | planned |  |
| `FALL` | 4 | planned |  |
| `GET_UP` | 5 | planned |  |
| `DEATH` | 6 | planned |  |
| `VICTORY` | 6 | planned |  |

Delivered sheets live at `anim/twin_fangs/`, the path `asset_manifest.json` declares.
Effects are defined in `twin_fangs_effects.json`, showcase poses in `twin_fangs_showcase.json`.

## Gate record

Each delivered row states the gate set it actually passed. The `standing` set checks silhouette
height scaled to 900 px, feet on baseline y=968 +/-2, subject coverage 0.12-0.40, the full
silhouette inside the 1024 canvas, genuine alpha, and 1024x1024 per frame, and records the numbers
per frame in the manifest fragment.

The `head-shape` gate is built but **not in force**. Its probe finds the head by shape, but it
inflates when a blade or a raised arm crosses the top band, so no row has been accepted on it.
Do not assume it was applied.

## Production notes, learned the hard way

- **Generate on pure white, not green.** Green plate came back as black on animation prompts, and
  a dark background key eats his interior: the face and torso vanish because the character is
  almost as dark as the plate. The render comes back unkeyed, white and all: a prompt that asks the
  model to key punches holes in his own highlights, and the matte is applied downstream.
- **Check the fringe at 100 percent on a dark canvas**, not on the plate colour. A halo is
  invisible on a light preview and obvious on his dark canvas.
- **Pose text has to name the limbs.** "Same stance, blade higher" produced near-identical frames.
  Naming the arm, the torso rotation, the weight foot and the blade path produced real motion.
- **One frame per generation, all frames of a row from the same approved master**, with the master
  as reference image 2 so scale and framing hold.
- The face stays a shadowed identity layer. The approved reference has no readable features and
  none are invented.

## What remains

- 13 of 13 rows still to generate (IDLE, WALK, RUN, BLOCK, HIT, ATTACK_1, ATTACK_2, SPECIAL_ATTACK, JUMP, FALL, GET_UP, DEATH, VICTORY), blocked by the platform image cap of 210 images per day.
- The five effect layers, once the rows they align to exist.
- The three front-facing showcase poses.

Everything needed to finish is kept: family master, 80 tagged frame prompts, the keying,
normalising and sheet pipeline, and the per-frame number records.
