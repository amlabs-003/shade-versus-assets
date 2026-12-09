# doom_axe IDLE, derived row

Built 2026-12-09 by the assembly lane from the single delivered drawing at
`NERO/raws/doom_axe/IDLE_v01/base/01_base_raw.webp` (sha256 17f188177f683e5bedc675f0b1fa13d193a132dddbcc0f12b3ce8af1f386e042,
ab5fe9ae). Sheet `anim/doom_axe/anim_doom_axe_IDLE_6x1024_v04.png`, parameters
`manifests/drafts/doom_axe_IDLE_derived_params.json`.

v04 is the derived row. v01, v02 and v03 are drawn six-frame sheets and under the derived rule for a
hold class they cannot be the row whatever the instrument says about them; the record on them is
unchanged and the choice of which version is the row is main's.

## Size and curve

Base content 1421 x 1532 px, so the row scale is 804 / 1532 = 0.5248. Curve, cells 1 to 6: 1.0000,
1.0065, 1.0130, 1.0090, 1.0010, 0.9970, vertical only about the sole line, horizontal unchanged. Arc
0, 0.5, 1, 0.69, 0.08, 0.

Cells 746 px wide, heights 804, 809, 814, 811, 805, 801. The sole measures 968 on all six. The crown
sits at 165, 160, 155, 158, 164, 168, so the head rises 13 px at the peak.

Feet: the deepest 8 percent of each cell is 305 to 307 px wide and 64 to 65 px tall. At the peak the
foot region is 0.7 percent wider and 1.6 percent taller than at rest, so the boots do not visibly
stretch.

## The two anchor bands

The anchor is the mean column of the ink in the deepest band of the content, and main asked for both
definitions on this row because the axe head sits low. Measured on the base drawing:

| band | rows (raw) | ink px | anchor x (raw) | anchor x at row scale |
|---|---|---|---|---|
| 5 percent, 77 rows | 1490 to 1566 | 19731 | 1005.5 | 527.7 |
| 2 percent, 31 rows | 1536 to 1566 | 6048 | 1026.7 | 538.8 |

The gap is 21.2 raw px, 11.1 px at row scale. Both bands contain boot ink and nothing else: the ink in
each spans x 845 to 1150, and the axe head's lowest ink is about 215 raw px above the sole (about 73 px
above the top of the 5 percent band). So the two bands disagree here, and the axe is not the cause. The
cause is the stance: the left boot's sole sits 48 row px higher than the right one, so both bands are a
slice of the right boot alone, and the 5 percent slice is wider and includes more of its outer side
than the 2 percent slice does. This is a property of the pose, recorded rather than resolved.

Clearance of the axe head, measured: the head's lowest ink is near row 855 at row scale, 113 px above
the sole row 968, which is 215 px on the 1600 canvas. The drawing lane's independent measurement of the
same drawing was about 220 px, and main's reading of about 25 px is the same distance at contact-sheet
scale, one eighth.

## Gate

`judge(box_mode="fixed", weapon="row")` passes: hips step 0.6 px against 13.6, legs 0.3 against 13.6,
zero reversals in the head and shoulder bands, foot slide 2.7 against 39.0. The row weapon mask comes
from frame 5 with mean IoU 0.90 and 6 of 6 frames supporting it. The historical per-frame-box measure
passes this row too (hips 0.4, legs 0.3), so the two frames of reference agree on this one.

Looked at twice: the contact sheet for motion (the six cells read as one pose breathing, no drift in
the axe or the hands) and cell 3 at full size for material (armour plating, gold fracture lines, the
violet blade glow and the shadowed face all read; no fringe, no interior damage, no fused grip).
