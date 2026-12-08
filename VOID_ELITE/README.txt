SHADE VERSUS - VOID ELITE
Chapter 5 - THE VOID REALM, void purple, elite enemy, in-game size 160 px

WHAT IS IN THIS PACK
  base/                  the 10 separate transparent layers of the character, 1024x1024,
                         plus assembled_preview.png, pivots.json and this README
  assembled_preview.png  the character assembled from the 10 layers, transparent
  animations/            one transparent row sheet per animation, 1024x640 per frame,
                         plus animations/frames/<name>/ with the individual frames
  contact/               one light-background contact sheet per animation, frame numbers
                         and the ground line drawn on it
  contact_sheet_all.jpg  every per-animation contact sheet stacked
  effects/               the 6 separate effect sprites, 6 frames of
                         512x512 each, plus effects/frames/<name>/
  video/                 one mp4 per animation at that animation's real fps
  all_animations.mp4     every animation in order
  manifest.json          frame counts, fps, loop flags, canvas, ground line and paths

METHOD
  Every frame is its own drawing. No rig, no rotated cut-outs, no tween between
  frames. Each frame was generated image-to-image from the approved master, with
  a short prompt naming the character's fixed identity and exactly one pose
  change, then matted to real alpha and placed at one fixed scale on one canvas
  with one ground line.

SPEC
  Canvas        1024 x 640 RGBA, real alpha, no background, no text
  Facing        right, side view
  Ground line   y = 600. Lowest solid pixel of a grounded frame sits on it.
                Airborne frames are lifted off it.
  Scale         every frame normalised so the drawn figure is 422 px tall
                (measured on the dense body, so a blade tip above the head or past
                the feet does not shrink the character). Lying frames are
                normalised by body length instead.
  Body x        torso centre pinned to x = 460, so the character does not
                slide sideways between frames or between animations.
  In game       scale the frame by 0.379 for the 160 px
                size, 0.303 for the 128 px size.

BASE
  base/          the 10 layers (head, body, front_arm, back_arm, front_leg,
                 back_leg, weapon, front_shoulder_armor, back_shoulder_armor,
                 floating_armor_fragment), all 1024x1024 RGBA cut from one master
                 drawing, plus pivots.json with the pivot, bbox and draw order of
                 each. Joints overlap by design so a limb swings without a gap.
                 The weapon, both shoulder armour pieces and the floating fragment
                 are separate files and stay separately editable.
  base/assembled_preview.png   the layers stacked, i.e. the approved character.

ANIMATIONS (frames / fps / loop)
  walk             8    10   yes
  idle             6     8   yes
  run              8    12   yes
  attack_1         6    12   no
  attack_2         8    12   no
  hit              3    12   no
  block            4     8   no
  jump             6    10   no
  special_attack  10    12   no
  victory          6     8   no
  fall             4    10   no
  get_up           5    10   no
  death            6    10   no

Total: 80 frames.

DRIFT AND CONSISTENCY - the straight list
  (measured after the frames are drawn)

ENCLOSED WHITE BACKGROUND
  6 of 80 frames had background that the figure encloses
  matted to opaque white. Those pockets were set to alpha 0 (592 px
  cleared) with a 2 px defringe along the boundary. Nothing was
  rescaled, renormalised or moved: the figure is untouched.

KNOWN QUIRKS
  none recorded yet

EFFECTS
  void_dash_afterimage, purple_blade_trail, void_execution_slash, purple_impact_burst, void_block_effect, void_death_effect
  512x512 RGBA per frame, 6 frames at 12 fps,
  never baked into a character sheet, built for additive or screen blending.
