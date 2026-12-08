# VOID WARRIOR - chapter 5, THE VOID REALM, VOID PURPLE

WORK IN PROGRESS. 31 of 80 frames. Canvas 1024x640, ground line 600, body height 338 px crown to
sole on every frame, print scale 0.379. Faces right, one dark corrupted sword, no text, no background.

## Row lengths (stated, not implied)
idle 6 | walk 8 | run 8 | block 4 | attack_1 5

## Rows complete and gated (31 frames)
- idle 6/6 - blade angle, band +/-10 of the 47.2 deg master: 47.4, 47.5, 49.6, 39.6, 42.3, 54.7
- walk 8/8 - tip height above the ground line, band 0..169 px; reads as a walk cycle on the strip
- run 8/8 - tip trailing behind the figure centre, >= 40 px (direction hard, attitude warn only);
  reads as one charge on the strip
- block 4/4 - blade angle, band 20 anchored on frame 02: -33.2, -27.5, -24.9, -25.9; one held guard
- attack_1 5/6 - frames 01-05 pass the swing gate

## attack_1 is FIVE frames, not six
The follow-through (frame 06) could not be drawn: three separate wordings each returned a blade that
swings back UP after the cut (step deltas ending -2.3 then +54.7). A derived frame was then built from
frame 05 - body, hand and feet kept, only the blade carried further along its arc to the ground line -
and it was rejected on sight: the vacated area filled black and read as a second sword, the rotated
blade crossed the torso, and the guard seam did not blend. A frame that looks pasted is a defect in
every replay of the animation, so the row ships as five frames and this line is the record of why.

## Gates every accepted frame passed
- crown-to-sole 337-339 px; raster aspect 1.50:1 landscape; plain white background at source
- weapon gate per row, declared in packs/VOID_WARRIOR.weapon.json (mode, reference, band, carry source)
- pack-wide md5 uniqueness: 31 frames, 31 unique images

## Provenance
PROVENANCE.md holds the thread index built from the Meta AI sidebar sweep: thread id, every prompt
bubble's length and closing words, the gallery image name, and which prompt each bubble matches.
Verified: idle 02 (bubble 1528 chars == typed 1528, nothing truncated) and block 04 (thread bc19daee,
gallery image_20261208_032152, md5 7172df5f). The remaining accepted frames are recorded as
provenance UNVERIFIED - their threads were not reached within the sweep cap, which is a limit of the
walk, not a defect in the frames.

## Not yet built
hit 3, attack_2 8, special_attack 10, jump 6, fall 4, get_up 5, death 6, victory 6, the 6 effects,
green sheet, videos, contacts, manifest, package. No zip yet.
