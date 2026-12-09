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
| `VICTORY` | 6 | rebuilt 2026-12-09 from the stance-clause redraw at `a33e18f8`, assembled and measured, then **REJECTED BY MAIN 2026-12-09 on the stance**: the base oscillates, boot separation 280, 282, 473, 313, 333, 466 px, so the figure bobs in and out rather than holding. A further redraw is coming and `rows.jsonl` is deliberately left untouched until it lands. See below |

## BLOCK, derived 2026-12-09

Three drawn BLOCK rows failed the same way: the model treats every frame as a new pose, so a held block
came back as two or more blocks alternating. For this family the drawn row alternated the scythe up
behind the shoulder in frames 1 and 3 with the weapon across the body low in frames 2 and 4. So BLOCK
stops being a drawn row: one frame is drawn, and the other three cells are resampled from it.

The base frame is `NERO/raws/soul_reaper/BLOCK/base/01_base_raw.png`, sha256
`0e73cf5bdd8c8786ab4cc2f3311fb36484a028281adc3457e0aac61556c58165`, figure 1470 px on a 1600 canvas.
The derivation is `NERO/tools/derive_held_row.py`, and the parameter record, with that hash, is
`NERO/manifests/drafts/soul_reaper_BLOCK_derived_params.json`. Re-running the tool on that frame with its
defaults rebuilds these exact four cells.

The delivered row, `anim_soul_reaper_BLOCK_4x1024_v01.png`:

    brace = [(1.000, 1.000), (0.9775, 1.015), (0.955, 1.030), (0.9775, 1.015)]

Vertical scale anchored on the sole line, horizontal on the figure's own centre, the figure never moved
down the canvas: the drop is the compression. Cell 1 is the frame as drawn, cell 3 is the peak, cells 2
and 4 carry exactly half the peak in both axes, so the arc loops. Cells 804, 786, 768 and 786 px tall,
709, 719, 730 and 719 wide, sole at 968 in all four. This is the standard for BLOCK across the library,
chosen by main on 2026-12-09 and written into `NERO/docs/BLOCK_DERIVATION.md` with the strips that
decided it.

Instrument, all four passing: hips step 1.4 against 27.1, legs step 2.1 against 27.1, hips reversals 0
against 1, foot slide 11.8 against 13.0. Two things about the slide worth knowing rather than assuming.
The contact band's centroid runs 472.9, 472.2, 470.9 and 472.2, a 2.0 px spread, so the feet are not
travelling; the band widens from columns 158..700 to 147..705 as the stance settles, and that is what the
measure sees. And the 13.0 px limit is borrowed from the family median foot length of 52 px, because this
row has no single-contact frame to measure a foot on: both boots touch in every cell. The instrument says
so itself in `foot_len_from`.

Two earlier renders are kept beside the row, not deleted, because each one explains a number:

- `anim_soul_reaper_BLOCK_4x1024_peak0970_comparison.png`, the first attempt at a 0.970 and 1.020 peak
  with half cells at 0.985 and 1.010. Cells 804, 792, 780 and 792 tall, contact spread 0.9 px, slide 7.7
  against 13.0. Accepted at the time, then superseded the same hour when main put the two peaks side by
  side at full size: at 0.970 the head barely drops and the compression has to be pointed out.
- `anim_soul_reaper_BLOCK_4x1024_half0985_comparison.png`, the strong peak with the half cells left at
  0.985 and 1.010. With the peak at 0.955 those are not half of anything, and they put 3 percent of height
  and 2 percent of width into one frame's step: slide 17.2 against 13.0, over the limit. That render is
  what showed the inconsistency, and the delivered row spreads the same load evenly and measures 11.8.

Two rulings that hold for every held row, not just this one:

- **A delivered held row is the uniform method.** A knee-led variant, which shortens the shin more than
  the torso, was measured on this same frame: contact drift 0.5 px, slide 6.1, it passes, and it is a
  warp. Main ruled on 2026-12-09 that every cell of a delivered row must be a resample of the same
  pixels, so it is not delivered. `derive_held_row.py --ramped` reproduces it and is marked do not
  deliver.
- **The numbers in `NERO/docs/BLOCK_DERIVATION.md` were a starting range, not a limit.** Main asked for a
  stronger peak the same day and chose it. The tool's own bounds exist to stop a load that no longer
  reads as the same drawing, and they are not a restatement of that document.

## VICTORY, rebuilt 2026-12-09

The 2026-12-08 delivery was marked superseded by foundation, and that mark stays: this build replaces
the frames, not the mark. The redraw at `c826e172` was rejected before assembly. The raws built here are
`a33e18f8`, six frames, replacing the rejected set at the same paths.

Assembled with `assemble_muse_row.py` at a per-row factor of 0.7665, widest cell 760 against 984, clip
gate zero, cells 804, 824, 770, 796, 816 and 801 px tall, sole at 968 in all six. Main accepted the draw
on his read, and asked whether the assembled row matches the raws and whether the stance holds from frame
2 through frame 6.

**Status: rejected on the stance, 2026-12-09.** Main accepted the draw by eye and withdrew that
acceptance the same session on the measurement below: the boot separation runs 280, 282, 473, 313, 333,
466 px, which is wide-narrow-wide, so at six cells the figure bobs in and out instead of settling. Both
statements are kept here on purpose, the acceptance as what he said at the time marked withdrawn and the
rejection as what the measurement supports, so a later session sees a row passed by eye and then failed
by measurement rather than a clean rejection. The row is being redrawn once more and `rows.jsonl` is
deliberately not rewritten until that lands, so the record is not updated twice.

**The assembly is faithful and the stance does not hold.** Every cell is its own raw frame, keyed, scaled
and pasted, and the per-cell widths reproduce the raws to the pixel: sheet 739, 633, 726, 608, 648, 760
against raw 1080, 925, 1076, 889, 947, 1110 times 0.6843. What the raws draw is not one stance held:

- **The weapon moves in every frame.** Low across the body, then up, then overhead, then up-right, then
  up-left, then diagonal across the body. Six positions, not one displayed weapon.
- **The stance width changes by 70 percent.** Boot separation in the raws: 280, 282, 473, 313, 333 and
  466 px. Frames 3 and 6 stand half again as wide as frames 1 and 2.
- **One boot carries the weight in every frame and it alternates.** Sole height of the lower boot minus
  the higher, in sheet pixels: 35, 41, 9, 34, 26 and 13. The lower boot is the left in frames 1 to 4 and
  6, the right in frame 5.
- **The figure is placed differently on the canvas each frame.** The raw figure box's left edge runs
  234, 432, 275, 447, 408 and 245, a 213 px spread, so the reference method pinned the character but not
  the framing.

The instrument agrees with the eye: hips step 117.3 px against 83.8 (fail), hips reversals 2 against 1
(fail), legs step 63.3 against 83.8 (pass). Sole series is 968 on all six cells, which it cannot fail on:
the builder pins the lowest pixel of a grounded cell to the baseline, and on this row the lowest pixel is
a boot toe in every frame, so the series is true and still says nothing about the stance. Foot slide reads
404.7 px and is unjudged on this class; the per-step series 0.8, 49.6, 52.6, 404.7 and 129.9 is the
contact reference jumping between the two boots, the same limitation `MOTION_GATE.md` records.

So the stance clause did not do what it was added for. Three drawn BLOCK attempts failed the same way and
the answer there was one frame plus a bounded brace; this row is the same shape of problem with a weapon
that has six positions instead of one. Recorded, not argued.
