# Drawing brief

Every row that fails the governing measure, one line each, with the number to draw towards.
Taken 2026-12-09 at instrument commit ccffd77f. Limits: docs/CLASS_LIMITS.md.
Measure: band centroid on the body box of frames aligned to the body silhouette by translation only, figure height as the denominator, adjacent frames only

## The count

| | frames | rows |
| --- | --- | --- |
| the brief asks for | 640 | 104 |
| exist in the tree | 218 | 34 |
| judged | 218 | 34 |
| on a passing row | 123 (56.4% of judged, 19.2% of the brief) | 19 |

A frame on a passing row has had its hips and legs bands measured on the body mask of
registration-aligned frames, and its foot slide judged where the brief plants the feet. It has
not been looked at: identity drift, a fused grip, a wrong-reading weapon, a filler duplicate
and a merely ugly frame all pass. The frames the brief asks for that no row exists for are
absent, not failing.

## Failing rows

| family | row | frames | hips step px | hips rev | legs step px | legs rev | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| doom_axe | IDLE | 6 | 17.4 | 1 | 55.7 | 3 |  |
| doom_axe | IDLE | 6 | 11.7 | 0 | 4.8 | 0 |  |
| doom_axe | IDLE | 6 | 4.3 | 0 | 5.8 | 0 |  |
| shadow_blade | IDLE | 6 | 42.0 | 3 | 109.3 | 3 |  |
| shadow_blade | SPECIAL_ATTACK | 10 | 143.4 | 5 | 241.6 | 8 |  |
| shadow_blade | WALK | 8 | 51.6 | 4 | 222.6 | 5 |  |
| soul_reaper | BLOCK | 4 | 32.0 | 0 | 53.3 | 2 |  |
| soul_reaper | IDLE | 6 | 9.2 | 1 | 4.2 | 0 |  |
| twin_fangs | RUN | 8 | 108.5 | 5 | 23.9 | 3 |  |
| void_spear | BLOCK | 4 | 10.9 | 2 | 30.7 | 1 |  |
| void_spear | DEATH | 6 | 60.3 | 2 | 70.4 | 2 |  |
| void_spear | GET_UP | 5 | 43.4 | 2 | 103.1 | 3 |  |
| void_spear | IDLE | 6 | 11.9 | 1 | 12.1 | 3 |  |
| void_spear | RUN | 8 | 87.7 | 4 | 78.3 | 4 |  |
| void_spear | VICTORY | 6 | 14.3 | 2 | 100.9 | 2 | foot slide recorded and unjudged |

The step limits are fractions of each row's own aligned figure height, from docs/CLASS_LIMITS.md;
the instrument prints the px limit for the row it is judging. Do not draw to a number from
another row's height.

## doom_axe IDLE, the three rows, each failing a different way

Written per row because a redraw aimed at the wrong band is a wasted draw. These are not three
copies of one defect and the shoulder-reversal story that was going round does not fit them.

- **IDLE v01** (6 frames): hips 17.4 and legs 55.7 against a 5.4 limit, plus a foot slide of 123.4
  against 37.2. Fails on both band steps and on the slide. The feet move and the legs carry the body
  with them; the reversals are clean.
- **IDLE v02** (6 frames): hips 11.7 against 5.4. Fails on the hips band only; legs 4.8 passes, the
  reversals pass and the slide passes. The body shifts sideways in a row where it should not move.
- **IDLE v03** (6 frames): legs 5.8 against 5.4 and head and shoulder reversals 3 against 1. Fails on
  a small leg step and on oscillation in the top bands. On doom_axe the top-band oscillation is
  usually the axe head entering the band rather than the head moving, so look there first.

## What the deadband did and did not do

The reversal deadband is 0.006 of figure height, the idle class's own noise floor. It took
soul_reaper VICTORY's hips from three reversals to none and BLOCK's from one to none, and it
left doom_axe IDLE v03 at three head and shoulder reversals, which are steps above the deadband
and therefore real oscillation in the top bands rather than noise.

## Families with no rows

- twinblade (double blade): 0 of 80 frames.
- war_claws (claws): 0 of 80 frames.
- war_hammer (hammer): 0 of 80 frames.
