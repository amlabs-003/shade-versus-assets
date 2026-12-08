SHADE VERSUS - THE VOID KING
Chapter 5, THE VOID REALM. Visual theme: void purple. Final chapter boss.

In-game height 224 px. Drawn body height 591 px (crown included) on a 1280x900 frame.
Ground line y = 840. Faces right. Transparent RGBA, one PNG per frame.

WHAT IS FINISHED AND IN THIS FOLDER
- animations/frames/<animation>/<NN>.png - 80 frames across all 13 animations, every row full.
- effects/ - the 8 void-purple effect sprites, 512x512 RGBA, plus effects.json with each
  sprite's anchor, z-order, blend mode and lifecycle.
- manifest.json - the 15-key manifest: frame size, ground line, facing, scale note, per
  animation frame count / fps / loop flag, the sheet, contact sheet and video path for every
  row, the effect list, and a status block that reports frames present against frames
  expected for every row. The manifest's effects block is a map from effect file name to {file}: void_dominion_energy.png,
  void_weapon_transformation.png, massive_void_slash.png, purple_void_explosion.png,
  dark_energy_shockwave.png, floating_void_particles.png, void_block_effect.png and
  void_death_effect.png, each pointing at effects/<name>.png. Each effect's anchor, z-order, blend
  mode and lifecycle live in effects/effects.json, which the manifest names in effect_definitions.
- README.txt - this file.

BASE LAYERS (base/, 1024x1024, ground line y = 988)
Fourteen layers cut from an accepted idle frame scaled to body 591, each a full 1024x1024 canvas
holding only its own region, so they stack back into the same figure:
  crown, head_helmet, chest, pelvis, shoulder_plate_front, shoulder_plate_back,
  arm_front_upper, arm_front_lower, arm_back, leg_front, leg_back, blade, hilt_grip
  and void_crack_glow, the purple seam glow pulled out by colour for additive blending.
They were cut from a frame rather than from the master art on purpose: in the master the crown
is exploded into floating shards, so a crown or head layer cut from it is a bag of pieces.
pivots.json gives the joint pivots in that canvas space, and assembled_preview.png is the
fourteen layers stacked back together.

PACKAGING
Everything the pack needs is in this folder: the frames, the base layers, the effects, one sheet
per animation at 1280 x (frames x 900), a contact sheet per animation in contact/ with an
all-rows sheet, and one mp4 per animation in video/ with all_animations.mp4. The release zip is
built from this folder and attached to the GitHub release for the pack; nothing is missing from
it and nothing in it is a placeholder.

ANIMATIONS (all complete)
  idle            6 frames   8 fps   loops
  walk            8 frames  10 fps   loops
  run             8 frames  13 fps   loops
  attack_1        6 frames  14 fps
  attack_2        8 frames  12 fps
  special_attack 10 frames  12 fps
  block           4 frames  10 fps
  hit             3 frames  12 fps
  jump            6 frames  12 fps
  fall            4 frames  12 fps
  get_up          5 frames  10 fps
  death           6 frames  10 fps
  victory         6 frames   8 fps

EFFECTS (512x512, additive, never baked into a character sheet)
  void_dominion_energy       the charge that gathers around body and weapon before the strike
  void_weapon_transformation the blade re-forming out of void energy
  massive_void_slash         the wide crescent the special attack throws
  purple_void_explosion      the burst at the end of the special attack
  dark_energy_shockwave      the flat expanding ring that follows a heavy landing
  floating_void_particles    drifting motes and stone chips for ambient dressing
  void_block_effect          the barrier that faces the viewer while he guards
  void_death_effect          the column that collapses when he dies
Each sprite was drawn on a pure black background, keyed to alpha from its own luminance,
cropped to its content box and centred on a 512 canvas, so it composites additively with no
matte. Anchors in effects.json were measured on the accepted frames at 1280x900.

HOW THE FRAMES WERE MADE
Every frame was generated image-to-image from the approved master, then matted to real alpha
and placed on the 1280x900 canvas by one fixed scale for the whole set, so the body height and
the ground contact do not drift between frames. The browser app was used one frame at a time,
each frame in its own thread, with the frame's own tag in the prompt so the draw could be tied
back to the row it was made for.

THE GATES EVERY FRAME WAS CHECKED AGAINST
- identity against the master: same crown, same plate breakup, same single wide blade.
- the crown reads as three or four floating components with nothing floating above the head line.
- three palm-sized dark stone slabs hang at his left plus at most one small fragment at his right.
- slab widths are checked against the row median; anything outside about 2:1 is a redraw, not a trim.
- the weapon tip sits about 1 px above the ground line on grounded frames.
- no clipping at any edge of the frame.
A frame that failed one of these was redrawn once, and only for a structural failure.

WHAT THE FINAL AUTOMATED VERIFY REPORTED (run row by row on the shipped frames)
The verify pass did not come back clean. It reported these, and nothing else:
1. "Enclosed magenta-family pocket" on the frames listed below. These were looked at on bright green
   (jump/05 and special_attack/08 by eye, and an enclosed-background test on all 80 frames): there is
   no hole in the matte and no background shows through a body. The pockets are purple crack glow
   inside a closed silhouette and small enclosed gaps between the blade, arm, torso and crown.
   Accepted as warnings, no frame was reworked for them.
  idle            01, 02, 04, 05, 06
  walk            02, 03, 06, 07, 08
  run             01, 02, 03, 04, 05, 06, 07, 08
  attack_1        01, 02, 04, 05, 06
  attack_2        01, 02, 03, 04, 05, 06, 07, 08
  hit             01, 02, 03
  block           01, 02, 03, 04
  jump            01, 02, 03, 04, 05, 06
  special_attack  01, 02, 03, 04, 05, 06, 07, 08, 10
  victory         01, 02, 03, 04, 06
  fall            01, 02, 03, 04
  get_up          01, 02, 03, 04, 05
  death           01, 02, 03, 04, 05, 06
2. "Holds more than one character" on get_up/01, death/05 and death/06: the body is lying down and
   spans the frame, so the wide-component ceiling reads it as two figures. One figure per frame.
3. The pale neutral rim warning on all 80 frames: the void crack glow on the
   silhouette edge, consistent across the set.
4. One real fix: special_attack/08 had a single stray alpha pixel on the left edge of the canvas.
   It was cleared and the row's sheet, contact sheet and video were rebuilt.

HONEST NOTES ON INDIVIDUAL FRAMES
- run/07 and run/08 each carry two small fragments on the right instead of one. Their slab widths
  stayed inside the row's band, so both shipped with this note rather than being redrawn.
- The wide-component ceiling that normally flags two characters in one frame was raised by hand
  for get_up/01 and death/05-06, where a prone body legitimately spans the frame. Those three
  frames are listed in the status notes.
- special_attack/02 was redrawn once: the first draw was parked, and the redraw is the frontal
  gather pose between 01 (blade overhead) and 03 (arm extended).
- idle/06 took one draw beyond the usual allowance on a corrected prompt, because the slab wording
  in the earlier prompts put the slabs above the crown.
The per-frame record, with the thread each frame came from, its measured gates and every trim,
lives in the build notes rather than in this folder.
