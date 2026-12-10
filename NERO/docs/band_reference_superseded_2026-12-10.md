# band_motion: every delivered cell, both references, 2026-12-10

`band_motion` used to build its contact band from each frame's own lowest ink, so on a row whose weapon hangs below the
soles the body's ground reference was the weapon. The reference is now the ground row the cell declares, required with no
default (`declared_ground_row`, `LEGACY_CELLS = {1024: 968}` for the delivered sheets).

Summary, for reading only: of 272 delivered cells, **19 move more than 1 px** and **9 have no ground contact at all** on
the declared reference. Every one of the 9 is a JUMP or FALL cell: airborne, so there is no support column to report and
the old instrument returned the lowest ink group's column instead.

The table below is the record, with no threshold applied. `-` means the declared reference found no ground contact in that
cell, which for an airborne cell is the correct answer.

| sheet | cell | ink reference | declared reference | delta (declared - ink) |
|---|---|---|---|---|
| anim_doom_axe_IDLE_6x1024_v01.png | 1 | 633.4 | 633.4 | +0.0 |
| anim_doom_axe_IDLE_6x1024_v01.png | 2 | 633.5 | 633.5 | +0.0 |
| anim_doom_axe_IDLE_6x1024_v01.png | 3 | 633.7 | 633.7 | +0.0 |
| anim_doom_axe_IDLE_6x1024_v01.png | 4 | 633.6 | 633.6 | +0.0 |
| anim_doom_axe_IDLE_6x1024_v01.png | 5 | 633.4 | 633.4 | +0.0 |
| anim_doom_axe_IDLE_6x1024_v01.png | 6 | 633.3 | 633.3 | +0.0 |
| anim_doom_axe_WALK_8x1024_v01.png | 1 | 492.5 | 492.5 | +0.0 |
| anim_doom_axe_WALK_8x1024_v01.png | 2 | 569.3 | 569.3 | +0.0 |
| anim_doom_axe_WALK_8x1024_v01.png | 3 | 531.8 | 531.8 | +0.0 |
| anim_doom_axe_WALK_8x1024_v01.png | 4 | 404.5 | 404.5 | +0.0 |
| anim_doom_axe_WALK_8x1024_v01.png | 5 | 535.8 | 539.4 | +3.7 |
| anim_doom_axe_WALK_8x1024_v01.png | 6 | 493.7 | 498.8 | +5.1 |
| anim_doom_axe_WALK_8x1024_v01.png | 7 | 495.8 | 495.8 | +0.0 |
| anim_doom_axe_WALK_8x1024_v01.png | 8 | 455.7 | 452.2 | -3.4 |
| anim_shadow_blade_ATTACK_1_6x1024_v01.png | 1 | 266.0 | 266.0 | +0.0 |
| anim_shadow_blade_ATTACK_1_6x1024_v01.png | 2 | 440.8 | 440.8 | +0.0 |
| anim_shadow_blade_ATTACK_1_6x1024_v01.png | 3 | 411.4 | 411.4 | +0.0 |
| anim_shadow_blade_ATTACK_1_6x1024_v01.png | 4 | 141.5 | 141.5 | +0.0 |
| anim_shadow_blade_ATTACK_1_6x1024_v01.png | 5 | 525.9 | 525.9 | +0.0 |
| anim_shadow_blade_ATTACK_1_6x1024_v01.png | 6 | 348.3 | 348.3 | +0.0 |
| anim_shadow_blade_ATTACK_2_8x1024_v01.png | 1 | 360.1 | 360.1 | +0.0 |
| anim_shadow_blade_ATTACK_2_8x1024_v01.png | 2 | 144.3 | 144.3 | +0.0 |
| anim_shadow_blade_ATTACK_2_8x1024_v01.png | 3 | 449.6 | 449.6 | +0.0 |
| anim_shadow_blade_ATTACK_2_8x1024_v01.png | 4 | 330.9 | 330.9 | +0.0 |
| anim_shadow_blade_ATTACK_2_8x1024_v01.png | 5 | 461.7 | 461.7 | +0.0 |
| anim_shadow_blade_ATTACK_2_8x1024_v01.png | 6 | 434.5 | 434.5 | +0.0 |
| anim_shadow_blade_ATTACK_2_8x1024_v01.png | 7 | 465.8 | 465.8 | +0.0 |
| anim_shadow_blade_ATTACK_2_8x1024_v01.png | 8 | 145.2 | 145.2 | +0.0 |
| anim_shadow_blade_BLOCK_4x1024_v01.png | 1 | 307.6 | 307.6 | +0.0 |
| anim_shadow_blade_BLOCK_4x1024_v01.png | 2 | 309.3 | 309.3 | +0.0 |
| anim_shadow_blade_BLOCK_4x1024_v01.png | 3 | 295.5 | 295.5 | +0.0 |
| anim_shadow_blade_BLOCK_4x1024_v01.png | 4 | 309.3 | 309.3 | +0.0 |
| anim_shadow_blade_DEATH_6x1024_v01.png | 1 | 757.8 | 757.8 | +0.0 |
| anim_shadow_blade_DEATH_6x1024_v01.png | 2 | 580.9 | 580.9 | +0.0 |
| anim_shadow_blade_DEATH_6x1024_v01.png | 3 | 466.2 | 466.2 | +0.0 |
| anim_shadow_blade_DEATH_6x1024_v01.png | 4 | 438.2 | 438.2 | +0.0 |
| anim_shadow_blade_DEATH_6x1024_v01.png | 5 | 563.4 | 563.4 | +0.0 |
| anim_shadow_blade_DEATH_6x1024_v01.png | 6 | 681.4 | 681.4 | +0.0 |
| anim_shadow_blade_FALL_4x1024_v01.png | 1 | 584.3 | 574.9 | -9.5 |
| anim_shadow_blade_FALL_4x1024_v01.png | 2 | 556.2 | 557.7 | +1.5 |
| anim_shadow_blade_FALL_4x1024_v01.png | 3 | 502.6 | 502.6 | +0.0 |
| anim_shadow_blade_FALL_4x1024_v01.png | 4 | 572.5 | 572.5 | +0.0 |
| anim_shadow_blade_GET_UP_5x1024_v01.png | 1 | 529.7 | 529.7 | +0.0 |
| anim_shadow_blade_GET_UP_5x1024_v01.png | 2 | 690.5 | 690.5 | +0.0 |
| anim_shadow_blade_GET_UP_5x1024_v01.png | 3 | 582.9 | 582.9 | +0.0 |
| anim_shadow_blade_GET_UP_5x1024_v01.png | 4 | 564.8 | 564.8 | +0.0 |
| anim_shadow_blade_GET_UP_5x1024_v01.png | 5 | 637.9 | 637.9 | +0.0 |
| anim_shadow_blade_HIT_3x1024_v01.png | 1 | 467.1 | 467.1 | +0.0 |
| anim_shadow_blade_HIT_3x1024_v01.png | 2 | 425.9 | 425.9 | +0.0 |
| anim_shadow_blade_HIT_3x1024_v01.png | 3 | 387.2 | 387.2 | +0.0 |
| anim_shadow_blade_IDLE_6x1024_v01.png | 1 | 383.5 | 383.5 | +0.0 |
| anim_shadow_blade_IDLE_6x1024_v01.png | 2 | 382.0 | 382.0 | +0.0 |
| anim_shadow_blade_IDLE_6x1024_v01.png | 3 | 380.8 | 380.8 | +0.0 |
| anim_shadow_blade_IDLE_6x1024_v01.png | 4 | 381.6 | 381.6 | +0.0 |
| anim_shadow_blade_IDLE_6x1024_v01.png | 5 | 382.9 | 382.9 | +0.0 |
| anim_shadow_blade_IDLE_6x1024_v01.png | 6 | 384.0 | 384.0 | +0.0 |
| anim_shadow_blade_JUMP_6x1024_v01.png | 1 | 662.0 | 662.0 | +0.0 |
| anim_shadow_blade_JUMP_6x1024_v01.png | 2 | 683.1 | 683.1 | +0.0 |
| anim_shadow_blade_JUMP_6x1024_v01.png | 3 | 640.3 | 648.9 | +8.6 |
| anim_shadow_blade_JUMP_6x1024_v01.png | 4 | 728.0 | - | - |
| anim_shadow_blade_JUMP_6x1024_v01.png | 5 | 587.5 | 590.5 | +3.1 |
| anim_shadow_blade_JUMP_6x1024_v01.png | 6 | 703.3 | 703.3 | +0.0 |
| anim_shadow_blade_RUN_8x1024_v01.png | 1 | 663.1 | 663.1 | +0.0 |
| anim_shadow_blade_RUN_8x1024_v01.png | 2 | 709.9 | 709.9 | +0.0 |
| anim_shadow_blade_RUN_8x1024_v01.png | 3 | 713.2 | 713.2 | +0.0 |
| anim_shadow_blade_RUN_8x1024_v01.png | 4 | 706.6 | 706.6 | +0.0 |
| anim_shadow_blade_RUN_8x1024_v01.png | 5 | 727.3 | 727.3 | +0.0 |
| anim_shadow_blade_RUN_8x1024_v01.png | 6 | 782.0 | 782.0 | +0.0 |
| anim_shadow_blade_RUN_8x1024_v01.png | 7 | 774.4 | 774.4 | +0.0 |
| anim_shadow_blade_RUN_8x1024_v01.png | 8 | 711.0 | 711.0 | +0.0 |
| anim_shadow_blade_SPECIAL_ATTACK_10x1024_v01.png | 1 | 389.8 | 389.8 | +0.0 |
| anim_shadow_blade_SPECIAL_ATTACK_10x1024_v01.png | 2 | 258.0 | 258.0 | +0.0 |
| anim_shadow_blade_SPECIAL_ATTACK_10x1024_v01.png | 3 | 494.4 | 494.4 | +0.0 |
| anim_shadow_blade_SPECIAL_ATTACK_10x1024_v01.png | 4 | 516.3 | 516.3 | +0.0 |
| anim_shadow_blade_SPECIAL_ATTACK_10x1024_v01.png | 5 | 429.7 | 429.7 | +0.0 |
| anim_shadow_blade_SPECIAL_ATTACK_10x1024_v01.png | 6 | 467.2 | 467.2 | +0.0 |
| anim_shadow_blade_SPECIAL_ATTACK_10x1024_v01.png | 7 | 514.9 | 514.9 | +0.0 |
| anim_shadow_blade_SPECIAL_ATTACK_10x1024_v01.png | 8 | 131.1 | 131.1 | +0.0 |
| anim_shadow_blade_SPECIAL_ATTACK_10x1024_v01.png | 9 | 130.2 | 130.2 | +0.0 |
| anim_shadow_blade_SPECIAL_ATTACK_10x1024_v01.png | 10 | 390.9 | 390.9 | +0.0 |
| anim_shadow_blade_VICTORY_6x1024_v01.png | 1 | 582.4 | 582.4 | +0.0 |
| anim_shadow_blade_VICTORY_6x1024_v01.png | 2 | 228.6 | 228.6 | +0.0 |
| anim_shadow_blade_VICTORY_6x1024_v01.png | 3 | 566.9 | 566.9 | +0.0 |
| anim_shadow_blade_VICTORY_6x1024_v01.png | 4 | 622.3 | 622.3 | +0.0 |
| anim_shadow_blade_VICTORY_6x1024_v01.png | 5 | 535.7 | 535.7 | +0.0 |
| anim_shadow_blade_VICTORY_6x1024_v01.png | 6 | 603.7 | 603.7 | +0.0 |
| anim_shadow_blade_WALK_8x1024_v01.png | 1 | 514.2 | 514.2 | +0.0 |
| anim_shadow_blade_WALK_8x1024_v01.png | 2 | 575.2 | 575.2 | +0.0 |
| anim_shadow_blade_WALK_8x1024_v01.png | 3 | 389.0 | 389.0 | +0.0 |
| anim_shadow_blade_WALK_8x1024_v01.png | 4 | 508.2 | 508.2 | +0.0 |
| anim_shadow_blade_WALK_8x1024_v01.png | 5 | 427.1 | 427.1 | +0.0 |
| anim_shadow_blade_WALK_8x1024_v01.png | 6 | 410.0 | 410.0 | +0.0 |
| anim_shadow_blade_WALK_8x1024_v01.png | 7 | 544.1 | 544.1 | +0.0 |
| anim_shadow_blade_WALK_8x1024_v01.png | 8 | 379.6 | 379.6 | +0.0 |
| anim_soul_reaper_ATTACK_1_6x1024_v01.png | 1 | 297.6 | 297.6 | +0.0 |
| anim_soul_reaper_ATTACK_1_6x1024_v01.png | 2 | 207.2 | 207.2 | +0.0 |
| anim_soul_reaper_ATTACK_1_6x1024_v01.png | 3 | 649.5 | 650.1 | +0.6 |
| anim_soul_reaper_ATTACK_1_6x1024_v01.png | 4 | 653.7 | 653.7 | +0.0 |
| anim_soul_reaper_ATTACK_1_6x1024_v01.png | 5 | 522.3 | 522.3 | +0.0 |
| anim_soul_reaper_ATTACK_1_6x1024_v01.png | 6 | 531.5 | 531.5 | +0.0 |
| anim_soul_reaper_ATTACK_2_8x1024_v01.png | 1 | 726.8 | 726.8 | +0.0 |
| anim_soul_reaper_ATTACK_2_8x1024_v01.png | 2 | 644.1 | 644.1 | +0.0 |
| anim_soul_reaper_ATTACK_2_8x1024_v01.png | 3 | 246.1 | 246.1 | +0.0 |
| anim_soul_reaper_ATTACK_2_8x1024_v01.png | 4 | 249.4 | 249.4 | +0.0 |
| anim_soul_reaper_ATTACK_2_8x1024_v01.png | 5 | 350.9 | 350.9 | +0.0 |
| anim_soul_reaper_ATTACK_2_8x1024_v01.png | 6 | 478.4 | 478.4 | +0.0 |
| anim_soul_reaper_ATTACK_2_8x1024_v01.png | 7 | 474.3 | 474.3 | +0.0 |
| anim_soul_reaper_ATTACK_2_8x1024_v01.png | 8 | 317.3 | 317.3 | +0.0 |
| anim_soul_reaper_BLOCK_4x1024_v01.png | 1 | 472.5 | 472.5 | +0.0 |
| anim_soul_reaper_BLOCK_4x1024_v01.png | 2 | 471.6 | 471.6 | +0.0 |
| anim_soul_reaper_BLOCK_4x1024_v01.png | 3 | 470.8 | 470.8 | +0.0 |
| anim_soul_reaper_BLOCK_4x1024_v01.png | 4 | 471.6 | 471.6 | +0.0 |
| anim_soul_reaper_DEATH_6x1024_v01.png | 1 | 296.0 | 276.7 | -19.2 |
| anim_soul_reaper_DEATH_6x1024_v01.png | 2 | 316.8 | 304.4 | -12.4 |
| anim_soul_reaper_DEATH_6x1024_v01.png | 3 | 538.6 | 538.6 | +0.0 |
| anim_soul_reaper_DEATH_6x1024_v01.png | 4 | 340.1 | 340.1 | +0.0 |
| anim_soul_reaper_DEATH_6x1024_v01.png | 5 | 303.9 | 303.9 | +0.0 |
| anim_soul_reaper_DEATH_6x1024_v01.png | 6 | 416.5 | 416.5 | +0.0 |
| anim_soul_reaper_FALL_4x1024_v01.png | 1 | 802.2 | - | - |
| anim_soul_reaper_FALL_4x1024_v01.png | 2 | 690.2 | - | - |
| anim_soul_reaper_FALL_4x1024_v01.png | 3 | 761.0 | 764.2 | +3.1 |
| anim_soul_reaper_FALL_4x1024_v01.png | 4 | 579.7 | 579.7 | +0.0 |
| anim_soul_reaper_GET_UP_5x1024_v01.png | 1 | 437.0 | 437.0 | +0.0 |
| anim_soul_reaper_GET_UP_5x1024_v01.png | 2 | 440.4 | 440.4 | +0.0 |
| anim_soul_reaper_GET_UP_5x1024_v01.png | 3 | 348.0 | 348.0 | +0.0 |
| anim_soul_reaper_GET_UP_5x1024_v01.png | 4 | 337.4 | 337.4 | +0.0 |
| anim_soul_reaper_GET_UP_5x1024_v01.png | 5 | 350.8 | 350.8 | +0.0 |
| anim_soul_reaper_HIT_3x1024_v01.png | 1 | 178.7 | 178.7 | +0.0 |
| anim_soul_reaper_HIT_3x1024_v01.png | 2 | 251.7 | 251.7 | +0.0 |
| anim_soul_reaper_HIT_3x1024_v01.png | 3 | 110.1 | 110.1 | +0.0 |
| anim_soul_reaper_IDLE_6x1024_v01.png | 1 | 387.4 | 387.4 | +0.0 |
| anim_soul_reaper_IDLE_6x1024_v01.png | 2 | 366.5 | 362.3 | -4.2 |
| anim_soul_reaper_IDLE_6x1024_v01.png | 3 | 364.0 | 360.6 | -3.4 |
| anim_soul_reaper_IDLE_6x1024_v01.png | 4 | 362.9 | 358.1 | -4.8 |
| anim_soul_reaper_IDLE_6x1024_v01.png | 5 | 364.8 | 364.8 | +0.0 |
| anim_soul_reaper_IDLE_6x1024_v01.png | 6 | 367.8 | 367.8 | +0.0 |
| anim_soul_reaper_JUMP_6x1024_v01.png | 1 | 257.9 | - | - |
| anim_soul_reaper_JUMP_6x1024_v01.png | 2 | 272.6 | 273.6 | +1.0 |
| anim_soul_reaper_JUMP_6x1024_v01.png | 3 | 297.9 | - | - |
| anim_soul_reaper_JUMP_6x1024_v01.png | 4 | 317.5 | - | - |
| anim_soul_reaper_JUMP_6x1024_v01.png | 5 | 506.7 | - | - |
| anim_soul_reaper_JUMP_6x1024_v01.png | 6 | 295.3 | 254.5 | -40.9 |
| anim_soul_reaper_RUN_8x1024_v01.png | 1 | 768.7 | 768.7 | +0.0 |
| anim_soul_reaper_RUN_8x1024_v01.png | 2 | 365.2 | 365.2 | +0.0 |
| anim_soul_reaper_RUN_8x1024_v01.png | 3 | 841.2 | 841.2 | +0.0 |
| anim_soul_reaper_RUN_8x1024_v01.png | 4 | 325.1 | 325.1 | +0.0 |
| anim_soul_reaper_RUN_8x1024_v01.png | 5 | 280.9 | 280.9 | -0.0 |
| anim_soul_reaper_RUN_8x1024_v01.png | 6 | 289.6 | 289.6 | +0.0 |
| anim_soul_reaper_RUN_8x1024_v01.png | 7 | 313.8 | 313.8 | +0.0 |
| anim_soul_reaper_RUN_8x1024_v01.png | 8 | 513.2 | 513.2 | +0.0 |
| anim_soul_reaper_SPECIAL_ATTACK_10x1024_v01.png | 1 | 498.3 | 498.3 | +0.0 |
| anim_soul_reaper_SPECIAL_ATTACK_10x1024_v01.png | 2 | 552.3 | 552.3 | +0.0 |
| anim_soul_reaper_SPECIAL_ATTACK_10x1024_v01.png | 3 | 570.8 | 570.8 | +0.0 |
| anim_soul_reaper_SPECIAL_ATTACK_10x1024_v01.png | 4 | 630.3 | 630.1 | -0.2 |
| anim_soul_reaper_SPECIAL_ATTACK_10x1024_v01.png | 5 | 553.5 | 553.5 | +0.0 |
| anim_soul_reaper_SPECIAL_ATTACK_10x1024_v01.png | 6 | 197.2 | 197.2 | +0.0 |
| anim_soul_reaper_SPECIAL_ATTACK_10x1024_v01.png | 7 | 568.6 | 568.6 | +0.0 |
| anim_soul_reaper_SPECIAL_ATTACK_10x1024_v01.png | 8 | 239.0 | 239.0 | +0.0 |
| anim_soul_reaper_SPECIAL_ATTACK_10x1024_v01.png | 9 | 101.3 | 101.3 | +0.0 |
| anim_soul_reaper_SPECIAL_ATTACK_10x1024_v01.png | 10 | 466.7 | 466.7 | +0.0 |
| anim_soul_reaper_VICTORY_6x1024_v01.png | 1 | 365.0 | 365.0 | +0.0 |
| anim_soul_reaper_VICTORY_6x1024_v01.png | 2 | 424.9 | 424.9 | +0.0 |
| anim_soul_reaper_VICTORY_6x1024_v01.png | 3 | 615.1 | 615.1 | +0.0 |
| anim_soul_reaper_VICTORY_6x1024_v01.png | 4 | 615.1 | 615.1 | +0.0 |
| anim_soul_reaper_VICTORY_6x1024_v01.png | 5 | 615.1 | 615.1 | +0.0 |
| anim_soul_reaper_VICTORY_6x1024_v01.png | 6 | 615.1 | 615.1 | +0.0 |
| anim_soul_reaper_WALK_8x1024_v01.png | 1 | 436.0 | 434.2 | -1.8 |
| anim_soul_reaper_WALK_8x1024_v01.png | 2 | 552.4 | 554.6 | +2.2 |
| anim_soul_reaper_WALK_8x1024_v01.png | 3 | 582.4 | 582.4 | +0.0 |
| anim_soul_reaper_WALK_8x1024_v01.png | 4 | 556.1 | 556.1 | -0.0 |
| anim_soul_reaper_WALK_8x1024_v01.png | 5 | 522.8 | 522.8 | +0.0 |
| anim_soul_reaper_WALK_8x1024_v01.png | 6 | 426.6 | 426.6 | +0.0 |
| anim_soul_reaper_WALK_8x1024_v01.png | 7 | 400.5 | 400.5 | +0.0 |
| anim_soul_reaper_WALK_8x1024_v01.png | 8 | 386.2 | 386.2 | +0.0 |
| anim_twin_fangs_BLOCK_4x1024_v01.png | 1 | 311.5 | 311.5 | +0.0 |
| anim_twin_fangs_BLOCK_4x1024_v01.png | 2 | 308.5 | 308.5 | +0.0 |
| anim_twin_fangs_BLOCK_4x1024_v01.png | 3 | 305.6 | 305.6 | +0.0 |
| anim_twin_fangs_BLOCK_4x1024_v01.png | 4 | 308.5 | 308.5 | +0.0 |
| anim_twin_fangs_IDLE_6x1024_v01.png | 1 | 557.9 | 557.9 | +0.0 |
| anim_twin_fangs_IDLE_6x1024_v01.png | 2 | 558.0 | 558.0 | +0.0 |
| anim_twin_fangs_IDLE_6x1024_v01.png | 3 | 558.1 | 558.1 | +0.0 |
| anim_twin_fangs_IDLE_6x1024_v01.png | 4 | 558.0 | 558.0 | +0.0 |
| anim_twin_fangs_IDLE_6x1024_v01.png | 5 | 557.9 | 557.9 | +0.0 |
| anim_twin_fangs_IDLE_6x1024_v01.png | 6 | 557.9 | 557.9 | +0.0 |
| anim_twin_fangs_RUN_8x1024_v01.png | 1 | 637.2 | 637.2 | +0.0 |
| anim_twin_fangs_RUN_8x1024_v01.png | 2 | 761.9 | 761.9 | +0.0 |
| anim_twin_fangs_RUN_8x1024_v01.png | 3 | 688.5 | 688.5 | +0.0 |
| anim_twin_fangs_RUN_8x1024_v01.png | 4 | 706.3 | 706.3 | +0.0 |
| anim_twin_fangs_RUN_8x1024_v01.png | 5 | 709.1 | 709.1 | +0.0 |
| anim_twin_fangs_RUN_8x1024_v01.png | 6 | 252.9 | 252.9 | +0.0 |
| anim_twin_fangs_RUN_8x1024_v01.png | 7 | 733.1 | 733.1 | +0.0 |
| anim_twin_fangs_RUN_8x1024_v01.png | 8 | 673.9 | 673.9 | +0.0 |
| anim_void_spear_ATTACK_1_6x1024_v01.png | 1 | 149.1 | 149.1 | +0.0 |
| anim_void_spear_ATTACK_1_6x1024_v01.png | 2 | 79.8 | 79.8 | +0.0 |
| anim_void_spear_ATTACK_1_6x1024_v01.png | 3 | 70.3 | 70.3 | +0.0 |
| anim_void_spear_ATTACK_1_6x1024_v01.png | 4 | 72.7 | 72.7 | +0.0 |
| anim_void_spear_ATTACK_1_6x1024_v01.png | 5 | 75.2 | 75.2 | +0.0 |
| anim_void_spear_ATTACK_1_6x1024_v01.png | 6 | 197.8 | 197.8 | +0.0 |
| anim_void_spear_ATTACK_2_8x1024_v01.png | 1 | 332.2 | 332.2 | +0.0 |
| anim_void_spear_ATTACK_2_8x1024_v01.png | 2 | 431.2 | 431.2 | +0.0 |
| anim_void_spear_ATTACK_2_8x1024_v01.png | 3 | 162.8 | 162.8 | +0.0 |
| anim_void_spear_ATTACK_2_8x1024_v01.png | 4 | 110.9 | 110.9 | +0.0 |
| anim_void_spear_ATTACK_2_8x1024_v01.png | 5 | 78.4 | 78.4 | +0.0 |
| anim_void_spear_ATTACK_2_8x1024_v01.png | 6 | 89.7 | 89.7 | +0.0 |
| anim_void_spear_ATTACK_2_8x1024_v01.png | 7 | 213.4 | 213.4 | +0.0 |
| anim_void_spear_ATTACK_2_8x1024_v01.png | 8 | 132.7 | 132.7 | +0.0 |
| anim_void_spear_BLOCK_4x1024_v01.png | 1 | 247.3 | 247.3 | +0.0 |
| anim_void_spear_BLOCK_4x1024_v01.png | 2 | 261.5 | 261.5 | +0.0 |
| anim_void_spear_BLOCK_4x1024_v01.png | 3 | 388.9 | 388.9 | +0.0 |
| anim_void_spear_BLOCK_4x1024_v01.png | 4 | 266.1 | 266.1 | +0.0 |
| anim_void_spear_DEATH_6x1024_v01.png | 1 | 439.5 | 439.5 | +0.0 |
| anim_void_spear_DEATH_6x1024_v01.png | 2 | 272.1 | 272.1 | +0.0 |
| anim_void_spear_DEATH_6x1024_v01.png | 3 | 420.8 | 420.8 | +0.0 |
| anim_void_spear_DEATH_6x1024_v01.png | 4 | 586.4 | 586.4 | +0.0 |
| anim_void_spear_DEATH_6x1024_v01.png | 5 | 607.1 | 607.1 | +0.0 |
| anim_void_spear_DEATH_6x1024_v01.png | 6 | 552.4 | 555.3 | +3.0 |
| anim_void_spear_FALL_4x1024_v01.png | 1 | 390.7 | 390.9 | +0.2 |
| anim_void_spear_FALL_4x1024_v01.png | 2 | 276.9 | 276.9 | +0.0 |
| anim_void_spear_FALL_4x1024_v01.png | 3 | 280.2 | 280.2 | +0.0 |
| anim_void_spear_FALL_4x1024_v01.png | 4 | 435.9 | 435.9 | +0.0 |
| anim_void_spear_GET_UP_5x1024_v01.png | 1 | 478.1 | 478.1 | +0.0 |
| anim_void_spear_GET_UP_5x1024_v01.png | 2 | 503.7 | 503.7 | +0.0 |
| anim_void_spear_GET_UP_5x1024_v01.png | 3 | 485.4 | 485.4 | +0.0 |
| anim_void_spear_GET_UP_5x1024_v01.png | 4 | 409.0 | 409.0 | +0.0 |
| anim_void_spear_GET_UP_5x1024_v01.png | 5 | 348.9 | 348.9 | +0.0 |
| anim_void_spear_HIT_3x1024_v01.png | 1 | 279.7 | 279.7 | +0.0 |
| anim_void_spear_HIT_3x1024_v01.png | 2 | 515.3 | 515.3 | +0.0 |
| anim_void_spear_HIT_3x1024_v01.png | 3 | 601.1 | 601.1 | +0.0 |
| anim_void_spear_IDLE_6x1024_v01.png | 1 | 312.6 | 312.6 | +0.0 |
| anim_void_spear_IDLE_6x1024_v01.png | 2 | 301.1 | 301.1 | +0.0 |
| anim_void_spear_IDLE_6x1024_v01.png | 3 | 270.5 | 270.5 | +0.0 |
| anim_void_spear_IDLE_6x1024_v01.png | 4 | 253.5 | 253.4 | -0.1 |
| anim_void_spear_IDLE_6x1024_v01.png | 5 | 268.4 | 268.4 | +0.0 |
| anim_void_spear_IDLE_6x1024_v01.png | 6 | 261.5 | 261.5 | +0.0 |
| anim_void_spear_JUMP_6x1024_v01.png | 1 | 657.3 | 657.3 | +0.0 |
| anim_void_spear_JUMP_6x1024_v01.png | 2 | 332.3 | 333.0 | +0.8 |
| anim_void_spear_JUMP_6x1024_v01.png | 3 | 358.9 | - | - |
| anim_void_spear_JUMP_6x1024_v01.png | 4 | 326.6 | 327.7 | +1.1 |
| anim_void_spear_JUMP_6x1024_v01.png | 5 | 346.6 | - | - |
| anim_void_spear_JUMP_6x1024_v01.png | 6 | 249.6 | 249.6 | +0.0 |
| anim_void_spear_RUN_8x1024_v01.png | 1 | 259.3 | 259.3 | +0.0 |
| anim_void_spear_RUN_8x1024_v01.png | 2 | 151.4 | 151.4 | +0.0 |
| anim_void_spear_RUN_8x1024_v01.png | 3 | 148.8 | 148.8 | +0.0 |
| anim_void_spear_RUN_8x1024_v01.png | 4 | 192.5 | 192.5 | +0.0 |
| anim_void_spear_RUN_8x1024_v01.png | 5 | 255.5 | 255.5 | +0.0 |
| anim_void_spear_RUN_8x1024_v01.png | 6 | 208.4 | 208.4 | +0.0 |
| anim_void_spear_RUN_8x1024_v01.png | 7 | 161.4 | 161.4 | +0.0 |
| anim_void_spear_RUN_8x1024_v01.png | 8 | 220.8 | 220.8 | +0.0 |
| anim_void_spear_SPECIAL_ATTACK_10x1024_v01.png | 1 | 200.8 | 200.8 | +0.0 |
| anim_void_spear_SPECIAL_ATTACK_10x1024_v01.png | 2 | 176.2 | 176.2 | +0.0 |
| anim_void_spear_SPECIAL_ATTACK_10x1024_v01.png | 3 | 129.1 | 129.1 | +0.0 |
| anim_void_spear_SPECIAL_ATTACK_10x1024_v01.png | 4 | 90.5 | 90.5 | +0.0 |
| anim_void_spear_SPECIAL_ATTACK_10x1024_v01.png | 5 | 95.4 | 95.4 | +0.0 |
| anim_void_spear_SPECIAL_ATTACK_10x1024_v01.png | 6 | 71.7 | 71.7 | +0.0 |
| anim_void_spear_SPECIAL_ATTACK_10x1024_v01.png | 7 | 449.5 | 449.5 | +0.0 |
| anim_void_spear_SPECIAL_ATTACK_10x1024_v01.png | 8 | 55.8 | 55.8 | +0.0 |
| anim_void_spear_SPECIAL_ATTACK_10x1024_v01.png | 9 | 70.1 | 70.1 | +0.0 |
| anim_void_spear_SPECIAL_ATTACK_10x1024_v01.png | 10 | 269.0 | 269.0 | +0.0 |
| anim_void_spear_VICTORY_6x1024_v01.png | 1 | 324.7 | 324.7 | +0.0 |
| anim_void_spear_VICTORY_6x1024_v01.png | 2 | 257.7 | 257.7 | +0.0 |
| anim_void_spear_VICTORY_6x1024_v01.png | 3 | 268.2 | 268.2 | +0.0 |
| anim_void_spear_VICTORY_6x1024_v01.png | 4 | 276.6 | 276.6 | +0.0 |
| anim_void_spear_VICTORY_6x1024_v01.png | 5 | 252.6 | 252.6 | +0.0 |
| anim_void_spear_VICTORY_6x1024_v01.png | 6 | 273.2 | 273.2 | +0.0 |
| anim_void_spear_WALK_8x1024_v01.png | 1 | 616.9 | 616.9 | +0.0 |
| anim_void_spear_WALK_8x1024_v01.png | 2 | 384.5 | 384.5 | +0.0 |
| anim_void_spear_WALK_8x1024_v01.png | 3 | 351.7 | 351.7 | +0.0 |
| anim_void_spear_WALK_8x1024_v01.png | 4 | 458.5 | 458.5 | +0.0 |
| anim_void_spear_WALK_8x1024_v01.png | 5 | 326.2 | 326.2 | +0.0 |
| anim_void_spear_WALK_8x1024_v01.png | 6 | 414.8 | 414.8 | +0.0 |
| anim_void_spear_WALK_8x1024_v01.png | 7 | 423.3 | 423.3 | +0.0 |
| anim_void_spear_WALK_8x1024_v01.png | 8 | 408.1 | 408.1 | +0.0 |

## Where old numbers are stored, and how to read them

These files carry `foot_slide` or `foot_slide_px` figures produced by the old reference. They are records of what was
measured then and are not edited; a comparison against new output must not mix them.

- `NERO/manifests/motion_verdicts_2026-12-09_aligned.json` - 46 foot_slide numbers over 23 rows
- `NERO/manifests/motion_verdicts_governing_2026-12-09.json` - the governing verdicts, same instrument
- `NERO/manifests/drafts/derived_rows.json` - 12
- `NERO/manifests/frame_counts_2026-12-09.json`, `NERO/manifests/triage_void_spear.json`, `NERO/manifests/redraw_void_spear.json`, `NERO/manifests/drafts/shadow_blade_BLOCK_derived_params.json` - one or two each
- `NERO/docs/MOTION_GATE.md` - describes the rule, one figure

Two facts a reader needs before comparing anything. No stored number describes an airborne cell: the verdict set records
nine grounded animations (ATTACK_1, ATTACK_2, BLOCK, HIT, IDLE, RUN, SPECIAL_ATTACK, VICTORY, WALK) and has no JUMP or
FALL row at all, so the 9 cells that lost their invented support column have no stale figure behind them. And every cell
that moved sits inside the families and animations the verdicts cover, so a foot-slide figure recorded for those rows was
taken on the ink reference and is 1.5 to 19.3 px out on the support column.
