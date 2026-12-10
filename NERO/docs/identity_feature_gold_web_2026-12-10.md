# The gold fracture web is missing from two delivered rows

**Status: recorded, not actioned.** No redraw is queued. Drawing costs Muse and the pool is the question he has not
answered, so this waits behind that answer with everything else. What is written here is what was measured, with the
instrument, so the next lane does not rediscover it.

## What the prompt states

The character lock in every frame prompt states, as fixed: "matte black plate carrying thin gold fracture lines in a web
across the chest, the pauldrons and the greaves, each line running gold at the edge of the crack and warmer orange where
it crosses, and the gold belongs to the armour and never to the weapon", and the lock adds "Never ... a different build".
So the gold web is a character identity feature stated as holding in every row.

## What the delivered rows show

Gold pixels inside the figure, normalised by the visible figure's own area, median of each row's frames, soul_reaper:

| row | gold per 1000 figure px | violet per 1000 figure px |
|---|---|---|
| ATTACK_1 | 5.61 | 32.94 |
| DEATH | 4.19 | 27.56 |
| WALK | 2.95 | 32.02 |
| ATTACK_2 | 2.86 | 36.34 |
| RUN | 2.65 | 32.40 |
| GET_UP | 2.53 | 8.90 |
| FALL | 1.95 | 25.08 |
| SPECIAL_ATTACK | 1.57 | 8.94 |
| IDLE | 1.14 | 6.70 |
| HIT | 0.95 | 4.21 |
| JUMP | 0.46 | 2.12 |
| BLOCK | 0.17 | 33.92 |
| VICTORY | 0.01 | 34.48 |

The raw count falls smoothly from 1061 to 2, which on its own would be a camera-angle artefact: a row turned away shows
less chest and less greave and therefore less gold. Normalised by the figure's own area the fall does not flatten out -
ATTACK_1 5.61 against BLOCK 0.17 and VICTORY 0.01 is a factor of 33 and 561. So this is not how much armour faces the
camera.

Violet is at the family's normal level in both rows (33.92 and 34.48 against a family range of 2.12 to 36.34), so the
lines are not absent from the drawing: the visual check on soul_reaper VICTORY f2 shows the fracture lines running violet
where ATTACK_1 f1 shows them gold. The feature is there in the wrong colour on two rows, which is the identity lock's
failure mode exactly: a fixed feature that a person can see is wrong on the delivered asset.

JUMP at 0.46 is a third row below the pack but not by two orders of magnitude, so it is recorded as low rather than as
missing.

## The instrument, and what it has not earned

The measure is a colour test on a hue band inside `head_box._mask`'s figure mask: gold is `R>140, G>95, B<95, R>G+30,
G>B+25`; violet is `B>120, R>80, B>G+45, R>G+20`. It reproduced the answer already visible by eye on ATTACK_1 (gold on
the greaves and across the skirt) and separates the rows by two orders of magnitude, but it has not been validated
against a hand count, and a hue band inside a mask can read warm rim light as gold. **It gates nothing until it gets the
blade-length treatment**: a defined measure on a known case, both directions, and the number written down with the
instrument that produced it.

## Why it is here

It is the first concrete evidence for what the identity lock should contain, and it came from looking at an image rather
than from any number in the gate tables. The invariants that matter are the ones a person can see are missing, and each
of them needs a measure that runs on the delivered asset rather than on the intent behind it.
