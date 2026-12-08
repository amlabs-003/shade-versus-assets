# SHADE VERSUS - character asset packs

Nineteen SHADE VERSUS characters, each packed as a single zip.

| Character | Download | Size |
| --- | --- | --- |
| FALLEN GUARD (Chapter 1: The Fallen Kingdom, blood red) | [FALLEN_GUARD.zip](FALLEN_GUARD.zip) | 26.7 MB |
| BRUTAL WARRIOR | [BRUTAL_WARRIOR.zip](BRUTAL_WARRIOR.zip) | 38.8 MB |
| PHANTOM WARRIOR (Chapter 2: The Cursed Lands, toxic green, elite enemy) | [PHANTOM_WARRIOR.zip](PHANTOM_WARRIOR.zip) | 46.5 MB |
| BLADE DANCER (Chapter 2: The Cursed Lands, toxic green, normal enemy) | [BLADE_DANCER.zip](BLADE_DANCER.zip) | 20.4 MB |
| DARK KNIGHT (Chapter 1: The Fallen Kingdom, blood red, elite enemy) | [DARK_KNIGHT.zip](DARK_KNIGHT.zip) | 26.4 MB |
| SHADE (player character, cold silver-white) | [SHADE.zip](SHADE.zip) | 34.1 MB |
| WAR CRUSHER (Chapter 3: The Iron Abyss, iron orange, normal enemy) | [WAR_CRUSHER.zip](WAR_CRUSHER.zip) | 24.5 MB |
| IRON BERSERKER (Chapter 3: The Iron Abyss, iron orange, elite enemy) | [IRON_BERSERKER.zip](IRON_BERSERKER.zip) | 30.9 MB |
| IRON BRUTE (Chapter 3: The Iron Abyss, iron orange, normal enemy) | [IRON_BRUTE.zip](IRON_BRUTE.zip) | 26.7 MB |
| SHIELD BREAKER (Chapter 3: The Iron Abyss, iron orange, normal enemy) | [SHIELD_BREAKER.zip](SHIELD_BREAKER.zip) | 26.4 MB |
| THE IRON COLOSSUS (Chapter 3: The Iron Abyss, iron orange, CHAPTER BOSS) | [THE_IRON_COLOSSUS.zip](THE_IRON_COLOSSUS.zip) | 81.3 MB |
| DESERT GUARD (Chapter 4: The Lost Dynasty, royal gold, normal enemy) | [DESERT_GUARD.zip](DESERT_GUARD.zip) | 14.7 MB |
| ROYAL SPEARMAN (Chapter 4: The Lost Dynasty, royal gold, normal enemy) | [ROYAL_SPEARMAN.zip](ROYAL_SPEARMAN.zip) | 20.3 MB |

Five zips are present in the folder without a table entry: SHADOW_ASSASSIN.zip, SPEAR_HUNTER.zip, POISON_FIGHTER.zip, THE_EXECUTIONER.zip and THE_NIGHT_STALKER.zip. They download fine and they are not documented here yet.

Click a file name, then the download button. Each zip is the complete character: base layers, effects, and all 13 animations drawn frame by frame.

## What is inside a zip

- `base/` - the 7 character layers as transparent PNGs, `pivots.json`, `assembled_preview.png` and build notes
- `effects/` - 4 effect sheets of 6 frames each
- `animations/` - one sprite sheet per animation, its individual frames, and `manifest.json` with frame count, fps, loop flag and ground line
- an mp4 preview of each animation, and contact sheets to check the frames

## Frame spec

- FALLEN GUARD: frames are 512x512 RGBA, transparent, ground line at y = 480.
- BRUTAL WARRIOR: frames are 640x620 RGBA, transparent, ground line at y = 580. Its widest and tallest poses do not fit in 512, hence the bigger canvas.
- PHANTOM WARRIOR: frames are 512x512 RGBA, transparent, ground line at y = 480, 160 px in-game size. Its body is kept at partial alpha so it reads as a semi-transparent ghost, and it ships 12 base layers including five separate floating armour plates.
- BLADE DANCER: frames are 900x700 RGBA, transparent, ground line at y = 640. Its long cloak and two curved swords need the wider canvas; the body is 338 px tall, the 128 px in-game size.
- DARK KNIGHT: frames are 1024x640 RGBA, transparent, ground line at y = 600, 160 px in-game size. The heavy greatsword needs the wider canvas; standing height 422 px.
- SHADE: frames are 1024x640 RGBA, transparent, ground line at y = 600, 160 px in-game size, standing height 422 px. The player character: 13 animations, 80 frames, eight region-cut base layers, and four silver effects plus a transparent sprite.
- WAR CRUSHER: frames are 1024x640 RGBA, transparent, ground line at y = 600, 128 px in-game size, drawn body 338 px. Chapter 3 normal enemy: 13 animations, 80 frames, seven region-cut base layers, and six iron-orange effects. Deliberately built on a slab-plate silhouette with a two-handed siege maul so he does not read as IRON BRUTE at 128 px.
- IRON BERSERKER: frames are 1024x640 RGBA, transparent, ground line at y = 600, 160 px in-game size, drawn body 422 px. Chapter 3 elite enemy: 13 animations, 80 frames, eight region-cut base layers with the two chain layers cut separately plus chain attachment points in pivots.json, and six iron-orange effects. Weakest frames are listed in its README.txt and manifest.json, including chain swing drift on an idle-to-run blend.
- IRON BRUTE: frames are 1024x640 RGBA, transparent, ground line at y = 600, 128 px in-game size, drawn body 338 px. Chapter 3 normal enemy: 13 animations, 80 frames, seven part illustrations plus a full-figure layer cut from the accepted idle frame, and six iron-orange effects. The seven parts are reference illustrations, not a rig: they do not assemble into one figure, which is stated plainly in its README.txt and manifest.json. Weakest frames are listed there too: a faint ember fleck at the shoulder on hit_01, and uneven timing in get_up because every frame is a separate pose.
- SHIELD BREAKER: frames are 1024x640 RGBA, transparent, ground line at y = 600, 128 px in game.
- THE IRON COLOSSUS: frames are 1280x900 RGBA, transparent, ground line at y = 840, drawn body 591 px, 224 px in-game size. Chapter 3 boss, the chapter's heaviest silhouette: the chapter enemies are 128-160 px in game and 338-422 px drawn, this one is 224 px in game and 591 px drawn. 13 animations, 80 frames, eight region-cut base layers plus pivots.json, and seven iron-orange effect sprites. One double-ended twinblade on a single continuous shaft, never a sword and a hammer. Weakest frames are listed plainly in its README.txt and manifest.json: seven frames where the hips or shoulders leave profile and the mass band narrows by 7.6% to 32.8% against the master (victory_04 and victory_05 worst). Its README.txt also records that all 80 frames were drawn single-panel from the master in Instant mode, not from a two-panel chain reference, which is the known deviation for this pack.
- DESERT GUARD: frames are 1024x640 RGBA, transparent, ground line at y = 600, 128 px in-game size, drawn body 338 px. Chapter 4 normal enemy: 13 animations, 80 frames, seven part illustrations cut from one master plus pivots.json, and five royal-gold effects. The curved scimitar ships as its own weapon layer with a brighter golden edge so it reads at 128 px. Two honest notes in its README.txt: the helmet reads with a pointed crown and neck lappet where the master has a rounder dome, uniform across all 80 frames, and the eye-glow scale gate could not isolate the muted gold glow, so frame consistency was checked by eye on the sheet instead.
- ROYAL SPEARMAN: frames are 1024x640 RGBA, transparent, ground line at y = 600, 128 px in-game size, drawn body 338 px. Chapter 4 normal enemy: 13 animations, 80 frames, seven region-cut base layers plus pivots.json, and five royal-gold effect sprites. The spear is 1.45x the body length, so the frame is wider than the 512 px chapter frame and the body is pinned at x = 470 to keep both ends of the weapon inside. Three honest notes in its README.txt: every frame was drawn from the master reference alone rather than a two-panel chain reference, four frames are accepted with measured caveats (shadow margins of 4 and 9 px on two grounded frames, a haft partly behind the body, and a foreshortened spear on one tumble), and the idle row was redrawn after the 1x sheet showed a squat inside a breathing loop.
- All characters face right and stand about 422 px tall, so they are the same size in game.
- For the 128 px in-game height, scale the frame by 0.303.
- Effect sheets are 6 frames of 512x512 at 12 fps, transparent, and never baked into a character sheet. They are built for additive or screen blending.
| GOLDEN WARLORD (Chapter 4: The Lost Dynasty, royal gold) | [GOLDEN_WARLORD.zip](GOLDEN_WARLORD.zip) | 55.7 MB |

## Work in progress (not a finished pack)

`THE_VOID_KING/` holds the drawn frames as individual PNGs, with its `manifest.json`, `README.txt` and
`effects/effects.json`. 44 of 80 frames: attack_1 and attack_2 are complete, special_attack is 9/10, walk 7/8,
idle 4/6, run 4/8, block 3/4, hit 2/3, jump 1/6, and fall, get_up, death and victory are not started. No base
layers, no effect sprites, no sheets or videos yet. Its manifest carries `pack_complete: false`, the missing
slot numbers and the cause. Kept in the tree as individual frames rather than a zip so a lost session loses
nothing; the finished pack will go out as a release asset, not as a file in history.
