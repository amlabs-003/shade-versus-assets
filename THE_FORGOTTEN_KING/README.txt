THE FORGOTTEN KING  -  SHADE VERSUS, Chapter 4: The Lost Dynasty
=================================================================

Chapter boss for Chapter 4, Royal Gold. In-game height 224 px (the chapter
boss scale; regular Chapter 4 enemies are 96 px). An ancient king of the lost
dynasty: near-black plate armour with Royal Gold borders, an oversized crown,
one glowing gold eye, two cloak layers, and one massive royal sword.

FILES
-----
base/                    11 separately drawn parts + assembled_preview.png
    head.png             helmet, face hidden, one glowing gold eye
    body.png             near-black gold-bordered torso plate
    front_arm.png        near arm
    back_arm.png         far arm, behind the torso
    front_leg.png        near leg
    back_leg.png         far leg
    crown.png            oversized royal crown, separate from the head
    front_cloak.png      the cloak layer over the body
    back_cloak.png       the long cloak trailing behind
    shoulder_armor.png   both oversized pauldrons
    weapon.png           the massive royal sword
    pivots.json          canvas, ground line, draw order, pivot and bbox per part
    contact_sheet.png    all parts at the same scale
    assembled_preview.png  all 11 layers stacked in draw order
    Base canvas 1024 x 1024, ground line y = 988, standing height 909 px,
    side view facing right. Every part shares that canvas, origin and scale.

animations/              13 animation sheets (one horizontal strip per animation)
    idle.png      6 frames      walk.png           8 frames
    run.png       8 frames      block.png          4 frames
    hit.png       3 frames      attack_1.png       6 frames
    attack_2.png  8 frames      special_attack.png 10 frames
    jump.png      6 frames      fall.png           4 frames
    get_up.png    5 frames      death.png          6 frames
    victory.png   6 frames
    frames/<anim>/NN.png      individual transparent frames
    contact_<anim>.png        light-background contact sheet per animation
    <anim>.mp4                preview video per animation
    raw_dims.json             source size and aspect for every frame

    Frame canvas 1280 x 900, ground line y = 840, standing height 591 px,
    body centre x = 540, every frame facing right.

effects/                 6 effect sprites, 512 x 512 per frame, transparent
    royal_sword_slash.png      royal_ground_shockwave.png
    royal_judgment_energy.png  royal_impact_burst.png
    royal_block_effect.png     royal_death_effect.png
    Each is a 6-frame horizontal strip, 3072 x 512, gold palette only.

METHOD
------
Every animation frame is an individually drawn pose generated from the approved
master drawing, not a rig, not a rotated part, not a tween. Each raw was matted
to real alpha, then scaled by its measured figure bbox to 591 px standing height
and placed on the fixed 1280 x 900 canvas at ground line 840. Source raws vary
in aspect, so no frame is placed by canvas fraction; see animations/raw_dims.json.
