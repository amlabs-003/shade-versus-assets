# The redraw order, and what each family buys

2026-12-10, draw lane. A plan, not a draw. The ordering input is one thing only: **how well the instruments
read each family today.** Game priority is Main's to set and is not in here.

Why instrument readiness orders the work: a redraw that cannot be judged is a redraw that will be judged by
eye, and every eye verdict in this library's history has cost more than the draw did. So the families whose
numbers hold go first, and the ones that fight the finder wait for the finder.

**This order was re-checked after the weapon-extent measure was retired the same night** (see
`LIBRARY_STATE_2026-12-10.md`). Extent was one of its inputs and the order does not rest on it: the ranks
below are set by ground-line agreement, the clip gate, how often the finder can find a weapon at all on a
cell, how many rows read a head near the 0.190 the master calibrates, and whether the anatomy instrument
answers, refuses or crashes on the family's own master.

## The order

| # | family | state | cells | what it buys | why it sits here |
| --- | --- | --- | --- | --- | --- |
| 1 | doom_axe | 2 rows drawn, pre-rebuild | 14 | 14 current cells and the first proof that the rebuilt text draws right, on the smallest surface in the library | Reads cleanest of the drawn set: ground 14 of 14, no clip, both rows' head readings inside the family range, weapon found on 8 of 14 cells, anatomy refuses cleanly. A wrong turn costs 14 cells, not 80 |
| 2 | twin_fangs | 3 rows drawn, pre-rebuild | 18 | 18 current cells, and the second-smallest surface to prove the route | Ground 18 of 18, no clip, every row's head reading inside range (0.134 to 0.199), weapon found on 11 of 18, anatomy refuses cleanly on all three rows |
| 3 | void_spear | 13 rows drawn, pre-rebuild | 80 | 80 current cells, and the first full-size family drawn from the rebuilt text | Ground 75 of 80 with all five exceptions airborne, no clip, weapon found on 39 of 80. The full-size rehearsal where most rows read normally: two of thirteen rows give a bad head reading rather than five |
| 4 | soul_reaper | 13 rows drawn, pre-rebuild | 80 | 80 current cells, plus the first family where a row is judged part by part rather than by a whole-frame number | Ground 73 of 80, no clip after tonight's re-pad, weapon found on 35 of 80, and five of thirteen rows give a head reading that is a box rather than a head. It also waits on the anatomy instrument: its master used to crash it, and the fix landed tonight at a4bc0b586 but the read is unvalidated until a redrawn frame supplies the known answer |
| 5 | shadow_blade | 13 rows drawn, pre-rebuild | 80 | 80 current cells, and the family that forces the weapon finder to be fixed | Worst instrument behaviour of the drawn set: weapon found on 33 of 80, a row whose head reads 0.578, and a sweep tonight where the component drifts 10 to 13 px between adjacent scales. Drawing it before the finder is fixed buys 80 cells nobody can certify |
| 6 | war_claws | never drawn | 80 | A whole new family, 80 cells, from a master that already exists | Its master reads badly in the way shadow_blade does: the weapon finder returns a 167 px mass and the exclusion fails outright. Cheap to draw because there is nothing to throw away; not cheap to judge |
| 7 | war_hammer | never drawn | 80 | A whole new family, 80 cells | Its master crashes the anatomy instrument (854 px canvas, before tonight's fix) and the weapon finder refuses on it, so nothing can be judged part by part until the finder is proven on this family's own frames |
| 8 | twinblade | never drawn | 80 | A whole new family, 80 cells | It has no usable master to draw from: `master_twinblade.png` is 1024x512 with a 239 px figure, which is not a single-frame hero master, and Main's ruling is that it gets a fresh 1024x1024 master rather than an upscale. A master has to exist before a row can |

Totals: five families to redraw from rebuilt text (272 cells to replace), three to draw from nothing
(240 cells that do not exist), 512 cells of animation work against the 640 the brief asks for.

## The instrument work that the order depends on

None of this is drawing. Two of the four are already fixed as of a4bc0b586:

1. **FIXED.** The anatomy instrument crashed on canvases narrower than 1024 px, bounding against the module
   constant instead of the frame it was handed. It now bounds correctly and refuses with a code. The read
   itself is still unvalidated by decision: no manufactured fixture, the first redrawn family supplies it.
2. **OPEN.** The weapon component choice is unstable: the same artwork at scales 0.0025 apart returns the
   whole figure instead of the weapon on the pinned reference case, and on a real shadow_blade row the
   component drifts 10 to 13 px between adjacent scales. This is what retired the extent measure and it is
   the first thing to fix before any family is judged on a weapon number.
3. **OPEN.** The collar-top measure refuses on 268 of 272 cells, 98.5 per cent. Not a result, a refusal: the
   socket finder needs a haft that crosses the body. No part-by-part weapon measure exists at library scale.
4. **OPEN.** `figure_head`'s head box widens or collapses on named rows: 0.578 shadow_blade RUN, 0.517
   soul_reaper HIT, 0.494 soul_reaper RUN, 0.404 void_spear RUN, 0.005 on soul_reaper WALK and DEATH.

## What this plan does not say

It does not say the method is broken. The measurement says the opposite: 255 of 272 cells stand on the
declared ground line with every exception an airborne pose, 270 of 272 are clean at the 2 px clip rule, and
the tall rows inside each family sit within 4.5 to 10 per cent of each other on body height. What the
redraw buys is the rebuilt weapon text, which no shipped row was drawn from.
