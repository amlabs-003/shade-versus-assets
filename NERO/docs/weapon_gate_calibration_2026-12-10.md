# weapon_gate: where the accepted set actually sits, 2026-12-10

`weapon_gate` fails all 44 delivered sheets. Two causes fit that - the locator that feeds the measures misses the head, or
the thresholds were set against a master the drawings do not reproduce - and this is the distribution that separates them.
`NERO/tools/weapon_gate_distribution.py` judges every delivered sheet in process, records each measure per frame, and
splits the distribution by whether `head_box` fired on that frame.

223 frames over 44 sheets. The locator fired on 107 and did not fire on 116 - so on half the frames a measure is a
number about nothing, and the gate's output cannot currently tell those apart from a real one.

| measure | n | min | p10 | median | p90 | max | not-fired median | not-fired p90 |
|---|---|---|---|---|---|---|---|---|
| head overlap (iou) | 223 | 0.059 | 0.205 | 0.433 | 0.732 | 0.939 | 0.480 | 0.728 |
| head area | 223 | 0.210 | 0.486 | 0.757 | 1.027 | 1.474 | 0.783 | 1.079 |
| haft angle vs forearm | 223 | 0.010 | 0.840 | 7.060 | 284.380 | 353.970 | 10.640 | 285.150 |
| haft thickness | 223 | 0.549 | 0.857 | 1.000 | 1.131 | 2.219 | 1.000 | 1.220 |
| blade length | 223 | -0.276 | -0.238 | -0.130 | 0.046 | 0.183 | -0.139 | -0.028 |
| blade width | 223 | -0.907 | -0.435 | -0.083 | 0.070 | 3.591 | -0.028 | 0.116 |

## What the split says, and the fate of each measure

**head overlap - fixed.** The frames where the locator did not fire have a *higher* median (0.480) than the frames where it
did (0.433). A measure of head placement cannot behave that way: if it were measuring the head, the group without a located
head would sit at the bottom. So this number is not measuring the head, and no threshold on it means anything.

**head area - fixed, same reason.** 0.757 against 0.783. It does not separate the groups either.

**haft angle vs forearm - fixed.** p90 is 284 degrees in both groups and the maximum is 354. The values are unwrapped: an
angle a few degrees one way from 0 is recorded near 360, so the gate sees a 300 degree error on a correct drawing. This is
a bug independent of any standard, and it has to be fixed before the measure can be read at all.

**blade length - calibrated from the accepted set.** Both groups sit at -0.130 and -0.139 with p10 at -0.238 and p90 at
+0.046: the accepted drawings are about 13 percent short of the master, consistently. A 4 percent tolerance around the
master fails the accepted set by construction. The floor belongs where accepted work sits.

**haft thickness - calibrated from the accepted set.** Median 1.000 in both groups with p90 at 1.13 and 1.22. This measure
does separate in the sense that the accepted set is tightly around 1.0; a tolerance taken from the accepted spread is
meaningful here.

**blade width - report-only.** Accepted values run -0.907 to +3.591 with a median of -0.083. A spread that wide cannot
produce a threshold that means anything, so it gets the same demotion the ink box width got, for the same reason.

## Caveats that limit what this table can be used for

- The 44 sheets span eight families and several weapon classes, and each class carries its own thresholds. The table pools
  them. A per-class distribution is what a threshold should be calibrated from, and this table is not that.
- `head_box`'s fire rate is itself a fault under investigation (189 of 318 anim cells, 15 of 23 t3 sprites). The fired group
  is "the locator fired", not "the locator fired correctly".
- No threshold is changed by this document. Calibration is per class, and it comes after the three fixed measures.

## The line worth keeping

0 of 44 delivered sheets would have passed this gate, and nobody noticed because nobody ran it on delivery. It is the
third gate tonight found measuring the wrong thing, and the strongest argument for running every gate once over the
delivered set before trusting it on new work.
