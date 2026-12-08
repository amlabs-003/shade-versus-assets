## Assembly

1. Load base_body, then base_head_face, then base_hair at the pivots in rig_manifest.part_pivots.
2. Stack the armor components for the chosen set and tier in rig_manifest.layer_order; every
   component is a full 1024x1024 transparent PNG sharing the same origin, so no offset maths is
   needed at runtime.
3. Parent the weapon layer to grip_near (and grip_far for two-handed and paired weapons) at
   z 84 behind the body or z 88 in front. The weapon is never fused into the hand.
4. Play the animation sheet for the weapon family, one frame at a time, 1024x1024 per frame.
5. Draw the effect layer at the z its definition names, over the weapon, additive where declared.

## Import settings

- PNG, RGBA, straight (non-premultiplied) alpha, sRGB, no colour profile embedded.
- Sprite import: never mipmap a sheet; the frames sit edge to edge and mipmapping bleeds one
  frame into the next.
- Sheet import: slice by fixed width (1024), not by transparency, because a wide weapon can
  reach the edge of its own frame.
- Pivot: feet centre at x=512, ground line y=968, so the sheet plays without per-frame offsets.
- Texture compression: keep the alpha channel lossless for sheets; lossy alpha shows as grey
  fringing against dark backgrounds.

## Animation sheets

Delivered sheets live at anim/<family>/anim_<family>_<ANIMATION>_<frames>x1024_v01.png, one
horizontal row, every frame exactly 1024x1024, genuine alpha, character facing +X, ground line
at y=968 and figure height 900px so every frame shares the rig.

Built by tools/build_anim_sheets.py from the model's raw row, then tools/splice_frame.py when a
single frame has to be replaced or cleaned. tools/build_anim_family.py rebuilds a whole family
from tools/anim_raws.json, so a sheet can be reproduced rather than remembered.

# Animation set specification

## Frame counts

| animation | frames | type | what the sheet must show |
|---|---|---|---|
| `IDLE` | 6 | loop | balanced ready stance, weight settled, weapon in its own guard angle |
| `WALK` | 8 | loop | grounded stride with contact, down, pass and up poses per step |
| `RUN` | 8 | loop | committed sprint, torso pitched forward, weapon carried to clear the legs |
| `BLOCK` | 4 | hold | guard pose entered, held, and absorbing a hit |
| `HIT` | 3 | one-shot | impact, recoil, partial recovery |
| `ATTACK_1` | 6 | one-shot | anticipation, active frames, impact, recovery |
| `ATTACK_2` | 8 | one-shot | second attack with distinct body rotation and footwork |
| `SPECIAL_ATTACK` | 10 | one-shot | charge, weapon-specific path, impact, finish |
| `JUMP` | 6 | one-shot | crouch, launch, rise |
| `FALL` | 4 | loop | airborne descent |
| `GET_UP` | 5 | one-shot | from the ground to standing |
| `DEATH` | 6 | one-shot | stagger, collapse, settle |
| `VICTORY` | 6 | one-shot | weapon displayed, identity readable |
| **total** | **80** | | per weapon family |

## Sheet rules

- One animation per file, one horizontal row, frames in play order left to right.
- Every frame is exactly 1024x1024. Sheet width is `frames x 1024`, height 1024.
- Genuine transparency. No checkerboard, white, black or coloured background painted in.
- Character scale, origin, baseline and pivots identical in every frame of every family.
- No clipping, no crop, no frame overlap, no off-canvas weapon or effect.
- No duplicated frames as filler: every frame is a distinct point in motion.
- Gameplay character faces +X.

## Timing

Frame counts are fixed by the brief, so timing comes from playback rate. Suggested rates at 60
fps: IDLE 8 frames per loop iteration, WALK 10, RUN 6, BLOCK 12, HIT 4, ATTACK_1 4, ATTACK_2 4,
SPECIAL_ATTACK 5, JUMP 6, FALL 8, GET_UP 6, DEATH 8, VICTORY 10. Tune per weapon mass: heavier
families hold anticipation and recovery frames longer.

## Effect alignment

Effects are separate layers aligned to the weapon's actual motion in the same frame index. They
never replace or hide the weapon geometry, and they draw at z 92 in front of the weapon.
