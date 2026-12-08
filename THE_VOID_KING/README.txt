SHADE VERSUS - THE VOID KING
Chapter 5, THE VOID REALM. Visual theme: void purple. Final chapter boss.
In-game height 224 px. Drawn body height 591 px on a 1280x900 frame. Ground line y=840.

STATUS: WORK IN PROGRESS - NOT A PLAYABLE PACK
This archive holds the finished frames only, as of 2026-12-08 07:31 EET.

Frames placed: 44 of 80.
Complete animations: attack_1 (6/6), attack_2 (8/8).
Partial: special_attack 9/10, walk 7/8, idle 4/6, run 4/8, block 3/4, hit 2/3, jump 1/6.
Not started: fall, get_up, death, victory.

Missing on purpose, not yet drawn:
- the 14 base layers on 1024x1024, pivots.json and assembled_preview.png
- the 8 effect sprites at 512x512 (their definitions are in effects/effects.json)
- the animation sheets, contact sheets and mp4s
- the final zip

Blocked by the account's daily image limit (210 per day), which resets at the user's local midnight.

HOW THE FRAMES WERE MADE
Every frame was generated image-to-image from the approved character, with the previous frame as a
second reference, then matted to real alpha and placed by one fixed scale for the whole set.
Each frame was gated on: identity against the master, the crown reading (three or four floating
components, none above the head line), three palm-sized stone slabs on his left plus at most one
fragment on his right, the weapon tip about 1 px above the ground line on grounded frames, and no
clipping at any edge. Frames whose art arrived with loose pieces were trimmed, and every trim is
recorded in the pack's status notes.

FILES
animations/frames/<animation>/<NN>.png   one PNG per frame, 1280x900, transparent
manifest.json                            the published 15-key manifest plus an explicit status block
effects/effects.json                     the 8 effect layer definitions with measured anchors
