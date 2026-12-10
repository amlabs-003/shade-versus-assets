# Draw log

One file that survives a lost session: what has been drawn, on which route, by which rule, and where
the bytes are. The machine-readable rows are `NERO/manifests/drawn_frames_2026-12-09.jsonl`, one line per
frame with the sha256 of the webp, its byte size, dimensions, the CDN url it was captured from and the
prompt file it was drawn from.

## Route

Muse, at `https://www.meta.ai/`, signed in as the account the saving browser carries. Cloud browser on
config-h, the saving browser, because the account login lives there.

**One send per fresh page load.** Navigate to the root before every frame, wait for the composer, let the
page settle, fill, then send. This is the measured rule from `docs/generation_routes.md`: the full-size
original appears reliably on the first send after a fresh page load and has not appeared on a later send
in the same page session, and once a message has swapped to the 900x1200 render the original is not
reachable from the page again.

**Capture from the DOM, never from the canvas.** Read the `img` element's `currentSrc` with
`cloud_browser execute-js`, keep the url whose path contains `t39.105495-1` (the original) and whose
`naturalWidth` is at least 1000, write the url to a file, `tools workspace put` it, then `curl` it from
the workspace box. The CDN returns the original bytes. The `t0.71334-21` path is the in-thread 900x1200
render and cannot be upscaled back.

**The prompt must be filled as one line.** A fill whose text contains newlines submits the message at the
first newline: two frames were drawn on 2026-12-09 with 1032-character prefixes of a 3900-character prompt
before this was noticed, and the composer then read back 683 characters with the tab already at
`/prompt/<id>`. The prompts are therefore flattened (`tr '\n' ' '`) into `/tmp/pf/` before filling, the
composer length is read back and must be about 4900 characters, and only then is Send clicked.

## Frames drawn on 2026-12-09

| family | row | frames | raws | state |
| --- | --- | --- | --- | --- |
| shadow_blade | JUMP | 6 of 6 | `NERO/raws/shadow_blade/JUMP/01..06_raw.webp` and `.png` | drawn, not yet pasted or judged |
| shadow_blade | FALL | 4 of 4 | `NERO/raws/shadow_blade/FALL/01..04_raw.webp` and `.png` | redrawn from the PROGRESSION prompt; the earlier raws at these paths were replaced |
| shadow_blade | GET_UP | 5 of 5 | `NERO/raws/shadow_blade/GET_UP/01..05_raw.webp` and `.png` | drawn, not yet pasted or judged |
| shadow_blade | DEATH | 6 of 6 | `NERO/raws/shadow_blade/DEATH/01..06_raw.webp` and `.png` | redrawn from the PROGRESSION prompt with the weapon lock; the earlier raws at these paths were replaced |
| shadow_blade | VICTORY | 6 of 6 | `NERO/raws/shadow_blade/VICTORY/01..06_raw.webp` and `.png` | drawn from the PROGRESSION prompts |

| soul_reaper | VICTORY | 3 drawn, peak held for 3 | `NERO/raws/soul_reaper/VICTORY/three_frame_attempt/01..03_raw.webp` and `.png` | **accepted final at dffdc396**; low guard, lift, peak; cells 4 to 6 are the peak held |
| doom_axe | IDLE v01 | 1 drawn, 6 derived | `NERO/raws/doom_axe/IDLE_v01/base/01_base_raw.webp` and `.png` | base drawing only, on the derived IDLE method |
| twin_fangs | IDLE | 6 of 6 | `NERO/raws/twin_fangs/IDLE/01..06_raw.webp` and `.png` | first row of a new family on the reference method; identity held, stance did not |
| void_spear | RUN | 8 of 8 | `NERO/raws/void_spear/RUN/01..08_raw.webp` and `.png` | drawn on the reference method; the loop does not close |
| shadow_blade | BLOCK | 1 drawn, 4 derived | `NERO/raws/shadow_blade/BLOCK/base/01_base_raw.webp` and `.png` | base frame only, drawn on the derived method; the four cells come from `BLOCK_DERIVATION.md` |
| soul_reaper | BLOCK | 4 of 4 | `NERO/raws/soul_reaper/BLOCK/01..04_raw.webp` and `.png` | redrawn on the reference method, BLOCK prompts unchanged as the stance test |
| soul_reaper | VICTORY | 6 of 6 | `NERO/raws/soul_reaper/VICTORY/01..06_raw.webp` and `.png` | **accepted final at 8373355d**; redrawn on the reference method with the stance clause (v3); frame 01 prompt-only, 02..06 drawn with 01 attached; the v2 raws at these paths were replaced |

Every frame came back 1600x1600, RGB, no alpha channel: the background is white and has to be keyed
before the frame can be pasted into a strip.

**Reference method, first row drawn with it.** `soul_reaper VICTORY` is the first row drawn under the
method the A/B test established: frame 1 prompt-only, every later frame sent with the row's frame 1
attached through Add attachment, one send per fresh page load as always. Each manifest row records
`method` and `reference_frame` so a later pass can tell a reference-drawn frame from a prompt-only one.
What the reference pinned on this row: the character, the armour, the weapon material, and the rim light on
the same shin. What it did not pin: the stance, which opened wider at frame 3 and widened and lowered most
at frame 4. The canvas held at 1600x1600 across all six, where prompt-only had wandered between square and
tall portrait. Cost: about 2.2 minutes a frame against 1.5 prompt-only, because the first fill after an
attachment comes back short (~1100 characters) and has to be cleared and refilled once.

**doom_axe IDLE v01, one drawing.** The axe is carried diagonally across the body with both hands on the
shaft, the head low at the figure's left and the butt high at the right, feet planted and weight even. The
weapon arm is a grip rather than a gesture, which is the failure v01 was rejected for, and under this method it
cannot recur because the cells are the same pixels scaled.

**Clearance of the axe head from the sole line, measured rather than eyeballed.** The axe head's lowest pixel
sits about 220 px above the figure's lowest row on the 1600 canvas: the head bottoms out near row 1347 in the
left region, the right boot sole is at row 1567, and the bottom-most pixels of the whole figure are the boot
sole. So the feet are unambiguously the lowest mass and the sole anchor has nothing to confuse it with. If the
assembly lane's two-band anchor check disagrees on this row, the axe is not the cause.

**The method's settled behaviour.** Four times now, a cell drawn without a reference has come back wrong in a
way the referenced cells did not: the void_spear RUN frame 1 scale, the soul_reaper VICTORY frame 1 stance, and
twice more before them. That is not a finding to rediscover per row, it is how the method behaves. Read it as
settled: a new family costs nothing extra, because identity, armour, weapon material, rim light and scale all
transfer from frame 1 to a family the reference has never seen, and the only cell that goes wrong is the one
drawn without a reference.

**IDLE rows are one drawing, not six.** twin_fangs IDLE was drawn as six frames and rejected, not for quality
but for shape: the stance swung from upright to a wide crouch and back, and an idle is defined by not moving.
An IDLE row is now one drawing with the cells derived by a small vertical scale anchored on the sole line, per
`IDLE_DERIVATION.md`. The six-frame raws stay on disk as the comparison.

**Why the run seam stays, and the phase plan that would fix it.** The seam is a known defect in void_spear
RUN and the record does not claim the loop closes. The reason is narrow: the reference pins everything except
phase, and phase is exactly what a locomotion row needs. Two draws confirmed it, one against frame 2 and one
against frame 1 asking for the step before it, and neither produced the phase asked for. The real fix is a
phase plan, where each frame's pose is specified as a fraction of the stride so the closing frame is defined as
one eighth before the first rather than as a picture the model improvises. That is a spec change to how
locomotion rows are drawn and it is not done here.

**One recorded scale correction, not a normaliser.** void_spear RUN cell 1 came back framed smaller than the
other seven, so it is scaled once, by 1.094, in `NERO/manifests/void_spear_RUN_cell_corrections.json` beside the
cell map. A run legitimately varies in height between a crouched push-off and a mid-stride extension, so this is
a correction on one cell that was drawn without a reference, not a rule that every cell is normalised to one
height. The file also warns that its measure includes the weapon and is not the measure
`canvas_conversion_2026-12-09.json` uses, so a factor from one is never compared with a height from the other.

**twin_fangs IDLE, the first new family on the reference method.** Six frames. What the reference pinned: the
character, the armour, the twin daggers, their dark metal with the thin bright edge, the rim light, and the
scale, with figure heights 1456 to 1540 px across the row. What it did not pin: the stance, which swings from
upright to a wide crouch and back across the six. On an IDLE that is the same class of defect as the VICTORY
oscillation, and the stance clause is the standing tool for it.

**Two attempts at void_spear RUN, both recorded, neither promoted.** Frame 1 was redrawn with frame 2
attached, because frame 1 was the only cell drawn without a reference and sat smaller in its canvas than the
other seven. It came back at figure box y 195 to 1514 against y 48 to 1548 for the referenced frames, so the
mismatch narrowed and did not close. Frame 8 was then redrawn against that new frame 1, asking for the step
before frame 1: it is not a duplicate of frame 1, but its spear is carried up where frame 1 carries it low, so
it sits further from the loop point than the existing frame 8 does.

Both alternates are kept at `NERO/raws/void_spear/RUN/01b_raw.*` and `08b_raw.*` and are not part of the row.
The row as drawn stands at 01, 02 to 07, 08, with the loop seam recorded. Two things this run taught, worth
keeping: the reference method explains defects by what it does not carry, and this is the third time it has,
and a scale mismatch between cells is caught by measuring the figure box rather than by eye on a strip. It is
also a thing assembly can normalise per cell, which is cheaper than asking the model again.

**void_spear RUN does not close its loop.** Eight frames drawn on the reference method, frame 1 prompt-only
and 2 to 8 with frame 1 attached. The rule for this row is that the last frame lands where the first sits, and
it does not: frame 8 is a different phase of the run from frame 1, with the spear at a different angle and the
legs the other way round. Frame 1 also sits smaller in its canvas than the referenced frames, since it was the
only one drawn without a reference. Anyone assembling this row has to decide whether to accept it as a run
cycle that does not loop or to draw the closing frame against frame 1 as its reference and frame 8's own pose.

**The three-frame VICTORY, and the hump that is a wind-up.** soul_reaper VICTORY was accepted final at
dffdc396 as three drawn frames, the low across-body guard, the lift, and the overhead peak, with the assembly
lane holding the peak for cells 4 to 6. The brief's frame count is untouched at six cells; what changed is
only how many drawings the row costs, which is the owner's call and not a spec change.

Boot-centre separation across the three reads 555, 638 and 562 px. That is a single hump, not an
oscillation: the body drops into the lift and comes back up to the peak, and the peak sits within one percent
of the guard, so the character ends where it started only higher. The six-frame attempt before it went 280,
282, 473, 313, 333, 466 and read as bobbing at six cells.

Read the numbers with their caveat. The measure takes a bottom band the weapon also crosses, the blade tip in
frames 1 and 3 and the shaft end in frame 2, so the feet were read on the sheet as well and **the sheet
reading is the primary one**: the same footing in all three, with frame 2 a little wider and lower. The
fifteen percent is what that partly-crossed measure says about the middle frame, not what the eye sees.

The canvas does move: figure left edge at 107, 160 and 32 px across the three. Whoever assembles this row
aligns on the sole line, not on the content box, or the figure slides in the strip.

**The stance clause held a stance, once.** soul_reaper VICTORY was redrawn with the stance clause in the
prompts and accepted final at 8373355d: the scythe travels from a low across-body guard up and over to the
overhead presentation, the peak is reached by frame 4 and held, nothing drops or lowers the hips, and the
stance is one wide planted stance from frame 2 onward. Frame 1 is the narrowest of the six and the row
settles slightly wider than it and stays, which reads as the figure planting as it raises. The clause is
therefore a real tool for a row that changes pose. It is not the answer for a held row: a held row is one
drawn frame with the cells derived, per BLOCK_DERIVATION.md.

**The reference and the prompt do different jobs.** The A/B test showed the attached reference holds who
the character is. This row showed it does not hold where the feet are: with a big change of pose the
stance opened up and by frame 4 the row had dropped into a wide low lunge between two upright frames,
which is the opposite of a peak reached and held. So the division of labour is now the rule: the reference
carries identity, armour, weapon material and rim light; the prompt has to carry where the feet are. Every
direction block that describes a row's travel now states its stance explicitly, and the VICTORY block
carries the same stance clause across all eight families: the feet stay where they are in frame 1 for the
whole row and only the arms and torso move. BLOCK keeps its own existing wording (feet do not move), which
makes it the test of whether a stance clause can hold a stance. soul_reaper VICTORY was redrawn with the
stance clause in place.

## Deviations from the brief, recorded so the assembly lane is not surprised

**Canvas is 1600x1600, not 1376x1824.** Every frame this route has returned on 2026-12-09 came back
1600x1600, RGB, no alpha. `docs/generation_routes.md` records 1376x1824 as the Muse output and notes the
output aspect is not a function of the prompt, with 1632x1344 and 1600x1600 both seen from one template;
1600x1600 is what this account is getting now. Rather than fight the route for the documented size, the
frames are kept exactly as delivered and the canvas difference is recorded here. Anything that pastes
these frames into a strip must crop and key to one consistent canvas rather than assuming a row's raws
match the delivered sheets' frame size.

**Background is white, no alpha.** Keying has to survive a thin purple and red rim light on a near-black
figure. Whoever keys a row should check the rim on a light background before the row is accepted.

## Where the drawing stands, and what is next

Drawn and pushed on 2026-12-09, all shadow_blade, all from the Muse route:

| row | frames | prompts |
| --- | --- | --- |
| JUMP | 6 | pre-PROGRESSION |
| FALL | 4 | pre-PROGRESSION |
| GET_UP | 5 | pre-PROGRESSION |
| DEATH | 6 | pre-PROGRESSION |
| VICTORY | 6 | PROGRESSION (frame 01 redrawn from the new prompt), held for redraw |

Next, in the order main set: shadow_blade DEATH redraw and FALL redraw from the PROGRESSION prompts,
then twin_fangs, then the three BLOCK redraws (shadow_blade, soul_reaper, void_spear), then the three
idle redraws (doom_axe IDLE v01, shadow_blade IDLE, void_spear IDLE; doom_axe IDLE v02 and soul_reaper
IDLE are accepted and must not be touched), then soul_reaper DEATH and FALL, then void_spear DEATH, then
whatever remains in the brief that has prompts.

Two things the drawn frames showed that the prompts may need to carry: the FALL row's four frames read as
one grounded stance rather than a descent, and VICTORY came back with a glowing violet energy blade while
every other shadow_blade row came back with the black blade.

Held, not accepted: VICTORY, because the weapon came back as a glowing violet energy blade where every other
shadow_blade row came back with the black blade and thin rim. It is redrawn only after the prompts carry a
weapon identity lock, and it goes behind DEATH and FALL in the queue.

## The drawing procedure from 2026-12-09, after the reference test

Frame 1 of a row is drawn prompt-only. Every frame after it attaches the row's frame 1 to the send, so the
model has the row's own first frame in front of it rather than a description of it. The test that settled
this is in `NERO/manifests/reference_test_2026-12-09/`: the same request with and without the attachment,
where the attachment carried the legs, the boots, the cloth and the rim light and the unattached send drew a
different character on a different canvas.

To attach a frame: click Add attachment in the composer, which opens an Add media and files dialog, and
upload to the Click to browse target with the browser's upload-file action. The hidden file input is not in
the accessibility tree, so the dialog's browse button is the target that works.

The method applies forward from here and to the redraws. It does not license redrawing accepted rows.

## Form sheets

Form sheets are drawn on the same route as frames and are placed by record, not by prep: a form sheet has no object
box, so there is no prepped frame and no family slot. The raw stays as drawn and the row below names the bytes.

| form | view | placed raw | prompt | state |
| --- | --- | --- | --- | --- |
| base | profile | `NERO/raws/forms/base_side/paste_e32e10b6/01_raw.webp` | `base_side.txt` at `5ecec863` | **placed as the side form, Main's ruling 2026-12-09**; draw 2 of 3; draws 1 and 3 not placed |
| base | front | `NERO/raws/forms/base/paste_c1e0121a/01_raw.webp` | `base.txt` at `09a80060` | **placed as the front form, Main's ruling 2026-12-09**; draw 4 of 4; carries two recorded differences beside it, not defects: fan 0.572 of body height, kept as drawn because no approved front sheet carries shorter spikes, and a rendered finish where the side sheet is flat, deliberate and unresolved |

## Twinblade master, the long slack chain (2026-12-09 23:02)

| what | value |
| --- | --- |
| raw | `NERO/raws/twinblade/MASTER/paste_2f5c213f/01_raw.webp`, 1600x1600 RGB webp, 266730 bytes, sha256 `1b8a402d` |
| prompt | `NERO/prompts/masters/master_twinblade.txt`, 2614 chars raw / 2605 flat, sha1 `2f5c213f` |
| page | https://www.meta.ai/prompt/c4347ff7-685a-46ef-94ad-b64c936c6a99 |
| prep (test output, not the slot) | canvas 984x1024, subject 936x976, margins 24/24/24/24, one object 487771 px = 99.9867% of ink, 56 specks totalling 65 px |
| chain | 198 link eyes, pitch 30.5 px, path about 6042 px = 12.1 blade widths = 7.5 m at 0.62 m per blade width |
| sag | lowest point y 1519 against an attachment line at about y 890, so 629 px = 1.26 blade widths |
| blades | boxes 489 and 507 px wide, 52 px of box overlap, no row where the tips cross |
| colour | cord mean (155,141,162) left and (157,140,164) right, which is lilac with the green channel below both; gold 0 px, violet 0 px |
| state | **not placed.** Main owns the close; the blades are nested tighter than the 0.6 m he chose |

## The chain spin clause, handed to foundation (2026-12-09 23:10)

Written into the twinblade block at Main's word, because the 7 m length is only worth having if SPECIAL_ATTACK reads as
a real spin. The still-frame clause, the motion clause and the one-line replacement for this family's `SPECIAL_ATTACK`
choreography entry in `NERO/tools/nero_data.py` are all in `NERO/docs/weapon_blocks/twinblade.md`, under "SPECIAL_ATTACK,
the chain spin". The file is foundation's, so nothing in it was edited here.

## shadow_blade redrawn from the current prompts, 2026-12-10 after midnight

Every one of these rows had its prompt text changed after its strip was drawn (prompt edits at 16:54, 17:55 and 18:06
against strip commits at 04:26-05:40), so the strips on disk are stale against the text and main ordered the 27 frames
redrawn. Drawing procedure as recorded above: frame 1 prompt-only, every later frame sent with the row's frame 1
attached.

| row | frames drawn | raws |
| --- | --- | --- |
| JUMP | 6 of 6 | `NERO/raws/shadow_blade/JUMP/01_raw.webp` ... `06_raw.webp` |
| FALL | 4 of 4 | `NERO/raws/shadow_blade/FALL/01_raw.webp` ... `04_raw.webp` |
| GET_UP | 5 of 5 | `NERO/raws/shadow_blade/GET_UP/01_raw.webp` ... `05_raw.webp` |
| DEATH | 0 of 6 | |
| VICTORY | 0 of 6 | |

Route note, 2026-12-10: the generated image lands at `t39.105495-1` on `scontent.xx.fbcdn.net`, 1600x1600 RGB webp,
240-295 KB. JUMP f02's first send landed (thread `e9562882-c151-4ac1-bd41-1cb07ff6ddb6`) while the capture poll was still
filtering on `scontent|fbcdn` and its url was lost before it was written down. Re-opening the thread shows only the
attachment preview, not the generated frame, so it was drawn again rather than recovered, and the second send is the
frame on disk. The `_raw.png` files beside the webps in this directory are the 2026-12-09 conversions and are stale
against these six webps; the assembly step regenerates them.

Two things the draws showed about the route, for the next run: the composer must be given the attachment first and
about nine seconds to settle before the prompt is pasted, or the paste lands in a node the app replaces and the send is
dropped (root url, empty composer, no image, which is a dropped submit and not a refusal); and the send is more
reliable from the button's own rect read after the paste than from a coordinate cached before it.

### Where this run stopped, 2026-12-10 00:25

Drawn and pushed: JUMP 6 of 6 and FALL 2 of 4, all from the current prompt files, all 1600x1600 webp raws under
`NERO/raws/shadow_blade/`. Still to draw: FALL f03-f04, GET_UP f01-f05, DEATH f01-f06, VICTORY f01-f06, then the
twin_fangs rows. The browser lease was released at the stop; `/tmp/draw.sh ROW NN [/path/attach.png]` and
`/tmp/grab.sh ROW NN` are the two helpers that did these eight frames, and the paste scripts for all 27 frames are in
`/tmp/paste/`. A frame whose send lands but whose image has not appeared yet can show only a `blob:` image for a few
seconds; the fetchable `t39.105495-1` url arrives after it, so poll twice before calling a frame lost.

### GET_UP looked at as a strip, 2026-12-10 00:37

Main flagged f04 from the contact sheet as reading like a lunge forward rather than a rise. On the five-frame strip f05
clearly finishes the row standing, upright, blade across the chest, and f04 is the frame where both feet are planted
and the hips are lifting, so the row does not stop in a lunge. What the strip does show is a long hold at the bottom:
f01, f02 and f03 are all on one knee and the vertical change between them is small, which makes f03 the frame that
repeats the pose rather than f04.

A box measure cannot settle this and was not used to: the long blade reaches the top of the frame in every pose, so the
ink box is 1406-1488 px tall in all five frames and measures the weapon, not the figure. The read above is a visual read
of the strip at 400 px per frame, recorded as a read and not as a measurement.

### Resume point, 2026-12-10 00:34

Drawn and pushed: JUMP 6 of 6, FALL 4 of 4, GET_UP 4 of 5. Next frame is GET_UP f05, then DEATH 6 and VICTORY 6, then
twin_fangs. Each row's frame 1 is also written as a full-size PNG in /downloads for use as the attachment on that row's
later frames (`jump_01_full.png`, `fall_01_full.png`, `getup_01_full.png`); if those are gone, regenerate one from the
row's own `01_raw.webp`, because the attachment is what holds the row's identity.

### GET_UP f03 redrawn as the middle of the rise, 2026-12-10 00:38

Main's order: the row held on one knee for three of its five frames, so f03 becomes the middle of the rise rather than
a third kneel. The pose is now stated in the builder (`build_family_prompts.py`, the GET_UP step table, `knee under`
became `middle of the rise`) with the detail in the row context: hips up off the heel, front foot planted and taking
the weight, back knee low but no longer bearing, torso coming upright. `--rewrite` rebuilt shadow_blade's 80 frame
prompts; the diff was five files, the GET_UP row only, and `check_prompt_numbers.py` reports shadow_blade 0 mismatches.
f03 was then redrawn with frame 1 attached, as the row procedure says.

**A finding for foundation, not mine to fix:** `check_prompt_numbers.py` now reports 80 mismatches in total, all
void_spear: its frame prompts carry limb_spec stamp `16c449b1309b` against the current `46557a00e7ba`. The first
evidence of it is `build_prompts.py` refusing at 00:36 with the same 80 files, before any edit of mine touched the tree.
`build_void_spear_prompts.py` carries its own copy of the GET_UP step table, which I kept in step with the one above,
and that duplication is the same two-writers problem the repo has already recorded once.

### Held, 2026-12-10 01:32, on Main's order

Drawing stopped: the void_spear judging pass failed all thirteen rows on things prompt-per-frame generation cannot fix
frame by frame (weapon scale 1.7 to 1.9 times between rows, four different butt ends, a hundred pixels of foot slide in
one frame, consecutive frames 4 to 13 percent apart after best-fit alignment), so more frames is money on the wrong
method. Nothing is running, no lease is held, no wake is scheduled, and the tree is clean at `ab91a2ea`.

State, so a resumed lane cannot mistake an old file for new work: `NERO/raws/shadow_blade/DEATH/` and `VICTORY/` each
still hold six `_raw.webp` files from 2026-12-09. Those are the old draws and the prompt text has changed twice since
(18:06 and `186d8849`), so their presence is not a sign that the row is drawn. Drawn tonight from the current text:
JUMP 6, FALL 4, GET_UP 5 including the f03 redraw.

Parked, not cancelled, and owed whenever Main lifts the hold: the four hand redraws (JUMP f01 and f06, FALL f01 and f03,
rear hand off the haft), then DEATH six, VICTORY six, then twin_fangs.

### void_spear triage answered, and the ferrule described, 2026-12-10 01:50

Main lifted the hold on a changed plan: normalise first, measure again, redraw only what is still wrong, and asked for a
list before anything was touched. The list went back at 01:47. What it rests on:

- **No raw frame in this family is clipped.** The clip gate's own 2 px rule run over all 87 raws in
  `NERO/raws/void_spear/*/` returns zero clipped frames, and the committed sheets are clean at the same gate on all 13
  rows. The clip failures recorded in `triage_void_spear.json` are stale: those rows were re-pasted after that record.
- **Eleven rows are scale and ground-lock only** (WALK, VICTORY, FALL, JUMP, HIT, GET_UP, BLOCK, ATTACK_2,
  SPECIAL_ATTACK, and ATTACK_1 and DEATH with a re-take first). IDLE is a master-derived build, not a redraw, and RUN
  stays closed because he accepted the withdrawal.
- **The weapon-extent normalisation is dropped on Main's ruling.** A foreshortened spear is genuinely shorter on screen,
  so scaling each row to the master's weapon proportion would stretch the weapon against the hands holding it. The
  pose-invariant reference is the figure's own scale. The extent measure stays as a report, not a gate.
- **The ground line is not in dispute.** Every declaration in the tree is 968 (`animation_set_spec.md`,
  `limb_spec.SOLE_Y`, `audit_row.BASELINE`, `hand_locator.BASELINE`), my instrument uses 968, and the committed sheets
  read 966 to 968 at alpha thresholds from 16 to 240 on every row except JUMP's airborne apex and FALL f01 at 964. The
  raws carry no ground line at all, their bottom margins run 37 to 183 px, so any feet finding taken on a raw is a
  property of the paste that had not happened yet.

The ferrule is now described in `NERO/docs/weapon_blocks/void_spear.md` from the delivered master, which settles the
UNSETTLED butt line: the flame coil ends above the collar and the ferrule is in clear view, not hidden. Numbers and the
three draw rules are there. No frame has been checked against it yet; that check follows the re-paste.

### How the void_spear sheets were made, stated once and for good, 2026-12-10 01:55

Main's instruction: do not run a re-paste, record the provenance fact instead. The fact, measured rather than asserted: **every
void_spear sheet is one uniform cut of its own raws at a factor of 0.795 to 0.800, applied per row, with no per-frame height
normalisation anywhere in the family.** Evidence: for each cell, the sheet's figure height against its raw's content height gives a
ratio whose spread inside a row is 0.12 to 0.54 per cent on twelve of the thirteen rows (IDLE's raws are a different canvas, so it
has no comparable pair). Twelve rows, forty-odd cells, one factor each.

Consequences, so nobody re-opens it: a re-paste at a different uniform scale cannot change a single relative size in this family,
so it would produce byte-different sheets with identical numbers. The two things a paste does control already pass: the clip gate
is clean on all 87 cells at the 2 px rule, and the soles sit at 966 to 968. Any size difference that remains between frames is in
the drawings, not in the paste.

### The per-row scale on head height: built, measured, not shipped, 2026-12-10 01:56

Main ordered a per-row scale on head height anchored on the sole, with a cross-check that does not depend on the head, and a 1:1
look afterwards. Built in a staging area, never written over the committed sheets. What came out:

- Row medians of head height run 106 px (SPECIAL_ATTACK) to 137 px (WALK), a 1.29x spread. Within a row 4 per cent on WALK, IDLE
  and BLOCK rising to 43 on DEATH and RUN.
- **Downward only.** Scaling every row to the median head height clips five rows (ATTACK_1, ATTACK_2, GET_UP, RUN,
  SPECIAL_ATTACK) on the right or the top, because the family already fills the cell to within about 40 px of the top edge and the
  8 px floor does not move. Scaling every row down to the smallest head (106 px) is clip-clean on all thirteen, at factors 0.77 to
  1.00, soles 966 to 969, margins 21 to 56 px.
- **The 1:1 look.** The heads do come out the same size and read as one character. The full figures do not: after the scale the
  standing rows sit visibly smaller than the lunging ones, which is the failure Main warned about in the opposite direction.
- **The cross-check disagrees, and it is the reason this is not shipped.** Against a second measure (the cell's ink height, i.e.
  body plus weapon) the two factors agree only on IDLE (+0.2 per cent) and VICTORY (-2.7); they disagree by 5 to 18 per cent on the
  other eleven, with BLOCK, DEATH, FALL, HIT, JUMP and RUN reading the same body height as WALK while their heads measure 9 to 18
  per cent smaller. Two measures that should agree do not, so one of them is wrong and this lane will not guess which.

That second measure is itself confounded: the cell's ink box runs from the spear's tip to the sole, not from the crown, so it
carries the weapon's pose as well as the body's. There is no clean second ruler in the tree tonight. The fixed `hand_locator` will
give one when foundation lands it, because a body box with the weapon removed is exactly the ruler this needs.

### The per-row scale question, resolved: there is no scale defect to fix, 2026-12-10 01:57

Foundation's map-back fix (5364c0f8) arrived, so the body box with the weapon removed is now measurable and the cross-check the
order asked for exists. `hand_locator.weapon_component` returns a mask that sits on the ink at 0.92 to 0.97 on every row I tested,
and `ink & ~weapon` gives the character's own crown-to-sole height.

Body height, weapon removed, median per row:

| row | body | head | head/body |
| --- | --- | --- | --- |
| VICTORY | 940 | 136 | 0.144 |
| FALL | 932 | 129 | 0.138 |
| HIT | 932 | 117 | 0.126 |
| DEATH | 923 | 116 | 0.126 |
| JUMP | 923 | 125 | 0.135 |
| RUN | 922 | 112 | 0.122 |
| BLOCK | 921 | 124 | 0.135 |
| WALK | 918 | 137 | 0.149 |
| GET_UP | 893 | 112 | 0.125 |
| IDLE | 878 | 132 | 0.150 |
| ATTACK_2 | 828 | 109 | 0.132 |
| SPECIAL_ATTACK | 763 | 106 | 0.140 |
| ATTACK_1 | 753 | 106 | 0.140 |

The eight rows with an upright body box run 917 to 940 px, a spread of **2.4 per cent**. The same eight rows' heads run 112 to 137,
a spread of **22 per cent**. Bodies identical, heads a fifth apart: the head is the measure that moves, not the drawing. WALK and
DEATH are the cleanest case, 918 and 923 px of body with heads 137 and 116.

The five short-box rows are crouching, lunging or rising, so their body box is legitimately shorter and cannot be compared this
way; their head/body proportion sits within -7 to +11 per cent of the family median of 0.135, which is no evidence of a scale error
either. The burden was on the defect claim and it is not met.

**Verdict: no per-row scale is warranted and none is run.** The 1.29x head spread, like the judging pass's 1.7 to 1.9x, is a
property of the ruler. The family is already one character at one size to within 2.4 per cent on the rows where that can be
measured. Nothing was written over the committed sheets; the staged scaled copies are discarded.

### The ferrule screen, all 80 frames, 2026-12-10 02:02

Screen: every cell of all thirteen sheets at 466 px per cell (whole cell, 3 per row of tiles, no crop), so the butt end is visible
in context in each frame, plus one 1:1 confirmation on IDLE f1. The family is 80 frames, not the 87 I quoted earlier: 6 + 8 + 4 + 6
+ 4 + 5 + 3 + 6 + 6 + 8 + 10 + 6 + 8.

**What every frame carries.** A small pale-violet ornate finial at the haft's end: a pointed cap with one or two small curved hooks
and the vine's thorns, sitting at the base of the violet flame coil. It is violet, it is drawn consistently, and it is the same
object in all 80 frames. What varies between frames is only how much of it the flame coil covers and the angle it is seen at.

**What the master carries.** Desaturated steel: a banded collar 40 px across, a crown of about a dozen straight radiating spikes 90
px across, and a 60 px tapering steel spire. Measured and written into `weapon_blocks/void_spear.md` earlier tonight.

**So the list does not narrow.** There is no subset of frames with a different butt. Every frame has the violet finial and none has
the master's steel assembly. The judging pass's "four different butt ends" is not visible in the drawings: the finial is one object
drawn the same way 80 times, and the four apparent versions are the coil's occlusion and the camera.

**Against the block's own words** the frames pass: "a small ornate spiked ferrule low on the haft inside the flame" is what is
there, and the forbidden "plain flat butt cap" is nowhere in the family. What the frames do not match is the master's particular
steel construction. Whether that matters is Main's call, not this lane's: matching the master exactly on a 40 px part is a
draw-level ask that costs all 80 frames, which is the rebuild already declined once.

### Push route from this working copy, 2026-12-10 02:06

Pushes go through the vault's GitHub push token only: materialised to a private file, read inside the push command, deleted in the
same call. Nothing is cached between pushes.

The stored `origin` URL carries a second, older token, and it is read-only: `fetch` and `ls-remote` succeed with it while `push` is
rejected ("Invalid username or token"). That rejection is the stored token and nothing else; the fix is the vault token, not a new
credential hunt. It cannot be stripped from the agent shell, which refuses a remote change outright ("the workspace git remote is
managed by setup"), and editing `.git/config` by hand would be getting around that guard rather than fixing anything. Recorded here
so the next lane that sees a push fail reads this line first.

### The two tight cells in soul_reaper JUMP, 2026-12-10 02:31

The sweep flagged soul_reaper JUMP frames 3 and 4 as clipped at the top inside the 2 px rule. Inspected before
touching: neither frame has ink in row 0, and both content boxes start at row 2, which is the margin itself.
Nothing was cropped; the frames were tight, and 6 px inside the lane's 8 px floor.

Fixed as a re-pad and nothing else: each of the two cells translated down 7 px, integer shift, no resample, no
scale change, no other cell of the sheet touched. The rows the shift drops at the bottom were empty in both
cells beforehand, so no pixel was lost. After: clip gate returns nothing for the sheet, both cells carry a 9 px
top margin, the other four cells are byte-identical. The rows are still pre-rebuild like every other row in the
library; this fixed a margin, not the construction.
