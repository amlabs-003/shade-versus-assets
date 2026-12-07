# SHADE VERSUS - character asset packs

Two SHADE VERSUS characters, each packed as a single zip.

| Character | Download | Size |
| --- | --- | --- |
| FALLEN GUARD (Chapter 1: The Fallen Kingdom, blood red) | [FALLEN_GUARD.zip](FALLEN_GUARD.zip) | 26.7 MB |
| BRUTAL WARRIOR | [BRUTAL_WARRIOR.zip](BRUTAL_WARRIOR.zip) | 33.9 MB |

Click a file name, then the download button.

FALLEN_GUARD.zip is the complete character: base layers, effects, and all 13 animations drawn frame by frame.

BRUTAL_WARRIOR.zip holds 11 of its 13 animations, 68 frames drawn one by one. death and victory are still being drawn and will be added to this same file.

## What is inside a zip

- `base/` - the 7 character layers as transparent PNGs, `pivots.json`, `assembled_preview.png` and build notes
- `effects/` - 4 effect sheets of 6 frames each
- `animations/` - one sprite sheet per animation, its individual frames, and `manifest.json` with frame count, fps, loop flag and ground line
- an mp4 preview of each animation, and contact sheets to check the frames

## Frame spec

- FALLEN GUARD: frames are 512x512 RGBA, transparent, ground line at y = 480.
- BRUTAL WARRIOR: frames are 640x560 RGBA, transparent, ground line at y = 520. Its widest and tallest poses do not fit in 512, hence the wider canvas.
- Both characters face right and stand about 422 px tall, so they are the same size in game.
- For the 128 px in-game height, scale the frame by 0.303.
- Effect sheets are 6 frames of 512x512 at 12 fps, transparent, and never baked into a character sheet. They are built for additive or screen blending.
