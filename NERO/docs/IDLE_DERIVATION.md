# IDLE rows: one drawing, six derived cells

An IDLE is defined by not moving. Six drawn frames cannot be nearly still, because every frame the model
returns is a new pose: twin_fangs IDLE came back with the stance swinging from upright to a wide crouch to a
wide low lunge and back, and that is not a badly drawn idle, it is the wrong shape of row. Drawing more frames
would buy the same failure at two minutes a frame.

So an IDLE row is one drawing. The cells are derived from it by a small vertical scale of the whole figure,
anchored on the sole line. A breath is exactly that: everything rises a little, the chest more than the hips
and the feet not at all. Because it is one drawing scaled, the row cannot wobble, cannot drift and cannot
change identity.

## The curve

Six cells, vertical scale of the whole figure, anchored on the sole line:

| cell | vertical scale | reads as |
| --- | --- | --- |
| 1 | 1.000 | settled |
| 2 | 1.007 | drawing breath in |
| 3 | 1.013 | fullest of the breath |
| 4 | 1.010 | starting to settle |
| 5 | 1.003 | nearly settled |
| 6 | 0.997 | just past settled, which closes the loop |

Rules the assembler must hold to:

- **Anchor the vertical scale on the sole line**, the lowest opaque row of the figure. The feet do not move at
  all, and everything above them rises or falls in proportion to its distance from the sole, so the head and
  chest travel more than the hips. That is the breath.
- **No horizontal scale.** A breath does not widen the figure, and widening it is what made the BLOCK rows
  read as a bounce rather than a load.
- **No translation.** The rise is the scale, not the figure being moved down the canvas.
- **One layer, one resample per cell.** Nothing is repainted, so identity, armour, both weapons, their material
  and the rim light are the same pixels in every cell.
- **Keep the curve small.** The numbers above are the whole of it. If a row needs more life than this, the
  answer is a different animation, not a bigger breath.
- **One parameter to change.** `breath_scale = [1.000, 1.007, 1.013, 1.010, 1.003, 0.997]`.

## twin_fangs IDLE

The single drawing is `NERO/raws/twin_fangs/IDLE/01_raw.webp` (and `.png`): upright, both daggers reading, a
clean silhouette. The other five raws in that directory are the six-frame attempt and stay on disk as the
comparison, not as cells.

## doom_axe IDLE

Drawn the same way: one drawing, cells derived here. The v01 rejection was the weapon arm gesturing across the
row, and a one-drawing idle makes that failure impossible rather than fixing it.
