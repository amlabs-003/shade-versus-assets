# The identity lock: invariants, not a garment list

**The rule this document exists to enforce.** An invariant has to be measurable on the delivered asset. If the only way
to check it is to read the prompt that asked for it, it is a garment list wearing a different hat. So every feature the
character lock and the weapon lock state as fixed is listed here with the measurement that would check it on a delivered
frame, and the ones with no such measurement are listed as unmeasured rather than given a proxy that reads a hue band and
calls it identity.

**The model is the gold fracture web.** The character lock states "matte black plate carrying thin gold fracture lines in
a web across the chest, the pauldrons and the greaves". The measurement: gold pixels inside `head_box._mask`'s figure
mask, divided by the figure's own area, so a row turned away from the camera cannot read as a row with no gold. Known
case: soul_reaper ATTACK_1, where the web is unmistakable by eye, reads 5.61 per 1000 figure pixels; VICTORY reads 0.01
and BLOCK 0.17, and the visual check shows those lines running violet instead of gold. The limits are written beside the
number in `identity_feature_gold_web_2026-12-10.md`: a hue band, unvalidated against a hand count, gating nothing.

## What the locks state, and what can check it on a delivered frame

| stated feature | measurement that would check it | status |
|---|---|---|
| thin gold fracture lines across chest, pauldrons, greaves | gold px per 1000 figure px | **measured**, instrument unvalidated: ATTACK_1 5.61 down to VICTORY 0.01 |
| red rim light near side, violet rim light far side | colour of the silhouette's near and far edge bands | **measurable, not built** |
| spiky black hair with a violet underlayer | violet px per 1000 head-region px | **measurable, not built**: 49 to 225 per 1000 across two families, which is a range, not a pass |
| face in deep shadow, no readable features | mean luminance and local contrast inside the head region | **partly measurable**: luminance yes (37.5 to 55.8), "no readable features" is a judgement and is not a measure |
| no bare skin anywhere | skin-tone px inside the figure | **UNMEASURED, and the reason is decisive**: gold and skin share the same hue band. A warm fracture line reads as skin at 3.09 per 1000 on ATTACK_1, the frame with the most gold. The band cannot separate them, so no threshold on it can mean "no bare skin" |
| larger pauldron on the character's right shoulder | compare pauldron extents either side of the centre line | **measurable, not built** |
| four long spikes on each pauldron | count silhouette peaks on each pauldron's outer edge | **measurable, not built** |
| cap plate with four layered lames | count horizontal plate edges in the shoulder region | **not built, and probably not separable** at gameplay resolution |
| high dark collar, red lining near, violet far | collar band colour either side | **measurable, not built** |
| torn skirt whose tears read as tears, not a hem | no measurement named | **unmeasured** |
| build fixed by the stated ratios | figure height and limb ratios | **partly measured**: figure height is in `figure_box`; the limb ratios are not |
| the weapon is the same object in every row | `weapon_gate`'s class measures | **measured**: haft thickness calibrated 0.80 to 1.20, blade length 0.5 percent on declared angles, overlap and area report-only |
| no gold on the weapon | gold px inside the weapon mask | **measurable, not built** |
| five barbs along the outer edge at stated positions | count spine peaks along the outer edge | **not built** |
| five chain strands with one pendant each | connected components hanging from the crown | **not built** |
| five spiked star clusters down the haft | count clusters along the haft axis | **not built** |
| the layers are modular and none is fused | nothing: a flattened delivered frame has no layers | **unmeasurable on delivered assets by construction.** It is a claim about the source file, and the only place it can be checked is a layer breakdown, which is its own draw |

## What this table says

One feature is measured, and it found a defect. One is measurably unmeasurable, and saying so is worth more than the gate
it would have produced: a skin detector built on hue would have reported gold fracture lines as bare skin on the best
frame in the library. The rest are either not built yet or not measurable, and each one names which.

The next three to build, in order of what they would catch: the weapon's no-gold check (one mask, one count, and the
weapon is already isolated), the rim-light sides (two edge bands, and a swapped rim is visible at a glance), and the
pauldron side (a centre-line comparison, which catches a mirrored build).

Nothing here gates anything yet. A measure joins a gate after it has a defined instrument, a known case in both
directions, and its limits written beside its number - the standard blade length met at 0.38 percent on 51 real frames.
