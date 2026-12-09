# soul_reaper

Row record for this family. Sheets live at `anim/soul_reaper/`, the path the pack declares.

The thirteen rows were delivered on 2026-12-08 and their records are in `NERO/manifests/rows.jsonl`.
This file records the rows built by the assembly lane from 2026-12-09 onward, with the numbers behind
each one. It does not restate the 2026-12-08 delivery.

| row | frames | record |
| --- | --- | --- |
| `IDLE` | 6 | 2026-12-08 delivery, pack record in `rows.jsonl`; a derived candidate from the family master is built 2026-12-09 at `anim_soul_reaper_IDLE_6x1024_v02_derived_candidate.png` and awaits main, the 12-08 sheet untouched | derived-row gate: fixed row frame, row weapon mask, foot slide |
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
| `VICTORY` | 6 | v03 rebuilt 2026-12-09 from the three-frame redraw at `dffdc396`: cells 1 to 3 are the three drawings and cells 4 to 6 are the peak, drawing 3, held pixel-identically. Factor 0.7537 from the row maximum body height 1559, cells 788, 775, 805, 805, 805 and 805 px, widest 791 against 984, clip gate zero, sole 968 in all six. Aligned on the feet, not the content box: feet centre 517.3, 512.6, 504.4 then flat, a 12.9 px spread where content-box centring would have given 79.0. Instrument: hips step 68.0 against 84.2, legs 74.3 against 84.2, hips reversals 0 against 1, all three pass; foot slide 495.3, unjudged on this class, and it is the contact reference moving from the left boot to the right between cells 2 and 3. See below |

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

## VICTORY, second redraw 2026-12-09: three drawings and a held peak

Main's row design for this one, and the design from here for a victory: three drawn frames, then the peak
held. Cells 1 to 3 are the drawings at `NERO/raws/soul_reaper/VICTORY/three_frame_attempt/`, cells 4 to 6
are drawing 3 again. A victory freezes on its last frame, so the hold is the peak rather than a return, and
the last four cells are one converted canvas written into each cell, not three near-copies: cells 3, 4, 5
and 6 are pixel-identical, checked by array equality rather than by matching measurements.

**Alignment.** The three drawings sit at content left edges 107, 160 and 32 px on their own canvases, so
centring the content box would have dragged the character sideways with the scythe. The builder gained
`--anchor sole`, which centres the alpha centroid of the deepest 5 percent of the content height, where the
boots carry nearly all the mass, and the assembler gained `--cells` and `--src-dir` so one drawing can be
spent on several cells. Measured on the delivered sheet, the feet centre runs 517.3, 512.6, 504.4, 504.4,
504.4, 504.4, a spread of 12.9 px; the content-box centres would have been 540.5, 612.0, 533.0, a spread of
79.0 px. The anchor is what kept the figure still, and those two spreads are the number to compare.

**The sole line.** 968 in all six cells, which the grounded pin guarantees, so that check cannot fail on
this row. What it does not say is that only one boot reaches the line in each cell and which one changes:
the planted boot is the left in cells 1 and 2 and the right in cells 3 to 6, with the other boot 20, 8, 18,
18, 18 and 18 px above it. That swap is the foot slide number, 495.3 px, and it is the same limitation
`MOTION_GATE.md` records: one contact group per frame, and here the group moves from one boot to the other.
It is not a foot travelling across the ground. Main's ruling, 2026-12-09: the swap is a property of the
pose and not a defect. The left boot carries through the lift and the right boot through the peak, which is
the character shifting weight as it comes up, and the slide number is that shift stated as a measurement.

**Stance width: the hump was an artifact, and no waiver applies.** Main's brief said to expect the middle
drawing about 15 percent wider than the first and the third, a wind-up to be accepted rather than failed.
Measured at 140 and 200 px above the sole, where the legs are separate runs of alpha, drawings 2 and 3 are
the same stance width to within 2 percent, 581.5 and 568.5 px at 140, and drawing 1's legs are not separable
at those heights at all, so it gives no comparable number. The middle frame was never wider. The earlier
reading came from a band that the weapon crosses, so the hump was the scythe moving through the measure and
not the legs, and main has ruled it an artifact of that reading rather than a shape the row has.

The record therefore carries two corrections, both his: there is no hump, and **no waiver applies** to a
shape that does not exist. The earlier instruction to accept a hump is kept here as what was said at the
time, marked superseded, so a later session does not find a waiver standing on its own with nothing under
it. What the row actually does between cells 1 and 3 is the scythe coming up from a low diagonal hold and
the body settling 96 px, hips 646.4, 578.4, 550.1, then holding flat.

The bottom-12-percent width on the delivered cells, 485, 448 and 533, is recorded as unusable rather than
passed: it picks up the haft end in drawings 2 and 3 and the blade tip in drawing 1, so it is not a stance
width.

**The two-band anchor check, and what it found here.** The anchor is recorded twice, at 5 percent of
content height and at 2, and on this row the two disagree by 146, 81 and 102 px across the three drawings.
Looking at what is actually in each band: the deepest 2 percent of drawing 1 is the left boot toe alone, of
drawing 2 the left toe and part of the right boot, and of drawing 3 the right boot alone, while the 5 percent
band carries both boots and is mass-weighted, so the bigger near boot dominates it. The disagreement is the
support alternating and the boots carrying unequal mass, not a weapon in the band, and that matters for
reading the check later: a large 2 against 5 gap is not by itself weapon contamination.

What the anchor did and did not hold, all measured on the delivered cells: the feet mass centroid runs
517.3, 512.6, 504.4, a 12.9 px spread; the geometric midpoint of the two boots runs 515.0, 482.5, 449.8, a
65.2 px spread; and the torso band centroid runs 541.9, 496.1, 454.3, an 87.6 px spread. So the paste held
the feet's mass still to 13 px and the body still moves 88 px left across the three drawings, because the
figure turns from a front-ish stance into a three-quarter back view as it comes up. That is the pose, not
the paste, and it is why the 12.9 px figure is a statement about the anchor rather than a claim that
nothing moved.

**Identity and material.** Checked at full size on the peak cell: face in shadow with no readable features,
hair spiking, the same armour with gold crackle and red rim light, the scythe solid dark with a violet edge
rather than a glowing energy blade, and nothing inside the 20 px margin. Repetition of cells 3 to 6 is the
row design and is not judged.

### IDLE, derived candidate from the master (2026-12-09)

The family master landed at 09:50 (`NERO/weapons/soul_reaper/master_soul_reaper.png`, 1024 square, source
alpha, one figure component, bbox x 339..794 and y 80..967, figure 888 px tall), and the master is machine
checked on both gates. Under the class rule a multi-frame IDLE cannot be the row, and the 12-08 delivery is
a drawn six-frame sheet, so the same method that closed shadow_blade and twin_fangs applies here at no pool
cost.

Row scale 804 / 888 = 0.9054. Curve 1.0000, 1.0065, 1.0130, 1.0090, 1.0010, 0.9970, arc 0, 0.5, 1, 0.69,
0.08, 0. Cells 803, 808, 814, 810, 804, 800 tall, sole 968 on all six, crown 166, 161, 155, 159, 165, 169
so the head rises 14 px at the peak, and the deepest 8 percent of each cell is 290 px wide on every cell.

Gate, `judge(box_mode="fixed", weapon="row")`: PASS. Hips step 0.5 px against 13.8, legs 0.5 against 13.8,
foot slide 1.1 against 12.5, zero reversals. The row weapon mask came from frame 2 with mean IoU 0.96 and 6
of 6 frames supporting it, and the band frame is 1144 against the row's own 1152, -0.69 percent. The
per-frame-box measure passes it too (0.6 and 0.6), so the two frames agree on this row.

Looked at twice: the sheet reads as the scythe held at the same angle with the body breathing, feet planted,
no drift in the hands; the peak at full size shows the scythe head with its gold fractures and violet
sheen, the spiked armour, the tatters and the shadowed face intact, boots on the line, no clipping.

This is a candidate, not the row. The 12-08 delivered sheet stays where it is until main rules which one is
the row, because that sheet went out in a pack.
