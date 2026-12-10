# The redraw order, and what each family buys

2026-12-10, draw lane. A plan, not a draw. The ordering input is one thing only: **how well the instruments
read each family today.** Game priority is Main's to set and is not in here.

Why instrument readiness orders the work: a redraw that cannot be judged is a redraw that will be judged by
eye, and every eye verdict in this library's history has cost more than the draw did. So the families whose
numbers hold go first, and the ones that fight the finder wait for the finder.

## The order

| # | family | state | cells | what it buys | why it sits here |
| --- | --- | --- | --- | --- | --- |
| 1 | doom_axe | 2 rows drawn, pre-rebuild | 14 | 14 current cells and a first proof that the rebuilt text draws right, on the smallest surface in the library | Instruments read it cleanest of the drawn set: ground 14 of 14, no clip, extent spread 1.17x (175-205 px), the tightest in the library. A wrong turn costs 14 cells, not 80 |
| 2 | twin_fangs | 3 rows drawn, pre-rebuild | 18 | 18 current cells, and the second-smallest surface to prove the route | Ground 18 of 18, no clip, extent 1.25x, weapon exclusion succeeds on 11 of 18. Its master is also the one whose anatomy refusal is a clean refusal rather than a crash |
| 3 | void_spear | 13 rows drawn, pre-rebuild | 80 | 80 current cells, and the first full-size family drawn from the rebuilt text | Best-instrumented of the three full families: extent 1.46x, ground 75 of 80 with all five exceptions airborne, no clip, exclusion 39 of 80. The full-size rehearsal where the finder mostly holds |
| 4 | soul_reaper | 13 rows drawn, pre-rebuild | 80 | 80 current cells, plus the first family where a row is judged part by part rather than by extent | Second of the full families, and it waits on one finder fix: its master is a 760 px canvas and the anatomy instrument crashes on it (IndexError, not a refusal). Ground 73 of 80, extent 1.69x, two rows' head readings collapse to 0.005 |
| 5 | shadow_blade | 13 rows drawn, pre-rebuild | 80 | 80 current cells, and the family that forces the component choice to be fixed | Worst instrument behaviour in the library: extent 5.25x with the finder returning fragments (BLOCK 142 px, ATTACK_1 202 px against 500-750 elsewhere), head reading 0.578 on RUN, exclusion 33 of 80. Drawing it before the finder is fixed buys 80 cells nobody can certify |
| 6 | war_claws | never drawn | 80 | A whole new family, 80 cells, from a master that already exists | Its master reads badly in exactly the way shadow_blade does: weapon 167 px, 0.208 of the figure, exclusion failing. Drawing it is cheap because there is nothing to throw away; judging it is not, until the component choice is stable |
| 7 | war_hammer | never drawn | 80 | A whole new family, 80 cells | Its master crashes the anatomy instrument (854 px canvas) and the weapon finder refuses on it outright, so nothing can be judged part by part until the finder is fixed on a canvas narrower than 1024 |
| 8 | twinblade | never drawn | 80 | A whole new family, 80 cells | It has no usable master to draw from: `master_twinblade.png` is 1024x512 with a 239 px figure, which is not a single-frame hero master. A master has to exist before a row can |

Totals: five families to redraw from rebuilt text (272 cells to replace), three to draw from nothing
(240 cells that do not exist), 512 cells of animation work against the 640 the brief asks for. The
remaining 128 are the three families' masters and the frame counts that differ from the brief's 13 rows.

## The instrument work that the order depends on

None of this is drawing, and each one is a separate fix owned by the lane that owns the tool. Listed in
the order they block the plan:

1. **The anatomy instrument crashes on canvases narrower than 1024 px.** `hand_locator.profile` bounds its
   index against the module constant `N = 1024` instead of the frame it was given, so on the 760 px
   soul_reaper master and the 854 px war_hammer master it raises `IndexError` instead of refusing. Two of
   the eight families cannot be measured part by part until this is a refusal or a bounds-correct read.
   Found here, not fixed here: it is foundation's file.
   **Fixed 2026-12-10 02:3x, foundation lane.** `profile()` now bounds against the frame it was given, and the
   anatomy wrap turns an unreadable frame into a refusal with a code instead of an exception:
   `frame_not_readable` when the frame cannot be read, `no_figure` when no figure is found. Verified on the four
   masters: soul_reaper reads (haft 39.5 degrees), war_hammer and twinblade refuse `no_fist`, the void_spear
   6x1024 strip refuses `no_head_box`. A refusal is a result the row can carry; a crash was not. The read is
   still UNVALIDATED against a known grip answer, because the tree holds no single gameplay frame to check it
   against, so it is a report and the first redrawn family supplies that frame.
2. **The weapon component choice is unstable**, which is why shadow_blade BLOCK reads 142 px and its master's
   family cousin war_claws reads 167 px. Until it is stable the extent column is a fact about the finder,
   not about the drawing, and it says so on every row.
3. **The collar-top measure refuses on 268 of 272 cells** (98.5 per cent). It is not a result, it is a
   refusal: the socket finder needs a haft that crosses the body, and a spear stood on its butt or an axe at
   rest gives it nothing to fit a rod to. No part-by-part weapon measure exists at library scale until that
   is answered.
4. **`figure_head`'s head box widens or collapses on named rows**: 0.578 shadow_blade RUN, 0.517 soul_reaper
   HIT, 0.494 soul_reaper RUN, 0.404 void_spear RUN, and 0.005 on soul_reaper WALK and DEATH. Those rows are
   named rather than averaged in, and a redraw that lands on one of them cannot be judged on the head until
   the box is fixed.

## What this plan does not say

It does not say the method is broken. The measurement says the opposite: 255 of 272 cells stand on the
declared ground line with every exception an airborne pose, 270 of 272 are clean at the 2 px clip rule, and
the tall rows inside each family sit within 4.5 to 10 per cent of each other on body height. What the
redraw buys is the rebuilt weapon text, which no shipped row was drawn from.
