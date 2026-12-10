# Shadow Hunter tier 1: the redraw list

## The test

This asset is seen at **171 px tall on screen**. A component passes when it reads correctly at that size on the
side-view body. It fails when it only works at 2x, when it reads as something else, or when it reads as nothing.

## The instrument

Each piece is composited alone on `NERO/base/body/nero_body_base_side_v01.png`, the composite is scaled so the
figure is exactly 171 px tall (scale 0.19 of the 1024 canvas), and the resulting sprite pixels are then enlarged
with nearest-neighbour so the eye judges the pixels that ship rather than a smoothed version of them. The same is
done for the whole set at once. Nothing here is judged from the full-resolution composite.

## Verdicts, piece by piece

| slot | at 171 px | what reads wrong |
| --- | --- | --- |
| `chest_plate` | **off the tree** | the raw holds two pieces, the plate front and back side by side; refused by the fit. Redraw as one piece, in the gameplay side view. |
| `collar` | **fails** | sits high and reads as a bright band across the jaw and the front of the throat: a choker, not a gorget. At sprite size it is the first thing the eye finds on the head, and it puts a light line where the character's chin should be. |
| `forearm_guard_near` | **fails** | reads as a thin pale sliver, not a guard. At 171 px the piece has no silhouette of its own: the arm looks bare with a highlight on it. |
| `forearm_guard_far` | **fails** | same as the near guard. |
| `boot_near` | **fails** | the pale cuff at the top of the shaft is the brightest mark on the whole leg and reads as a sock or a rubber boot's rolled top, not as armour. The boot is also wider than the calf, so the lower leg reads as footwear rather than as a plated shin. |
| `boot_far` | **fails** | same as the near boot. |
| `head_face` | borderline | the mask and the hair merge into one dark mass with a single bright ridge; the mask's lower edge and the jaw do not separate, so the face reads as a shadow under the hair. |
| `hair` | borderline | the silhouette reads as spiked hair, but at sprite size the lit tips read as a magenta halo around the head rather than as lit hair. |
| `shin_near` | passes, one note | the plate reads, but its top edge ends in a bright horizontal line that reads as a knee-high sock cuff, the same defect the boots have. |
| `shin_far` | passes, one note | same. |
| `thigh_near` | passes | plated thigh with a central ridge; reads as armour at sprite size. |
| `thigh_far` | passes | same. |
| `upper_arm_near` | passes | the shoulder-to-elbow plate reads. |
| `upper_arm_far` | passes | reads, though the plate's lower edge stops mid-arm and leaves a dark gap above the forearm. |

## What the family-level read says

The pieces that pass all pass the same way: one bright specular ridge down the middle of a dark plate, and a
silhouette that is wider than the limb it covers. The pieces that fail all fail the same way: they have detail but
no reading element at 171 px, or their brightest mark is in the wrong place (a cuff, a choker, a halo).

So the redraw brief for this family is not "more detail". It is: **give each piece one bright reading edge on the
side the light comes from, and put its brightest mark where the piece's own form is, never at a seam, a cuff or a
cut.** A piece whose brightest line is its top edge will read as a band of cloth whatever it is drawn as.

## Order

1. `chest_plate` (off the tree, the family has no chest without it)
2. `collar`
3. `boot_near`, `boot_far`
4. `forearm_guard_near`, `forearm_guard_far`
5. `head_face`, `hair`
6. the shin cuff note, on the next pass of those two pieces
