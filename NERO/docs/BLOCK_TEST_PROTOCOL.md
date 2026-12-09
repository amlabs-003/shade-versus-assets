# Does the block alone carry the weapon?

The test run on each rewritten family block. It is identical for all eight families so the results
compare rather than read as eight judgements. Nothing is attached in this test.

## Why it exists

Three families drawn on 2026-12-09 (soul_reaper, doom_axe, war_hammer) came back with generic dark
weapons carrying the armour's gold veins, whatever reference was attached. The pairs recorded at
`NERO/raws/*/MASTER/ab_2026-12-09/` show the attachment moving framing and sometimes construction
while the block decided the palette and ornament. So the block is the lever, and the question is
whether it can carry a specific weapon on its own.

## Procedure, per family

1. Flatten `NERO/prompts/weapon_showcase/<family>_t1.txt` to one line. Append the two standing
   clauses: the head is bare with the face in deep shadow and no readable features; any chain stays
   attached to the hand or the weapon. The prompt file itself is not edited.
2. One send on a fresh page load, **nothing attached**. Never a second send in the same page session.
3. Save the raw the moment it lands, under `NERO/raws/<family>/MASTER/block_test/`.
4. Prepare with `python3 NERO/tools/prep_master.py <family> --raw <path to the raw>`. Then look at the
   placement line before any pixel work: if the alpha box starts at y 0, or comes within a few pixels of
   any canvas edge, stop and report it. A clipped weapon is a failed draw, not a master with a defect, and
   the frame gate does not catch it because it checks components and placement rather than the canvas edge.
   This is the check that was missing on the first two soul_reaper block tests; it now sits here so it is
   not missed again on any family.
5. Inspect at full size, then read every region of the weapon at 12x, not the blade alone. The regions are:
   the crown and its spikes and counter-blades, the blade's spine, the haft over its whole length (both its
   finish and anything mounted on it), the ferrule, the chains and every charm on them, and the grip where
   the hands meet the haft. Twice on soul_reaper a defect sat in a region the read skipped, once cream-gold
   veining on the lower haft and once a row of barbs mounted on the haft instead of the spine, so the list is
   the check rather than the blade.
6. Compare against the family reference under `NERO/reference/weapons/` at full size, and answer
   four questions yes or no, each with what differs:

   - **construction**: head shape, how many bits or blades, the socket, the butt, the grip.
   - **silhouette**: does the weapon read as itself at 128 px tall against a dark ground.
   - **ornament**: are the reference's named ornaments present, skull, scrollwork, chains, ribbons,
     gems, barbs, spikes.
   - **glow colour**: does the weapon carry the reference's glow colour as a colour, with no aura
     painted on.

7. Answer the **gold-veins tell**: are gold fracture veins on the weapon. If they are, the block is
   missing the sentence that forbids them, not the drawing is bad.
8. Record in one file per family: reference path, prompt thread, the four verdicts, the gold-veins
   answer, and one line naming what the block is missing.

## What the result means

- All four yes on every family: the block carries the weapon, nothing is ever attached again, and
  the pipeline has one input that can be diffed.
- Construction and silhouette yes, ornament and colour no: the block carries shape but not finish,
  and the missing finish has to be written into the blocks in words the model will draw, not left to
  a reference.
- Construction no: a text block at this level of specificity cannot carry a specific weapon, and the
  approach needs rethinking before eight blocks are written.

No master is promoted from this test. It tests the block, not the drawing.

## The reporting order, fixed

Every report on a weapon goes through it in this order and says a line for each, so a part cannot be
skipped without the omission being visible in the report itself:

1. blade or head
2. spine
3. crown or socket
4. haft, top to bottom
5. ferrule
6. chains
7. charms
8. ribbons
9. glow

The two soul_reaper misses that led to this both sat in step 4, because the read covered the part named in the
question and not the whole object.

## Framing: tight is acceptable, clipped is the only failure

Ruling of 2026-12-09. A raw whose subject sits inside the canvas with a small margin (measured at 18/49/13/16 px on the 1600 sheet at commit 8fdd2ff3) is tight, not defective: the fit rescales to the body height and nothing was lost. Clipping is the failure, because those pixels were never drawn. Do not spend a draw on margin, and do not record a tight raw as a defect. The 102 px quantity clause is dropped.
