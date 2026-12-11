# PICKUP - SHADE VERSUS un-keyed white pocket fix

Branch `effects-pocket-fix`, off `main` at bf12275.
Nothing here is delivered. `main` and the four pack zips in the repo are untouched.

## What the fix is

Deterministic alpha keying, no image generation. A pocket is a region that is
enclosed, near-white (min channel >= 200), neutral to within 3 levels, fully
opaque, at least 100 px, not touching the canvas border, and not adjacent to a
transparent pixel. Those pixels get alpha 0. RGB is never touched.

Fixed files live under `_fix/pocket-fix/<PACK>/` at the same relative paths they
hold inside that pack's zip.

Changed pixels equal detected pixels, asserted per file, and the changed set
equals the detected set exactly:

| pack | frames | regions | px | sheets | sheet regions | sheet px |
|---|---|---|---|---|---|---|
| WAR_CRUSHER | 30 | 33 | 25,017 | 11 | 33 | 25,017 |
| IRON_BERSERKER | 22 | 38 | 25,953 | 10 | 38 | 25,953 |
| IRON_BRUTE | 0 | 0 | 0 | 0 | 0 | 0 |
| SHIELD_BREAKER | 5 | 5 | 7,622 | 4 | 5 | 7,622 |
| **total** | **52** | **71** | **50,970** | | | |

`IRON_BRUTE/effects/hammer_slash.png` is a separate fix, not a pocket: an opaque
black 512x341 rectangle (66.6% of the canvas, only two alpha values in the file)
was luminance-keyed out. 156,384 px alpha changed, 219,759 px fully transparent
after (87,552 already + 132,207 black box), 18,208 px stay opaque 255 in the
crescent core. RGB untouched.

## Sheet correction, read this before touching sheets again

Sheets are NOT byte-identical to their frames in every pack. IRON_BERSERKER's
are exact. WAR_CRUSHER's match in alpha but differ in RGB on 634-2,121 px per
frame slice. SHIELD_BREAKER's differ in alpha and RGB. Splicing frames into
sheets therefore rewrites unrelated pixels, and an alpha-only gate will not see
it. Every sheet in this branch was keyed in place with the same detector
instead, and asserted to change alpha only.

## Deliberately left alone, with counts

- 720 IRON_BERSERKER chain-link faces of 15-49 px: untouched, 720 before and 720 after. The 100 px floor exists to protect them.
- Below-floor regions: WAR_CRUSHER 32 components of 15-99 px in 23 frames; IRON_BERSERKER 2 of 50-99 px.
- Effect sprites: untouched except hammer_slash. `IRON_BRUTE/effects/metal_sparks.png` 457 px white listed, not changed.
- `SHIELD_BREAKER/base/assembled_preview.png`: one 100 px region of the same kind, listed, not changed (base reference, not a frame or sheet).
- Contact sheets and review art: never touched.

## Still needs generation, cannot be keyed

Four effect sprites are flat under the densest-pixel reading (bands < 4 and
spread < 90): `WAR_CRUSHER/effects/dust_effect.png` 2 bands / 9.94 spread,
`IRON_BERSERKER/effects/iron_orange_energy.png` 2 / 35.0,
`IRON_BRUTE/effects/ground_shockwave.png` 2 / 0.2,
`IRON_BRUTE/effects/iron_orange_energy.png` 1 / 0.3. These need redraw and the
image allowance. Nothing in this branch touches them.

## The detector refuses to report a bare count

`_fix/pocket-fix/tools/pocketscan.py` requires a classification on every region
(un-keyed-gap, white-costume, vfx-core, white-mask) and exits 2 while any region
is UNCLASSIFIED. That is on purpose: SHADE measures 112,255 px of enclosed white
that is the character's bandages, and quoting that number bare would be wrong.

## Steps to turn this branch into the delivered zips

1. For each pack, extract the zip from `main` into a working directory.
2. Copy every file under `_fix/pocket-fix/<PACK>/` over the same relative path in the extracted pack. These 83 files are the only ones that change.
3. Re-zip with the same top-level folder name. SHIELD_BREAKER's original zip carries no directory entries (135 entries, 0 dirs): build it with `zip -r -D`. The other three keep directory entries: `zip -r`.
4. Expected sizes, old to new: WAR_CRUSHER 25,688,319 -> 25,653,787; IRON_BERSERKER 30,860,900 -> 30,819,471; IRON_BRUTE 26,746,014 -> 26,753,343; SHIELD_BREAKER 26,766,010 -> 26,716,550. All within 0.2%. Files: 139, 142, 141, 135.
5. Verify before publishing: extract each new zip and hash every file against `main`'s zip. File sets identical, nothing missing or extra, and the files whose bytes differ are exactly the 41 / 32 / 1 / 9 listed in `CHANGES.json`.
6. Only after he approves: commit the four zips to `main` at their existing paths so his bookmarked links keep working.

## Provenance

Fixed from the delivered zips on `main` at commit bf12275, read 2026-12-10.
Every number above was measured on those files. Nothing was pushed to `main`,
no zip was replaced, and no link he has bookmarked was touched.
