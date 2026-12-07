# SHADE VERSUS - character asset packs

Two complete SHADE VERSUS character packages, each one a single zip.

| Character | Download | Size |
| --- | --- | --- |
| FALLEN GUARD (Chapter 1: The Fallen Kingdom, blood red) | [FALLEN_GUARD.zip](FALLEN_GUARD.zip) | 4.0 MB |
| BRUTAL WARRIOR | [BRUTAL_WARRIOR.zip](BRUTAL_WARRIOR.zip) | 3.2 MB |

Click a file name above, then the download button. Each zip unpacks to its own top folder (`FALLEN_GUARD/` or `BRUTAL_WARRIOR/`) containing:

- `base/` - the 7 character layers as transparent PNGs, `pivots.json`, `assembled_preview.png` and a README with the build notes
- `effects/` - the effect sheets at 512x512, plus per-frame PNGs where they were exported

## Frame spec

- Every frame is 512x512 RGBA with a transparent background.
- Ground line: y = 480 measured from the top of the frame. Both feet sit on it in every grounded frame.
- The character faces right.
- The character stands 422 px tall inside the 512 frame. For the 128 px in-game height, scale the frame by 0.303.
- Effect sheets are 512x512 frames at 12 fps, transparent, and never baked into a character sheet. They are built for additive or screen blending.

## animations/

The animations folder is being rebuilt with the redrawn frames and will appear in this same repo when it is ready. These zips ship `base/` and `effects/` only.
