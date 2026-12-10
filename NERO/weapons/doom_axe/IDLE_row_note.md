# doom_axe IDLE, derived row

Built 2026-12-09 by the assembly lane from the single delivered drawing at
`NERO/raws/doom_axe/IDLE_v01/base/01_base_raw.webp` (sha256 17f188177f683e5bedc675f0b1fa13d193a132dddbcc0f12b3ce8af1f386e042,
ab5fe9ae). Sheet `anim/doom_axe/anim_doom_axe_IDLE_6x1024_v04.png`, parameters
`manifests/drafts/doom_axe_IDLE_derived_params.json`.

**This sheet is the row, at the canonical path.** Main ruled on 2026-12-09 that the derived sheet takes
the canonical v01 name and the drawn six-frame sheets become comparison, because a canonical path
pointing at something that is not the row is the same defect class as a `no_frames` row that has a
sheet. The rename happened in one commit with this record; the map is
`manifests/drafts/doom_axe_IDLE_rename_2026-12-09.json`.

| before | after | what it is |
|---|---|---|
| `anim_doom_axe_IDLE_6x1024_v01.png` (drawn) | `anim_doom_axe_IDLE_6x1024_v01_drawn_rejected_comparison.png` | drawn six-frame, rejected for the weapon-arm gesture |
| `anim_doom_axe_IDLE_6x1024_v02.png` | `anim_doom_axe_IDLE_6x1024_v02_drawn_comparison.png` | drawn six-frame, passes the instrument, class-invalid under the derived rule |
| `anim_doom_axe_IDLE_6x1024_v03.png` | `anim_doom_axe_IDLE_6x1024_v03_drawn_comparison.png` | drawn six-frame, passes the instrument, class-invalid under the derived rule |
| `anim_doom_axe_IDLE_6x1024_v04.png` (derived) | `anim_doom_axe_IDLE_6x1024_v01.png` | the row |

Manifests and docs that name the drawn sheets by their old paths are now stale: the per-instrument
verdict files (`motion_verdicts_*_2026-12-09*.json`), `raw_boxes_doom_axe_IDLE_v0{2,3}.json`,
`weapon_mask_scale_scan_2026-12-09.json` and `docs/RAW_COVERAGE.md` all point at paths that no longer
exist. They are foundation's files, so this record names them rather than editing them.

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

## Acceptance

Accepted final by main on 2026-12-09, on the numbers below and the full-size look.

## Gate

`judge(box_mode="fixed", weapon="row")` passes: hips step 0.6 px against 13.6, legs 0.3 against 13.6,
zero reversals in the head and shoulder bands, foot slide 2.7 against 39.0. The row weapon mask comes
from frame 5 with mean IoU 0.90 and 6 of 6 frames supporting it. The historical per-frame-box measure
passes this row too (hips 0.4, legs 0.3), so the two frames of reference agree on this one.

Looked at twice: the contact sheet for motion (the six cells read as one pose breathing, no drift in
the axe or the hands) and cell 3 at full size for material (armour plating, gold fracture lines, the
violet blade glow and the shadowed face all read; no fringe, no interior damage, no fused grip).

## 2026-12-10: the head-width failure on the composed row is withdrawn

The composed twelve-frame row was reported as failing "head width over figure height" at the top of the sway. That is a
measure defect, not a row defect: the head reads 551 px against the master's 550 while the denominator - the weapon's own
bounding extent on a row with no figure in it - falls 910 to 865 px. The measure now reports not applicable on a
weapon-only row. Numbers and reasoning in `NERO/docs/GATE_RULES.md`. No defect is recorded against this row.
