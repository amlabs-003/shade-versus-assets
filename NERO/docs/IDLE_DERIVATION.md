# IDLE rows: the drawing side

The method lives in `BLOCK_DERIVATION.md`, section **IDLE is derived, not drawn**, with the curve and the
measurements, and `NERO/tools/derive_held_row.py` implements it. This file holds only what the drawing side
owns: which single drawing each IDLE row starts from, and the rule that nothing else is drawn for it.

**The rule.** One drawing per IDLE row. No second frame, no reference frames, no six-frame attempt. Everything
after the first drawing belongs to the assembler.

## Base drawings

| family | row | base drawing | note |
| --- | --- | --- | --- |
| twin_fangs | IDLE | `NERO/raws/twin_fangs/IDLE/01_raw.webp` and `.png` | upright, both daggers reading, clean silhouette; the other five raws in that directory are the rejected six-frame attempt and stay as the comparison, not as cells |
| doom_axe | IDLE v01 | `NERO/raws/doom_axe/IDLE_v01/base/01_base_raw.webp` and `.png` | axe carried diagonally across the body, both hands on the shaft, head low at the figure's left, feet planted; the weapon arm is a grip, not the gesture that failed v01 |
