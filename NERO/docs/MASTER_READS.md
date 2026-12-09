

## Region read: doom_axe weapon master draw 5, the first sheet drawn from the master prompt

Raw: `NERO/raws/doom_axe/MASTER/paste_b5d42b20/01_raw.webp`, served 1600x1600, 258562 bytes, sha256
`7249f836b113187e3c9eb480b5139ac662dd2ff1921900b1dd76df61e24a4c57`. Prompt
`NERO/prompts/masters/master_doom_axe.txt` from `NERO/tools/build_master_prompts.py`, sha1 `b5d42b20`, 3209
characters, composer read back identical, one paste and one send on a fresh page, page
`https://www.meta.ai/prompt/2c4f9044-e398-479a-bf1a-e56d9cf5c943`. **Gate: handedness PASS, frame FAIL by 4 px
on top and 8 px on the bottom** (margins 229 left, 222 right, 4 top, 8 bottom; subject box 1587 px, 99.2% of the
canvas). No second object, one 8 px speck.

This is the first doom_axe sheet that is the same kind of object as its reference: the weapon alone on white
ground, no figure, no hands, no arm. The read-back before the paste found no body word in any rendering clause;
figure, character, body, hands, arm and portrait appear only inside the Never: prohibition.

1. **The side and the crescent's own shape match the reference.** Chord (793,57)-(485,974), 19 degrees off
   vertical, bulge (302,192) 422.5 px left of the chord. The reference is 19 degrees and 203.9 px left. The
   bulge is larger in pixels only because the weapon fills more of the frame: bulge over chord is 0.436 here
   against 0.415 on the reference, so the arc's own shape is within 5 percent, and this is the first comparison
   in this lane where the two numbers are measuring the same kind of sheet.
2. **The band is proportionally bigger and still too white.** Band run 819 px, 51.2% of the frame height, against
   the reference's 476 px and 36.4%; that is the weapon filling the frame, not a band defect. But the band's mean
   RGB is (216,246,233) against the reference's (189,240,218): the colour clause moved it a little and not enough,
   red still 27 points high, and that drift is what fragmented draw 3's band into seven pieces.
3. **The flame is still 1.7 times the reference's proportional rise.** 206 px above the crescent's top, 0.129 of
   frame height, against 97 px and 0.074. The flame sentence held the flame inside the head's silhouette in the
   sense that the topmost ink is no longer a soft flame tip, and the flame is still taller than the reference's.
4. **The frame is one margin away and it is the same behaviour as before.** 4 px on top, 8 px on the bottom, the
   weapon filling 99.2% of the canvas. Removing the figure did not change the fill: 97.7% with a figure, 99.2%
   without one. So the fill is a property of this route, not of what is in the picture, and it is now the only
   thing standing between this sheet and a master.
5. **What the sheet gets right.** The crescent's mass and its glowing band lie left of the haft with the opening
   right, the winged gothic head carries the skull and the spiked finial on the back wing, two more skulls sit on
   the head, the collar boss holds its own skull, the shaft carries the spiral wire wrap and ribbed rings, and the
   winged butt cap holds the cyan diamond. No gold anywhere, no second object, clean white ground.

**One margin from a master.** The side, the arc and the composition now measure like for like against the
reference and agree; the two remaining differences are the band's whiteness and the flame's rise, and the failure
that refuses the sheet is the 4 px top margin, which is the route's fill and not this drawing's composition.
Recommendation: do not take it as the master yet; the frame needs a mechanism that is not a composition sentence,
and the band colour clause needs a second pass with the red channel named more plainly than a reference to 189.

## Weapon-alone master: doom_axe, `paste_b5d42b20` (draw 5), delivered

Prepared by `NERO/tools/prep_weapon_master.py`, which is a separate function from `prep_master` on
purpose: the figure convention (804 px body, sole on 968, centred at 512) has no referent on a sheet
with no figure, so this path sets the canvas from the weapon's own box and the 24 px margin floor.

| | |
|---|---|
| raw | `NERO/raws/doom_axe/MASTER/paste_b5d42b20/01_raw_rgba.png` (1600x1600, subject box x 229-1377, y 4-1591, aspect 0.7236) |
| canvas | 754 x 1024, aspect 0.7363, long edge 1024 px |
| scale | 0.61461 (long side of the subject takes 1024 - 48 px) |
| margins | 24 / 24 / 24 / 24 px left, right, top, bottom |
| subject | 706 x 976 px, 95.3 percent of the canvas height |
| delivered | `NERO/weapons/doom_axe/master_doom_axe.png` sha256 e1708e79c6534758 |

Gate, run on the prepped frame and not on the raw: PASS. Edge margins 24/24/24/24 clear of the 8 px
floor; the edge band runs 502 px, 49 percent of the frame height against a 19 percent floor (largest
pale component 19485 px, x 75-319 y 153-656, 34 px thick); handedness reads on the left, the declared
side. 24 specks under the 200 px second-object floor sit outside the figure, largest 22 px at box
[24,401,35,413], and one 20 px hole at box [87,404,97,406] is enclosed by the drawing; the clean path
whitens the specks, and the delivered sheet keeps them, so a speck here returns in every frame of the
row. Cleaning the master is a change to the drawing and is not taken here.

Cleaned, then delivered again. `NERO/tools/clean_master_specks.py` removes only whole connected
components of the ink mask that are not the weapon's own component and are under the 200 px
second-object floor. It does not edit the weapon's component at all, which is the difference between
cleaning specks and changing the drawing: a general clean path that raises an alpha floor or nibbles
faint haze would alter the sheet, and the gate's own clean copy does exactly that (it zeroes 151 px of
alpha 25-41 on the weapon, including the 20 px enclosed region at [87,404,97,406]).

The diff between the prepped frame and the delivered one is 267 px in 8 components, every one of them
a separate component under the floor, and 0 px inside the weapon's component:

| px | box |
|---|---|
| 84 | [24,387,35,413] |
| 64 | [673,416,677,431] |
| 34 | [666,392,675,396] |
| 32 | [68,133,74,142] |
| 24 | [39,418,46,422] |
| 11 | [137,35,141,37] |
| 9 | [723,657,725,660] |
| 9 | [53,472,56,476] |

Every removed pixel went from an alpha between 25 and 255 to 0 and to white. The enclosed 20 px region
at [87,404,97,406] is unchanged, because it belongs to the weapon's component and is the drawing's own
detail. Margins after cleaning are 26 / 24 / 24 / 24 and the subject is 704 x 976 px, the left margin
having grown by 2 px because the removed speck was the leftmost ink; sha256 a434a4ec2e527616.

Gate on the cleaned frame: still PASS, and it now reports 12 specks outside the figure where it
reported 24, the 11 remaining being faint patches inside the weapon's footprint plus the enclosed
region it also lists as a hole on the line above. That double listing is a fault in the gate's speck
reading, not a fact about the sheet, and the clean path is not used on this master for that reason.

Stated deviation, not a defect to rediscover: the flame's rise is 1.7 times the reference's
proportional rise. It is the one feature on this sheet that differs from the reference by more than a
few percent. Everything else the reference states, the sheet holds.
## Region read: soul_reaper weapon master draw 1, from the master prompt

Raw `NERO/raws/soul_reaper/MASTER/paste_637d6bc9/01_raw.webp`, served 1600x1600, 182,058 bytes, sha256
`c3454aee6cf95d3a0dcc7de5f2e8635937fb251f93553416e91c8d2b60287322`. Prompt
`NERO/prompts/masters/master_soul_reaper.txt`, 4391 characters raw and 4382 flattened, sha1 `637d6bc9`, composer
read back identical with an in-page SHA-1 match before one click, page
`https://www.meta.ai/prompt/9617b985-d694-461c-8821-7cbdb430c24e`. **Frame class TIGHT**: margins 240 left, 214
right, 17 top, 13 bottom, nothing on an edge. No figure, no hands, no arm, white ground on all four sides.

1. **The side is right and two measures agree, one of which counts.** The chord is (1156,418)-(1332,845), 22.4
   degrees off vertical, with the bulge 60.0 px right of it and a band 22 px thick on a 462 px chord (0.047). The
   declared side for this family is right, measured at +142 px in the grip audit. Caveat that limits the number:
   the chord locked onto a 462 px sub-arc of the blade, not the blade's whole sweep, so it describes a piece of the
   blade rather than the blade. The body-axis read also says right (axis x 786, glow 1152-1335, reach -366 left and
   +549 right), and that one is not evidence on this sheet: a weapon-only sheet has no body, and the tool says so
   itself. It is recorded because it agreed, not because it settled anything.
2. **One detached piece of red, and it is the only defect on the sheet.** A separate component of 396 px sits in
   white at x 786-817, y 412-445: a torn-off shard of ribbon floating beside the haft with nothing joining it to the
   weapon. The prompt forbids a stray piece anywhere off the object. Everything else in the frame is one connected
   component of 319,692 px, plus 53 anti-aliasing specks of 1 to 6 px.
3. **The blade is a heavier reading of the reference than the reference itself.** Same side, same direction of sweep,
   and the required parts are all present: red veining, a glowing red cutting edge along the inner curve, a red star
   core at the root with one long spike sweeping up, two crescent counter-blades left of the socket, five chain
   strands with spiked star pendants at five depths, five star clusters down the haft strung on the torn crimson
   ribbon, and the tapering point at the butt. Where it departs: the reference's blade is a slim barbed sweep with
   teeth standing off a long edge, and this blade is shorter and deeper with the teeth as scalloped hooks cut into
   the inner curve; the reference's ribbons stream off the crown and haft as long torn sheets, and these are short
   stubs on the haft; the pendants here are chunkier than the reference's. That is a style difference to state, not a
   gate.
4. **The reference cannot be used to calibrate any of this, for three reasons.** Its ground is a 241 median, below
   the 245 ink rule, so the tool's white-ground box is a lower bound rather than the weapon; it is cropped inside its
   own frame, with the weapon reaching y 0 and the last row at every threshold from 240 down to 150 (margins 0 top
   and 0 bottom, 5 to 6 left, 0 to 17 right); and its own chord refuses at 31 degrees, past the 25 degree limit, so
   the chord does not judge this family's reference either. Its aspect is therefore a lower bound, 0.67, against the
   draw's measured 0.730.
5. **There is no flame in this family.** The analogous feature is the long spike above the blade root, and it is the
   topmost ink on the sheet at y 17, which is what the 17 px top margin is.

Recommendation: the sheet is TIGHT and reads right on the declared side with one detached shard of ribbon. The shard
is a candidate for the detached-component clean that the doom_axe master went through, not for a redraw, because it
is a separate component with nothing inside the weapon touching it. That is a call for the close, not for this lane.

## Weapon-alone master: soul_reaper, `paste_637d6bc9`, delivered

Prepared by `NERO/tools/prep_weapon_master.py`, the same path as doom_axe: canvas from the weapon's own box,
24 px margin floor, no figure height.

| | |
|---|---|
| raw | `NERO/raws/soul_reaper/MASTER/paste_637d6bc9/01_raw_rgba.png` (1600x1600, subject box x 240-1385, y 17-1586, margins 240/214/17/13) |
| canvas | 760 x 1024, aspect 0.7422, long edge 1024 px |
| scale | 0.62166 |
| margins | 24 / 24 / 24 / 24 px |
| subject | 712 x 976 px, 95.3 percent of the canvas height |
| delivered | `NERO/weapons/soul_reaper/master_soul_reaper.png` sha256 4b423127fd5e7034 |

Gate on the prepped frame: PASS, margins clear the 8 px floor, handedness reads on the right, the declared
side. The accepted figure portrait is preserved beside it as
`master_soul_reaper_figure_2026-12-09.png` with its own fit record; it stays in the tree, non-conforming and
not withdrawn, per main's ruling.

**One component removed, as a named exception.** The sheet came back with a detached shard of red-black ribbon,
396 px at box [786,412,817,445] on the raw, joined to nothing. `clean_master_specks.py --weapon-alone` removes
every component other than the weapon's main one and prints each removal; here that was one component, 153 px
at [364,270,383,290] on the prepped frame, which is the same shard at the 0.62166 scale. Nothing inside the
weapon's component changed: the diff is 153 px, all of them that component, all to alpha 0.

Confirmed by eye before delivery, and the crops are named for what they show rather than for the claim they
support: `soul_shard_1_before_removal_prepped_5x.png` is the prepped frame with the shard still in place,
`soul_shard_3_on_raw_3x.png` is the same region on the raw, and `soul_shard_2_delivered_prepped_5x.png` is the
same box on the delivered file. A sliver floating in white, joined to nothing, not part of the ribbon it
resembles. The delivered state, measured rather than asserted: inside box [364,270,383,290] the delivered frame
carries 5 ink pixels, which are the weapon's own edge crossing the corner of that box, and the whole frame is one
connected component of 124,732 px at [24,24,735,999]; the same box before the clean carried 158 ink px in two
components, the larger 153. The flag is a named exception for weapon-alone masters, not a rule, because a design
with an intentional floating element would lose it silently; the printed list and the look are what make it
safe.

**The keying rule changed on this sheet.** The fit's white-ground ramp started at luminance 250, and this raw's
border ring carries a pixel at 247, so the fit measured a subject box reaching row 0 and column 0 and refused a
clean raw as clipped. The ramp now starts at the gate's own ink rule, smallest channel under 245, so the fit and
the gate agree on the subject. Verified: under the old ramp this raw gave a box of 0-1523 x 0-1596, under the new
one 240-1385 x 17-1586, which is the gate's box. doom_axe is unaffected, because its raw carries a real alpha
channel and never used the ramp.

**Two things for the family's record.** The reference cannot calibrate this family either: its ground median is
241, below the ink rule's 245, so its white-ground box is a lower bound, it is cropped inside its own frame with
the weapon reaching row 0 and the last row, and its own chord refuses at 31 degrees, past the 25 degree limit.
That is the second family reference in a row that is a cropped sheet. The pattern to carry: **the family
references are cropped illustrations and the masters are now composed better than the sheets they came from**, so
a master will always look more generous at the edges than its reference, and that is not drift.

**Style departure, stated and not fixed.** The blade is deeper, with scalloped inner hooks, against the
reference's slimmer barbed sweep. This sits beside doom_axe's flame rise of 1.7 times the reference's
proportional rise as a departure the next reader should not rediscover.

## A derived row that names a superseded master: soul_reaper IDLE v02 candidate

Found 2026-12-09 while delivering the weapon-alone master. The assembly lane's derived candidate
`NERO/anim/soul_reaper/anim_soul_reaper_IDLE_6x1024_v02_derived_candidate.png` is recorded in
`manifests/drafts/derived_rows.json` with:

```
"derived_from": "NERO/weapons/soul_reaper/master_soul_reaper.png"
```

That path was the figure portrait when the candidate was derived at 09:52. It is now the weapon-alone sheet
delivered at 16:12, so the record names a file whose contents have changed under it. The row is not wrong and it is
not retro-failed: it was built from the portrait and its numbers describe the portrait's derivation (hips 0.5, legs
0.5, slide 1.1 against 13.8, 13.8, 12.5).

Correction applied, and the premise changed while it was being applied. The params record pins the sheet it used with
`derived_from_sha256 = c6fbdd9c53ecfd6b727bdb55`. That hash is the master as committed at `945c064c`, and it is not the
figure portrait: the portrait preserved at `master_soul_reaper_figure_2026-12-09.png` is `39cdd3a8`, a later sheet
committed at 12:32. The family master was replaced four times after the candidate was built, so the sheet this row was
actually derived from exists only in history, at `945c064c`, and no path in the tree holds it.

So the record now says that, rather than pointing at the nearest surviving sheet:

- `derived_from`: `git:945c064c:NERO/weapons/soul_reaper/master_soul_reaper.png`, with `derived_from_note` carrying the
  sha and the four replacements. Pointing it at the portrait would have been a correct-looking pointer to the wrong
  sheet, which is the failure this section is about.
- `source_state`: `superseded`, `superseded_by`: `NERO/weapons/soul_reaper/master_soul_reaper.png`.
- `status` carries the supersession in words, so nobody builds on the row.

The format fix, applied rather than described: `manifests/drafts/derived_rows.json` now has a `row_schema` block
declaring `source_state` (`current` or `superseded`) and `superseded_by` (a path, or empty) as required on every row,
and all six rows carry the pair, the five current ones included so the field is exercised rather than only appearing
when something breaks. `manifests/drafts/soul_reaper_IDLE_derived_params.json` carries the same pair. In
`manifests/stance_manifest.json`, whose haft numbers are free-text derivations rather than rows, each family that has
one now carries `haft_px_derivation_source_state`: doom_axe `superseded` (its 473 px haft and 806 px body basis were
measured on the portrait, which is now `withdrawn_master_doom_axe.png`, while the path its note names is the
weapon-alone sheet), soul_reaper `superseded` (measured on an unaccepted block test), war_hammer `current`.

Class check, same day, on the other five rows in that file: twin_fangs IDLE names a raw (`NERO/raws/twin_fangs/IDLE/`)
rather than a master, and the three rows naming `master_shadow_blade.png` and `master_twin_fangs.png` name masters
that are still the family's masters. doom_axe IDLE names a raw, not the withdrawn doom_axe master. soul_reaper's is
the only instance in the tree.
## Region read: twinblade weapon master draw 1, the pair joined by a chain

Raw `NERO/raws/twinblade/MASTER/paste_32e91c7b/01_raw.webp`, served 1600x1600, 205,074 bytes, sha256
`1682a961563264e67fd4dd04de427c7d7a91dceb5cc2e1ae6d8913596afa201a`. Prompt
`NERO/prompts/masters/master_twinblade.txt`, 1487 characters raw and 1479 flattened, sha1 `32e91c7b`, composer read
back identical with an in-page SHA-1 match before one click, page
`https://www.meta.ai/prompt/c85730ca-0054-417b-ab29-aa008c570773`. Read back before the paste: the only body words
are inside the Never: prohibition.

1. **Connectivity first, and it holds.** 235 components in total. The largest is 554,665 px and its box is x 378-1233,
   y 119-1522, which spans both blades, both grips and the chain: it contains 17,681 px in the chain's sag region and
   6,903 and 7,204 px where the chain meets the left and right grip. The chain is continuous, its links interlock, and
   it ends in a ring at each grip, so the pair is one object and the chain runs its full length inside the frame.
2. **What the other 234 components are.** Seven between 20 and 3000 px: 141, 115, 90, 86, 77, 54 and 27 px, all of
   them glow wisps off the blade tips (y 103-265) and two flecks at the chain's attach points (y 848-855). The other
   227 are under 20 px, anti-aliasing and glow fringe. None of them is a link, a blade or a tassel: the tassels are
   part of the largest component.
3. **Frame class TIGHT, judged on the object.** The drawn ink box is x 378-1233, y 119-1522, so margins are 378 left,
   366 right, 103 top, 77 bottom and nothing is cut. The subject is 856 by 1420 px, aspect 0.603.
4. **The object came back tall, not wide.** The brief calls for the pair in motion with the chain extended, and the
   expectation was a frame wider than it is tall. This draw is a mirrored pair standing face to face with the chain
   sagging between the grips, so its own box is taller than it is wide, and a canvas built from that box would be
   about 636 by 1024, not wide. The cause is in the prompt, not the drawing: the composition clause says "upright and
   centred" and the canvas clause says "1024x1024", and the model composed to those words. A wide canvas needs the
   composition clause to ask for the spread.
5. **The parts are all there.** Two black crescent kama with a bright blue-white inner edge, a hooked rear spur on
   each, one glowing blue rune on each flat, purple-wrapped grips over a violet-blue core, a spiked star head weight
   with a blue tassel at the butt of each, and dark interlocking links between them. No figure, no hands, no gold, no
   red glow, no second weapon, no stray piece off the object.
6. **One tension inside the prompt itself.** The positive clause asks for "purple-wrapped grips over a violet-blue
   core" and the Never: clause forbids "red or violet glow". The draw has violet glow in both grip cores, which is
   what the positive clause asked for. That is a prompt-text conflict for foundation to settle, not a drawing fault.

**prep_weapon_master refuses this raw, and not for a drawn reason.** It keys with the 250-to-238 luminance ramp, and
on that ramp 12 pixels at L = 248.0 reach the frame: 8 in row 0 at columns 580-591 and 4 in column 0 at rows 736-739,
all of them 0.8% below white and invisible to the eye. Nothing below L = 245 comes within 77 px of any edge. So the
tool reports CLIPPED on compression noise from the glow, while the drawn ink is 103 px from the top and 77 px from
the bottom. The raw is not clipped and the tool's ramp is the thing to look at; that is foundation's call, and this
lane will not widen the floor to make its own sheet pass.

**Resolved the same evening, at the definition rather than the threshold.** The fit now takes the subject box from the
weapon's own connected component, so a noise pixel can no longer decide the frame
(`MASTER_METHOD.md`, "The subject is a connected object"). Re-run on this raw it no longer refuses: the component box
is x 379-1233, y 120-1521, and it preps to a 643 x 1024 canvas with 24 px margins. Draw 1 still stands superseded, on
its composition, which is what the rest of this read says.

## Region read: twinblade weapon master draw 2, from the 1,881-character prompt

Raw `NERO/raws/twinblade/MASTER/paste_248ea815/01_raw.webp`, served **1920x1280**, 195,060 bytes, sha256
`c5b91c1c5c6d86b7a7a635fec572261768f47026ca305c92f110feeaa52efdc2`. Prompt
`NERO/prompts/masters/master_twinblade.txt` at 1881 characters raw and 1873 flattened, sha1 `248ea815`, the version
after the violet conflict was settled in favour of the Never list: lilac cord over a dark core, a faint blue floral
engraving, blue-white inner edge, blue tassels, no violet. Read back identical on a fresh page load, in-page SHA-1
match, one click, page `https://www.meta.ai/prompt/bbdde3ed-b1fb-46e7-b3c2-80f92929304c`.

Draw 1 (sha1 `32e91c7b`, the 1,487-character prompt) is superseded: it stood the pair face to face with the chain
hanging between them because its composition clause said upright and centred on a square canvas. Its connectivity
and frame numbers stand as the record of that sheet and are not a comparison for this one.

1. **The frame is wide, as the clause asks.** The served image is 1920x1280 and the subject box is 1847 by 878 px,
   aspect 2.10, so the object came back wider than tall for the first time in this pipeline. At prep's long edge of
   1024 with a 24 px floor the canvas from this box would be 1024 by 512, aspect 2.0.
2. **Connectivity first, and it holds.** 30 components in total, and one of them is 480,915 px with a box of
   x 30-1876, y 246-1123: both blades, both lilac grips, both spiked star end weights, both tassels and the whole
   chain are one object. The chain is continuous and interlocking from grip to grip, runs horizontally across the
   gap, and is inside the frame along its whole length. The other 29 components are 16 px or smaller, all of them
   single-pixel-to-4-pixel flecks at the frame border or stray specks in the white ground, none of them part of the
   weapon.
3. **Frame class TIGHT on the drawn ink, and the tool disagrees on one pixel.** Drawn ink box x 30-1876, y 246-1123:
   margins 30 left, 43 right, 246 top, 76 bottom, nothing cut. `prep_weapon_master` still refuses, now for a single
   border pixel: x = 0, y = 951, smallest channel 243. Two more sit at 244 in column 0, five at 244 in column 1 and
   six at 244 in the last column, none of them on the weapon, which starts at x = 30. Under the new rule the ink floor
   is `min channel < 245` with the alpha ramp 245-to-232 and `ALPHA_FLOOR = 24`, so a pixel at 243 counts as ink while
   a pixel at 244 does not: one 0.8%-below-white pixel decides the whole sheet.
4. **The parts match the new colour clause.** Two black crescent kama with a bright blue-white inner edge, a hooked
   rear spur on each, a faint blue floral engraving on each upper flat, a short lilac cord grip over a dark core that
   does not glow, a spiked star end weight with a small blue light in its centre and a blue tassel at each end, dark
   interlocking links between the grips. No violet glow anywhere, no red, no gold, no figure, no second weapon.
5. **One composition note, not a defect.** The chain is what joins the pair and it also carries the right-hand star
   weight, so that end weight reads as threaded on the chain beyond the grip rather than set on the butt. It is
   attached and inside the frame; whether the end weight belongs on the butt is a reading of the reference, not a
   measurement.

**The refusal is a one-pixel floor artefact, not a clipped sheet.** The drawn weapon is 30 px from the left edge and
43 px from the right at its closest. I am not clamping the pixel, narrowing the ramp or re-drawing for it: the floor
belongs to foundation, and a re-draw would be spending a sheet on the hope that the compression noise lands
elsewhere, which is exactly what this lane has been punished for twice today.

**Foundation's ruling of 2026-12-09, 4:29 pm, and the delivery it produced.** The fix is the definition of the
subject, not the threshold: the fit takes the box from the subject's own connected component, defines clipping
against that component, and keeps one guard, a refusal when the largest component holds under 90 percent of the
sheet's ink. Applied here the component box is x 30-1876, y 246-1123, which is the drawn ink box this read measured,
and the sheet delivers:

| | |
|---|---|
| raw | `NERO/raws/twinblade/MASTER/paste_248ea815/01_raw_rgba.png` (1920x1280, subject component box x 30-1876, y 246-1123, aspect 2.1036) |
| canvas | 1024 x 512, aspect 2.0000, long edge 1024 px, the first wide canvas in this pipeline |
| scale | 0.528424 |
| margins | 24 / 24 / 24 / 24 px left, right, top, bottom |
| subject | 976 x 464 px, 90.6 percent of the canvas height |
| components | 7 on the raw: the weapon 479,174 px (99.9987 percent of 479,180 ink px), and 6 debris components totalling 6 px, 5 of them inside the subject box. The prepped frame carries 1 component: the single-pixel specks do not survive the resize |
| raw edge gaps | 30 left, 43 right, 246 top, 156 bottom, so the raw is clear of the 24 px floor and is not tight |
| delivered | `NERO/weapons/twinblade/master_twinblade.png` sha256 f3ce6770b76d828e, fit record `master_twinblade.fit.json` |

Gate, on the prepped frame and not on the raw: PASS, margins 24/24/24/24 clear of the 8 px floor, figure 134,135 px
at 25.6 percent of the canvas, subject box height 464 px at 90.6 percent of the canvas height. The one-pixel refusal
that produced the fix is recorded with it: x = 0, y = 951, smallest channel 243, a 1 px component on column 0, and
the weapon 30 px away from it.

## Region read: void_spear weapon master draw 1, a single tall object with no side to declare

Raw `NERO/raws/void_spear/MASTER/paste_594ed3e8/01_raw.webp`, served 1600x1600, 145,260 bytes, sha256
`bf0eeaa5b02e7f20bbec07d51137f9c536f0fbfb8fa5fbf71ebf367b4bc06ca5`. Prompt
`NERO/prompts/masters/master_void_spear.txt`, 2481 characters raw and 2473 flattened, sha1 `594ed3e8`, read back
identical with an in-page SHA-1 match before one click, page
`https://www.meta.ai/prompt/5063c834-90d5-4264-b89c-37ce50c9cdd9`. The prompt carries no handedness sentence, which
is the declaration for this family and not a gap: the blade is a closed spire symmetric about its own axis, `BLADE_SIDE`
has no void_spear entry, and `handedness_clause` returns empty for it by design.

1. **One object, one component.** 51 components under the 245 ink rule; the subject is one component of 212,710 px with
   a box of x 519-1082, y 15-1586, so the blade, the collar, both ravens, the haft, the vine, the blooms and the ferrule
   are a single connected thing. The other 50 are 4 px or smaller, anti-aliasing flecks on the white ground. Under
   prep's own ink rule the subject is 211,401 px, 99.9976% of all ink, with five other components totalling 5 px.
2. **Frame class TIGHT.** Margins 519 left, 517 right, 15 top, 13 bottom; the 15 px at the top is the blade's tip and
   the 13 px at the bottom is the ferrule's lowest spike. Nothing is cut. Subject 564 by 1572 px, aspect 0.359.
3. **Prep runs clean on this one.** `prep_weapon_master` reports "tight, not clipped: the weapon's box comes within 13 px
   of an edge", then delivers a 398 by 1024 canvas, aspect 0.3887, subject 350 by 976 px at 24,24, margins 24 on all
   four sides, scale 0.62087. The prepped frame is kept beside the raw as `prepped_void_spear.png` with its `.fit.json`
   and was not written into the family slot: the existing `master_void_spear.png` is restored byte-identical to its
   commit (sha256 `87b4e2df9d03ecbcdd94fe647369916e54aec27314d0633eff25c4958eb65c0c`) and gating it is foundation's step.
4. **The parts, and the counts that are not all right.** Present: a long narrow closed spire blade in pale lavender-pink
   with a long diamond window filled with red-pink lightning-crack lines, small nicks on the upper left edge, uneven and
   never a saw edge, two short pointed flares at the blade base; a dark violet openwork filigree collar with a glowing
   pink-red keyhole core and one curved claw hook at each lower side; two ravens perched on the collar, one each side,
   facing inward with wings raised and spread; a thin straight mauve haft with an ornate silver ring sleeve at its top; a
   thorned vine spiralling the whole way down; a small ornate spiked ferrule low on the haft; a violet-pink flame coil of
   two or three loops round the lower third.
   **One count is short: four lotus blooms, not five.** The block asks for five, three close together near the top, one in
   the middle and one low. This draw has two near the top (one either side of the haft), one at the middle and one low,
   which is four, and the low one sits above the flame rather than beside the ferrule. Recorded as a count difference for
   the close, not as a redraw reason on its own.
5. **No side claim, and none is available.** Nothing in the drawing is mirrored or off-axis about the weapon's own axis:
   the blade, the window, the collar, the ring sleeve and the ferrule are all centred on the haft, and the two ravens are
   placed one each side. That is what makes the family's absent side clause honest rather than unmeasured.

## Region read: shadow_blade weapon master draw 1

Raw `NERO/raws/shadow_blade/MASTER/paste_65958a93/01_raw.webp`, served 1600x1600, 147,804 bytes, sha256
`2ead1c96b07e7c3d02fb14447f77677d0ddb3254b430f60b963cc4810e8f80c3`. Prompt
`NERO/prompts/masters/master_shadow_blade.txt` at 2097 characters raw and 2089 flattened, sha1 `65958a93`, the version
with "mirror-identical pair of crests" in place of "symmetric", read back identical with an in-page SHA-1 match before
one click, page `https://www.meta.ai/prompt/6c26cee9-ee1b-4c15-8f95-ff1686e51367`. No side clause, by design: the
blade mirrors onto itself at 0.969.

1. **One object.** 19 components; the subject is one of 253,479 px with a box of x 540-1059, y 23-1578. The other 18
   are 4 px or smaller. Prep's own rule: subject 253,189 px, 99.9976% of all ink, four other components totalling 6 px.
2. **Frame class TIGHT.** Margins 540 left, 540 right, 23 top, 21 bottom; subject 520 by 1556, aspect 0.334. Prep
   delivers 374 by 1024, aspect 0.3652, subject 326 by 976 at 24,24, margins 24 on all four sides, scale 0.62725. The
   prepped frame is kept beside the raw as `prepped_shadow_blade.png`; the family slot was restored byte-identical to
   its commit (sha256 `4af7c0220250b36a900c2bfe484c017e764eeaff8514a1febc0c69930528f08e`).
3. **The parts are present.** One broad straight greatsword with no teeth; charcoal-violet and black steel with a black
   central fuller and glowing red fissures through the blade; a broad shield-shaped openwork guard with side wings,
   pierced voids of irregular size, and a red cross-shaped burst at its centre; two long horns curving up and inward
   with a dense crest of shorter curved spikes between them, of clearly varying length and uneven spacing; a long
   slender near-black textured hilt rod ending in a small spiked finial. No pair of blades, no second object.
4. **One orientation difference from the reference, and it is a decision rather than a defect.** `w_shadow_blade.jpg`
   draws its three tiers **point down**: hilt rod at the top, blade below it, which is why the block says the hilt rod
   rises "from the top of the guard". This draw is blade up and hilt down, the way the doom_axe, soul_reaper and
   void_spear masters are all composed. So the sheet is consistent with the library and inverted against its own
   reference sheet. The block's wording is correct for the reference and reads backwards for this master; whether the
   library wants weapon-up or reference-up is a convention call, not a drawing fault.

> **Convention call, 2026-12-09.** Main took the orientation question in point 4: blade up, hilt down, like the other
> four masters, because the library is a set of assets that sit on a figure and one member inverted against its own
> reference is the worse outcome. The master stands as drawn. The block's hilt sentence was rewritten to describe this
> master and to note that the reference sheet is point down.

## Region read: twinblade weapon master draw 3, the short slack chain

Raw `NERO/raws/twinblade/MASTER/paste_c0cf7bb7/01_raw.webp`, served 1920x1280, 197,080 bytes, sha256
`4020cfd36d0767d1fff3ff47ea411f1d396bdde8836bdecb769e150ec3c0606c`. Prompt
`NERO/prompts/masters/master_twinblade.txt` at 2146 characters raw and 2138 flattened, sha1 `c0cf7bb7`, the version
that carries the chain-length proportion, read back identical with an in-page SHA-1 match before one click, page
`https://www.meta.ai/prompt/8d7c3371-9daa-4ad0-962a-b935433c7f42`. This sheet supersedes `paste_248ea815`, which was
replaced at the user's note that its chain was too long.

1. **The change the clause asked for landed.** The two blades are close together with the chain falling in a slack U
   between them, where the rejected sheet had them held apart with the chain taut across the gap. The frame followed:
   1024 by 789 at prep, aspect 1.2978, against the rejected sheet's 1024 by 512 and aspect 2.0, so the canvas is back
   toward the shape the other masters have.
2. **Connectivity holds.** 625 components, and one of them is 378,230 px with a box of x 213-1692, y 100-1223, holding
   both blades, both grips, both star weights, both tassels and the whole chain. Prep's own rule: subject 376,113 px,
   99.8946% of all ink, with 254 other components totalling 397 px. That is more speckle than the rejected sheet's 30
   components, and prep passes it.
3. **Frame class TIGHT.** Subject box x 213-1692, y 100-1223, so the drawn weapon is 213 px from the left edge, 227
   from the right, 100 from the top and 57 from the bottom. Prep delivers 1024 by 789, margins 24 on all four sides,
   subject 976 by 741, scale 0.65946.
4. **Two things for the close.** First, the blades now **overlap**: the left blade's tip crosses in front of the right
   blade's body, so the gap between the two blade boxes is about zero and the pair reads as interlocked rather than
   near. That is the far side of the correction and it is a judgement about the picture, not a measurement failure.
   Second, the grip cord reads **pale blue-grey, not lilac**: mean RGB (99,124,145) over the left grip region and
   (99,123,143) over the right, blue-dominant, where lilac is red and blue high with green lower. The clause asks for
   lilac cord over a dark core and the draw did not deliver that colour.
5. **Everything else is in place.** Two black crescent kama with a bright blue-white inner edge, a hooked rear spur on
   each, a faint blue floral engraving on each upper flat, a spiked star end weight with a small blue light and a blue
   tassel at each end, and dark interlocking links running from grip to grip. No violet glow, no red, no gold, no
   figure, no second weapon, no stray piece off the object.

## Region read: war_hammer weapon master draw 1

Raw `NERO/raws/war_hammer/MASTER/paste_e9ce87b4/01_raw.webp`, served 1600x1600, 129,460 bytes, sha256
`d23d291e84d98c5168601f6b05b237f46af32436bc4d3225ba663e2c0c62483a`. Prompt
`NERO/prompts/masters/master_war_hammer.txt` at 2281 characters raw and 2273 flattened, sha1 `e9ce87b4`, read back
identical with an in-page SHA-1 match before one click, page `https://www.meta.ai/prompt/c3300ec1-41c0-4e92-ace9-9f90530be750`.
No side clause, by design: `BLADE_SIDE` carries no war_hammer entry, because the head is symmetric about the body's own
axis and a mirrored drawing of it is the same drawing.

1. **One object.** Subject component 268,610 px, 99.9993 % of 268,612 ink px, box x 561-1038, y 16-1585; the other
   two components total 2 px. No second weapon, no loose piece, and none of the reference sheet's flying red
   splinters, which are effect and not weapon.
2. **Frame class TIGHT.** Margins 561 left, 561 right, 16 top, 14 bottom; subject 478 by 1570, aspect 0.304. Prep
   delivers 345 by 1024, aspect 0.33691, subject 297 by 976 at 24,24, margins 24 on all four sides, scale 0.621656.
   The prepped frame is kept beside the raw as `prepped_war_hammer.png`. war_hammer has no family slot yet
   (`NERO/weapons/war_hammer/` does not exist), so prep ran with `--out` and created none: there is nothing to
   restore, and no master is delivered from this lane.
3. **Every part in the block is present.** A stacked angular armoured cap carrying four spikes, one large pointing
   up, two small, one pointing outward at the lower end; a carved centre block of dark relief faces and filigree over
   a glowing red-orange panel, with one small spike on top; a large flat striking plate facing the viewer, the widest
   thing on the sheet at 479 px; two curved flanges standing behind it; a flared bell below it; then all seven haft
   elements in the block's order, the wide flared disc collar, the band with one red rectangular gem, a ring collar,
   one crimson cord-wrapped grip, a flared disc collar, a diamond-lattice shaft with thin red lines, a ring collar and
   faceted conical block, and a faceted pommel with small spikes and one large arrowhead point at the very end. No
   chains, no ribbons, no pendants, no figure, no gold. The one ornament that did not arrive is the flange notching:
   the flanges behind the plate are curved and segmented but their outer edges read smooth at 2x, where the block asks
   for a notched outer edge.
4. **The head is stacked along the haft instead of lying across it, and that is the structural difference.** The
   block's first sentence puts the head across the top of the haft in three zones, and `w_war_hammer.jpg` draws it
   that way: cap at one end, the centre block over the haft, the striking plate at the other end, so the head's long
   axis runs at right angles to the haft. This draw keeps the three zones and turns them into a vertical column, cap
   y 16-350, centre block y 350-500, plate y 650-800, with the haft leaving from under the plate. The head's own box
   is 784 tall by 479 wide, 1.64 tall per wide, where a head lying across its haft is wider than tall. The object
   still reads as a hammer and it passes the block's identity test as that test is written, but it reads as a tower
   mace rather than the reference's crosswise hammer, and the canvas is the narrowest in the set because of it:
   aspect 0.33691 against shadow_blade's 0.3652 and void_spear's 0.3887.
5. **The cone spike hangs under the plate, pointing down the haft.** The block and the read put it projecting from
   the end of the striking face. Here it sits on the axis below the bell at y 800-900 with its tip lit red: present,
   the right size and shape, and its direction follows from point 4, because with the head stacked the end of the
   face is the underside.
6. **Colour is right.** The panel's hot core is red-orange, mean RGB (231,62,53) and brightest (255,135,137); the cord
   wrap's red-dominant pixels average (122,69,65), a dark crimson and not the pale blue-grey the twinblade draw came
   back with; there are no violet pixels and no teal pixels anywhere on the sheet; 221 warm pixels pass a gold test on
   a first sweep and 219 of them sit inside the panel core at mean (250,116,82), which is the glow rather than gold.
7. **What the arrangement costs, and the one change that would test it.** A wording change and one more draw: state
   the arrangement geometrically in the block's first sentence instead of by the word "across", the head's long axis
   at right angles to the haft, the haft meeting the head at the centre block, the cap and the plate pointing to
   opposite sides and both of them horizontal. That is a wording change with the reference read as its reason rather
   than a fix, and the second sheet is a redraw rather than a repair, because nothing drawn here is wrong: the
   arrangement is the thing that differs. It is not drawn yet.

## Region read: war_hammer weapon master draw 2, the head across the haft

Raw `NERO/raws/war_hammer/MASTER/paste_ac123a23/01_raw.webp`, served 1600x1600, 221,790 bytes, sha256
`eb6f504ef0b21138ca6f58721df624f202a771e602cb294b26a25841c8e69915`. Prompt
`NERO/prompts/masters/master_war_hammer.txt` at 2699 characters raw and 2691 flattened, sha1 `ac123a23`, read back
identical with an in-page SHA-1 match before one click, page `https://www.meta.ai/prompt/c6fc888a-9530-4d7d-a949-0bf3eb52d679`.
This is the first sheet drawn after the arrangement sentence went into the block and the model, and after the generic
composition sentence stopped asking for "its flame", which this family does not have. Draw 1's prompt is kept as
`master_war_hammer_as_drawn.txt`.

1. **The arrangement landed.** The head now lies across the top of the haft: cap at the left end, centre block over the
   haft, striking plate at the right end, the cone spike projecting to the right from the end of the face. Measured, the
   head's own box is y 72-609 by x 214-1481, 538 tall by 1268 wide, 2.36 wide per tall, where draw 1's head was 784 tall
   by 479 wide and 1.64 tall per wide. The canvas followed: prep delivers 854 by 1024 at aspect 0.8340 against draw 1's
   345 by 1024 at 0.33691. That is the crosswise hammer the reference draws, and the tower-mace reading of draw 1 is
   gone.
2. **One object.** Subject component 485,468 px, 99.9990 % of 485,473 ink px, box x 214-1481, y 42-1577; the other five
   components total 5 px. No second weapon, no loose piece, no flying splinters.
3. **Frame class TIGHT.** Margins 214 left, 118 right, 42 top, 22 bottom; subject 1268 by 1536. Prep delivers 854 by
   1024, subject 806 by 976 at 24,24, margins 24 on all four sides, scale 0.63542. The prepped frame is kept beside the
   raw as `prepped_war_hammer.png`. war_hammer's family slot already holds a master, `master_war_hammer.png` sha256
   `67343831c3ca69ff2493079c8e0f55718d455b6d5e1deb4d481592ce107ede48`, drawn from
   `NERO/prompts/weapon_showcase/war_hammer_t1.txt`, and its own record says the construction, the ornament and the glow
   colour are all absent from it. That file was not touched: prep ran with `--out`, so nothing was written to the slot.
4. **The notching arrived.** The outer edge of the striking plate is cut into a row of about ten square notches: a
   column scan at x 1200 finds eleven white gaps between y 40 and 620, against draw 1's flanges reading smooth at 2x.
   The curved flange stands behind the plate as the C-shaped form hooking up and left of it.
5. **The one part of the head list that is not clearly separate: the second flared flange.** The block lists "a second
   flared flange below it". On this sheet the plate's lower lobe flares a little at its bottom edge and then ends; there
   is no second flange standing below the plate as a distinct element. Everything else in the head is present: four cap
   spikes with one large pointing up and out, two small on top and one outward at the lower end, the carved block of
   relief faces over the red-orange panel with one small spike on top, and the cone spike from the face.
6. **The haft is the block's seven elements in the block's order.** The wide flared disc collar at the head, the band
   with one red rectangular gem, a ring collar, the crimson cord wrap, a flared disc collar, the diamond-lattice shaft
   with thin red lines, a ring collar and faceted conical block, and the faceted pommel with small spikes and one large
   arrowhead point at the end. No chains, no ribbons, no pendants, no figure.
7. **Colour is right.** The panel's hot core is red-orange, mean RGB (237,70,44) over 9,681 pixels and brightest
   (255,139,137); the cord wrap's red-dominant pixels average (131,45,45), a deep crimson; no violet pixels and no teal
   pixels anywhere on the sheet; 850 warm pixels pass a gold test and their mean is (249,118,79), which is the glow and
   the rim lights rather than gold, the same false positive draw 1 produced.
8. **Identity.** The test as it now reads is satisfied: the head lies across the top of the haft, the cap at one end, the
   flat striking plate at the other, a red-glowing centre between them, and no stacked column above the plate.

## Region read: shadow_blade weapon master draw 2, the crown on the hilt side

Raw `NERO/raws/shadow_blade/MASTER/paste_b70be616/01_raw.webp`, served 1600x1600, 142,262 bytes, sha256
`9acb82f5a4654c2c23123eea1503b5e111671a58e62e16ac3fee0e02131e29ba`. Prompt
`NERO/prompts/masters/master_shadow_blade.txt` at 2338 characters raw and 2330 flattened, sha1 `b70be616`, pulled at
2,338 characters and confirmed before the paste, read back identical with an in-page SHA-1 match before one click, page
`https://www.meta.ai/prompt/5d9eb2b3-bd8b-4fc1-b760-f6b3fc0c6828`. Drawn on its own lease, after the war_hammer draw and
not sharing one with it.

1. **The crown fix landed.** The two long horns are on the guard's hilt side, sweeping down along the hilt rod and
   curving inward over it, with the dense crest of shorter curved spikes between them, and the rod passes between the
   two horns while the blade leaves the guard on the opposite side. Draw 1 had the crown on the blade side.
2. **One object.** Subject component 243,946 px, 99.9951 % of 243,958 ink px, box x 523-1075, y 39-1581; the other
   eleven components total 12 px. No second blade, no stray piece, no figure.
3. **Frame class TIGHT.** Margins 523 left, 524 right, 39 top, 18 bottom; subject 553 by 1543. Prep delivers 398 by
   1024, aspect 0.3887, subject 350 by 976 at 24,24, margins 24 on all four sides, scale 0.63253. The prepped frame is
   kept beside the raw as `prepped_shadow_blade.png`. The family slot holds the placed draw-1 master, sha256
   `1c0822b8fe5790ccb96a902520473ab3c0d036d05ee5b4a60cf832e2b2ffa029`, and was not touched: prep ran with `--out`.
4. **The blade has no point, and the prompt never asked for one.** The blade's top edge is a flat straight cut 118 px
   wide at y 38 and the blade widens to 144 px where it meets the guard at y 700, so there is no taper anywhere on it.
   Draw 1 tapered to 4 px of ink in its top row. The block's construction says "one long broad straight blade tapering
   to a fine point ... the fuller ending near the tip in a small diamond shape", and the model's finish text carries
   neither the taper nor the diamond: the generated prompt contains no "taper" at all. That is the prompt missing a part
   the block states, not the drawing failing a sentence it was given, and it is the reason this sheet is a candidate and
   not a master.
5. **The hilt rod runs longer than the block's proportion.** From the guard's underside at y 1040 to the finial's top at
   y 1440 is 400 px of the object's 1543, 0.26, against "about a fifth" in the block and 0.225 measured on the reference
   (155 px of 690 on stage 1).
6. **Everything else is in place.** A broad straight blade with no teeth, a black fuller channel with glowing red
   fissures through the body, a shield-shaped openwork guard with side wings and pierced voids of irregular size and
   shape, a red cross-shaped burst at the guard centre, and a small spiked finial at the rod's end. Colour: blade body
   mean RGB (57,28,31), fissures mean (191,50,45), no violet-light pixels and no teal pixels anywhere, and 50 warm pixels
   at (251,117,84) that are rim highlights rather than gold.
7. **Not drawn a third time.** The two draws this family is allowed without asking are used, and point 4 is a wording
   decision before it is a drawing one, so the third sheet waits on that.

## Region read: shadow_blade weapon master draw 3, the blade with a point

Raw `NERO/raws/shadow_blade/MASTER/paste_a7e5cf47/01_raw.webp`, served 1600x1600, 216,256 bytes, sha256
`7f0f2be79d614ef535035a924e94888ac056327c55b4126ad78f30675fc13d1d`. Prompt
`NERO/prompts/masters/master_shadow_blade.txt` at 2452 characters raw and 2444 flattened, sha1 `a7e5cf47`, the version
that carries the blade's point, the fuller's diamond and the rod at a quarter, read back identical with an in-page SHA-1
match before one click, page `https://www.meta.ai/prompt/391b0204-eec3-4f9b-8637-4eb442547dae`. Drawn on its own lease.

1. **The point landed, and so did the diamond.** The blade's tip is 2 px of ink in the prepped frame's first row, 8 px
   at row 29, 20 px at row 44 and 48 px at row 84, where draw 2's blade began as a flat 118 px edge and widened from
   there. At 2x a small diamond-shaped recess sits in the blade just below the point, which is the fuller's diamond the
   block asks for, and the black central fuller runs down from it with the red fissures through the body.
2. **The crown is still on the hilt side.** Two long horns sweep down along the rod and curve inward over it, the dense
   crest of shorter curved spikes sits between them, the rod passes between the two horns, and the blade leaves the
   guard on the opposite side. Same arrangement as draw 2, which is what the block now states.
3. **One object.** Subject component 240,202 px, 95.6854 % of 251,033 ink px, box x 564-1041, y 16-1597; 409 other
   components total 10,831 px, 3,937 of them inside the subject box. That is far more speckle than draw 1's 18
   components at 4 px or draw 2's 11 at 12 px, and it comes from the ground, see point 6. Prep passes it, and the
   delivered frame carries none of it: measured on the prepped frame, there are 0 pixels above alpha 24 outside the
   subject box.
4. **Frame class TIGHT.** Margins 564 left, 558 right, 16 top, 2 bottom; subject 478 by 1582. Prep delivers 343 by
   1024, aspect 0.3350, subject 295 by 975 at 24,24, margins 24/24/24/25, scale 0.61694. The prepped frame is kept
   beside the raw as `prepped_shadow_blade.png`. The family slot was not touched: prep ran with `--out`.
5. **The rod proportion did not move.** The bare rod below the crest runs 130 px of the object's 975, 0.13, and the rod
   plus the finial 193 px, 0.19. Draw 2 read 0.09 and 0.18 by the same two measures. The block now asks for a quarter
   for the rod alone, the reference measures 0.225, and the drawing stayed where it was: the number changed and the
   sheet did not follow it. Stated as a deviation rather than drawn again, because a third draw was the blade's.
6. **The ground is not pure white for the first time in this family.** The corners read (248,248,248) with a faint
   texture across the sheet, where draws 1 and 2 came back on white. It keyed cleanly and left nothing in the delivered
   frame, but it is the reason the raw carries 409 debris components, and a fourth sheet would want the white back.
7. **Everything else is in place.** A broad straight blade with no teeth, a shield-shaped openwork guard with side wings
   and pierced voids of irregular size and shape, the red cross-shaped burst at the guard centre, and a small spiked
   finial at the rod's end. Colour: blade body mean RGB (67,42,52), fissures mean (190,44,46), guard wings (97,95,100)
   which is the violet-grey the block asks for, 1 violet-light pixel, no teal pixels, and 5 warm pixels at (238,115,85)
   that are rim highlights rather than gold.

## Region read: twin_fangs weapon master draw 1, the parts landed and the pair did not

Raw `NERO/raws/twin_fangs/MASTER/paste_058b5702/01_raw.webp`, served 1600x1600, 317,054 bytes, sha256
`6e6452a2719aef6fc2494e7d268c88f5f7e5450748a93f84b0da1c363622c9d1`. Prompt `NERO/prompts/masters/master_twin_fangs.txt`
at 2168 characters raw and 2160 as pasted, sha1 `058b5702`, read back identical with an in-page SHA-1 match before one
click, page `https://www.meta.ai/prompt/9b1b5673-b229-4558-9416-28cdb53247bf`.

1. **The three restored parts are all on the sheet.** Each blade narrows to a sharp point at its end away from the
   handle, small flame tongues stand off the edges and off the points, and the beast head carries a small fan crest above
   its eyes. The pass that took the point and the tongues from the construction quote, and the upstream repair that took
   the crest, are both visible in the drawing rather than only in the prompt.
2. **The rest of the block is there too.** A round gold boss at each blade base holding one large swirled blue cabochon,
   a flared gold guard curl and one small gold spur, gold scroll engraving on the blade base, crescent-curved gold
   filigree handles, and blue enamel inlays of clearly varying size and shape: 21 blue blobs of 40 px or more, the two
   cabochons at 5,382 and 5,143 px and the rest running 936 down to 237, which is an irregular scatter and not a row.
   Colour is warm throughout: 137,569 gold px, 95,357 orange flame px, 0 strict violet and 654 px of pale cyan in the
   flame cores. No gold fracture veins, no dark steel, no third blade, no cord grips.
3. **The pair is one object, and that is the defect.** The two crescent handles meet at a single gold beast head at the
   bottom, so the sheet is one symmetrical double-bladed ornament. The block asks for "the same dagger twice with the
   second turned half a way round", and its identity test reads "one pointing up and one down"; here both blades point up,
   the left tip at y 29 and the right at y 22, and there is one beast head where each handle should end in its own. Mirror
   IoU about the vertical axis is 0.675 with ink split 242,445 left against 246,042 right, so the pair is a left-right
   mirror, which the block's forbidden list names outright.
4. **Why the model did that, and it is the same class as the flame.** The finish text says two daggers and the
   composition says "The sheet is the weapon by itself: one object", and the canvas sentence says "no second weapon, no
   duplicate head". For a two-dagger family those two generic sentences instruct against the second dagger and against its
   head, and they are nearer the end of the prompt than the finish text. Five of the eight families are one object, so the
   sentence is true of them and false of this one, which is exactly the shape of the "and its flame" bug.
5. **A consequence for the fix that has to be decided before the next draw.** Prep refuses a sheet whose largest
   component holds under 90 % of its ink, and this sheet passes at 99.3024 % only because the daggers are fused. Two
   separate daggers as the reference has them would come back as two components of roughly half the ink each and be
   refused as fragmented. So a fix that un-fuses the pair needs either a two-object rule in prep for this family or a
   drawing where the daggers touch.
6. **Frame class TIGHT.** Gaps 315 left, 21 top, 338 right, 41 bottom; subject component 517,848 px of 521,486 ink px,
   230 other components at 3,638 px with 3,637 inside the subject box. Prep delivers 649 by 1024, aspect 0.6338, subject
   601 by 976 at 24,24, margins 24 on every side, scale 0.63459. The prepped frame is kept beside the raw as
   `prepped_twin_fangs.png`; the family slot was not touched.
7. **Verdict, as a recommendation.** Do not take this as the master. Every part the block names is on it, and it is the
   best-built sheet this lane has had, but it is the wrong object: one fused mirror-symmetric ornament where the family is
   two daggers with one turned half a way round. The next move is a two-object composition sentence, not a redraw of the
   same prompt, because the prompt as written asks for what came back.

## Region read: twin_fangs weapon master draw 2, the pair is right and a cast shadow is not

Raw `NERO/raws/twin_fangs/MASTER/paste_f68a3ac0/01_raw.webp`, served 1600x1600, 163,140 bytes, sha256
`c77c22569cda4ea6fe24df6a513a9e49c8fd19c5262a114baf160bd3c056680c`. Prompt
`NERO/prompts/masters/master_twin_fangs.txt` at 2468 characters raw and 2460 as pasted, sha1 `f68a3ac0`, read back
identical with an in-page SHA-1 match before one click, page `https://www.meta.ai/prompt/ded5b256-5391-409b-9470-e0c653db0d38`.

1. **The pair is right, which is the thing draw 1 got wrong.** Two daggers standing clear of each other, one pointing up
   and the other turned half a way round so it points down, each ending in its own gold bird head at its own handle end:
   a crest and one blue eye on each, and no head shared where they meet. The composition and canvas sentences rewritten
   for a two-object family are what changed, and the drawing followed them.
2. **The parts survived the change.** A point on each blade, small flame tongues off the edges and the points, a gold boss
   with one large swirled blue cabochon at each blade base, a flared guard curl and one small spur, scroll engraving, blue
   enamel inlays of varying size, and the orange flame band along both edges. Colour: 37,749 gold px, 12,068 blue px,
   12,926 orange px, 0 strict violet, 515 px of pale cyan in the flame cores, and no dark steel anywhere.
3. **A cast shadow is the defect.** The sheet has a soft grey shadow under the lower dagger, and under prep's ink rule
   (min channel ramped from 245) it is ink: it bridges the two daggers into one component that spans y 10 to 1599, and it
   runs off the last row of the raw. Measured on solid ink alone (min channel under 180) the pair separates cleanly into
   88,182 and 82,590 px. So the objects are whole and the pair is two, and what prep refuses on is the shadow.
4. **The weapon itself is inside the frame.** The lower blade's dark ink ends at y 1563 and its flame at y 1565, leaving 35
   px of clear white to the bottom edge. Rows 1590 to 1599 carry only a 25 to 30 px wide grey at RGB (234,232,231), which
   is the shadow and not the weapon. The point is not clipped; the shadow is.
5. **One flame tongue is drawn detached.** A 890 px piece of flame sits free of the lower dagger at x 372-455, y
   1464-1499, inside the weapon's box. Under the new speck floor it is below the refusal size, and it is the kind of
   piece the canvas sentence's "no stray piece anywhere off the objects" is aimed at.
6. **Prep refuses this sheet, on the shadow twice over.** With the two-object rule in place the fit reads the shadow
   as part of the object, so the two daggers arrive as one component of 277,696 px with a 2,144 px speck beside it, and
   it stops with "the smallest of the 2 largest things on this one is 2,144 px (0.47 % of the sheet's ink), under the
   5 % floor for an object". The same component also reaches the last row of the 1600x1600 raw, which the clip check
   would refuse on its own. Both refusals are the shadow, and the answer to them is a composition sentence or another
   draw, not a loosened gate: the sheet asked for a clean white studio ground and came back with a cast shadow.
7. **Verdict, as a recommendation.** The pair, the heads, the crests, the points and the tongues are all correct, and this
   is the sheet the family needs except for the shadow. A third draw with the ground stated as no shadow, no cast shadow,
   no ground contact shadow, and no drop shadow under either object should deliver it. That needs main's word: this family
   has now used its two draws.

## Region read: twin_fangs weapon master draw 3, the pair and the ground

Raw `NERO/raws/twin_fangs/MASTER/paste_7fddacc8/01_raw.webp`, served 1600x1600, 265,506 bytes, sha256
`a99450e2ace9f47e2fe72b79c494d92edf32cc7bf197ed36e4c57a180537e1a6`. Prompt
`NERO/prompts/masters/master_twin_fangs.txt` at 2713 characters raw and 2704 as pasted, sha1 `7fddacc8`, read back
identical with an in-page SHA-1 match before one click, page `https://www.meta.ai/prompt/cd4d10a6-713e-44bb-95c6-0d6de9ad5534`.

1. **Two daggers, and the second is turned half a way round.** Components of 303,761 and 303,758 px: the same dagger twice,
   three pixels apart in size. Measured on the silhouette, the 180-degree rotation overlaps at IoU 0.982 and the mirror at
   0.484, so this is one dagger turned half a way round rather than a mirrored pair, which is what the block asks for and
   what its forbidden list names.
2. **Each dagger has its own bird head at its own handle end.** The lower dagger's head is at the bottom of its handle
   facing left, the upper dagger's at the top facing right; both carry a feathered crest and one blue eye, and no head is
   shared where the two stand near each other.
3. **The ground is clean.** The cast shadow that stopped draw 2 is gone: the sheet carries 10 other components totalling
   37 px, against 537 components and 16,187 px on draw 2. Prep passes at 2 objects, 607,519 px, 99.9939 % of 607,556 ink
   px, box x 279-1321 y 37-1562, gaps of 279, 37, 279, 37, so the sheet is neither clipped nor tight. Fit: 715 by 1024,
   aspect 0.69824, subject 667 by 976 at 24,24, margins 24 on every side, scale 0.639581.
4. **The tongues are continuous.** The detached 890 px tongue of draw 2 is not repeated: the largest thing on this sheet
   that is not one of the daggers is a few pixels.
5. **Points on both blades.** The upper dagger's blade is 4 px wide in its top row, the lower dagger's 2 px in its bottom
   row, and each narrows from there to the point.
6. **Colour.** 188,624 gold px, 24,337 blue px, 117,788 orange flame px, 0 strict violet, 1,265 px of pale cyan in the
   flame cores. Blade interiors sampled across both blades read pale: (255,236,216), (253,218,164), (251,243,223),
   (252,174,77). The 15,663 px below a maximum channel of 70 have a mean of (43,18,9), which is deep amber shadow inside
   the flame and not dark steel; there is no grey metal anywhere on the sheet and no gold fracture veining.
7. **Verdict, as a recommendation.** This is the master. It carries every part the block names, the pair arrangement is
   measured rather than described, and the two defects that cost draws 1 and 2 are both gone. The prepped frame is kept
   beside the raw as `prepped_twin_fangs.png`; the family slot was not touched.

## Region read: NERO Base Form character sheet, draw 1, the first NERO character art

Raw: `NERO/raws/forms/base/paste_1cd86986/01_raw.webp`, served 1600x1600, 229992 bytes, sha256
`496cbcb4347581b63430addded3aa3ef12238a52d5910a340eecf8278dd8797f`. Prompt `NERO/prompts/forms/base.txt` from
`NERO/tools/build_prompts.py`, 4601 characters, sha1 `797ed6e2`; as pasted, whitespace flattened, 4593 characters,
sha1 `1cd86986`, composer read back identical, one paste and one send on a fresh page, page
`https://www.meta.ai/prompt/eb2dd7c6-3895-49ce-bb64-e7636db61c59`. The request returned two images: this sheet and
`02_breakdown.webp`, 1920x1280, 230362 bytes, sha256 `b5de3727a5703cf55a3ed53debc4f2989e69f1fcf91f0bf23cb75c4aa4dc5153`.

The send landed on the second config tried, because the first was signed out: there the reply was that image
generation is available after logging in, and no image came back. No pixel was clamped, no gate was changed and no
prompt text was edited.

1. **One subject, one speck.** The keyed sheet has 2 ink components: the figure with its blade holds 603,405 px,
   100.0% of the ink, and the second component is 2 px. Measured with `frameops.key_light` (205 to 242 ramp) at
   alpha > 24, the same measure that reproduces the twin_fangs draw 3 fit record to within 1 px: it puts that raw's
   box at 315,21,1260,1556 against the recorded 315,21,1261,1558.
2. **The margins, and the one under the floor.** Subject box x 145 to 1319, y 7 to 1586: margins left 145, right
   280, top 7, bottom 13. Nothing touches or crosses an edge, so this is tight and not clipped, but the top margin
   is 7 px against the 8 px floor, and the floor does not move. There is no form prep: `prep_weapon_master` reads its
   object count from the weapon family table and its gates are weapon gates, so the frame is left as drawn rather
   than fitted by a tool that would be measuring the wrong kind of sheet.
3. **A ground line is drawn under the feet.** A continuous dark line (max channel below 200) runs from x 356 to
   x 1303 in rows 1555 to 1575, unbroken across 948 columns, under both boots, and its fade is the rightmost ink on
   the sheet. The studio clause says no floor and no horizon, so this is a defect on the sheet, and it is the
   prompt's own doing: the pose sentence asks for "feet on the ground line" and the studio clause forbids the line
   that sentence asks for. The drawn frames carry no such line.
4. **The build screen fails three of four rows, and that does not separate this sheet from accepted art.**
   `character_drift.py --frame war_hammer:01_raw_rgba.png` gives head_width 0.166 against 0.134 (+23.9%),
   head_height 0.198 against 0.175 (+13.1%), waist_span 0.132 against 0.189 (-30.2%), leg_length 0.600 against
   0.578 (+3.8%). The mask was the figure and its weapon, because the weapon finder refused with a TypeError, so the
   blade hanging beside the legs is inside every row this reads; and the accepted masters fail the same screen
   (shadow_blade 3 rows, doom_axe 2, twin_fangs 3). It is a screen that says look at the head, not a verdict.
5. **The identity list, read at full size.** Bare head with the face in deep shadow and no readable features: holds.
   Spiky black hair with a violet underlayer along the fringe and the outer spikes, reading as spikes and not as a
   cap: holds. High dark collar with a red inner lining on the viewer-left and a violet one on the viewer-right:
   holds. Matte black plate with thin gold fracture lines webbing the chest, the pauldrons and the greaves: holds,
   and 0 gold-like pixels in the blade box x 150 to 420, y 700 to 1000, so the gold stays on the armour. Ragged
   waist wrap over a torn skirt whose tears read as tears: holds. Black plated gauntlets with segmented fingers and
   no bare skin: holds. Red rim light on the viewer-left and violet on the viewer-right and no other light: holds,
   and the grey clusters on the sheet are that ramp, the largest reading red at (217,51,55). Long straight blade
   with a red edge, held in the hand at the viewer-left and pointing down-left: holds, no gold on it. No energy
   beyond the rim light: holds.
6. **The one identity question this sheet raises.** The viewer-right pauldron is the larger of the two and carries
   four long spikes; the viewer-left one carries four shorter ones. In a front view the viewer-right shoulder is the
   character's left, and the block says the right shoulder carries the larger pauldron. On the drawn frames the
   four-spike pauldron is the one on the viewer-left when the figure faces right. Whether the frames put the larger
   pauldron on the character's right or left is not settled here: the handedness instrument tests the weapon's
   declared side, not a pauldron, and I did not run it on a sheet it does not describe.
7. **The breakdown sheet carries the wrong weapon.** Eleven pieces, no text: the chest and collar plate with the red
   and violet collar lining, the head in shadow, the hair mass with its violet underlayer, the layered chest plate,
   a pair of pauldrons with four spikes each, a pair of arms, the ragged waist wrap, the torn skirt, a pair of legs,
   a pair of shins, and the weapon. The weapon is drawn as a war hammer, not the long straight blade with a red edge
   that the base form carries and that the first image of the same request draws. The model said so itself in its
   reply and offered to regenerate the breakdown alone with the blade corrected. Every other piece on the breakdown
   matches the layers the sheet itself draws.
8. **Verdict, as a recommendation.** The sheet is the character: every clause of the identity lock holds on it at
   full size, and it reads as the figure in the drawn frames rather than as a new one. Against it are a drawn ground
   line the studio clause forbids and a top margin of 7 px. The line is prompt-shaped and the fix belongs in the
   prompt builder; the margin is a composition fact a second draw can land differently. So: not to be placed as the
   canonical base form yet, one more draw once the ground-line phrase is settled, and the breakdown sheet's weapon
   redrawn on its own. The raw and the breakdown are kept as drawn; no prepped frame exists for a form sheet.

## Region read: NERO Base Form character sheet, draw 3, the empty hands and no line, with the fan wider

Raw: `NERO/raws/forms/base/paste_2f194772/01_raw.webp`, served 1600x1600, 245942 bytes, sha256
`c6eab11f75acf17a82c469796cbf6c82b420a20de323fcde802e13873cb046ed`. Prompt `NERO/prompts/forms/base.txt` from
`NERO/tools/build_prompts.py` at `e883f678` ("No prompt asks for a surface, the form hand is a parameter"), file
sha1 `b52a5ecc`, 4920 characters; as pasted, whitespace flattened, 4912 characters, sha1 `2f194772`, composer read
back identical, one paste and one send on a fresh page, page
`https://www.meta.ai/prompt/f3f7a086-4ed7-464c-a5c7-c574528645b8`.

Draw 2 was taken on the pre-`e883f678` builder, which still carried "feet on the ground line"; it came back with
empty hands and no line at all, and it was discarded rather than read because the pose sentence it was drawn from
had already been replaced.

1. **The three things asked for.** Both hands are empty and plated, with no bare skin and no weapon anywhere in the
   frame. No ground line: no continuous dark run of 100 columns or more within 25 rows of the lowest ink, where
   draw 1 had one 812 columns long. Margins left 151, right 34, top 7, bottom 37: nothing touches an edge, but the
   top margin is 7 px again, the same as draw 1, so the room asked for on top did not arrive. The builder asks for
   nothing but a whole subject inside the frame, on the recorded ruling that clipping is the only failure and a
   tight draw is rescaled, so the margin was never going to be asked for in the prompt.
2. **The fan is wider than the drawing that was approved.** The widest row in the top 30 percent of the figure is
   889 px against draw 1's 761 px, 0.572 of body height against 0.482: the pauldron spikes read as a wing of long
   blades fanning out on both sides rather than four long spikes along each outer edge with the outermost pointing
   away from the body. The lock's count is still four per pauldron on the closer read, but the length and the fan
   are not what the sheet the user approved by eye carries.
3. **The fracture lines are hotter than the approved sheet.** The web now reads yellow-white at the crossings and
   orange along the runs, where draw 1 read thin gold. The builder changed that sentence between the two draws
   ("gold fracture lines running gold to orange"), so this is the builder's change landing, not the draw's.
4. **The rim sides are mirrored against draw 1.** Violet 12,396 px left and 2,627 right; red 3,584 left and 13,756
   right. Draw 1 measured red 9,582 left and violet 9,099 right, which is the side the drawn frames carry. Two
   draws of the same form have now put the near-side red on opposite sides, so "red near, violet far" is ambiguous
   on a front-facing figure and the two draws split on it.
5. **One fragment above the speck floor.** 89 ink components, the figure holding 99.78 percent; the next four are
   285, 188, 87 and 69 px. The 285 px piece is above the 200 px floor the gate uses, and its position was not read
   against the object box because a form sheet has no object box and no prep.
6. **The build screen.** head_width 0.186 against 0.134 (+38.8%), head_height 0.222 against 0.175 (+26.9%),
   waist_span 0.065 against 0.189 (-65.6%), leg_length 0.601 against 0.578 (+4.0%). The waist row is not usable
   here: 0.065 of a 1552 px body is 101 px, narrower than one thigh, so the row landed on something that is not the
   waist. Read the head rows as the screen and the waist row as no reading at all.
7. **Verdict, as a recommendation.** This sheet answers the three asks except the top margin, and it is not the
   drawing that was approved by eye: the fan is wider, the lines are hotter and the rim is mirrored. It is the same
   character and it is placeable as a reference, but placing it fixes those three things for every frame built from
   it. My recommendation is a fourth draw with the spike length stated in the block rather than another edit to the
   prompt, and that the rim side be stated as a side rather than as near and far, since two consecutive draws split
   on it. The parent owns the close and the placement; the raw is kept as drawn and no family slot was written.

## Region read: NERO Base Form profile sheet, draw 1, the rig requirements and the two things that broke

Raw: `NERO/raws/forms/base_side/paste_992c7a28/01_raw.webp`, served 1600x1600, 136982 bytes, sha256
`bbe70619010634c2dce437071efafb7858e7a01da683e6eca93a30a23ee3ad31`. Prompt `NERO/prompts/forms/base_side.txt`
from `NERO/tools/build_prompts.py` at `b8e94cf5` (side_variant flag on the base form), file sha1 `42cf88f7`;
as pasted, whitespace flattened, 7515 characters, sha1 `992c7a28`, composer read back identical, one paste and one
send on a fresh page, page `https://www.meta.ai/prompt/24ae4269-3237-43fc-b180-d8347d0518c4`. The request returned
two 1600x1600 images; the sheet is read here and the breakdown was not captured.

1. **Fit and one subject.** Margins left 507, right 534, top 19, bottom 20, so nothing touches an edge and the top
   margin is 19 px against draw 1's 7. Ten ink components, the figure holding 100.0 percent, the next five at 5, 2,
   1, 1 and 1 px.
2. **No ground line, and the one dark run is a boot.** The only continuous dark run of 100 columns or more within
   25 rows of the lowest ink is 205 columns wide, from x 746 to x 950, which is the near boot's own sole. Draw 1's
   ground line was 812 columns and reached past both boots. No line, no floor, no shadow.
3. **No baked rim.** The edges carry no glowing rim on either side. 1,437 red pixels sit inside the collar lining at
   the back, which the prompt asks for, and no rim colour appears along the figure's outer edge. The rim sentence
   was obeyed.
4. **The rig requirements that hold.** Both legs drawn in full with both shins visible and the feet flat and level;
   the far arm and the far leg complete and offset, both readable; the near arm hanging clear of the torso; the
   armour in overlapping segments with the thigh plate over the knee plate and the boot over the shin; the near
   pauldron on the shoulder with the upper arm visible below it; the skirt as separate free strips with visible top
   edges and air between them, not painted onto the thighs.
5. **The hair is the failure that matters.** The crown reads as one smooth cap with four tufts hanging behind it.
   The tufts are separate and have a gap to the shoulder, so the "never one welded mass" half of the sentence was
   obeyed, but the cap broke "reading as spikes in silhouette and never as a smooth cap", which the front sheet
   holds. The likely cause is in the rig list: "the hair as three or four separate hanging tufts, each with its own
   complete outline and a gap between the hair and the shoulder" is the only hair sentence in the profile prompt's
   rig list, and it describes the tufts without restating the spiked crown, so the crown was left as a shape with
   nothing asked of it. The identity block still carries the spiked hair, so the two sentences disagree and the
   rig list won.
6. **The cloth reads grey.** The waist wrap and the skirt strips sample at a mean of (59,59,59) against the chest
   plate's (37,35,33), and the pale "visible top edge" the prompt asks for on each strip is what makes the wrap and
   skirt read grey rather than black at a glance. The cloth has no colour sentence of its own: "matte black plate"
   covers plate, and the front sheet's skirt is black because the whole figure is drawn dark, not because a
   sentence says so.
7. **A sentence that cannot be obeyed in profile.** The identity block says the face has no jaw line, and a profile
   silhouette has a nose and a chin by definition. This sheet draws them. That is not a drawing fault and not a
   defect to fix with another draw: the block needs the profile wording to say the face is in shadow with no
   readable features and let the silhouette carry the profile.
8. **The build screen.** head_width 0.165 against 0.134 (+23.1%), head_height 0.150 against 0.175 (-14.3%),
   leg_length 0.581 against 0.578 (+0.5%), waist_span 0.071 which is not a reading on this figure either and is
   not quoted as one.
9. **Verdict, as a recommendation.** For the rig this sheet is close: every limb is separate and complete, nothing
   is welded, there is no rim and no line. It is not yet the same character as the front sheet, because the crown
   lost its spikes and the cloth went grey, and both of those are sentences rather than drawing faults. One more
   profile draw with the crown restated in the rig list and a colour sentence for the cloth would answer it; the
   jaw line is a block wording question and belongs to foundation, not to a draw.

## Region read: NERO Base Form profile sheet, draw 2, the crown and the cloth landed and the legs closed up

Raw: `NERO/raws/forms/base_side/paste_e32e10b6/01_raw.webp`, served 1600x1600, 137476 bytes, sha256
`575d249f757f317e0f1908a7653dbc504b5cc21ef4f9e554984211db09e43677`. Prompt `NERO/prompts/forms/base_side.txt`
from `NERO/tools/build_prompts.py` at `5ecec863`, file sha1 `6304f6c9`, 8138 characters; as pasted, whitespace
flattened, 8106 characters, sha1 `e32e10b6`, composer read back identical, one paste and one send on a fresh page,
page `https://www.meta.ai/prompt/c277f01d-0863-436e-a552-856c23a48dc0`.

Two sentences were rewritten before this draw and nothing else: the rig list now states that the hair reads as
spikes in silhouette from every angle, profile and crown included, and still hangs as three or four separate tufts
with a gap to the shoulder; and the skirt bullet now states that the wrap and the strips are the same near-black as
the plate, with a lit edge on a black strip rather than a pale band, and that if both cannot be drawn the strip is
black.

1. **The crown came back.** The hair reads as spikes in silhouette at the crown as well as at the fringe, with the
   violet underlayer along the outer spikes, and the tufts still hang separate with a gap to the shoulder. Both
   halves of the rewritten sentence are on the sheet, which is the thing draw 1 lost.
2. **The cloth came back.** The wrap and the strips sample at (45,43,40) and (38,37,35) against the chest plate's
   (43,40,36), so the cloth now reads as the same near-black as the plate. Draw 1 sampled (59,59,59) against
   (37,35,33). The pale top edge is gone and the strips read by their outlines.
3. **The legs closed up, and that is the requirement this draw lost.** Measured as separate ink runs across the
   figure at fixed heights: draw 1 has two runs at 0.88 of figure height, x 545 to 614 and x 753 to 829, and two at
   0.92, x 528 to 630 and x 749 to 838. Draw 2 has one run at both heights, x 698 to 824 and x 684 to 850. The two
   legs read as one column from the knee down, so the rig has no second shin and no planted foot to bend.
4. **Nothing else moved the wrong way.** Margins left 505, right 581, top 36, bottom 35, the best top margin of the
   three sheets and nothing near an edge. Nine ink components, the figure holding 100.0 percent and the next five at
   1 px each. No ground line: the only dark run of 100 columns or more within 25 rows of the lowest ink is 230
   columns wide and it is the boots' own sole. No baked rim: 4,147 red pixels, all inside the collar lining at the
   back, with no rim colour along the figure's outer edge. Both hands empty and plated.
5. **What produced the lost legs, stated as what is known rather than as a guess.** The legs bullet is unchanged
   between the two draws and still says both legs drawn in full from hip to foot with both shins visible and
   separated, so this is not a sentence that went silent. The two sentences that did change are about the hair and
   the cloth, and both were satisfied. So the failure is composition: the draw met the two rewritten requirements
   and dropped one it had already met, which is the behaviour the lane has recorded before, that a sheet can lose a
   part the prompt asks for without the prompt changing. Naming a sentence for it would be a guess and the rule is
   not to redraw on a guess.
6. **Verdict, as a recommendation.** Two of the three things this draw was for landed and one regressed. The sheet
   is closer to the front sheet than draw 1 was in the two places the character was wrong, and worse in the one
   place the rig needs most. The next move is not obvious from here and it is the parent's: either a third profile
   draw with the legs stated as a number (the gap between the shins in pixels, as the limb specs do), or take
   draw 1's legs and draw 2's hair and cloth as the two things to hold, which is a sentence the builder can carry
   by moving the leg gap out of prose and into a figure. I have not drawn again.

## Region read: NERO Base Form profile sheet, draw 3, the leg gap stated as a number and the legs still closed

Raw: `NERO/raws/forms/base_side/paste_6fdefc17/01_raw.webp`, served 1600x1600, 104130 bytes, sha256
`06df8a82d61fa91b9e4cbf12987158b60dd8788daf0d9a0818ba828b7b791831`. Prompt `NERO/prompts/forms/base_side.txt`
from `NERO/tools/build_prompts.py` at `cff999c4`, file sha1 `131d68a4`, 8876 characters; as pasted, whitespace
flattened, 8832 characters, sha1 `6fdefc176e3890550fef318ad8aac5501bde50cc`, composer read back identical, one
paste and one send on a fresh page, page `https://www.meta.ai/prompt/3a9e1ee8-58f7-4a69-9a15-4d15c23a930d`.

One sentence changed before this draw and nothing else: the legs bullet now states the separation as a floor of at
least 5 percent of figure height of clear white at knee height and again at 90 percent of figure height, measured as
separate ink runs across the figure. The hair and cloth bullets are byte-identical to draw 2's.

1. **The legs did not separate.** Measured as separate ink runs across the figure at fixed fractions of figure
   height, draw 3 is a single run at every height tested: 0.60 x 767 to 922, 0.65 x 771 to 899, 0.70 x 749 to 885,
   0.75 x 716 to 865, 0.80 x 709 to 842, 0.85 x 726 to 832, 0.88 x 729 to 835, 0.92 x 713 to 861, 0.95 x 719 to
   951. There is no white between the legs at either height the prompt names, where the floor asks for 78 px on this
   1558 px figure. The far leg is drawn as far as the foot, since a second boot sits behind the near boot and its toe
   is inside the 0.95 run, but the far shin is behind the near leg from the knee down. That is the welded case the
   bullet exists to prevent, and it is the second draw in a row to do it.
2. **The crown held.** Spiked in silhouette at the crown and along the fringe, with the violet underlayer on the
   outer spikes and the tufts still separate with a gap to the shoulder. Nothing regressed against draw 2, which is
   the thing this draw was not allowed to lose.
3. **The cloth held.** The wrap and the skirt sample at (41,41,41) and (40,40,40) against the pauldron's (31,32,39):
   the same near-black as the plate, no grey band, no pale top edge. Draw 1 sampled (59,59,59) against (37,35,33).
4. **The gold fracture web is gone, and that is not one of the two things this draw was watching.** Warm pixels under
   the rule that finds 4,476 of them on draw 2 and 973 on draw 1: zero on draw 3. The fracture lines are drawn, 649
   pale pixels in the leg region alone, but they are neutral grey, a mean of (141.5,141.4,141.6) and a brightest of
   (206,206,206), so they read as light grey lines on black rather than gold at the crack edge and warmer orange where
   it crosses. The only warm pixels on the sheet are 844 in the collar lining at the back of the collar, bbox x 720 to
   775 and y 236 to 256, sampled (101,21,25).
5. **Nothing else moved the wrong way.** Margins left 456, right 610, top 20, bottom 21: the tightest top of the three
   profile sheets and 12 px above the 8 px floor, nothing touching an edge. No baked rim: no warm pixel anywhere on
   the figure's outer edge. No ground line: the lowest ink rows taper 221, 207, 118 and 9 columns and the widest dark
   run within 25 rows of the lowest ink is the boots' own sole. Both hands empty and plated.
6. **The instrument, checked against a known answer before its number is quoted.** Draw 1 is the only profile draw
   that separated the legs, and the same instrument on its raw reproduces the two runs already on record: at 0.88, x
   546 to 613 and x 754 to 828, gap 140 px, 8.99 percent; at 0.92, x 529 to 628 and x 750 to 836, gap 121 px, 7.77
   percent. The 8.7 and 7.4 recorded for draw 1 came from those same two runs counted between outline edges rather
   than between outermost ink pixels. At knee height draw 1 reads 57 px, 3.66 percent, and the row needs a note: at
   0.70 it shows four dark runs because a gold fracture line splits each leg, so the leg-to-leg gap is the 57 px
   between x 712 and x 770, not the first gap on the row.
7. **What that means for the sentence, stated as evidence rather than as a guess.** The legs bullet has now been
   written three ways. At `a95b45c1` and again unchanged at `5ecec863` it read "both legs complete and separated, both
   shins visible, feet flat, legs apart". The unchanged sentence produced draw 1's separation and draw 2's merge. The
   numbered sentence at `cff999c4` produced draw 3's merge. So the wording is not the variable, and a fourth
   statement of the same requirement in the same form has nothing behind it. What draw 1 has, and draws 2 and 3 do
   not, is a stance the picture can show: the far foot planted far enough behind the near one that the whole far leg
   clears it. A sentence about how the drawing will be measured tells the model how the sheet will be checked, not
   where to put the foot. Draw 1 also reads below the 5 percent floor at knee height, 3.66 against 5, so the floor at
   that height sits above the best result this lane has produced; the 8.7 and 7.4 it was compared against are the 90
   percent rows.
8. **Verdict, as a recommendation.** Draw 3 fails the one thing it was drawn for and holds one of the two things it
   had to hold. It is not a candidate for placement on the legs, and it is not a straight regression either: it is
   draw 2 with a tighter top margin, plus a lost gold web. Two moves are open and both are the parent's. State the
   stance as a distance between the two feet, the far foot a full boot length behind the near one with the far shin
   clear of the near leg, which is a sentence about the picture and the only form that has ever produced separated
   legs here; or settle the knee-height floor against the fact that the only separated draw reads 3.66 percent there.
   The gold web is a third question and it is a sentence too: nothing in this draw's prompt changed the gold, and it
   went anyway. I have not drawn again.

The keyed copy beside the raw, `01_raw_rgba.png`, is my own white-to-alpha key for the matte check and not the gate's
output; prep and the gate are foundation's files and I have not touched them.

## Placement: the NERO Base Form profile sheet is draw 2

Main ruled on 2026-12-09 that the profile stops at three draws and that draw 2 is the side form. Recorded here so the
close is not a conversation anyone has to remember.

**Placed: draw 2.** Raw `NERO/raws/forms/base_side/paste_e32e10b6/01_raw.webp`, 1600x1600, 137476 bytes, sha256
`575d249f757f317e0f1908a7653dbc504b5cc21ef4f9e554984211db09e43677`, drawn from `NERO/prompts/forms/base_side.txt` at
`5ecec863`. It carries the crown as spikes in silhouette with the tufts clear, the wrap and skirt at the plate's
near-black, the gold fracture web, the profile, empty plated hands, no baked rim, no ground line, and margins of 505,
581, 36 and 35 px. It has no prepped frame and no family slot, on the convention already recorded for form sheets: a
form sheet has no object box, so `prep_weapon_master` measures the wrong kind of sheet and the raw is kept as drawn.

**Not placed.** Draw 1, at `a95b45c1`: separated legs at 8.99 and 7.77 percent, but a smooth crown cap and grey cloth.
Draw 3, at `cff999c4`: crown and cloth held, legs still one column at every height from 0.60 to 0.95, and the gold
fracture web lost entirely, zero gold pixels against draw 2's 4,476.

**What the third draw proved, in Main's words and in mine.** The legs bullet was written three ways. At `a95b45c1` and
unchanged at `5ecec863` it read "both legs complete and separated, both shins visible, feet flat, legs apart", and that
one unchanged line produced draw 1's separation and draw 2's merge. The numbered bullet at `cff999c4`, which states a
floor of 5 percent of figure height at knee height and again at 90 percent, produced draw 3's merge and cost the gold
web. So the wording is not the variable, and the numbered bullet did not produce a separated far leg on a pure profile.

**The numbered bullet stays in the prompt.** It is right, and it will matter for any front or three-quarter sheet, where
the two legs are side by side and a gap between them is a thing the picture can hold. It will not be tested by another
profile draw.

**The far shin is a rig problem with a rig answer.** Two-dimensional cut-out animation synthesizes a far limb from the
near one, darkened and offset, so the sheet does not need a drawn far shin to animate. That is what the lane will do,
and it is why the missing shin does not hold the sheet back.

**What is still open on this form.** Nothing for the profile. The five-frame twin_fangs test stays unspent on Main's
order until the sheet is placed, and the sheet is now placed.

## Region read: NERO Base Form character sheet, draw 4, the rim stated as a side and it landed on that side

Raw: `NERO/raws/forms/base/paste_c1e0121a/01_raw.webp`, served 1600x1600, 223624 bytes, sha256
`0ef61fb5c2c26b20ef6dd100308484c55e6f2e295bc77a35bbed6b2ad02c02f2`. Prompt `NERO/prompts/forms/base.txt` at
`09a80060`, file sha1 `311cf20c`, 4974 characters; as pasted, whitespace flattened, 4966 characters, sha1
`c1e0121a25b6d5a311a5ed4abea92774a9afd2ec`, composer read back identical, one paste and one send on a fresh page,
page `https://www.meta.ai/prompt/87ee060b-ddd7-4431-9a6c-c7b7588610d3`.

The one sentence that changed since draw 3 is the rim and the collar lining: `09a80060` states them as the viewer's
left and the viewer's right instead of near and far, because two consecutive draws had put the near-side red on
opposite sides of a front-facing figure. Nothing else in the prompt moved.

1. **The rim sentence landed, and it landed on the side the words name.** Read at the silhouette rather than in
   clusters: the left edge of the figure is red on 862 rows and violet on 7, and the right edge is violet on 862 rows
   and red on none. Counted by pixel, red is 12,576 on the left and 1,190 on the right, violet 430 on the left and
   11,055 on the right. Draw 1 read red 9,709 left and violet 11,162 right on the same instrument, so draw 4 agrees
   with draw 1 and with the block; draw 3 was the mirrored one, at violet 702 rows on the left edge and red 712 on the
   right. This is the first prompt change on this form in three draws that can be shown to have moved the drawing.
2. **The fan is still the wide one.** The widest ink extent in the top 30 percent of the figure is 881 px, 0.572 of
   body height, which is draw 3's 0.572 to three decimals and well above draw 1's 0.482. The count is still four long
   spikes per pauldron with the larger pauldron at the left of the image, so the count holds and the length and spread
   do not. Nothing in the prompt states a spike length, so this is the block question the draw 3 read named, and it
   did not change because nothing changed to change it.
3. **The fracture web is still hotter than the approved sheet, and cooler than draw 3.** Warm pixels under one rule:
   9,164 on draw 1, 22,993 on draw 3, 15,885 here. Hot yellow-white pixels: 1, 2,167, 580. Strict gold-range pixels: 2,
   1,961, 908. The gold sentence is byte-identical across all three draws, so the heat is draw-to-draw spread, not a
   sentence landing. Draw 4 sits between the approved sheet and draw 3 rather than on either.
4. **No ground line.** The widest dark runs within 25 rows of the lowest ink are 103 and 102 columns, one under each
   boot, they end together at row 1562 and there is white between them; nothing spans both feet. Draw 1 carried a
   209-column run there, draw 3 a 95-column one.
5. **Margins left 250, right 371, top 23, bottom 35.** The best top of the four front draws and 15 px above the 8 px
   floor, with the most room on both sides of any of them. Nothing touches or crosses an edge.
6. **The legs separate on this view, and by more than the floor.** At 0.88 of figure height the two legs are separate
   ink runs at x 616 to 690 and x 922 to 983, a gap of 217 px, 14.12 percent of figure height; at 0.92, x 606 to 693
   and x 906 to 994, 213 px, 13.79 percent. Draw 3 read 8.29 and 7.25 on the same rows. The knee-height row is not
   quoted as a leg gap: at 0.70 it crosses the hanging skirt strips as well as both legs.
7. **The one thing this draw introduced that nobody asked for: it is rendered, not flat.** The mid-tone share of the
   figure is 0.237 against draw 3's 0.193 and draw 1's 0.148, with luminance standard deviation 125.6 and bright
   speculars along the plate edges. The front prompt has no flat-light clause at all (there is no instance of "flat" in
   `base.txt`), so this is not a sentence being disobeyed; it is the route choosing a rendered finish. It matters
   because the side sheet now placed is flat, and two sheets of one form that disagree about light disagree about what
   a cut-out limb looks like when it turns.
8. **Verdict, as a recommendation.** The draw answers the question it was sent for: the rim is on the stated side and
   the collar lining matches it, the hands are empty and plated, there is no ground line, the margins are the best of
   the four, and the legs separate by more than twice the floor on this view. Against it, the fan is still wide, the
   web is still hotter than the approved sheet, and the finish is rendered where the placed side sheet is flat. The
   first two are block questions and belong to foundation; the third is a sentence the prompt does not have. On the
   strength of the rim alone this is the best front draw so far, and I would not place it until the finish question is
   settled, because placing it fixes a rendered front sheet against a flat side sheet.

## Placement: the NERO Base Form character sheet is draw 4

Main ruled on 2026-12-09 that the front form stops at four draws and that draw 4 is the front sheet. Recorded here so
the close is not a conversation anyone has to remember.

**Placed: draw 4.** Raw `NERO/raws/forms/base/paste_c1e0121a/01_raw.webp`, 1600x1600, 223624 bytes, sha256
`0ef61fb5c2c26b20ef6dd100308484c55e6f2e295bc77a35bbed6b2ad02c02f2`, drawn from `NERO/prompts/forms/base.txt` at
`09a80060`, page `https://www.meta.ai/prompt/87ee060b-ddd7-4431-9a6c-c7b7588610d3`. It is the best of the four on the
things that were asked for: the rim is red on the viewer's left and violet on the viewer's right at the silhouette on
both edges, the legs separate by 14.12 and 13.79 percent of figure height against a 5 percent floor, both hands are
empty and plated, there is no ground line, and the margins are 250, 371, 23 and 35 px, the best top of the four.

**Two differences recorded beside the sheet, not as defects.**

1. **The fan stays as drawn.** The widest ink extent in the top 30 percent of the figure is 881 px, 0.572 of body
   height, against draw 1's 0.482. There is no approved front sheet with the shorter spikes, so 0.572 is not a
   regression from anything the user signed off; it is the only front sheet he will have seen. Main ruled on
   2026-12-09 that it stays, and that if he wants the spikes shorter he will say so, which settles it by his eye on a
   picture rather than by a number in a block. No spike length has been added to the block.
2. **The finish is deliberate and unresolved.** The mid-tone share of the figure is 0.237, against draw 3's 0.193 and
   draw 1's 0.148, with speculars along the plate edges: this sheet is rendered where the side sheet is flat. Main
   ruled on 2026-12-09 that this is not a defect and that no flat-light clause is to be added to `base.txt`, because
   the front sheet is the character master and the reference every frame is judged against while the side sheet is the
   cut-out, and the two are different jobs that do not need the same light. If a later decision needs them to match,
   that is when the clause gets written, with a reason.

**Also on the record.** The gold web reads 15,885 warm pixels against draw 3's 22,993 and draw 1's 9,164, and the gold
sentence is byte-identical across all three draws, so the heat is draw-to-draw spread rather than a sentence landing.
The sheet is placed by record and not by prep: a form sheet has no object box, so there is no prepped frame, no family
slot and no manifest row, and the raw stays as drawn.

**Where the form work stands.** Both base form sheets are placed: the profile at draw 2 from `5ecec863`, the front at
draw 4 from `09a80060`. The five-frame twin_fangs test is unspent and now unblocked, and it is not started until Main
asks for it.
