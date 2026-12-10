# Superseded records for twin_fangs

`anim_twin_fangs_IDLE_6x1024_v01.png` is the draw lane's flattened six-frame IDLE record for twin_fangs, on a
1024 cell, and `strip_anim_twin_fangs_IDLE_6x1024_v01.png` is its preview strip.

Both are superseded. The composer's frame table has been twelve frames since 2a8ae7, and this family's rows are
now composed per hand at twelve frames each:

  NERO/weapons/twin_fangs/rows/row_IDLE_right.png
  NERO/weapons/twin_fangs/rows/row_IDLE_left.png

They were moved here because a six-frame sheet sitting in `NERO/anim/twin_fangs/` where the gate's fallback glob
looks is an artefact that answers a question nobody asked: the gate reported "sheet holds 6 frames, manifest says
12" against this file instead of against the rows, which is a failure about a record rather than about a drawing.
Nothing reads this path. The gate now finds the family's rows and never falls back for an animation that has them.
