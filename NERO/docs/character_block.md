# Character block, NERO Base Form

The character every weapon family is drawn on. Written from the canonical image
`NERO/reference/character/canonical_base_form.png`, from the approved
`NERO/weapons/war_hammer/master_war_hammer.png` master it was cut from, and from the measurements in
`NERO/docs/character_drift_baseline.json`.

Why this file exists: on 2026-12-09 the same nine-line identity paragraph produced three different
builds across three block tests, 145747, 198932 and 142223 px of figure. A paragraph of adjectives
cannot pin a character. This block is written the way the weapon blocks are: everything that matters
is countable or measurable, and everything that matters is said more than once, once in the identity
paragraph and again in the identity lock.

One authority: the counts and ratios below are generated from `NERO/tools/character_model.py`, which
reads the ratios from `NERO/docs/character_drift_baseline.json` and holds no copy of them. The prompt
generators take their text from the same module. If a number here disagrees with the module, the module
is right and this file is stale.

## Canonical image

`NERO/reference/character/canonical_base_form.png`, 340x276 px, transparent ground. It is a cutout of
the character region, head and both pauldrons with margin, taken from the approved `war_hammer` master
at master box x 248..588, y 154..430. In the crop's own pixels the alpha box is x 10..323, y 8..275; the
top, left and right borders carry no opaque pixels at all, and the bottom edge is a deliberate cut
through the upper chest at master y 430, which is below the last lame of both pauldrons, so no part of
either pauldron is cut.

It is the file to attach to an anchor draw, and it is the only attachment: the weapon comes from the
weapon block and no weapon reference is attached. It is not the armour showcase renders in
`NERO/reference/armor/`; those are the five alternative armour sets, not this character.

It carries no legs, so nothing about waist span or leg length can be read from it: those two are
measured on the master named in the baseline, and the baseline is the record.

## What was counted on the picture, and how

Pauldrons, counted on 2026-12-09 by eye on a 6x nearest-neighbour zoom of `NERO/weapons/war_hammer/master_war_hammer.png`
(left pauldron from master box x 240..400, y 240..520; right from x 400..600, y 240..520), and again
on the same zooms taken from the canonical crop:

- one cap plate with a raised crest on each shoulder;
- four layered lames below the cap plate on each pauldron;
- four long spikes along the outer edge of each pauldron, the outermost pointing away from the body;
- the right pauldron, the one on the viewer's left, is the larger of the two and carries the red inner
  lining; the left carries the violet.

The earlier version of this block said three plates and three spikes. That was a plausible number
written from a description, not a counted one, and the picture shows four of each. The picture is the
authority here: the block follows it, not the other way round.

## The block

Identity paragraph:

> Character identity, fixed by the canonical reference: a bare head, no hood, no helm, no horn, no visor and no mask, with the face in deep shadow under the fringe and no readable features, no eyes, no mouth, no jaw line; spiky black hair with a violet underlayer along the fringe and the outer spikes, reading as spikes in silhouette and never as a smooth cap; a cap plate with a raised crest and four layered lames below it on each shoulder, each pauldron carrying four long spikes along its outer edge with the outermost pointing away from the body, the right shoulder carrying the larger pauldron; matte black plate carrying thin gold fracture lines in a web across the chest, the pauldrons and the greaves, and the gold belongs to the armour and never to the weapon; a high dark collar with a red inner lining on the near side and a violet inner lining on the far side; black plated gauntlets with fingers segmented in plate and no bare skin anywhere; a ragged waist wrap and a torn skirt whose tears read as tears and not as a hem; red rim light on the near side and violet rim light on the far side, and no other light on the figure.

Build, as ratios of body height:

> Build, as ratios of body height, measured on the approved war_hammer master with the instrument in character_drift.py: body height 1.000, head width 0.134, head height 0.175, waist span 0.189, leg length 0.578. Waist span is the narrowest width of the figure between 40 and 52 percent of its height and leg length runs from that waist row to the lowest point of the figure, so the two are not interchangeable with the waist's position. The figure keeps those ratios within 12 percent in every drawing: a drawing outside them is a different build, not a different pose.

Identity lock, repeated wherever the other rules that matter are repeated:

> CHARACTER IDENTITY LOCK. It is the same character in every family and every row: a bare head with the face in shadow and no readable features, spiky black hair with a violet underlayer, a cap plate with four layered lames and four long spikes on each pauldron, matte black plate with thin gold fracture lines, black plated gauntlets with no bare skin, a torn skirt, red rim light near and violet rim light far. The build is fixed by the ratios above. Never a helm, a hood, a horn, a visor, a mask, a visible face, a bare hand, a second character, a different build, or gold on the weapon.

## How each ratio is measured

All four are taken by `NERO/tools/character_drift.measure` on a frame's own pixels after its alpha is
read, and each is divided by the figure's body height, which is the vertical extent of the body mask.

- **head width**: the widest single row of the figure within the top 12 percent of its height.
- **head height**: the row where the figure first reaches 1.6 times the head width, which is the
  shoulder row, measured down from the top of the figure. It is head plus neck, and it is the
  instrument's stand-in for head height.
- **waist span**: the narrowest widest row of the figure between 40 and 52 percent of its height.
- **leg length**: from the waist row found above to the lowest point of the figure.

Waist span and leg length are not each other's complement and neither is the waist's position: the
waist row sits at 0.422 of body height, which is what the old prompt called "waist span 0.422"
and what this file called leg length 0.811. Both of those numbers were wrong labels on a right
measurement, which is how the prompt and the gate came to disagree. There is now one definition, one
derivation and one file: the baseline.

Baseline record: `NERO/docs/character_drift_baseline.json`, measured on `NERO/weapons/war_hammer/master_war_hammer.png`, body
height 805 px, ratios head width 0.134, head height 0.175,
waist span 0.189, leg length 0.578, tolerance 0.12 relative.

### The head is open: the definition does not carry from the bust to a full-body sheet

Main ruled on 2026-12-09 that the form sheet's head ratio goes into this block as the spec
correction. It cannot yet, and the reason is the definition rather than the drawing.

- Both head definitions above were calibrated on the canonical bust crop, where the top 12 percent of
  the crop is hair and nothing else. On a full-body sheet the top 12 percent of body height is 190 px
  on `NERO/raws/forms/base/paste_1cd86986/01_raw_rgba.png`, and the pauldron spikes reach into that
  band, so the widest row in it reads 521 px, 0.330 of body height: that is the shoulders, not the
  head. The definition does not transfer.
- The figure-versus-weapon instrument in `NERO/tools/figure_separation.py` takes the head as the first
  local maximum of the body's row widths and cuts at the neck. On that sheet, with its blade removed,
  it currently reads 129 px, 0.082 of body height, which is a hair bulge above the skull and not the
  head. So the instrument is not a second opinion yet either.
- Read against the sheet's own crop, the head runs from the top of the hair to the jaw at about 260 px
  wide and 225 px tall, 0.166 and 0.142 of body height. That is an eye read on a crop, which is the
  kind of number this block exists to replace, so it is recorded as a lead and not as a spec.
- The two heights are not the same quantity either: this block's head height is head plus neck, top of
  the figure to the shoulder row, while 225 px is top of the hair to the jaw. They cannot be compared
  until one definition is used for both.

What is not in doubt is the direction: the spec's 0.134 comes from one master, and the form sheet's
head is visibly wider than that. The figure is what is in doubt.

Five sheets of one character, one instrument, 2026-12-09. `character_drift.py` on every front and
profile sheet drawn so far, each reading the same two definitions above:

| sheet | head width | head height |
| --- | --- | --- |
| front draw 1 `paste_1cd86986` | 0.166 | 0.198 |
| front draw 4 `paste_c1e0121a`, the placed front sheet | 0.131 | 0.184 |
| profile draw 1 `paste_992c7a28` | 0.165 | 0.150 |
| profile draw 2 `paste_e32e10b6`, the placed side form | 0.239 | 0.150 |
| profile draw 3 `paste_6fdefc17` | 0.160 | 0.226 |
| this file's baseline | 0.134 | 0.175 |

That is the answer to the question this section opened with, and it is not the answer I first wrote here.
The head width reads 0.131 to 0.239 on one character with one instrument, a spread of 1.8 times, so it
is not measuring the build: it is the widest row inside the top 12 percent of body height, which is a
silhouette band, and in profile the hair mass fills that band. The two readings that agree, 0.165 and
0.166, are one profile sheet and one front sheet, and with the other three at 0.131, 0.160 and 0.239
that agreement is coincidence. A measure that agrees with the number you already have is not evidence,
and I recorded it as evidence before running the other three. Head height has the same problem over a
smaller range, 0.150 to 0.226.

So the baseline is not shown to be the outlier and the head stays open for the plainer reason: neither
head definition is a build measure across views, so no number from them can be a spec. Nothing here
changes the baseline, and no prompt asks for a different head.

To close it: give the head one definition that works on a full-body frame, with the hair bulge
rejected, then measure the form sheet and the war_hammer master with that one definition and record
both numbers here with their sources. Until then the baseline stands at head width 0.134 and head
height 0.175, and no prompt asks for a different head.

## What may not change, and what may

- Hair, head, pauldron count, lame count and spike count, gauntlet plating, skirt tears, rim light
  colours: fixed.
- Pose, framing, which hand holds what: free, and every family differs.
- The armour sets in `NERO/reference/armor/` are alternative looks for the same character, not this
  block. A family drawn in another set is a decision for main, not a drift.

## How it is checked

`NERO/tools/character_drift.py` measures the four ratios on any drawn frame and compares them to the
baseline. It is a screen, not a gate: a three-quarter turn narrows the shoulders and a raised arm moves
the waist minimum, so a failing frame is worth looking at by eye and a passing frame is not certified.
Its history file, `NERO/docs/character_drift_history.csv`, records every run, starting with the three
block tests that motivated it.

## The full-body canonical, attempted and not produced

Main asked for a full-body canonical derived by masking the weapon out with `band_motion.body_mask`.
Attempted on 2026-12-09 on five approved masters and it does not work with this instrument: the mask
removed 0.9 percent of the opaque pixels on war_hammer, 0.7 percent on shadow_blade, 1.2 percent on
doom_axe, 1.5 percent on twin_fangs and 0.9 percent on the first soul_reaper block test, and the
rendered result still shows the whole weapon, hammer head and haft included. That is the same
weapon-finder defect recorded for the finish gate: on this art the weapon is fused into the body, so a
component-based finder returns fragments rather than the weapon.

So the crop is the canonical character image for now, as the fallback main named. A full-body canonical
needs a weapon mask someone stands behind, drawn by hand on one approved master, not a finder's pick;
that is its own piece of work. When it is cut, its own alpha box goes beside it so the next person can
tell at a glance whether it is whole.

## The gate refuses weapon frames, and why that is the right state

`character_drift.py` measures a form sheet and refuses a weapon frame. That is deliberate and it is
recorded here because the refusal names this file.

What was wrong, in the order it was found:

1. The weapon finder raised `TypeError` on every frame, so the body mask was silently the figure mask
   and the record said so in a string nobody read. The cause was `hand_locator._canon` handing PIL an
   int64 array; it now casts to uint8, and the finder runs.
2. With the finder running, a sheet with no weapon still gets an answer: on the placed front sheet
   `paste_c1e0121a` it removed a 44 px sliver of hair and reported "weapon removed". A form sheet has no
   weapon by definition, so a form family is now measured as the figure and the record says that.
3. On a weapon frame the finder reports success and leaves a mask that is not the body. Measured on
   `NERO/raws/shadow_blade/JUMP/01_raw.png` with its alpha rebuilt from its own ink, it reported "weapon
   removed" and the mask it left has a head 0.033 of its own height while keeping the figure's full
   height: what it removed was the head, not the blade.

So no weapon frame gets a drift number. A gate that reports a confident number off a mask like that is
worse than a gate that says it cannot measure, because the number is indistinguishable from a real one.
The condition that lifts it: a finder mask shown to be the body on a weapon frame, with the head and
shoulder rows matching the drawing, recorded as evidence beside the frame.
