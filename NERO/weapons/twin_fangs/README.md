# TWIN FANGS (twin_fangs)

Weapon family for NERO in SHADE VERSUS. Three visual tiers, one weapon identity, one animation
set of 80 frames across 13 sheets. Contract: PROMPT 03/04 of NERO_modular_asset_prompts.md in
amlabs-003/shade-versus-prompts.

13 sheets, 80 frames, one animation set shared by all three tiers.

## Grip and attachment

One compact dagger in each hand: grip_far for the character's left, grip_near for the right, z 84 and 88. Both hands and both blades move independently. Two blades, never one sword, and neither dagger is ever fused into the hand.

## Tiers

| tier | construction | material | fitting | edge |
|---|---|---|---|---|
| t1 | matched pair of compact curved single-edged daggers, short wrapped grips, small round pommels | matte dark steel | plain iron | thin red edge line |
| t2 | same pair, hooked tips, gold fracture lines | dark steel with gold fracture lines | iron with gold inlay | red edge glow |
| t3 | same pair, black steel with gold-etched spines, sharp hooks, violet thread grips | black steel | blackened gold | bright red edges |

Tiers change material, finish and restrained effects only. The construction is the same at every
tier, which is what keeps the family recognisable.

## Frame inventory

| animation | frames | status | gate set |
|---|---|---|---|
| `IDLE` | 6 | derived, ACCEPTED FINAL by main 2026-12-09 (sheet `anim_twin_fangs_IDLE_6x1024_v01.png`) | derived-row gate: aligned band on the fixed row frame, weapon mask from the row, foot slide |
| `WALK` | 8 | planned |  |
| `RUN` | 8 | drawn, redrawn 2026-12-09, PASS MARGINAL (hips 78.3 against 77.3, inside the measured 3.7 px repeatability floor, floor provisional pending the canonical grid) | clip, scale, blob, aligned band |
| `BLOCK` | 4 | **derived, ACCEPTED FINAL by main 2026-12-09** from the family master `master_twin_fangs.png` on the standard brace (`anim/twin_fangs/anim_twin_fangs_BLOCK_4x1024_v01.png`) | derived-row gate: fixed row frame, row weapon mask, foot slide |
| `HIT` | 3 | planned |  |
| `ATTACK_1` | 6 | planned |  |
| `ATTACK_2` | 8 | planned |  |
| `SPECIAL_ATTACK` | 10 | planned |  |
| `JUMP` | 6 | planned |  |
| `FALL` | 4 | planned |  |
| `GET_UP` | 5 | planned |  |
| `DEATH` | 6 | planned |  |
| `VICTORY` | 6 | planned as master frame 1 plus two drawings, peak held for cells 4 to 6: two pool frames, not three (main, 2026-12-09) | clip, scale, blob, aligned band |

Delivered sheets live at `anim/twin_fangs/`, the path `asset_manifest.json` declares.
Effects are defined in `twin_fangs_effects.json`, showcase poses in `twin_fangs_showcase.json`.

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

- 13 of 13 rows still to generate (IDLE, WALK, RUN, BLOCK, HIT, ATTACK_1, ATTACK_2, SPECIAL_ATTACK, JUMP, FALL, GET_UP, DEATH, VICTORY), blocked by the platform image cap of 210 images per day.
- The five effect layers, once the rows they align to exist.
- The three front-facing showcase poses.

Everything needed to finish is kept: family master, 80 tagged frame prompts, the keying,
normalising and sheet pipeline, and the per-frame number records.

## Effects in a character frame

Effects in a character frame: a frame may carry a thin trail along the blade's own path and nothing else.
Detached fragments, sprays, bursts and impact clouds belong to the effects sheet, never to a character frame.
This is a standard, not a per-frame judgement: the same rule holds for every family.

### RUN, second drawing (2026-12-09, night)

The first drawing measured a 108.5 px hips step against a 77.3 px limit, and the arc it was drawn
to implies a worst adjacent step of 28.5 px, so the row was the fault and not the spec. It was
drawn again from the same arc: hips 78.3 against 77.3, legs 37.0 against 77.3, every cell one
connected component, every cell 55 px from its edge, one baseline. That is 1.0 px over a 77.3 px limit, and the instrument's own repeatability, measured on this rig
on 2026-12-09, is 3.7 px worst case: one real frame put through the full path at five scales from
0.998 to 1.002 crossed with one pixel of translation either way, twenty-five perturbations, band
centroids and adjacent steps both spreading 2.6 to 3.7 px. A pixel of paste offset lands one to one
in a raw centroid and the support-foot subtraction cancels it exactly, which is why the relative
series is the governing measure. So the floor here is the measured 3.7 px and not the 0.006
convention, and 1.0 px over the limit sits inside it. The 3.7 px is provisional: it was measured on
the instrument as it stands, which erodes the figure by an integer 22 px radius before it labels
anything, so artwork free to land anywhere on a sub-pixel grid reshapes that core by a whole pixel
under a 0.2 percent scale change. It will be re-measured once frames are canonicalised to a single
pixel grid before any morphology, and a lower floor only moves this verdict further inside it: recorded as PASS, MARGINAL, a row cannot fail
by less than the ruler can resolve, and a marginal row that looks wrong to the eye is a drawing
regardless of the label.

The reason the row is marginal, and the thing that should drive a second pass rather than the
1 px: the pose that jumps is one adjacent pair, and the
alignment shifts for this row run 0, 33, 73, 17, 6, 50, 10, 38, so the frames drawn furthest
from the row's own registration are the first place to look.

### IDLE, derived (2026-12-09)

One drawing, not six. Muse designated frame 1 of the rejected six (`af43da74`) as the row's single
drawing, and the six cells are that drawing loaded by a vertical breathing curve about the sole line,
horizontal unchanged. Family scale 0.5552 (target 804 over a base figure height of 1448).

Curve, cells 1 to 6: 1.0000, 1.0065, 1.0130, 1.0090, 1.0010, 0.9970. It is the assembly lane's, and main
accepted it over the drawing lane's 1.000, 1.007, 1.013, 1.010, 1.003, 0.997 on 2026-12-09.

Cells: 629 wide, heights 804, 809, 815, 811, 805, 802. The sole measures 968 on all six cells and the
crown rises 13 px at the peak. The foot region spans 55 px on every cell and the peak adds 0.7 px, so
the boots do not visibly stretch at this amplitude.

Gate: `judge(box_mode="fixed", weapon="row")` passes. Hips step 0.6 px against 13.8, legs 0.4 against
13.8, foot slide 1.3 against 37.0, zero reversals in the head and shoulder bands.

The first reading of this row was hips 41.4 against 13.8 and it was the instrument, not the row: the
weapon finder ranks components by area, and on cell 5 it picked the skirt tatters at the left hip
instead of a dagger, so the body mask lost left-hip mass and the hips x-centroid moved 33 px on a
drawing that is identical in every cell. The plain silhouette, weapon included, reads 635.74, 635.34,
635.59, 635.87, 635.64, 636.12 on the six cells: 0.78 px of spread, so nothing moved. The fix is
`weapon="row"`: the mask the row's frames agree on (frame 6, mean IoU 0.70, 5 of 6 frames support it) is
applied to every cell, and a weapon that is the same object in every cell cannot create motion.

The six drawn raws `raws/twin_fangs/IDLE/01..06` are rejected and stay as comparison only.

Accepted final by main on 2026-12-09: sole 968 across the six cells, crown rise 13 px, foot stretch
under a percent, and the full-size look at cell 3 rather than the sheet alone. This is the row.

### BLOCK, derived from the master (2026-12-09)

The master `NERO/weapons/twin_fangs/master_twin_fangs.png` is a guard stance with both daggers up and both
boots planted, so it carries a block without a drawing. 1024 square, source alpha, one figure component of
196,639 px, crown row 68, content bottom 968, figure 901 px tall, row scale 804 / 901 = 0.8923.

Derived on the standard brace: 1.000:1.000, 0.9775:1.015, 0.955:1.030, 0.9775:1.015, arc 0, 0.5, 1, 0.5.
Cells heights 803, 785, 766, 785, sole 968 on all four, crown 166, 184, 203, 184 so the peak drops the head
37 px. The deepest 8 percent of each cell runs 494 to 509 px wide as the stance widens.

Gate, `judge(box_mode="fixed", weapon="row")`: PASS. Hips step 3.3 px against 33.4, legs 6.0 against 33.4,
zero reversals. **Foot slide 14.3 against a 17.5 limit, 82 percent of it, and that is the number to watch**:
the 3 percent widening moves each boot about 7 px, exactly as it did on shadow_blade where the same brace
spent 19.5 of 20.8. The per-frame-box measure also passes (hips 14.7, legs 21.2, one reversal at the limit
of one), which is worth knowing: on this row the two frames of reference are not interchangeable even
though both pass.

Looked at twice: the contact sheet reads as the body sinking and the stance widening with the daggers held
in the same guard, no drift in the hands or the blades; the peak cell at full size shows both blades, the
gold fractures, the tatters and the shadowed face intact, boots on the line, no clipping, no fused grip.

Main's ruling on strength carries over from shadow_blade: a derived BLOCK is a brace, not a drop, and the
widening this method can express is capped by foot slide rather than by what a block should look like.

### BLOCK accepted, and what the master bought (2026-12-09)

Accepted final by main: four cells, the body sinking and the stance widening with both daggers in the same
guard, hands and blades steady, the peak clean at full size. Foot slide at 82 percent of its limit is the
same ceiling shadow_blade hit, and it is a property of the brace rather than of this row.

This row cost zero pool frames. With the IDLE row that makes the family's first ten frames of hold class
work free from one master drawing, and main's VICTORY shape adds the eleventh: the master is a guard, and a
victory's first frame is a guard, so VICTORY is the master as frame 1, two drawings for the lift and the
peak, and the peak held for cells 4 to 6. Two pool frames for six cells instead of three drawings.

The rule that follows, recorded in the lane notes: a master pays for itself several times over. One drawing
buys IDLE, BLOCK and the first frame of VICTORY, and the method already requires the master as reference
image 2 for every other row in the family, so its marginal cost is zero where a master has to exist anyway.
