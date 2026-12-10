# The identity lock: invariants, not a garment list

**The rule this document exists to enforce.** An invariant has to be measurable on the delivered asset. If the only way
to check it is to read the prompt that asked for it, it is a garment list wearing a different hat. So every feature the
character lock and the weapon lock state as fixed is listed here with the measurement that would check it on a delivered
frame, and the ones with no such measurement are listed as unmeasured rather than given a proxy that reads a hue band and
calls it identity.

**The model is the gold fracture web, and it is also the model of what goes wrong.** The character lock states "matte
black plate carrying thin gold fracture lines in a web across the chest, the pauldrons and the greaves". The first
measure was gold pixels inside the figure mask per 1000 figure pixels, and it reported the web missing from soul_reaper
BLOCK and VICTORY at 0.17 and 0.01 against ATTACK_1's 5.61. That finding is withdrawn. Both rows carry the web: BLOCK in
a cream-gold whose blue channel is 112 where the band required below 95, VICTORY in a paler bone-gold. The band accepted
one saturation of gold and called the others absent, and the violet it read was the rim light, which a 12 px erosion of
the figure mask collapses from 32.94 to 1.40 while gold survives the same erosion at 5.61 to 3.30. The replacement is a
warm-line count with the weapon removed and the silhouette eroded, and it reads a web on all 44 rows of all five families.
Numbers, tables and limits in `identity_feature_gold_web_2026-12-10.md`.

## What the locks state, and what can check it on a delivered frame

| stated feature | measurement that would check it | status |
|---|---|---|
| thin gold fracture lines across chest, pauldrons, greaves | warm-line px per 1000 armour px, weapon excluded, silhouette eroded | **measured, present on all 44 rows of all five families**: 1.09 to 21.15 per 1000, and the colour of the lines varies from (187,64,40) to (189,168,112), which is a constancy question and not a missing feature. The earlier two-row failure is withdrawn |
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
| no gold on the weapon | gold px inside the weapon mask | **measured, and it cannot be a gate as built**: it reads a warm edge highlight as gold. 12.56 per 1000 on shadow_blade WALK f7, 11.66 on doom_axe WALK f1, and the counted pixels are a dashed line down the cutting edge and the bright rim of the crescent, not trim. Every IDLE row reads 0. Known cases both ways (0 clean, 576 dirty on a painted patch) in `identity_scan --self-test` |
| five barbs along the outer edge at stated positions | count spine peaks along the outer edge | **not built** |
| five chain strands with one pendant each | connected components hanging from the crown | **not built** |
| five spiked star clusters down the haft | count clusters along the haft axis | **not built** |
| the layers are modular and none is fused | nothing: a flattened delivered frame has no layers | **unmeasurable on delivered assets by construction.** It is a claim about the source file, and the only place it can be checked is a layer breakdown, which is its own draw |

## A row's frame 1 is a drawing, not a standard

Every weapon measure in the gate is taken against the row's first frame. On shadow_blade ATTACK_1 that frame reads
31.48 px of haft while the other five read 15.53 to 16.55 - five drawings agreeing with each other to within about six
percent, divided by one that is nearly twice their width. The gate was failing them for disagreeing with the outlier.

So the reference is split into the two questions it was always two of, and frame 1 stops being special in both:

- **Consistency within the row**: the reference is the row's own median haft width, and the question is whether a frame
  departs from its row's consensus. That catches a locator that jumped to another structure. It cannot catch a row that
  is uniformly wrong, and it does not try.
- **Correctness against the weapon**: the reference is the weapon's own sprite, whose haft width is a property of the
  design and not of any drawing, scaled by the row's declared scale. shadow_blade ATTACK_1: sprite 19.48 px at scale
  0.74519 gives an expected 14.51 px, and the frames read 1.054 to 1.160 of it, with one at 2.752. That is the number
  that says whether the drawn haft is the specified weapon.

Where a row's provenance names no sprite, the second check reports that it is not checked rather than falling back to
frame 1. The haft gate stays in the waiting column until the sprite reference is proved the way the others were.

**Every haft number in this document is withdrawn, 2026-12-10.** The thickness ratios, the continuous widths, the
station widths, the master's 31.48 against 15.53 to 16.55 and the sprite's 19.48 against an expected 14.51 were all
measured on a component that is not the haft: the selector keeps every mask pixel under 32 px thick, which is 30,320 of
the figure's 38,478 pixels on shadow_blade ATTACK_1 frame 1, and returns a 12,504 px piece of the figure in a 384 by
212 box. They are kept here rather than deleted so the old figures and the withdrawal are found together.

**And there is a larger caveat under all of that, found on 2026-12-10:** the component the haft measures are taken on is
not the haft. On shadow_blade ATTACK_1 frame 1 it is 12,504 px in a 384 by 212 box, a piece of the figure, because 79
percent of the character's mask passes the "under 32 px thick" rule that selects it. So the haft thickness ratio, the
continuous width and the station widths are measurements of armour rather than of a grip, and none of them is evidence
about the weapon. The isolation has to be rebuilt from the hand point and the declared blade angle in the row's own
provenance before any haft number means anything.

## What this table says

One feature is measured and it turned out to be present everywhere; the check that said otherwise was the defect. One
is measurably unmeasurable, and saying so is worth more than the gate it would have produced: a skin detector built on
hue would have reported gold fracture lines as bare skin on the best frame in the library. Two are built and refused as
gates for stated reasons rather than quietly dropped: the weapon's no-gold band, which reads an edge highlight, and the
figure's gold web, which reads a warm line but not the shape or the constancy of one. The rest are either not built yet
or not measurable, and each one names which.

The next two to build, in order of what they would catch: the rim-light sides (two edge bands, and a swapped rim is
visible at a glance), and the pauldron side (a centre-line comparison, which catches a mirrored build). The weapon's
no-gold check is built and waiting on a band that can tell trim from an edge highlight; the separator to try is the same
one that worked on the figure, eroding the object's own mask so that a line on the silhouette and a line on the body are
different populations.

Nothing here gates anything yet. A measure joins a gate after it has a defined instrument, a known case in both
directions, and its limits written beside its number - the standard blade length met at 0.38 percent on 51 real frames.

## The haft, both measures side by side

This is the clearest evidence in the tree for what the haft line was about, so the two numbers go next to each other.

On shadow_blade ATTACK_1 frame 3 the old measure - a global thinness threshold and then the largest connected component
of it - fails the frame at **0.62 of the master**, outside the 20 percent band. The frame is a good drawing. The measure
was reading armour, and on that frame the piece it happened to catch was a different piece.

On the same frame the grip profile, taken as run lengths across the row's own declared blade angle from the row's own
hand point, reads **1.022 to 1.054** against the weapon's own sprite at the row's declared scale.

One measure called a delivered frame wrong by 38 percent; the other, on the same pixels, found the haft within six
percent of the weapon it was drawn from. A false failure is as bad as a false pass, and this is what it looks like when
the two are printed together.

