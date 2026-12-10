# Identity and the ladder

## The rule, in one sentence

A part's shape is identity and stays on every tier; a part's finish, colour and light belong to the ladder and
arrive at a named tier.

## The test that settles a disputed part

Ask what the absence of that part does. If the weapon stops being that weapon without it, it is identity. If it
is still the same weapon, only unlit or unfinished, it belongs to the ladder. Shape, silhouette, structure,
count, placement, and which part grows out of which are always identity. Light, glow, a bright core, a burning
edge, a lit window, a flame that gives off light, and the degree of polish are always the ladder.

One nuance that is settled and should not be reopened. The colour of a surface is identity: the twin fangs are a
gold-and-blue weapon at every tier, the void spear is a lavender-pink one, the shadow blade is charcoal-violet
steel. What a lowest tier may do to that colour is desaturate it, not contradict it. The colour of the light the
weapon gives off is the ladder, and so is whether it gives off light at all.

## Why the lowest tier is unlit

A ladder exists to be seen at a glance, so a part that sits on every tier gives the lowest tier nothing to be
without. Light is the cheapest thing to give a ladder, because removing it changes how the weapon looks without
changing what it is. So tier 1 carries no light of its own: fissures are dark cracks, a burst is a dark cut, a
core is a pale matte channel, and the flame-shaped tongues stand off the blade as unlit silhouette in the same
dull material as the blade. Glow arrives at tier 2 and deepens at tier 3.

The honest prompt line below the lighting tier is not a shorter light. It is no light: "the weapon carries no
light of its own at this tier."

## The four checks every family gets before a tier is drawn

1. **The identity list carries no light.** No glowing, lit, white-hot, burning, or flame-that-gives-light among
   the identity parts. A part may be flame-shaped; it may not be described as burning.
2. **The construction paragraph agrees with the identity list.** The construction text prints at every tier, so
   any light in it lights every tier. A part's light moves into the ladder with the part.
3. **The light line is filtered by tier.** A family whose whole light lives above tier 1 says so at tier 1, and a
   family with light at every tier says which part carries it.
4. **Every tier names a legal material.** A tier with no material named will invent one, and it invents whatever
   the family's negatives forbid. twin_fangs tier 1 had no metal left once dark steel and white metal were both
   banned, and the draw came back in white metal.

## Two worked examples from 2026-12-10

**twin_fangs.** Identity keeps the S-shaped double-curved blade in the family's flame silhouette and the flame
tongues standing off it, because those are shape. The white-hot body, the pale core and the orange-yellow flame
band move to the ladder, arriving at tier 2. Tier 1 is a dull charcoal-ember blade under a plain matte finish
with the tongues unlit, carrying the full gold filigree handle and blue enamel, because the handle is identity at
every tier. That draw is the reference for what a lowest tier should look like.

**shadow_blade.** Identity keeps the straight black blade, the shield-shaped openwork guard, the horns, the
crest, the hilt rod, the diamond at the fuller's end and the cross-shaped burst at the guard centre. The word
red leaves the burst, and the glow leaves the fissures; both arrive at tier 2. Tier 1 is matte dark steel with
plain iron fittings, the fissures as dark cracks and the burst as a dark cut.

## The check a pair passes before it is delivered

Written 2026-12-10 after twin_fangs tier 2 and tier 3 went to the user and came back with "there is no difference
between tier 2 and tier 3". Every light measure had stepped upward - mean luminance 148.4 to 158.5, red-hot
fraction 0.7188 to 0.7313, bright fraction 0.4472 to 0.5022 - and the picture had not changed, because the only
thing that moved was the guard and the hilt, which is a small part of the frame. The fractions were right and the
delivery was still wrong.

So a pair gets one more check, and it is the one a person does with their eyes:

**Cover the small parts and ask whether the outline changed.** If the two silhouettes are the same shape, the
ladder is not readable at arm's length no matter what the fractions say. Differing is the cheap half; a tier must
also read as an increase, and the increase has to be in something large enough to see.

The requirement is the silhouette change, not light leaving the object. Light leaving the weapon is one way to
change an outline; a war hammer's cap growing tongues of red heat at the spike bases is another, and it obeys the
block that forbids cast light where a ring of light would not. How the outline changes belongs to the weapon, and
the only fixed part is that two tiers cannot be mistaken for each other at arm's length.

`NERO/tools/silhouette_step.py` is the instrument for the half of it that can be measured, run on the delivered
files at 1:1, lower tier first:

| what it prints | what it means |
| --- | --- |
| envelope, long axis, px and % | whether the outline grew along the weapon's own length, which is the direction a tier reaches when it is sent past the tips |
| light outside, share and px | how much of the upper tier's bright ink lies more than 3 px outside the lower tier's ink. A tier lit entirely inside the weapon reads near zero here however bright it is |
| shape residual after registration | the ink that disagrees once the two ink boxes coincide. Secondary: it is noisy across two separate generations, because every flame tongue is redrawn |

The envelope is reported, not judged. A tier that lights only the fissures inside the blade is supposed to leave
the envelope where it is; a tier whose own sentence says the light leaves the weapon is not. State which kind of
tier it is before reading the number.

Two known answers, so the instrument can be checked rather than trusted:

| pair | envelope, long axis | light outside | what the user or the lane said |
| --- | --- | --- | --- |
| twin_fangs t2 v04 to t3 v06 | 975 to 974 px, -1 px | 0.0957 | the user: no difference between the two tiers. The change is inside the guard and hilt, and the envelope says so |
| shadow_blade t2 v04 to t3 v04 | 976 to 968 px, -8 px | 0.0120 | the lane: no light off the weapon, t3 fails the boundary test. The instrument agrees on both counts |

The second row is the one that matters most: the instrument finds the failure the lane already found by eye, on a
pair that was never delivered, which is the only way to know the number is reading the thing it claims to read.

## What this does not decide

It does not decide what a part is made of at a tier where the brief names no material, and it does not decide
which of two tiers a surface colour belongs to when a family's own line contradicts its construction. Those are
brief decisions, and they go to main with the conflict written out rather than being drawn around.

## A hue inside the family's own light is heat, not a second hue

Ruled 2026-12-10 03:02 on war_hammer, whose top tier grows tongues of red heat at the cap spikes and which drew
them white-hot at the core inside a red flame. The rule that colour never changes between tiers does not fail
here: a white-hot core inside the family's own red light is the same light at its own centre, which is how heat
reads at this scale.

The distinction to keep: a hue inside the family's own light reads as heat. A hue on a part that carries no light
does not - a white metal guard on a red family, or a blue flame on a red one, is a second colour and fails. Ask
which part carries the hue before calling it a second hue.
