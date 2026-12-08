# TWIN FANGS frame prompts

80 files, one per frame, named `<ANIMATION>_f<NN>.txt`. The same 80 files are written to
`NERO/prompts/frames/twin_fangs/`, the house path the drawing lane scans, so this family sits where the
other weapon families sit. Both copies come from one generator and must stay identical.

`master_twin_fangs.png` next to this folder is the approved family master: NERO base form, side view
facing +X, 1024x1024, real alpha, feet on y=968. Every frame is generated from it.

## What each file carries

- The animation context and the phase name for that frame.
- A `LIMB SPEC` line with the numbers for that frame alone: shoulder raise, elbow flexion, the
  gripping hand position, hip and knee flexion, head pitch, foot positions, which foot carries the
  weight, both blade heads and the travel in px from the previous frame.
- The grip and carry clause: the weapon never detaches, floats free, lies on the ground or stands
  beside him, and there is exactly one weapon (TWIN FANGS) in the image.
The pair clause is in every file: one dagger in each hand, both blades visible, exactly two weapons,
neither laid down, and the two hands at different heights and angles. A frame where both hands match
is the wrong frame, and the numbers make that checkable rather than a matter of taste.
- The reach rule: 300 px from grip to tip, and a weapon at full reach stays inside the frame
  with at least 40 px of margin. It binds a short blade at a thrust the same way it binds a polearm.
- The identity block, the framing line and the pure white studio background, which comes back unkeyed and is
  matted downstream. Green turns the black plate black-on-black, and a prompt that asks the model to
  key punches holes in his own highlights.

## Where the numbers come from

Joint angles, haft angle and the row's motion profile come from `NERO/tools/limb_spec.py`, the shared
convention: one arc profile per animation driven by a curve, so a row animates instead of repeating
one pose.

The gripping hand is derived from the arm angles, and the blade head from that hand at the family's
own reach. The shared spec's hand anchors assume a haft held across the body, which is not how a
two-handed twin fangs is carried. Each row is then scaled about its own hands to fit
the canvas margin, so a row keeps its motion and loses only reach; clamping per frame would park
several frames on the limit and hand back a row that passes every static check and does not animate.

## Checks run before these were committed

- 13 rows, 80 files, counts per animation matching the library frame table.
- No row too still to animate under the shared check.
- Every file carries a LIMB SPEC line, the carry clause, the canvas line, the full-reach rule and the
  ground line.
- No two frames in a row share a limb line.
- Every blade head inside the margin: x within 472 px of the body centre line, y between 30 and 928 px
  above the ground line, so the furthest point on the canvas leaves at least 40 px.
- Twin Fangs: no frame with both blades at the same x.
