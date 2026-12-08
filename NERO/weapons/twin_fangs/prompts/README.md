# TWIN FANGS frame prompts

One text file per frame, 80 in total. `master_twin_fangs.png` is the approved family master: NERO base
form, side view facing +X, 1024x1024, real alpha, feet on y=968. Every frame is generated from it.

## What each file is

Each `<TAG>-<ANIMATION>-F<nn>.txt` is the complete prompt for exactly one frame of one animation.
The tag is the first line of the file and the filename, so a generated image can be bound to its
frame by the tag it was sent with, never by matching prompt text afterwards. Near-identical prompts
give false text matches, so bind by the tag.

| animation | frames | prompt tags |
|---|---|---|
| `IDLE` | 6 | TF-IDLE-F01, TF-IDLE-F02, TF-IDLE-F03, TF-IDLE-F04, TF-IDLE-F05, TF-IDLE-F06 |
| `WALK` | 8 | TF-WALK-F01, TF-WALK-F02, TF-WALK-F03, TF-WALK-F04, TF-WALK-F05, TF-WALK-F06, TF-WALK-F07, TF-WALK-F08 |
| `RUN` | 8 | TF-RUN-F01, TF-RUN-F02, TF-RUN-F03, TF-RUN-F04, TF-RUN-F05, TF-RUN-F06, TF-RUN-F07, TF-RUN-F08 |
| `BLOCK` | 4 | TF-BLOCK-F01, TF-BLOCK-F02, TF-BLOCK-F03, TF-BLOCK-F04 |
| `HIT` | 3 | TF-HIT-F01, TF-HIT-F02, TF-HIT-F03 |
| `ATTACK_1` | 6 | TF-ATTACK_1-F01, TF-ATTACK_1-F02, TF-ATTACK_1-F03, TF-ATTACK_1-F04, TF-ATTACK_1-F05, TF-ATTACK_1-F06 |
| `ATTACK_2` | 8 | TF-ATTACK_2-F01, TF-ATTACK_2-F02, TF-ATTACK_2-F03, TF-ATTACK_2-F04, TF-ATTACK_2-F05, TF-ATTACK_2-F06, TF-ATTACK_2-F07, TF-ATTACK_2-F08 |
| `SPECIAL_ATTACK` | 10 | TF-SPECIAL_ATTACK-F01, TF-SPECIAL_ATTACK-F02, TF-SPECIAL_ATTACK-F03, TF-SPECIAL_ATTACK-F04, TF-SPECIAL_ATTACK-F05, TF-SPECIAL_ATTACK-F06, TF-SPECIAL_ATTACK-F07, TF-SPECIAL_ATTACK-F08, TF-SPECIAL_ATTACK-F09, TF-SPECIAL_ATTACK-F10 |
| `JUMP` | 6 | TF-JUMP-F01, TF-JUMP-F02, TF-JUMP-F03, TF-JUMP-F04, TF-JUMP-F05, TF-JUMP-F06 |
| `FALL` | 4 | TF-FALL-F01, TF-FALL-F02, TF-FALL-F03, TF-FALL-F04 |
| `GET_UP` | 5 | TF-GET_UP-F01, TF-GET_UP-F02, TF-GET_UP-F03, TF-GET_UP-F04, TF-GET_UP-F05 |
| `DEATH` | 6 | TF-DEATH-F01, TF-DEATH-F02, TF-DEATH-F03, TF-DEATH-F04, TF-DEATH-F05, TF-DEATH-F06 |
| `VICTORY` | 6 | TF-VICTORY-F01, TF-VICTORY-F02, TF-VICTORY-F03, TF-VICTORY-F04, TF-VICTORY-F05, TF-VICTORY-F06 |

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
                       {"file_path":"weapons/twin_fangs/t1/weapon_twin_fangs_t1_sprite_v01.png"}]' \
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
