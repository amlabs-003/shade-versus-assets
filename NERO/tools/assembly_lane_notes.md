# Assembly lane notes

Operational notes for whoever builds a row from delivered raws. This lane assembles; it does not draw.

## Raws not to build

- **soul_reaper BLOCK, raw commit `e52d15fc`.** Rejected by main on 2026-12-09 and not to be
  assembled. The weapon alternates between up behind the shoulder in frames 1 and 3 and across the body
  low in frames 2 and 4, so it is two different blocks alternating rather than one held. BLOCK stops
  being a drawn row: one frame is handed over and the other three are derived from it by
  `NERO/tools/derive_held_row.py`.
- **soul_reaper VICTORY, raw commit `c826e172`.** Rejected by main on 2026-12-09 before assembly, so it
  was never built and there is no strip to withdraw. Frame 4 drops into a wide low lunge and frames 5
  and 6 come back up, so the row reaches its low point in the middle instead of building to a peak and
  holding it. It is being redrawn with a stance clause added to its prompt. If these raws are on disk,
  skip them and say so in the report rather than building a row main has already rejected. Build the
  row only from a later commit.

## What new raws look like

The drawing method changed on 2026-12-09, at the drawing lane's hand and on main's word: every frame up
to then was drawn from text alone, and frames are now drawn with the row's own frame 1 attached as a
reference. That pins the character, the armour, the weapon material and the rim light, and brings every
frame back on the same 1600x1600 canvas. It does not pin the stance, so the stance still has to come
from the prompt.

Two consequences here:

- The canvas should stop wandering between rows, so a scale or clip failure that used to trace back to
  an odd canvas is now a real signal about the row rather than an artifact of the draw.
- The identity drift this lane has been flagging should disappear from new rows. Do not go back over
  accepted rows looking for it.

## Held rows are derived, not drawn

A hold class (IDLE, BLOCK, VICTORY) is a pose that is held. Drawing each of its frames as a new
generation is what failed BLOCK three times in a row: the model returns four different stances and the
row becomes two or more blocks alternating. So a held row is built from one delivered frame by
`NERO/tools/derive_held_row.py`, which loads that same drawing by a bounded parameter:

    --compress   how much the body above the hip shortens, as a fraction of figure height
    --drop       how far the hip line descends, as a fraction of figure height
    --widen      how much the body widens, as a fraction of figure width, above the ankle
    --arc        how much of the peak each cell carries, default 0,0.5,1,0.5: the drawing, half the
                 load, the peak, and the way back, which also loops cleanly

The foot below the ankle is carried through unchanged, so the feet cannot float, cannot change shape
and cannot move: the contact band measured 167.1, 167.0, 166.8 and 167.0 px across the four cells of
the first build. Everything is recorded beside the strip in
`NERO/manifests/drafts/<family>_<anim>_derived_params.json`, including the source frame's hash, so a
row can always be traced to the one drawing it came from. Change a number and re-run; nothing is
redrawn.

## Alignment on the feet, not the content box (2026-12-09)

A row whose weapon changes its reach from frame to frame cannot be pasted by centring the content box: the
box follows the weapon and the character slides. `build_anim_sheets.py --anchor sole` centres the alpha
centroid of the deepest 5 percent of the content height instead, where the boots carry the mass and a weapon
tip that reaches the floor is thin enough not to move it, and it slides the whole row by one offset so a
frame whose weapon reaches far to one side still fits inside the margins. The default stays `content`, so
every row already delivered is untouched.

Measured on soul_reaper VICTORY 2026-12-09: feet centre spread 12.9 px with the anchor against 79.0 px of
content-box spread on the same three drawings. The anchor is the fix for the class of row where the weapon
moves; it is not a licence to paste anything anywhere, because the feet themselves still have to be drawn
in the same place.

`assemble_muse_row.py` gained `--cells` and `--src-dir` in the same change: a row may spend one drawing on
more than one cell, and writing the same converted canvas into each of those cells is what makes a held
peak pixel-identical instead of three near-copies.

## The anchor default, and why it is resolved rather than fixed (2026-12-09)

Main's ruling after the victory row: sole anchoring is the general case, because every drawn row lands its
figure somewhere different on its canvas, and content is the fallback only where there are no feet to find.
The assembler now resolves `--anchor` instead of holding one default:

- A row whose conversion record carries an anchor re-runs at that anchor. That is what keeps a delivered
  row reproducible, since the anchor changes the pixels.
- A row with no record and no sheet is new and takes the class rule: `sole` for a grounded row, `content`
  for an airborne one, whose lowest mass is a dangling foot or a trailing limb rather than a plant.
- A row with a sheet but no recorded anchor was pasted before the anchor existed, which means content, and
  the assembler refuses rather than re-pasting it under a new rule. The operator names the anchor.

The builder's own default stays `content`, so a direct call on an old row still reproduces it. The reason
the assembler does not simply default to `sole` everywhere is that the flag decides pixels: a default that
silently re-pastes twenty delivered rows is worse than a default that asks.

## The two-band anchor check (2026-12-09)

Main's addition, and it is a check on the definition rather than on the shape: the sole anchor is computed
twice, on the deepest 5 percent of the content height and on the deepest 2, and both numbers go into the
conversion record with the gap between them. Agreement means the lowest mass is broad and foot-like; a large
gap means something narrow is down there and the strip is where a person looks. Nothing is scored and
nothing refuses.

First firing, on soul_reaper VICTORY: gaps of 146, 81 and 102 px. The cause was not a weapon. The deepest 2
percent was one boot toe on drawing 1, both on 2, the other boot on 3, while the 5 percent band carries both
boots weighted by mass, so the support alternation alone moves the two numbers apart. Recorded here because
the obvious later misreading is to treat a large gap as proof of a weapon in the band. It is a prompt to
look, and on that row the look cleared it.

## The weapon mask belongs to the row on a derived row (2026-12-09)

`band_motion.judge(..., weapon="row")`. The weapon finder ranks components by area. On a derived row
the cells are one drawing resampled at scales a percent or two apart, and the ranking then swaps two
masses of nearly equal area: on twin_fangs IDLE cell 5 it picked the skirt tatters at the left hip
instead of a dagger, the body mask lost left-hip mass, and the hips x-centroid moved 33 px on a drawing
that is identical in every cell. That is what the 41.4 px hips failure was. The row mask is the mask
most frames agree on (highest mean IoU against the others), applied to every cell, and the same row then
reads 0.6 px. A weapon that is the same object in every cell cannot create motion, so its mask is a
property of the row. Default stays `weapon="frame"`, so every earlier verdict reproduces.

## The fixed row frame is in canonical pixels, not cell pixels (2026-12-09)

`fixed_row_box` first took the family target height (804, a height on the 1024 px sheet) and used it as
a height on the canonical grid, where the figure's own height is CANON_HEIGHT 1150. The box was 30
percent short and the bands sat on the chest, the abdomen and the thighs while the report called them
head, shoulder, torso, hips and legs. It now converts: target * CANON_HEIGHT / the row's own cell figure
height, and records both numbers.

## The fixed row frame is not a safe blanket switch for drawn rows (2026-12-09)

Measured, not assumed. In the fixed frame of reference soul_reaper RUN still passes, and shadow_blade
VICTORY flips from pass to fail: its per-frame body boxes run 903 to 1141 px, so one absolute band frame
puts the band boundaries at different body landmarks on different frames, and the hips band then counts
2 reversals against a limit of 1 where the per-frame box counts 0. The per-frame box is the measure those
rows were accepted on. Recommendation: fixed frame for derived rows, where the box is constant by
construction and the per-frame box is what a one percent scale change perturbs; per-frame box for drawn
rows whose figure height changes between frames; and the mode recorded per row either way.

## The gate mode is recorded per row, and the library is not re-judged (main's ruling, 2026-12-09)

Adopted as put to him: **fixed row frame for derived rows, per-frame body box for drawn rows whose figure
height changes between frames, and the mode recorded per row either way.** Rows already accepted stay
accepted on the measure they were accepted on. Re-judging accepted work onto a new instrument turns a
stable library into permanent churn, and shadow_blade VICTORY flipping on the fixed frame is the proof
that the two measures disagree about drawn rows rather than that one of them is wrong.

## A band whose name and position disagree now refuses (2026-12-09)

`band_motion.band_position_check`, called from the fixed-frame path. Two assertions against the row's own
measured geometry, no new threshold: the band frame's height is within 10 percent of the row's median body
box height, and the row's median crown and sole rows fall inside the bands the report calls head and legs
within that same tolerance. It refuses loudly rather than reporting numbers, and it says it is an
instrument check rather than a verdict on the row.

It exists because the fixed frame was first built 30 percent short, taking the family target height in
cell pixels and using it on the canonical grid, and the bands then sat on the chest, the abdomen and the
thighs while the report still named them head, shoulder, torso, hips and legs. On the unconverted box the
check refuses at 28.9 percent; on the converted box the two accepted IDLE rows read 0.61 and 1.06 percent,
and shadow_blade VICTORY, whose frames run 903 to 1141 px, reads 6.7 percent.

## Property of the method: a derived row can pass every gate and still be wrong (2026-12-09)

Main's ruling, 2026-12-09, after shadow_blade IDLE: write this as a property of the method, not of that row.

A derived row changes one bounded parameter and nothing else. That is what makes it reproducible and it is
also what the gates cannot see. The gate set measures motion: band centroids, steps, reversals, foot slide,
and the instrument's own self-checks. It does not measure size, identity or material, because on a drawn row
those come in with the drawing and the drawing is reviewed by eye. On a derived row the drawing is one
input, so every property of that input is inherited silently and at full strength:

- **Size.** The six cells can breathe exactly as specified and still be short of the family, because a hold
  class does not measure size. The row scale comes from the base's own figure height, target over base, not
  from the family constant: shadow_blade's family scale is 0.6991 for a 1150 px raw, and applied to a 901 px
  master it lands at 630 px with every gate still green.
- **Identity and material.** The base is one sprite, so its face, its weapon, its material band and its tier
  all arrive unexamined. A master from the wrong tier produces a row that passes and is the wrong weapon.

So a derived row carries obligations the instrument does not check and cannot: the row scale measured from
the base, the cells' content heights recorded per cell, the row's size compared against its own family's
other rows before it is called done, and a full-size look at the peak cell for identity and material. Those
are review steps, not thresholds, and the row is not finished until they are recorded beside the verdict.

## A scale is only right in its own context (2026-12-09)

The family scale is the number that takes a *raw* to the row: for shadow_blade, 0.6991, because the drawn
raws stood 1150 px and the row wants 804. The family master is not a raw. It stands 901 px with its sole
already on row 968, so applying 0.6991 would have put it at 630 px, short of every other row in its own
family, and applying the family target unconverted to the cell would have done the mirror of that. The row
scale for a derived row comes from the master's own figure height: 804 / 901 = 0.8923.

The shape is the same as the fixed row frame measured in cell pixels and applied on the canonical grid
earlier today: a number that is right in one context, used in another. Both were caught by measuring the
thing in front of the tool instead of trusting the constant, and the second one is now refused by
`band_position_check` rather than caught by hand.

## What a master costs and what it buys (2026-12-09)

Main asked for the cost of a master as a number, so it can go in front of the queue rather than after it.

**Cost: one pool frame.** One generation at 1024 square, one full-body character in a stance the hold
classes can use, plus the review every frame gets: one figure component, identity and material at full
size, the sole on the line. The review is not optional and the record says why: a defect on the master is
copied into every frame of every row derived from it (`NERO/docs/generation_routes.md`), so the master is
the one frame where a missed defect multiplies.

**What it buys, from the record and not from theory:**

| row | cells | pool frames with a master | pool frames drawing every frame |
|---|---|---|---|
| IDLE | 6 | 0 (proven: shadow_blade, accepted) | 6 |
| BLOCK | 4 | 0 (proven: twin_fangs, accepted) | 4 |
| VICTORY | 6 | 2 (master as frame 1, two drawings, peak held 4 to 6; main's shape, not yet built) | 6 |
| total | 16 | 2 plus the master = 3 | 16 |

So one master and two drawings close a family's three hold classes: 13 pool frames saved per family, and
eleven of the sixteen are saved by the master alone. Against the platform cap of 210 images a day, five
masters are 2.4 percent of one day's pool and they remove 55 frames of drawing, 26 percent of a day.

The method already requires the approved master as reference image 2 for every other row in the family
(`NERO/weapons/*/README.md`), so for a family that has no master yet the marginal cost of the master is
zero: it has to exist before the first drawn row can be generated at all.

## The writer is one function and the checks are several (main, 2026-12-09)

The derived prompt set was correct all along: `limb_spec.frame_spec` writes it and the numbers in the files
match it exactly, while the check had been re-deriving against `family_row`, which is not the writer, and
disagreed on all 160 frames. So the rule for this lane as much as that one: when a tool disagrees with what
a single writer produced, the tool is the suspect until it is proven otherwise, and a prompt or a sheet is
never regenerated to satisfy a disagreeing check.

Both instrument faults found today are that shape. The weapon finder disagreed with a drawing that is
identical in every cell and was wrong; the band frame disagreed with the row's own measured geometry
because of a unit error and was wrong. In each case the artifact was right and the check was the defect.

Also recorded: the masters for shadow_blade, twin_fangs and soul_reaper are machine checked on both gates as
of 2026-12-09 09:50, and the doom_axe master candidate on disk is unpromoted, so nothing is derived from it.
Before 09:50 the master check could not run for part of the night, so no master was machine checked then.

## A row's evidence is a built row and a human verdict, not the instrument (main, 2026-12-09)

Said plainly so it does not creep: when this lane says a row is proven, it means the row was built, judged,
looked at twice and then accepted by main. That is row evidence. It is not instrument evidence, and it is
not master-check evidence. The distinction matters because the master check could not run for part of the
night of 2026-12-09 and the master state on disk changed twice inside an hour (soul_reaper landed at 09:50,
doom_axe was promoted at cdb0f3c7), so any claim resting on a tool's current output has a shelf life of
minutes while a claim resting on an accepted row does not.

## Identity is not judgeable on a comparison sheet (2026-12-09)

A two-row comparison at two rows on one page puts each cell at about 135 px wide, and at that size gold
fracture lines read as red and violet crackle and a torn skirt reads as a long coat. Main read the two
rows as two different characters off an image built that way, and the full-size cells show one character.
The rule that already exists for material applies to identity too: a contact sheet is for motion and for
layout, never for who the character is. Judge identity at full size, on a few cells rather than a whole
row, or not at all.

Second thing learned here: "consistency with the pack" is only a standard when the pack is consistent.
The soul_reaper pack's weapon finish runs from a red-glowing blade with hanging chains in IDLE and
ATTACK_1 to a dark blade with a violet edge in VICTORY, measured as the red share of ink, 5.08 and 6.85
against 1.82 and 0.34 in VICTORY's own raw. Whichever way an identity question lands, check the pack
against its own lock before treating it as the reference.


## A lock must name the artifact that settles it, and be checked against every artifact (2026-12-09)

Main's ruling on the soul_reaper weapon finish named six lines and one authority, the VICTORY raw. Before
recording it as a lock I checked the family's other authorities, and the reference library disagrees with it
on chains, ornaments and glow colour: the user-supplied w_soul_reaper.jpg carries a red glowing blade with
hanging chains and dangling ornaments, which is the treatment main called drift. The tier sprites disagree
with it too, a red edge at tier 1 and violet at tiers 2 and 3, with gold cracks on the blade in two of three.

The lesson is the one main gave in the same message, taken one step further. A lock that names nothing let
three scythes into one family. A lock that names lines but not the artifact that outranks the other artifacts
would do it again, more quietly, because it reads as settled. So: name the artifact, list every artifact that
claims authority for the same property, and if they disagree, say so in the record and ask before the lock is
written in force. Recording a conflict costs one message. Recording a wrong lock costs a redraw per row and
the user's trust in the reference library.

## A derived row carries a reproduction hash, not just a parameter record (2026-12-09)

A parameter record can be written after the fact and still be wrong, so the check that settles provenance is
re-running the tool from the record and comparing the output byte for byte. soul_reaper IDLE was checked that
way at 09:59: rebuilt sheet sha256 8b77c48f84ccb22064d1a9d9e9ea37fbda7727deb57bbf462c6c51d053a13db6, identical
to the committed cell sheet, params, brace and per-cell numbers equal. The record is in derived_rows.json under
the row's reproduction key, so the next person can repeat it in one command instead of asking.

Foundation could not find the params file at 09:58 although it was on origin/main from c719bde5. Two reasons
worth remembering: this checkout is sparse, so a plain directory listing misses files, and the file landed
about six minutes before the question was asked. Neither is a reason to answer "it is not there" from a
listing; `git ls-tree origin/main <dir>` is the check that does not depend on what is checked out.
