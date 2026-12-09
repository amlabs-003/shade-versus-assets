# BLOCK rows: one drawn frame, four derived cells

Three drawn BLOCK rows failed the same way. The model treats every frame as a new pose, so a held block
came back as alternating poses: in soul_reaper BLOCK frames 1 and 3 carried the scythe up behind the
shoulder and frames 2 and 4 brought it across the body low. That is two different blocks in one row, and it
is not something a prompt can be written out of.

So a BLOCK row is no longer drawn frame by frame. One frame is drawn, the guard up and the weapon set, and
the remaining cells are derived from that same frame by a small bounded compression of the whole figure.
Base, weapon, material and rim light are then identical by construction, because every cell is the same
pixels, and the only thing that changes is the body loading under the blow.

## The base frame

`soul_reaper`: `NERO/raws/soul_reaper/BLOCK/base/01_base_raw.webp` (and `.png`), 1600x1600 RGB, white
ground, no alpha. Figure box 237,72 to 1538,1541; height 1469 px. Drawn on the BLOCK frame-01 prompt on the
Muse route, one send on a fresh page load, captured from the DOM `src`.

## The derivation spec

Every cell is one resample of the whole base frame as a single layer. No part is edited, repainted or
re-rendered.

| cell | vertical scale | horizontal scale | reads as |
| --- | --- | --- | --- |
| 1 | 1.000 | 1.000 | the base frame as drawn, guard up |
| 2 | 0.9775 | 1.015 | brace begins, body takes the load |
| 3 | 0.955 | 1.030 | deepest brace, the held cell |
| 4 | 0.9775 | 1.015 | recovery, back toward the guard |

**Chosen 2026-12-09, and this is the standard for every BLOCK row in the library.** The peak was 0.970 and
1.020 when this document was written. Two rows were rendered from the same soul_reaper base, one at each
peak, and main put the two at full size side by side. At 0.970 the head barely drops and the compression
has to be pointed out; at 0.955 the head sits lower, the shoulders take the load and the stance widens
under it, and it still reads as a soldier bracing rather than a rubber figure. The evidence is
`NERO/docs/evidence/2026-12-09_block_peak_0970.png` and
`NERO/docs/evidence/2026-12-09_block_peak_0955.png` for the two strips and
`NERO/docs/evidence/2026-12-09_block_peak_compare.png` for the two peaks at full size. A BLOCK row uses
the peak above without re-running that comparison.

The half cells are exactly half the peak in both axes, which is what they were in the original table
and what they stay here. A version with the half cells left at 0.985 and 1.010, the values from the
original 0.970 table, was rendered and rejected: with the peak at 0.955 they are not half of anything,
and they put 3 percent of height and 2 percent of width into one frame's step to buy a peak that had
already been chosen. It measured a foot slide of 17.2 px against a 13.0 px limit where the delivered row
measures 11.8. It is kept at
`NERO/anim/soul_reaper/anim_soul_reaper_BLOCK_4x1024_half0985_comparison.png` beside the row, and the
first attempt at 0.970 and 1.020 at
`NERO/anim/soul_reaper/anim_soul_reaper_BLOCK_4x1024_peak0970_comparison.png`, so a later session can see
the difference rather than take it on trust.

Rules the assembler must hold to:

- **Anchor the vertical scale on the sole line**, the lowest opaque row of the figure (1541 in the base).
  The feet stay planted and the compression shows in the knees, hips and shoulders.
- **Anchor the horizontal scale on the figure's horizontal centre** (887 in the base), so the figure
  widens symmetrically instead of sliding.
- **Do not move the figure down the canvas.** The drop in cells 2 to 4 is the compression itself, not a
  translation. The sole line is at the same y in all four cells.
- **Uniform scale in each axis, applied to the whole layer.** No shear, no per-limb transform, no warp. A
  non-uniform scale between the two axes is what makes a figure look squashed rather than braced.
- **Bounds.** The 3 percent shorter and 2 percent wider written here first were a starting range, not a
  limit: main asked for a stronger peak on 2026-12-09 and the chosen standard is 4.5 percent shorter and
  3 percent wider. Past that it starts to read as a bounce or a squat, not a brace. The real ceiling is not
  this number but foot slide: see "What the method can express" below. If a row needs to read stronger than
  that, it is a drawn row, not a bigger parameter.
- **One parameter to change.** `brace_scale = [(1.000, 1.000), (0.9775, 1.015), (0.955, 1.030),
  (0.9775, 1.015)]`. The amounts live there and nowhere else, so a judgement on how strong the brace should
  be costs one edit rather than a redraw.
- **Output** 1600x1600 RGB, white ground, no alpha, same canvas as the base and as the rest of the library.

## A BLOCK row is one drawn frame and no drawn row

The standard for every BLOCK row from here: draw one frame with the guard up and the weapon set, then derive
the cells as above. No drawn multi-frame BLOCK row. That is what makes the row cost a single frame.

## Status

The four-frame drawn BLOCK rows are superseded. For soul_reaper the drawn row at
`NERO/raws/soul_reaper/BLOCK/01..04_raw.*` is kept only as the record of what went wrong; the cells to
assemble come from `base/01_base_raw.*` and the spec above.

## What the method can express

Main's ruling, 2026-12-09, after the first shadow_blade row built this way:

- **A derived BLOCK is a brace, not a drop.** The character absorbs a hit on the weapon and braces behind it.
  A dramatic drop is a different animation, and the drawing would have to carry it.
- **The widening is capped by foot slide at about 1.6 percent.** On shadow_blade, 1.5 percent widening spends
  19.5 px of a 20.8 px slide limit, so there is roughly a tenth of a percent left before the boots visibly
  slide. The standard brace is therefore the amount this method can express, not the amount a block should be.
- **A heavier block is a drawn row**, where the knees actually bend and the feet are redrawn. It does not come
  from a bigger number here.
- **The borrowed slide limit is information, not a per-family gate.** The limit is the family's median foot
  length whenever a row has no single-contact frame, so the same brace costs a wide-stanced family more than a
  narrow one. Keep it as a number to read; do not turn it into a per-family gate unless a real row blows it.

Two further properties recorded from the same row, neither of them defects: a base whose rear heel is raised
leaves the rear boot above the ground line in every cell, and that gap is constant to about a pixel across the
cells, so it is the drawing's own brace rather than drift; and the sole series of a derived row cannot fail,
because every cell pins the same lowest pixel to the baseline.
