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
`NERO/manifests/drafts/soul_reaper_BLOCK_derived_params.json`.

v01, the delivered row:

    brace = [(1.000, 1.000), (0.985, 1.010), (0.970, 1.020), (0.985, 1.010)]

That is 0, 1.5, 3.0 and 1.5 percent shorter and 0, 1, 2 and 1 percent wider. Vertical scale anchored on
the sole line, horizontal on the figure's own centre, the figure never moved down the canvas: the drop
is the compression. Cell 1 is the frame as drawn, cell 3 is the peak, cell 4 is on its way back, so the
arc loops. Cells 804, 792, 780 and 792 px tall, 709, 716, 723 and 716 wide, sole at 968 in all four.
The contact band's centroid moves 0.9 px across the row; its columns widen from 158..700 to 151..704 at
the peak, which is the stance settling wider rather than a foot sliding. Instrument: hips 1.0 against
27.1, legs 1.7 against 27.1, hips reversals 0 against 1, foot slide 7.7 against 13.0. All four pass.
Main read the strip on 2026-12-09 and accepted it: the feet planted, half a pixel of contact drift, and
the only thing that moves is the load.

A stronger peak is rendered and awaiting his choice, at 0.955 and 1.030 (4.5 percent shorter, 3 percent
wider): `anim_soul_reaper_BLOCK_4x1024_v02_candidate_peak045.png`, parameters in
`NERO/manifests/drafts/soul_reaper_BLOCK_derived_params_peak045.json`. Cells 804, 786, 768 and 786 tall,
709, 719, 730 wide, contact centroid spread 2.0 px, foot slide 11.8 against 13.0. It also passes, and it
is closer to the slide limit, which is the cost of the wider stance.

Two rulings that hold for every held row, not just this one:

- **A delivered held row is the uniform method.** A knee-led variant, which shortens the shin more than
  the torso, was measured on this same frame: contact drift 0.5 px, slide 6.1, it passes, and it is a
  warp. Main ruled on 2026-12-09 that every cell of a delivered row must be a resample of the same
  pixels, so it is not delivered. `derive_held_row.py --ramped` reproduces it and is marked do not
  deliver.
- **The numbers in `NERO/docs/BLOCK_DERIVATION.md` are a starting range, not a limit.** Main asked for a
  stronger peak the same day. The tool's own bounds exist to stop a load that no longer reads as the
  same drawing, and they are not a restatement of that document.
