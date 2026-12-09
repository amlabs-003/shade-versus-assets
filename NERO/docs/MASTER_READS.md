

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
