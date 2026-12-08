# SHADOW BLADE frame prompts

One text file per frame, 80 in total. `master_shadow_blade.png` is the approved family master: NERO base
form, side view facing +X, 1024x1024, real alpha, feet on y=968. Every frame is generated from it.

## What each file is

Each `<TAG>-<ANIMATION>-F<nn>.txt` is the complete prompt for exactly one frame of one animation.
The tag is the first line of the file and the filename, so a generated image can be bound to its
frame by the tag it was sent with, never by matching prompt text afterwards. Near-identical prompts
give false text matches, so bind by the tag.

| animation | frames | prompt tags |
|---|---|---|
| `IDLE` | 6 | SB-IDLE-F01, SB-IDLE-F02, SB-IDLE-F03, SB-IDLE-F04, SB-IDLE-F05, SB-IDLE-F06 |
| `WALK` | 8 | SB-WALK-F01, SB-WALK-F02, SB-WALK-F03, SB-WALK-F04, SB-WALK-F05, SB-WALK-F06, SB-WALK-F07, SB-WALK-F08 |
| `RUN` | 8 | SB-RUN-F01, SB-RUN-F02, SB-RUN-F03, SB-RUN-F04, SB-RUN-F05, SB-RUN-F06, SB-RUN-F07, SB-RUN-F08 |
| `BLOCK` | 4 | SB-BLOCK-F01, SB-BLOCK-F02, SB-BLOCK-F03, SB-BLOCK-F04 |
| `HIT` | 3 | SB-HIT-F01, SB-HIT-F02, SB-HIT-F03 |
| `ATTACK_1` | 6 | SB-ATTACK_1-F01, SB-ATTACK_1-F02, SB-ATTACK_1-F03, SB-ATTACK_1-F04, SB-ATTACK_1-F05, SB-ATTACK_1-F06 |
| `ATTACK_2` | 8 | SB-ATTACK_2-F01, SB-ATTACK_2-F02, SB-ATTACK_2-F03, SB-ATTACK_2-F04, SB-ATTACK_2-F05, SB-ATTACK_2-F06, SB-ATTACK_2-F07, SB-ATTACK_2-F08 |
| `SPECIAL_ATTACK` | 10 | SB-SPECIAL_ATTACK-F01, SB-SPECIAL_ATTACK-F02, SB-SPECIAL_ATTACK-F03, SB-SPECIAL_ATTACK-F04, SB-SPECIAL_ATTACK-F05, SB-SPECIAL_ATTACK-F06, SB-SPECIAL_ATTACK-F07, SB-SPECIAL_ATTACK-F08, SB-SPECIAL_ATTACK-F09, SB-SPECIAL_ATTACK-F10 |
| `JUMP` | 6 | SB-JUMP-F01, SB-JUMP-F02, SB-JUMP-F03, SB-JUMP-F04, SB-JUMP-F05, SB-JUMP-F06 |
| `FALL` | 4 | SB-FALL-F01, SB-FALL-F02, SB-FALL-F03, SB-FALL-F04 |
| `GET_UP` | 5 | SB-GET_UP-F01, SB-GET_UP-F02, SB-GET_UP-F03, SB-GET_UP-F04, SB-GET_UP-F05 |
| `DEATH` | 6 | SB-DEATH-F01, SB-DEATH-F02, SB-DEATH-F03, SB-DEATH-F04, SB-DEATH-F05, SB-DEATH-F06 |
| `VICTORY` | 6 | SB-VICTORY-F01, SB-VICTORY-F02, SB-VICTORY-F03, SB-VICTORY-F04, SB-VICTORY-F05, SB-VICTORY-F06 |

## Rules that are inside every prompt file

1. One pose per generation. Never a grid, strip or sheet in one image.
2. Flat pure white background. Green plate comes back black on these prompts, and a dark background
   cannot be keyed without eating his interior.
3. Reference order: image 1 approved NERO reference, image 2 the family master, image 3 the tier-1
   weapon sprite.
4. After generating, check the silhouette edge at 100 percent on a dark canvas.

## Running a frame

```
tools image edit --model-mode smart --image-size 1K --aspect-ratio 1:1 \
  --reference-images '[{"file_path":"<approved NERO reference>"},
                       {"file_path":"<this family master>"},
                       {"file_path":"weapons/shadow_blade/t1/weapon_shadow_blade_t1_sprite_v01.png"}]' \
  --prompt-file "<TAG>-<ANIMATION>-F<nn>.txt" --output-filename "<TAG>.png"
```

Then key the white plate on a luminance ramp of 205 to 242, scale the silhouette to 900 px, put the
feet on y=968 and the body centre line on x=512, and assemble the row as one horizontal sheet,
frames exactly 1024x1024, `frames x 1024` wide. Record the per-frame numbers.

## The LIMB SPEC block

Every prompt carries a `LIMB SPEC` line with the numbers for that one frame: shoulder raise, elbow
flexion, wrist height above the ground line, hip and knee flexion, head pitch, the front and back
foot positions either side of the body centre line, which foot carries the weight, and the weapon
head's position with its travel in px from the previous frame. Angles are degrees from the neutral
joint, side view facing right, ground line y=968, body centre line x=512.

This exists because mood words ("blade higher", "same stance") produce near-identical frames, and a
row of near-identical frames passes every static gate and is still a dead animation. Judge a
generated frame against the numbers, not against whether it looks like a good picture. Twin Fangs
runs its two hands off separate phases, so the blades are at different shoulder and wrist values in
the same frame; a frame where both hands match is wrong.

The numbers come from `limbspec.py` in the lane's workspace, which derives them from an arc profile
per animation. If a row has to be rebuilt, rebuild the numbers first, not the pictures.
