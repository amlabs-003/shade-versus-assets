# SHADOW BLADE (shadow_blade)

Weapon family for NERO in SHADE VERSUS. Three visual tiers, one weapon identity, one animation
set of 80 frames across 13 sheets. Contract: PROMPT 03/04 of NERO_modular_asset_prompts.md in
amlabs-003/shade-versus-prompts.

13 sheets, 80 frames, one animation set shared by all three tiers.

## Grip and attachment

One hand on the grip in the right hand, attached at grip_near, z 88. The free left hand balances and defends. The sword is its own layer and is never fused into the hand.

## Tiers

| tier | construction | material | fitting | edge |
|---|---|---|---|---|
| t1 | simple forged one-handed sword, straight slightly tapered blade, short crossguard, wrapped grip, plain pommel | matte dark steel | plain iron | single thin red edge line |
| t2 | same construction, fuller groove down the blade, longer crossguard with a ward spike | dark steel with gold fracture lines | darkened iron with gold inlay | red edge glow |
| t3 | same construction, layered black steel, gold-etched fuller, severe ornate guard | layered black steel | ornate blackened gold | bright red glowing edge |

Tiers change material, finish and restrained effects only. The construction is the same at every
tier, which is what keeps the family recognisable.

## Frame inventory

| animation | frames | status | gate set |
|---|---|---|---|
| `IDLE` | 6 | **derived** 2026-12-09 from the family master `master_shadow_blade.png` by `derive_held_row.py` on the breathing curve, at the canonical path `anim/shadow_blade/anim_shadow_blade_IDLE_6x1024_v01.png`; the drawn six-frame sheet is kept beside it as `_v01_drawn_rejected_comparison.png` | derived-row gate: aligned band on the fixed row frame, weapon mask from the row, foot slide |
| `WALK` | 8 | re-pasted from its raws 2026-12-09: the shipped paste was clipped at the left edge, widest cell now 771 against the 984 budget, clip gate zero. The stride reads contained rather than expansive across the eight frames, 1 and 2 close together, 3 and 4 likewise, widest separation around 5 and 6, which is plausible for a heavy blade and a cape; unjudged for repetition, since a step measure cannot tell a contained walk from a repetitive one | clip, scale, blob, aligned band |
| `RUN` | 8 | sheet built 2026-12-09 from raws drawn earlier, widest cell 825, clip gate zero, unjudged on the instrument and unjudged for repetition | clip, scale, blob |
| `BLOCK` | 4 | v03 **derived** 2026-12-09 from the single drawn base frame at `f786a5c4` (`NERO/raws/shadow_blade/BLOCK/base/01_base_raw.png`), by `NERO/tools/derive_held_row.py` on the standard brace 1.000:1.000, 0.9775:1.015, 0.955:1.030, 0.9775:1.015 at family scale 0.6991. Cells 704x804, 715x786, 726x768, 715x786 px, widest 726 against 984, clip gate zero, content x 149..874 so nothing is inside the 20 px margin, sole 968 on all four cells, centroid 511.5, 512.0, 511.5, 512.0, spread 0.5 px. Instrument verdict PASS on all four checks: hips step 4.4 against 31.1, legs step 12.0 against 31.1, hips reversals 0 against 1, foot slide 19.5 against a 20.8 limit borrowed from the family median foot length of 83 px because no cell has a single contact group. That slide is 94 percent of its limit and the number to watch: the 1.5 percent widening moves each boot about 10 px, so the pass is narrow rather than comfortable. Only the front boot reaches the ground line; the rear boot sits 11, 10, 10 and 10 px above it, constant to 1 px across the cells, so it is the drawing's own rear-heel-raised brace and not drift. Peak cell checked at full size and at 2x on the head and blade crossing: the head sits under the blade line with background between hair and blade edge, the crossguard and hands come down with the body without clipping the forearm, and the blade reads as dark steel with a violet highlight edge and red rim, the same material band as the other rows. **FINAL, accepted by main 2026-12-09** after a full-size look at the strip, the peak cell and a 2x zoom on the head and blade crossing: no clipping, the head clear of the blade with background between the hair and the edge, the hands and crossguard coming down with the body without cutting the forearm or the spikes, and the material band matching the other rows. Delivered at the canonical path `anim/shadow_blade/anim_shadow_blade_BLOCK_4x1024_v01.png`, the file `asset_manifest.json` declares; the rejected drawn v02 is kept beside it as `anim_shadow_blade_BLOCK_4x1024_v02_rejected_comparison.png` rather than deleted. Main's ruling on strength, recorded here: **a derived BLOCK is a brace, not a drop.** The widening this method can express is capped by foot slide at about 1.6 percent, since 1.5 percent already spends 19.5 of a 20.8 px limit, so the standard brace is the amount the method can express and not the amount a block should be; a heavier block is a drawn row where the knees bend and the feet are redrawn. The borrowed slide limit is the family's median foot length, so the same brace costs a wide-stanced family more than a narrow one: information, not a per-family gate, unless a real row blows it. History: v02 was a drawn redraw assembled 2026-12-09 at factor 0.7439, widest 747, clip zero, cells 803, 731, 814, 759, and **REJECTED BY MAIN 2026-12-09** because the stance is different in all four frames, one boot on the line per cell with the other lifted 21, 34, 24 and 57 px and the support alternating L R L R; instrument FAIL on hips 65.6 and legs 33.7 with no weapon contamination, and its 736.8 px slide was the contact reference swapping boots rather than a foot travelling. That rejection is why BLOCK stopped being a drawn row and became one drawing plus a bounded load, and this row is the first to arrive that way. Repetition unjudged | clip, scale, blob, aligned band |
| `HIT` | 3 | sheet built 2026-12-09 from raws drawn earlier, widest cell 700, clip gate zero, unjudged on the instrument and unjudged for repetition | clip, scale, blob |
| `ATTACK_1` | 6 | sheet built 2026-12-09 from raws drawn earlier, widest cell 829, clip gate zero, unjudged on the instrument and unjudged for repetition | clip, scale, blob |
| `ATTACK_2` | 8 | sheet built 2026-12-09 from raws drawn earlier, widest cell 839, clip gate zero, unjudged on the instrument and unjudged for repetition. The eight frames read closer to each other on the strip than ATTACK_1's six, and a step measure cannot detect that: repetition is the one failure no limit here catches | clip, scale, blob |
| `SPECIAL_ATTACK` | 10 | sheet built 2026-12-09, f06 and f08 rebuilt from their unkeyed renders, verdict provisional pending the re-paste | clip, scale, blob, aligned band |
| `JUMP` | 6 | v03 assembled 2026-12-09 from the redraw that lets the airborne frames leave the ground line, canvas converted by 0.7526, widest cell 705 against 984, clip gate zero, cell heights 787, 828, 804, 721, 813, 731. JUMP is a class that ends grounded at both ends, so the first and last cells are pinned to the ground line and every cell between them is left as drawn: soles 967, 968, 957, 888, 959, 968, peak at cell 4, 80 px above the line at 968. Shape gate: first and last on the ground line PASS; at least one cell clearly airborne PASS; sole series rises to a single peak and returns PASS, with a 2 px deadband so a rounding step between two cells both on the line is not a second peak. Centroid 635.0, 568.6, 516.1, 547.2, 485.5, 594.4, travel 148.5 px, 3 reversals, which is a jump alternating by nature. FINAL, accepted by main 2026-12-09 | clip, scale, airborne shape |
| `FALL` | 4 | v03 assembled 2026-12-09 from the direction-block raws, canvas converted by 0.7877, widest cell 770 against 984, clip gate zero, cell heights 797, 787, 804, 759. The class ends grounded, so the builder pins the sole from the first cell that reaches the ground line and only from there: contact at cell 3, soles 954, 965, 968, 968. FINAL, accepted by main 2026-12-09. Direction clauses: frame 1 has the highest sole PASS; the sole descends to contact and is pinned from there PASS; the body centroid descends monotonically FAIL, it rises 12.5 px across the first two steps (508.6, 502.2, 496.1, 593.7) before dropping 97.6 px into the absorb, 85 px net. **Clause 3 was WAIVED on main's read, not passed**: the rise is a stumble straightening before the knee goes, and the clause exists to catch a row that never comes down. The waiver is recorded here so a later session sees it rather than a pass this row did not earn | clip, scale, airborne direction |
| `GET_UP` | 5 | assembled 2026-12-09 from Muse raws, canvas converted by 0.7703, widest cell 798 against 984, clip gate zero, unjudged on the instrument. Reads as a real progression, kneeling to standing | clip, scale, blob |
| `DEATH` | 6 | v02 assembled 2026-12-09 from the redrawn PROGRESSION raws, canvas converted by 0.7718 (body 1490 to 1150), widest cell 770 against 984, clip gate zero. FINAL: passed by main 2026-12-09. Reads as a real collapse, standing, kneeling, down. Centroid 560.8, 572.3, 588.3, 560.5, 622.3, 645.0, travel 84.5 px, 2 reversals with the frame 3 to frame 4 step rising 27.8 px before the row continues down. The row resolves grounded, so the sole is planted on every cell and the descent is the body folding rather than the figure translating down | clip, scale, blob |
| `VICTORY` | 6 | v02 assembled 2026-12-09 from the redraw with the direction block, canvas converted by 0.7424, widest cell 739 against 984, clip gate zero, cell heights 803, 807, 789, 805, 782, 777. Grounded class, so every cell pins: soles all at 968. Centroid 576.5, 589.4, 566.1, 565.4, 564.0, 542.7, travel 46.7 px, 1 reversal, steps +12.9, -23.3, -0.7, -1.4, -21.3. FINAL, accepted by main 2026-12-09: frames 1 and 2 are the low wind-up, 3 brings the free arm up, 4 is the peak with the fist raised and the stance widest, and 5 and 6 hold it with the arm opening outward, so frame 6 is a flourish on the same pose rather than a departure and counts as holding. Instrument verdict PASS, the first row of the night to pass outright: hips step 19.6 against 86.4, legs step 55.3 against 86.4, hips reversals 0 against 1. Foot slide 169.0 px against a 31.2 px limit, recorded and unjudged because the brief gives the row as a one-shot with no phases; the content centre moves 47.6 px across the row and the feet centre 113 px, and main read that 113 px as a step into a wider stance, which a victory does, so it is not a defect. Blade material checked by number against the other rows (red-edge pixels 3511 to 8760, the same band as DEATH, FALL and JUMP) and confirmed at full size: a solid dark blade with a violet tint and the red edge, not a glowing energy blade, so the identity drift that got v01 rejected is gone | clip, scale, blob |

Delivered sheets live at `anim/shadow_blade/`, the path `asset_manifest.json` declares.
Effects are defined in `shadow_blade_effects.json`, showcase poses in `shadow_blade_showcase.json`.

## Gate record

Each delivered row states the gate set it actually passed. The `standing` set checks silhouette
height scaled to 900 px, feet on baseline y=968 +/-2, subject coverage 0.12-0.40, the full
silhouette inside the 1024 canvas, genuine alpha, and 1024x1024 per frame, and records the numbers
per frame in the manifest fragment.

The `head-shape` gate is built but **not in force**. Its probe finds the head by shape, but it
inflates when a blade or a raised arm crosses the top band, so no row has been accepted on it.
Do not assume it was applied.

## Production notes, learned the hard way

- **Generate on pure white, not green.** Green plate came back as black on animation prompts, and
  a dark background key eats his interior: the face and torso vanish because the character is
  almost as dark as the plate. The render comes back unkeyed, white and all: a prompt that asks the
  model to key punches holes in his own highlights, and the matte is applied downstream.
- **Check the fringe at 100 percent on a dark canvas**, not on the plate colour. A halo is
  invisible on a light preview and obvious on his dark canvas.
- **Pose text has to name the limbs.** "Same stance, blade higher" produced near-identical frames.
  Naming the arm, the torso rotation, the weight foot and the blade path produced real motion.
- **One frame per generation, all frames of a row from the same approved master**, with the master
  as reference image 2 so scale and framing hold.
- The face stays a shadowed identity layer. The approved reference has no readable features and
  none are invented.

## Row procedure

- **The contact sheet is for motion; full size is for material, edges and artifacts.** A gold blade
  and a speckled boot both survive at one-eighth scale, and neither survives at 100 percent on a
  dark canvas.
- **Judge material by number, not by eye.** Blade material passes when the share of lit pixels in
  the gold band stays under 2.1 percent, three times the t1 sprite's share. The sprite is the
  reference because it is the weapon the frames are supposed to be drawing.
  `NERO/tools/blade_material.py` is the gate. It prints the red-edge share and hue beside the
  verdict because those two do not separate a gold blade from a correct one, and the next person
  should see that rather than trust a threshold.
- **A prompt that asks the model to key is a prompt asking it to punch holes.** He is nearly as
  dark as the plate, so a luminance threshold takes his own highlight planes along with the
  background. The render comes back unkeyed and the matte decides.
- **Run the committed matte, never a lane copy.** `NERO/tools/proc_row.py` prints the matte path it
  resolved and stops if that is not the file beside it. A lane copy of a keyer ran for hours
  unnoticed and cost a delivered sheet 2,068 px of interior.
- **Record the route per frame, `source_alpha` or `white_composited`, and keep the raw render
  beside the processed frame.** Without the raw a delivered sheet can only be counted, never
  attributed, and a source-alpha frame reported as a keying fault is a silent defect.
- **Measure the artifact, not the log.** A "redraw" that is byte-identical to the frame it replaces
  reads exactly like a redraw in a session log; the gold share caught it in one line.
- **Fit the blade at the length it is drawn, and never past vertical.** Capping at full reach
  forced the blade almost flat; taking the first angle that cleared the margin let it flip back
  over the shoulder on raised frames.
- **A number you cannot stand behind is worse than a missing one.** A wrong anchor in a manifest
  turns a gate into noise everyone learns to ignore, so a record stays unwritten until its
  measurement survives a look at the marked image.
- **Read a minted token from the page's accessibility tree, not its visible text.** The value sits
  in a code element the text read drops, and a token whose value is lost is a token to delete.

## What remains

- 7 of 13 rows still to draw (JUMP, FALL, GET_UP, DEATH, VICTORY, plus the stale IDLE and WALK redraws), blocked by the platform image cap of 210 images per day.
- RUN, BLOCK, HIT, ATTACK_1, ATTACK_2 and SPECIAL_ATTACK are drawn but not delivered: their raws and raw content boxes are published under NERO/weapons/shadow_blade/raw/ and NERO/manifests/raw_boxes_shadow_blade.json, and nothing is scaled or pasted until foundation's family-scale callable lands.
- The five effect layers, once the rows they align to exist.
- The three front-facing showcase poses.

Everything needed to finish is kept: family master, 80 tagged frame prompts, the keying,
normalising and sheet pipeline, and the per-frame number records.

## Effects in a character frame

Effects in a character frame: a frame may carry a thin trail along the blade's own path and nothing else.
Detached fragments, sprays, bursts and impact clouds belong to the effects sheet, never to a character frame.
This is a standard, not a per-frame judgement: the same rule holds for every family.

### IDLE, drawn 2026-12-09 (fails)

The arc implies a worst adjacent pelvis step of 4.9 px against a 4.82 px limit, so an idle drawn
exactly to the arc lands on the gate with no headroom. The drawing came in at hips 21.7 and legs
7.5, which is 4.4 times what the arc asks for: the model did not hold the near-static pose it was
given, it swayed. Recorded as a provisional fail, not a final one: the instrument is about to move twice, and a
near-static pose drawn as six independent generations is what a contaminated instrument produces
as easily as what a sway produces. It is not redrawn until the instrument is settled. Every cell
is one connected component, 55 px from its edge, on one baseline.

The method change is approved and it is not a shortcut: the spec asks for 2 to 4 px of travel on a
near-static pose, and independent generation cannot produce near-identical images, which is why
every idle row tonight has come back as a sway. One base pose, with the other five derived by
moving only the chest, shoulders, head and cloth, makes the row measurable.

Two conditions on that method. The figure's vertical travel must still land inside the spec's 2 to
4 px band, measured on the head top against the sole baseline, and it is reported with the row: a
row that passes the step limit by having no motion at all has been made static, not passed. And it
applies to IDLE rows only. Attacks, run cycles and anything with a real pose change are drawn, not
derived from a base, because there the pose change is the work.

### IDLE, derived from the master (2026-12-09)

Foundation's ruling at 08:07: shadow_blade IDLE and BLOCK cost zero drawings, because the family master
already sits at `NERO/weapons/shadow_blade/master_shadow_blade.png`. The master is 1024 square, RGBA from
source alpha and not re-keyed, one figure component of 214,493 px, crown at row 68 and the content bottom
on row 968, so its figure is 901 px tall and the row scale is 804 / 901 = 0.8923. Cells come out 646 wide
and 804, 809, 815, 811, 805, 801 tall.

**The family scale is not the master's scale, and using it here would have been silent.** 0.6991 takes a
1150 px raw to 804; the master is 901 px, so 0.6991 would have landed it at 630 px, short of every other
row in the family, with the sheet still passing every gate because a hold class does not measure size. The
row scale for a derived row comes from the master's own figure height. This is the same shape as the
family-scale duplication that cost a morning, and as the fixed row frame measured in cell pixels and used
on the canonical grid: a number that is right in one context, used in another.

Curve, cells 1 to 6: 1.0000, 1.0065, 1.0130, 1.0090, 1.0010, 0.9970, vertical only about the sole line,
horizontal unchanged, arc 0, 0.5, 1, 0.69, 0.08, 0. Sole 968 on all six cells. The crown runs 165, 160,
154, 158, 164, 168, so the head rises 14 px at the peak. The deepest 8 percent of each cell is 520 px wide
on every cell and 64 to 65 px tall, so the feet do not stretch at all in width and by one pixel in height.

Gate, `judge(box_mode="fixed", weapon="row")`: PASS. Hips step 1.4 px against 13.5, legs 1.1 against 13.5,
foot slide 3.5 against 20.8, zero reversals in the head and shoulder bands. The row weapon mask came from
frame 2 with mean IoU 0.89 and 6 of 6 frames supporting it. The band frame is 1143 px against the row's
own 1125 px, 1.60 percent, so the band-position check passes. The per-frame-box measure also passes this
row (hips 1.3, legs 1.2), so the two frames of reference agree here as they did on doom_axe.

Looked at twice: the contact sheet reads as one pose breathing, with the sword angle, the stance and the
tatters identical across the cells and no drift in the hands; cell 3 at full size on white shows the dark
steel blade with its violet highlight and red rim, the gold fracture lines on the armour, the tattered
cloth and the shadowed face intact, with clean edges and no interior damage.

The drawn six-frame sheet it replaces was a PROVISIONAL FAIL at hips 21.7 against a 4.82 limit, and under
the derived rule for a hold class a multi-frame IDLE cannot be the row whatever its numbers, so it is kept
as `anim_shadow_blade_IDLE_6x1024_v01_drawn_rejected_comparison.png` rather than deleted.
