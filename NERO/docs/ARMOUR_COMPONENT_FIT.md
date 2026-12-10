# The armour component fit

`NERO/tools/prep_armor_component.py` takes one raw draw and puts it on the rig's side view. It writes the placed
piece and a `.fit.json` beside it that records every number it used. The rules below are the ones it enforces; the
code carries the same text next to each rule, because the fit is where they are read.

## What it does, in order

1. Matte the raw with the tree's own rule (`matte_sheet.matte`), so a piece comes out of the pipeline already clean
   and the matte is never a pass somebody has to remember to run at the end.
2. Count the pieces in the draw. A draw holding two comparable objects is refused by name. The Shadow Hunter tier-1
   chest plate draws the same plate from the front and from the back, side by side; fitted as one object it landed
   on the body twice and no margin or edge test noticed.
3. Read the piece's own long axis and its extent along the bone it belongs to.
4. Rotate onto the bone **only where the piece's long axis is within 45 degrees of it**. A limb segment is drawn
   hanging, so the rotation is a correction. A chest plate or a collar is wider than it is tall: its long axis runs
   across the body, and rotating it onto the bone turned it ninety degrees and then sized it off the wrong side.
   Everything else is placed as drawn and scaled by its extent **along** the bone.
5. Scale, then place, then test the margins and the frame edge.

## The span each slot is sized by

| slot | span | why |
| --- | --- | --- |
| `upper_arm_*`, `forearm_guard_*`, `thigh_*`, `shin_*` | the slot's own bone, to its child | the piece covers that bone and nothing else |
| `collar` | neck to chest | the rig's chain does not run the way the piece does |
| `chest_plate`, `torso_underlayer` | chest to pelvis | as above |
| `head_face`, `hair`, `helmet` | head pivot to the crown the scale block fixes | the head's own height is already fixed |
| `boot_*` | **knee to sole**, not ankle to toe | see below |
| pauldrons, gloves, belt, skirt, tassets, cape, scarf, back attachment | no bone span: placed as drawn, no rotation, scaled to the shoulder yoke | a pauldron is sized by the shoulder it covers, not by a bone length |

## The boot rule

The rig's foot bone runs ankle to toe: 79 px, almost horizontal. The drawn boot's long axis is its shaft. Sizing the
shaft to the foot bone shrank the piece to a stub and then hung it off the bottom of the frame, because the piece's
top was placed at the ankle and the boot extends downward from there.

A boot's shaft covers the shin and its sole stands on the ground, so the boot is sized **knee to sole** (268 px on
the 900 px figure, taking `sole_y` from the rig's own scale block, under the ankle rather than at the frame centre).
Its top lands at the knee, its sole lands on the ground line, and its foot comes from the drawing's own proportion
rather than from a bone length the piece was never drawn along.

## What the fit cannot decide

The fit puts a piece where the rig says it goes. It does not judge whether the piece reads as armour at sprite size,
whether it is drawn in the same view as the rig, or whether its light matches. Those are decided by looking at the
placed pieces on the body and at the size they will ship at, and by nothing in this tool.
