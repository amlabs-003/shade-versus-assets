GOLDEN WARLORD - 13 animations, drawn frame by frame
============================================================

SHADE VERSUS - THE LOST DYNASTY. Royal Gold. Class: elite enemy, 160 px in game.
Every frame here is an individually drawn pose. Nothing is rigged, nothing is a rotated
part, and no frame is a tween of another. Each frame was drawn from the approved master
reference, so the armour, the two curved swords, the royal gold trim and the glowing eyes
stay the same across the whole set.

WHAT IS IN THE PACK
-------------------
manifest.json                   frame count, fps, loop flag, ground line, paths
animations/frames/<name>/NN.png individual frames, 1024x640 RGBA, transparent
animations/<name>.png           one row sheet per animation, frames left to right
animations/<name>.mp4           one video per animation at that animation's real fps
animations/contact_<name>.png   light-background contact sheet per animation
base/                           9 character layers cut from the master at
                                1024x1024, plus assembled_preview.png and pivots.json
effects/                        5 effect sprites, one 512x512 RGBA PNG each,
                                same layout as the other packs in the repo
assembled_preview.png           the character assembled from the layers

PREVIEWS
--------
contact_all_13.png              every animation, one row each, in order
all_13_animations.mp4           all 13 played back to back, each at its own fps

SPEC
----
Canvas        1024 x 640, RGBA, real transparency, no background, no text
Facing        right, side view
Ground line   y = 600 on grounded frames. Airborne frames are lifted.
Scale         body height 422 px - the 160 px enemy standard, the same
              standing height as the other chapter 4 packs.
Body x        torso centre pinned to x = 512 so the character does not slide between frames.
Order         walk, idle, run, attack_1, attack_2, hit, block, jump, special_attack, victory, fall, get_up, death

ANIMATIONS
-----------
name             frames  fps  loop
walk               8   10  yes
idle               6    8  yes
run                8   12  yes
attack_1           6   12  no
attack_2           8   12  no
hit                3   12  no
block              4    8  no
jump               6   10  no
special_attack    10   12  no
victory            6    8  no
fall               4   10  no
get_up             5   10  no
death              6   10  no

Total: 80 frames.

DRIFT - the straight list
-------------------------
The frames are drawn one at a time by the model, so the figure is not pixel-identical
between frames. Measured body height per animation (top of the head to the lowest solid
pixel of the body), in the 1024x640 canvas the frames ship in:

name             min  median   max
walk             421    422   422
idle             422    422   422
run              421    422   422
attack_1         421    421   422
attack_2         421    421   422
hit              422    422   422
block            420    422   423
jump             421    421   422
special_attack   421    421   422
victory          421    422   422
fall             422    422   423
get_up           421    422   426
death            370    421   422
FRAME MODES
-----------
Frames 1-74 (everything before the death row) were drawn in the generator's Instant mode,
with the approved master as the only reference image. The six death frames were drawn in
Thinking mode, which gives more dynamic collapsed poses. The mix is recorded here so the
pack is honest about how it was made.

MEASURED AND ACCEPTED (not missed)
----------------------------------
Enclosed-background scan, run on every frame on the green render: 2 hits remain, both soft
near-white haze at the blade-to-hand junction, and both were looked at and kept.
  death 05: 133 px, mean 244
  death 06:  67 px, mean 243
Both are highlights, not background: zeroing them would punch a translucent hole in the
blade exactly where the eye goes. At 160 px in game they are under a pixel.
One real pocket was found and cleared, not kept: death 06, 134 px at bbox 196,505-217,517,
opaque near-white inside the figure, set to alpha 0 with a 2 px defringe.

EFFECT SPRITES
--------------
Painted on a magenta matte, downloaded at 1600x1600 RGB with no alpha channel, and keyed on
distance from the measured corner matte colour - never on the absence of green, which would
eat a purple or violet effect. Despilling took three passes; the one that removed the last
pink bleed from the solid embers was a gold hue clamp (no pixel bluer than green).
golden_death_effect deliberately keeps two small crossed blades at the base of the flare:
this character's whole silhouette is two heavy curved swords, so the last flare of those
blades belongs in it. That is a keep, not an oversight.
