# soul_reaper

Row record for this family. Sheets live at `anim/soul_reaper/`, the path the pack declares.

The thirteen rows were delivered on 2026-12-08 and their records are in `NERO/manifests/rows.jsonl`.
This file records the rows built by the assembly lane from 2026-12-09 onward, with the numbers behind
each one. It does not restate the 2026-12-08 delivery.

| row | frames | record |
| --- | --- | --- |
| `IDLE` | 6 | 2026-12-08 delivery, pack record in `rows.jsonl` |
| `WALK` | 8 | 2026-12-08 delivery, pack record in `rows.jsonl` |
| `RUN` | 8 | 2026-12-08 delivery, pack record in `rows.jsonl` |
| `BLOCK` | 4 | v01 derived 2026-12-09, accepted by main. See below |
| `HIT` | 3 | 2026-12-08 delivery, pack record in `rows.jsonl` |
| `ATTACK_1` | 6 | 2026-12-08 delivery, pack record in `rows.jsonl` |
| `ATTACK_2` | 8 | 2026-12-08 delivery, pack record in `rows.jsonl` |
| `SPECIAL_ATTACK` | 10 | 2026-12-08 delivery, pack record in `rows.jsonl` |
| `JUMP` | 6 | 2026-12-08 delivery, pack record in `rows.jsonl` |
| `FALL` | 4 | 2026-12-08 delivery, pack record in `rows.jsonl` |
| `GET_UP` | 5 | 2026-12-08 delivery, pack record in `rows.jsonl` |
| `DEATH` | 6 | 2026-12-08 delivery, pack record in `rows.jsonl` |
| `VICTORY` | 6 | 2026-12-08 delivery. The 2026-12-09 redraw at `c826e172` was rejected before assembly |

## BLOCK, derived 2026-12-09

Three drawn BLOCK rows failed the same way: the model treats every frame as a new pose, so a held block
came back as two or more blocks alternating. For this family the drawn row alternated the scythe up
behind the shoulder in frames 1 and 3 with the weapon across the body low in frames 2 and 4. So BLOCK
stops being a drawn row: one frame is drawn, and the other three cells are resampled from it.

The base frame is `NERO/raws/soul_reaper/BLOCK/base/01_base_raw.png`, sha256
`0e73cf5bdd8c8786ab4cc2f3311fb36484a028281adc3457e0aac61556c58165`, figure 1470 px on a 1600 canvas.
The derivation is `NERO/tools/derive_held_row.py`, and the full parameter record, with that hash, is
`NERO/manifests/drafts/soul_reaper_BLOCK_derived_params.json`. Re-running the tool on that frame with
its defaults rebuilds these exact four cells.

The delivered row, `anim_soul_reaper_BLOCK_4x1024_v01.png`:

    brace = [(1.000, 1.000), (0.985, 1.010), (0.955, 1.030), (0.985, 1.010)]

Vertical scale anchored on the sole line, horizontal on the figure's own centre, the figure never moved
down the canvas: the drop is the compression. Cell 1 is the frame as drawn, cell 3 is the peak, cell 4 is
on its way back, so the arc loops. Cells 804, 792, 768 and 792 px tall, 709, 716, 730 and 716 wide, sole
at 968 in all four. This is the standard for BLOCK across the library, chosen by main on 2026-12-09 and
written into `NERO/docs/BLOCK_DERIVATION.md` with the two strips that decided it.

**Foot slide reads 17.2 px against a 13.0 px limit, and the feet are not moving.** The contact band's
centroid runs 472.9, 472.0, 470.9 and 472.0 across the four cells, a 2.0 px spread, and what the measure
sees is the band widening from columns 158..700 to 147..705 as the stance settles under the brace. That
is the limitation `NERO/docs/MOTION_GATE.md` carries: one contact group per frame cannot separate a wider
stance from a foot travelling. Recorded, not tuned, and not a near miss to be argued down: it is a number
this measure cannot decide.

The half cells are the one place the row could be smoother. At a 0.955 peak, half the peak would be
0.9775 and 1.015 rather than the 0.985 and 1.010 delivered, and that version measures a foot slide of
11.8 px against the same 13.0 limit. It was rendered and is not the delivered row, because 0.985 and
1.010 are the values main named. One string changes it.

Instrument on the delivered row: hips step 1.0 against 27.1, legs step 1.7 against 27.1, hips reversals
0 against 1, all passing.

The first render, at a 0.970 and 1.020 peak, is kept rather than deleted, at
`anim_soul_reaper_BLOCK_4x1024_v01_peak0970_comparison.png`. It was accepted at the time and superseded
within the hour when main put the two peaks side by side at full size: at 0.970 the head barely drops and
the compression has to be pointed out. Its numbers were cells 804, 792, 780 and 792 px tall, contact
centroid spread 0.9 px, foot slide 7.7 against 13.0, all four checks passing.

Two rulings that hold for every held row, not just this one:

- **A delivered held row is the uniform method.** A knee-led variant, which shortens the shin more than
  the torso, was measured on this same frame: contact drift 0.5 px, slide 6.1, it passes, and it is a
  warp. Main ruled on 2026-12-09 that every cell of a delivered row must be a resample of the same
  pixels, so it is not delivered. `derive_held_row.py --ramped` reproduces it and is marked do not
  deliver.
- **The numbers in `NERO/docs/BLOCK_DERIVATION.md` were a starting range, not a limit.** Main asked for a
  stronger peak the same day and chose it. The tool's own bounds exist to stop a load that no longer
  reads as the same drawing, and they are not a restatement of that document.
