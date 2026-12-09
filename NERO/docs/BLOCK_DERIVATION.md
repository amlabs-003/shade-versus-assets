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
| 2 | 0.985 | 1.010 | brace begins, body takes the load |
| 3 | 0.970 | 1.020 | deepest brace, the held cell |
| 4 | 0.985 | 1.010 | recovery, back toward the guard |

Rules the assembler must hold to:

- **Anchor the vertical scale on the sole line**, the lowest opaque row of the figure (1541 in the base).
  The feet stay planted and the compression shows in the knees, hips and shoulders.
- **Anchor the horizontal scale on the figure's horizontal centre** (887 in the base), so the figure
  widens symmetrically instead of sliding.
- **Do not move the figure down the canvas.** The drop in cells 2 to 4 is the compression itself, not a
  translation. The sole line is at the same y in all four cells.
- **Uniform scale in each axis, applied to the whole layer.** No shear, no per-limb transform, no warp. A
  non-uniform scale between the two axes is what makes a figure look squashed rather than braced.
- **Bounds.** Never more than 3 percent shorter or 2 percent wider. Past that it reads as a bounce or a
  squat, not a brace. If the row needs to read stronger, the fix is the parameter, not more cells.
- **One parameter to change.** `brace_scale = [(1.000, 1.000), (0.985, 1.010), (0.970, 1.020),
  (0.985, 1.010)]`. The amounts live there and nowhere else, so a judgement on how strong the brace should
  be costs one edit rather than a redraw.
- **Output** 1600x1600 RGB, white ground, no alpha, same canvas as the base and as the rest of the library.

## Status

The four-frame drawn BLOCK rows are superseded. For soul_reaper the drawn row at
`NERO/raws/soul_reaper/BLOCK/01..04_raw.*` is kept only as the record of what went wrong; the cells to
assemble come from `base/01_base_raw.*` and the spec above.
