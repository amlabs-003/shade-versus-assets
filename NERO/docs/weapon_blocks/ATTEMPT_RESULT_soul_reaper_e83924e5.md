# soul_reaper attempt draw paste_e83924e5: the four ratios, measured once

Status: **attempt, not a master, and not a baseline.** The draw failed the frame gate on detached barbs at the
star flash (five separate components in the alpha mask), so nothing here is a baseline for another draw and
nothing here is used to judge the family. It is measured because the four ratios are about head, waist and legs
and the detached barbs touch none of them, and because main asked for the master that comes back from the fixed
prompt to be measured once.

Source: `NERO/raws/soul_reaper/MASTER/paste_e83924e5/01_raw_rgba.png`, 1600x1600, prompt commit e83924e5,
prompt 9780 characters entered by synthetic paste and read back identical, one send in a fresh session, no
attachment.

Instrument: `manual_drift.py`, five hand-placed marks, not `character_drift.py`. The automatic screen measures
the haft as torso and the pauldron spikes as head width on this family, and it did both on 2026-12-09.

Marks: `e83924e5_manual_marks.json` beside this file; overlay `e83924e5_manual_drift_overlay.png`, inspected
after it was written. Read at 1:1 on two grid crops with a 10 px grid.

| ratio | baseline | measured | delta | verdict |
| --- | --- | --- | --- | --- |
| head_width | 0.134 | 0.149 | +11.2% | inside the 12% tolerance |
| head_height | 0.175 | 0.188 | +7.4% | inside |
| waist_span | 0.189 | 0.158 | -16.4% | **outside** |
| leg_length | 0.578 | 0.594 | +2.8% | inside |

Body height 1513 px (crown to sole), crown to shoulder 285 px, jaw to crown 250 px (reported, not compared).

## The waist is the one number that is out, and the row it is marked on is the soft part

Waist is marked at the sash row, y 660, spanning x 535 to 774. The narrowest row of the torso in this draw is
y 620, spanning 552 to 753, which would put waist_span at 0.133 and the delta at -30%. That row sits under the
haft and both hands, which is why the sash row was marked instead: a waist row crossed by a haft is a
measurement of the haft and the waist together.

So the honest statement is: on this draw the waist is between 0.133 and 0.158 of body height against a 0.189
baseline, and it is outside the tolerance on either reading. That is a real difference between this draw and the
war_hammer master the baseline came from, and it is not resolved by moving the mark to whichever row passes.

## The baseline is one master's drawing, so this is not yet a fact about the character

The build ratios the draws are judged against were measured on the approved **war_hammer** master, which is one
drawing. That makes two possibilities live at once, and they are kept apart here rather than one of them quietly
becoming the truth:

1. **This draw's waist is narrow.** The drawing drifted, the baseline is right, and the character is being drawn
   thinner at the waist than the spec says. Fix the draw.
2. **The baseline's waist is wide.** The war_hammer master is an outlier, the character spec's 0.189 is wrong,
   and these draws are drawing the character consistently. Fix the spec.

Main's rule, recorded on 2026-12-09: if two clean draws agree with each other and disagree with that baseline,
the baseline is the outlier and the character spec is what is wrong, not the drawings. One clean draw cannot
separate the two, and this attempt is not even that, since it failed the gate.

The test that separates them: measure the next draw that clears the gate the same way, with the sash row marked
and the narrowest row reported beside it. If its waist lands near this one, 0.133 to 0.158, the two draws agree
and possibility 2 is the answer. If it lands near 0.189, this draw was the outlier and possibility 1 is. Until
then the waist number is recorded as a measurement of one draw, not as a property of the character.

## The other results on this draw

- Handedness: **passes**. `handedness_check.py` reads the blade glow at x 1035-1390 against a body axis at
  807.9, reach left -227.1 and right 582.1, so the blade lies to the right of the figure, which is the side the
  block declares. This is the first draw made from a prompt that states the side in frame terms.
- Barbs: **fail**, and visibly so in the overlay. The white star flash at the blade root is drawn as a starburst
  with long thin spikes floating around it and detached from the blade, which is the defect the block now names
  in words.
- Framing: alpha box margins 18, 49, 13 and 16 px on a 1600 px canvas, clear of the 8 px floor, not clipped.
