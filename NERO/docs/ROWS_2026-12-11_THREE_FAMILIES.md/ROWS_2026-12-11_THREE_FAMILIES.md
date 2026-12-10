# The three missing families: rows built, and the two decisions behind them

Written 2026-12-11 by the motion lane, for whoever builds the next rows. twinblade, war_claws and war_hammer had
sprites at all three tiers and no rows at all; they now have 39 rows and 258 cells, built from the sprites by
transform and compositing only, and every row passes the reproduction measure.

## 1. The decisions, with the reason next to each

**No t1 and t2 rows for the five families that already have rows.** The built families are composed from the family
master, which is tier-neutral by construction, so composing a t1 and a t2 row from it would produce three identical
tiers wearing three different names. That is worse than an absent row: an absent row is visible in the manifest, and
three identical rows are not. Tier rows need tier sprites as their source, which is a separate decision about whether
the animation is meant to change with the tier at all.

**twinblade does NOT split per hand, reversing the call made at 01:18.** The reason is in the artwork rather than in
the plan: the twinblade's two blades are joined by the chain into ONE connected object. Measured on
`weapon_twinblade_t3_sprite_v03.png` at alpha >= 24 the largest component is 217,221 px and the next largest is 6 px,
so there is no second object to isolate. twin_fangs split per hand because its master draws one dagger twice, in two
components of 123,172 and 123,216 px, and the declared-grip composer selects a hand's object by growing the ink from
that hand's declared point. On the twinblade that growth reaches the whole chained weapon from either grip, so a
per-hand pair of rows would be two copies of the same weapon, not a weapon in each hand. Cutting the chain to make
two objects would be editing the drawing, and this lane composes, it does not draw.

## 2. The three grip declarations

Each family gets `<family>_grip_declaration.json` beside its sprites, with the declared point, the measured axis, the
carry and a 3x evidence crop. The point is a person's declaration on a drawing; the axis is measured, because the
declared point is the pivot the whole row turns about and a pivot off the axis makes the weapon orbit instead of turn.

| family | sprite the row is composed from | grip px | carry | reach | scale |
| --- | --- | --- | --- | --- | --- |
| twinblade | `t3/weapon_twinblade_t3_sprite_v03.png` | (169, 430) | 0 | 700 | 1.23894 |
| war_claws | `t3/weapon_war_claws_t3_sprite_v03.png` | (493, 505) | 0 | 220 | 0.46908 |
| war_hammer | `t3/weapon_war_hammer_t3_sprite_v04.png` | (504, 470) | 180 | 560 | 1.26126 |

Three notes that a successor will otherwise have to rediscover.

**The twinblade's carry is 0, not the 180 the other head-up masters use.** Its chain is drawn looping BELOW the grip,
so a 180 turn puts the chain arching over the hand in the idle, which is not a pose a chain can hold. The drawn
orientation is also the honest one for the reach: the furthest ink from the grip is the far end of the chain (565 px),
not the held blade's tip (405 px), and 700 px is the family's reach in the weapon manifest, which for a chained
weapon is the chain's length. With carry 0 the scale realises 700 px along the chain and the placement guard measures
it there.

**The war_hammer's carry is decided by which end the reach is measured to, not by counting ink.** A hafted weapon has
ink above and below the hand, so the "more ink above the grip" rule that works on a sword gives the wrong answer: the
head is above the grip and the haft runs on below it to a butt spike. The head is the end that strikes and the end the
manifest's 560 px measures, so the carry is 180.

**war_claws has no haft to close a hand on.** Its declared point is the wrist, on the gauntlet's measured axis, because
that is the joint the claws sweep around. The declaration check's "the run at the declared row is at most a quarter of
the weapon's widest row" rule is marked not applicable for this family: no row of a gauntlet is that narrow, and the
substitute rule is that the point sits on the measured axis at the wrist.

## 3. What was built, and the measure

39 rows, 258 cells: 13 animations x 3 families. Cells are per row, sized to that row's own ink plus the declared 40 px
edge on the 64 grid, with `layer_origin_offset_px` in the sidecar mapping each cell back into the 1536 character cell
at body centre x=758 and ground y=1360.

Every row passes the reproduction measure, swept with `reproduce_row.py --sweep`, which found 39 rows by both layouts
and measured all 39:

- worst gap -0.0016 (twinblade HIT, 0.9904 against a ceiling of 0.9907), best +0.0002 (war_hammer SPECIAL_ATTACK)
- every row inside the 0.005 margin, none at or above its own ceiling by more than 0.0002

The twinblade's cells are large, up to 2432x2176, and that is the fit rule meeting a chained weapon: the grip sits
between the held blade and the chain, so the ink extends about 500 px one way and 700 px the other and the whole
object turns about that point. A sword's envelope barely changes as it turns; a chained weapon's sweeps a disc.

## 4. How to rebuild any row

```
python3 NERO/tools/frames/derive_from_declaration.py --family twinblade --anim ATTACK_1 --fit \
    --out NERO/weapons/twinblade/t3/rows/row_ATTACK_1.png
python3 NERO/tools/reproduce_row.py --family twinblade --anim ATTACK_1
```

Both are deterministic: the row is a function of the declaration, the sprite and the arc table, and the measure
rebuilds it from the sidecar and the sprite alone. The declarations above are the whole input; nothing here was drawn.

## 5. What is still open

- The 39 row PNGs are 139 MB and are not in the tree as of this commit: twinblade 77 MB, war_hammer 53 MB, war_claws
  9 MB. They are built, measured and reproducible with the commands in section 4.
- Whether tier rows are wanted at all, and if so whether the animation should change with the tier.
- The image allowance question is untouched by any of this: no row in this lane needs an image token.
