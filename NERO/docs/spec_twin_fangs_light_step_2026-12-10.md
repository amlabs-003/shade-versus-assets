# Twin Fangs: the t2 to t3 light step, re-specced

Written 2026-12-10 at main's order, in the same round as the shadow_blade re-spec and for the same reason.

## What the delivered pair measures

Mean luminance and red-hot area of the weapon's own ink, on the delivered 1024 sprites:

| tier | ink px | mean luminance | p95 luminance | red-hot fraction | bright fraction |
|---|---|---|---|---|---|
| t2 v03 (754c684649a3) | 240723 | 141.6 | 240.4 | 0.7439 | 0.4078 |
| t3 v03 (e32dd0406bf5) | 241310 | 112.2 | 241.5 | 0.5692 | 0.2653 |

Tier 3 is the darker of the two. The tiers are easy to tell apart, but the ladder runs backwards: a change of
light is not an increase in it. Reports, not gates; red-hot area is not extent.

## The same cause, and the audit that shows it is every family's

`build_tier_prompts.py` writes the light paragraph from `weapon_model.glow()`, one bare colour per family, so
tier 2 and tier 3 of twin_fangs both receive `The weapon's own light is orange flame.`

`NERO/tools/light_step_audit.py` reads all eight families' generated text without drawing anything. Every one
of the eight gives its lit tiers an identical light sentence, and what separates the lit tiers is the TIER line
and nothing else:

    families whose lit tiers receive an identical light sentence: 8 of 8

A second leak shows up in the same report: every family's shared construction paragraph, which prints at every
tier, carries light words. twin_fangs' construction says the blade is `white-hot with a pale core and an
orange-yellow flame band along its edges`, and that sentence prints at tier 2, at tier 3, and (with the
ladder-omission sentence doing the work) at tier 1. So twin_fangs has two tier-agnostic light statements, and
the identity list has a third: tier 2's part reads `white-hot blade with a pale core`. Three fields carrying an
amount, none of them the one that carries the amount for a given tier.

That is the same class main named on shadow_blade's "burning": a word that belongs to another tier sitting in a
field that prints at every tier.

## The rule this settles, and it outranks the ladder

Main's ruling of 2026-12-10 02:41: **our ladder never overrides his own description of the weapon.** The brief's
construction sentence for this family says the blade is `white-hot with a pale core and an orange-yellow flame
band along its edges`. That stays true at every lit tier. A family that contradicts his sentence to satisfy our
rule is a family that will fail his eye, and he will not be able to tell us why.

So the step between tier 2 and tier 3 is extent, and nothing else. The fire is the same fire at both tiers; at
tier 2 it stays on the blades and at tier 3 it reaches the guard and the hilt.

This replaces an earlier draft of this document that cooled tier 2 to a single colour of fire. That draft is
withdrawn: it bought the step by spending his description, which is the wrong currency.

## Tier 2: the fire on the blades

Replace the tier summary with:

    the two blades white-hot with a pale core and an orange-yellow flame band along their edges, the fire held
    to the blades and not reaching the guard, the boss or the hilt

Replace tier 2's light sentence with:

    The weapon's own light is the flame of the two blades: each blade white-hot with a pale core and an
    orange-yellow flame band along its edges, and at this tier the fire is held to the blades, with nothing lit
    on the guard, the boss or the hilt.

Tier 2's identity part stays exactly as it is: `white-hot blade with a pale core and an orange-yellow flame band
along its edges, the band's tongues continuous with the blade`. It is his sentence and it is correct at this
tier. The earlier draft changed it to a red-orange form and that change is withdrawn.

## Tier 3: the same fire, further

Replace the tier summary with:

    the same white-hot blade with its pale core and its orange-yellow flame band, and the fire now reaching
    beyond the blades onto the guard curl, the boss and the hilt

Replace tier 3's light sentence with:

    The weapon's own light is the flame of the two blades, white-hot with a pale core and an orange-yellow band
    along the edges, and at this tier the fire reaches beyond the blades onto the guard curl, the boss and the
    hilt, so the light covers more of the weapon than at the tier below.

Add at tier 3, and only at tier 3:

    the fire reaching off the blades onto the guard and the hilt

Nothing else moves between the two tiers. Same colour, same temperature, same core: more of the weapon alight.

## How the step gets measured

Extent of light, not brightness of light: the red-hot and near-white area of the whole weapon, t3 against t2, on
the delivered 1024 sprites. The step is upward when that area is larger at tier 3, and the increase is expected
outside the blade region because that is where the new light is. It is a report and not a gate, as every area
measure in this library now is.

## Two negatives in this family that touch the new light

1. `a polished flat, a ground bevel or white metal highlights` - this bans a highlight on steel, not the flame's
   own pale core. His blade has a pale core at every lit tier and the negative must not delete it.
2. `an unadorned gold handle` - the fire reaching the hilt must leave the gold filigree, the blue enamel inlays
   and the bird head intact and readable. Lit gold is still gold, and the handle is identity at every tier.

## After the stamps arrive

Redraw tier 2 and tier 3 only, tier 1 untouched. Judge the three at 1:1, then the one-second test on t2 against
t3, and report the extent numbers with the pictures. The set does not go to the user until the step runs upward.
