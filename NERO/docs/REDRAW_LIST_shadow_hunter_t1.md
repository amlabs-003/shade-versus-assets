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
| `collar` | **fails, for a different reason than the eye first gave** | the bright band across the throat is the rig body's own neck, lit red, and it is there with no collar on the figure at all (NERO/base/body/nero_body_base_side_v01.png, checked by compositing the body alone at sprite size). The collar does not cover it because the raw is not a collar: it is a bust of the whole upper torso - both pauldrons with their spikes, the shoulder scarf, the chest plate and a high collar, all in one draw. The fit places it as one object on the neck and it lands as a spiked shoulder piece. This is a redraw of the slot, and it is also why the composite appeared to have pauldrons on it. |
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
| `cuirass` | **fails on five draws and on the crop, 2026-12-11 to 2026-12-12** | Two text draws and three reference-image draws, then the cuirass lifted out of the one draw that held the side view. The reference route fixed isolation, the fracture rule, the spike and lame count, the rim colour, the layer weight and value separation, and every isolated draw still came back three-quarter front. The crop has the right view and cannot be shipped: the fit sizes a no-bone-span slot by the piece's full width, and the two spike fans make that 373 px, so the plate collapses inside a 52 x 39 px placement; the crop carries its cut edges where the near arm crossed it, a straight cut across the collar top and one loose truncated spike; and it has no flat cut faces because the piece's lower left was never drawn, the arm's shading ends it. Fit boxes: 53 x 56, 52 x 47, 52 x 49, 52 x 45, 52 x 39 px against the ~150 px a cuirass covers. At 171 px every one is a patch on the chest; the crop is a 36-ink-pixel smudge. Raws: `NERO/raws/armor/shadow_hunter/t1/cuirass_t1_draw01..05.png` and `cuirass_t1_crop01.png`; records: `NERO/manifests/cuirass_t1_draw01_2026-12-11.json`, `..._draw02_2026-12-12.json`, `NERO/manifests/cuirass_reference_route_2026-12-12.json`, `NERO/manifests/cuirass_crop_2026-12-12.json`. Next step is a different generator for the component pass. |

## The family-level requirement, above the bright ridge

At 171 px the armour is almost invisible. The bodysuit is near-black and the plates are near-black, and what actually
reads on the assembled figure is the hair, the boot cuffs and one pale edge on the arm. A viewer cannot tell an armoured
character from an unarmoured one at the size the game is played at, and that will be true of tiers two and three for the
same reason.

So every piece in the family has to **separate from the bodysuit in value at 171 px**. A piece the same darkness as the
body under it is texture, not armour, and no amount of specular ridge fixes it. Either the plate is clearly lighter than
the suit, or its silhouette stands off the limb so the dark plate reads against the ground. The pieces that pass
tonight do the second.

The instrument reports the number rather than the verdict. `sprite_read.py` now prints `value_delta_at_sprite`, the
piece's mean luminance at sprite scale less the body's under the same pixels:

| piece | value delta at 171 px |
| --- | --- |
| boot_near | 30.0 |
| shin_near | 25.2 |
| boot_far | 22.7 |
| head_face | 17.6 |
| thigh_near | 17.4 |
| forearm_guard_near | 17.0 |
| shin_far | 16.1 |
| upper_arm_near | 11.1 |
| thigh_far | 10.8 |
| hair | 5.6 |

No threshold is set from these ten. A band drawn from the rows it judges is not a band, and the eye has not yet
separated a passing value from a failing one at family level: the pieces that read here are the ones with silhouette,
not the ones with the highest number. The number is recorded so the first draw can be compared with it, and so a
family that comes back at a delta of five is caught before fifteen sprites exist.

## What the family-level read says

The pieces that pass all pass the same way: one bright specular ridge down the middle of a dark plate, and a
silhouette that is wider than the limb it covers. The pieces that fail all fail the same way: they have detail but
no reading element at 171 px, or their brightest mark is in the wrong place (a cuff, a choker, a halo).

So the redraw brief for this family is not "more detail". It is: **give each piece one bright reading edge on the
side the light comes from, and put its brightest mark where the piece's own form is, never at a seam, a cuff or a
cut.** A piece whose brightest line is its top edge will read as a band of cloth whatever it is drawn as.

## What the instrument says

`NERO/tools/sprite_read.py` measures the two things the eye was finding, so the next family can be screened before
anyone sits down to look: where the piece puts its brightest row, as a fraction of its own height, and how much of
the piece's ink stands outside the body's silhouette at 171 px. The numbers are recorded in
`NERO/manifests/sprite_read_shadow_hunter_t1_2026-12-11.json`.

It reproduced the known answer on the pieces the eye called first: both boots flagged on the bright row at the top
of the shaft (0.000 and 0.004 of the piece's height), shin_near flagged at 0.113, and the four pieces the eye passed
- both thighs, both upper arms - not flagged, with their bright row at 0.72 to 0.88, down the middle of the form
where it belongs.

Its first version did not reproduce it, and that is recorded rather than deleted: the centroid of the brightest
decile sat at 0.40 to 0.59 of the piece's height on every piece in the set, the boots included, so it separated
nothing. The measure was replaced with the row, because the mark the eye finds is a horizontal line, not a mass. No
band was moved to make a piece pass.

Two pieces sit outside it: shin_far at 0.162, just past the 0.15 band while its near pair is flagged, so the band is
a screen and not a verdict; and hair and head_face, flagged at 0.084 and 0.034 on a bright row that is real, the lit
fringe and the mask's top edge, but which is not the fault the eye saw there.

## The far side does not show in a strict side view

The other measure is the one worth carrying into the next family. At 171 px, ink standing outside the body's
silhouette, per piece: shin_near 168 px, boot_near 158, upper_arm_near 104, collar 83, thigh_near 53,
forearm_guard_near 40 - and then upper_arm_far 0, thigh_far 4, forearm_guard_far 3, hair 3, shin_far 16, boot_far 16.
Every far-side piece is almost entirely inside the body's own silhouette, because in a strict side view the far limb
is behind the near one.

So a far-side component can be perfectly fitted, correctly drawn and still contribute nothing to the sprite. That is
not a redraw fault and it is not a fit fault: it is a question about the view. Either the far-side slots matter only
where the far limb clears the near one, or the rig's side view has to offset the far limb so it reads. I am not
settling that in a redraw list; it goes to main as a question about the rig.

## Order

1. `chest_plate` (off the tree, the family has no chest without it)
2. `collar`
3. `boot_near`, `boot_far`
4. `forearm_guard_near`, `forearm_guard_far`
5. `head_face`, `hair`
6. the shin cuff note, on the next pass of those two pieces
