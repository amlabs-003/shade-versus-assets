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

## Tier 2: one colour of fire, the whole blade

Replace the tier summary with:

    the two blades burning with red-orange flame along their whole length, bright and complete from base to
    point, one single colour of fire with no white core in it

Replace tier 2's light sentence with:

    The weapon's own light is red-orange flame, and at this tier it is the whole blade: both blades burn bright
    and complete from base to point in one single colour of fire, with no white core and no second colour
    anywhere in the flame.

Replace tier 2's tier part with:

    the blade burning with red-orange flame along its whole length, the flame tongues continuous with the blade

The old part asked for `white-hot blade with a pale core`. That is an amount in the identity list, and it is the
reason tier 2 came back as bright as it did: an identity list that carries an amount wins against a tier line
that carries less.

## Tier 3: the same fire, hotter and further

Replace the tier summary with:

    the same fire gone hotter at the core, white-hot down the middle of each blade with the flame edges turning
    blue-white, and the fire reaching beyond the blades onto the guard and the hilt

Replace tier 3's light sentence with:

    The weapon's own light is the same flame, and at this tier it has gone hotter: each blade is white-hot down
    its middle with its flame edges turning blue-white, and the fire reaches off the blades onto the guard curl,
    the boss and the hilt.

Add at tier 3:

    the flame white-hot down the middle of each blade with its edges turning blue-white
    the fire reaching off the blades onto the guard and the hilt

Both ends move, so the increase is intensity and extent together, and it is one colour of fire getting hotter
rather than a second colour arriving.

## Three things for the builder to watch, all from this family's own negatives

1. `a polished flat, a ground bevel or white metal highlights` - the blue-white at tier 3 is flame light on the
   flame edges, not a white metal highlight on steel. If the negative reads it as metal, tier 3 loses the edge
   colour. The tier part says "flame" and "its edges", which is the surface the negative was not written about.
2. `violet or teal light` - blue-white sits close to both in wording and nowhere near them in the picture. It
   must not drift to either.
3. `an unadorned gold handle` - the fire reaching the hilt must leave the gold filigree, the blue enamel inlays
   and the bird head intact and readable. Lit gold is still gold, and the handle is identity at every tier.

## One conflict main should know about, with my read

The brief's own construction sentence for this family is `white-hot with a pale core and an orange-yellow flame
band along its edges`. Main's tier 2 asks for a single colour of fire with no white core. The tier line
overrides material wording, so it can be drawn, but it means tier 2 draws a cooler blade than the user's own
description of the weapon, and tier 3 restores it and goes past it.

I am building it as ordered, because a hotter core at tier 3 needs a cooler core at tier 2 to be hotter than. If
main would rather keep the brief's white-hot blade at both tiers, the two tiers then have to separate on extent
alone: tier 2's fire stays on the blades and tier 3's reaches the guard and the hilt. That is a one-line change
and it should be settled before foundation builds, not after.

## After the stamps arrive

Redraw tier 2 and tier 3 only, tier 1 untouched. Judge the three at 1:1, then the one-second test on t2 against
t3, and report the numbers with the pictures. The set does not go to the user until the step runs upward.
