# Shadow Blade: the two-ended ladder

Main's spec, 2026-12-10 02:45, built the same night. Both ends move, because the shipped pair stopped at the blade at
both tiers and at arm's length read as the same picture. The colour is constant across the three tiers; what changes is
how much of the weapon is lit and whether any of it leaves the weapon.

| | tier 1 | tier 2 | tier 3 |
|---|---|---|---|
| **what is lit** | the two edge lines of the blade | the edge lines and the fuller groove | the whole flat, the edge lines, the fuller, the fissures, the cross burst, and the light past the tip |
| **what stays dark** | the fissures, the cross burst, the guard, the hilt | the fissures, the cross burst, the guard, the hilt | nothing on the blade or the guard |
| **does light leave the weapon** | no | no | yes: a visible pool of red past the tip |
| **tier line** | T1 simple forged construction, matte dark steel, plain iron fittings, red light in the two edge lines only, the fissures unlit as dark cracks in the steel, and the cross burst a dark cut at the guard centre | T2 the fuller groove lit red down the blade with the two edge lines lit with it, the fissures still dark cracks in the steel, and the cross burst still a dark cut at the guard centre | T3 layered black steel, violet-grey etched fuller, severe ornate guard, the whole flat of the blade lit red with the edge lines and the fuller, the fissures filled and burning, the cross burst burning red at the guard centre, and the light leaving the weapon past the tip in a visible pool |
| **light sentence** | red, and at this tier it is two lines: the edge of the blade carries red along both of its sides, and nothing else on the weapon is lit | red, and at this tier it is the edge lines and the fuller: the groove down the blade carries red between them, the fissures stay dark cracks, and none of it leaves the blade | red, and at this tier it fills the blade and leaves it: the flat, the edge lines and the fuller are all lit, the fissures burn, and the light falls past the tip in a visible pool |

Tier 2 is LOWER than what shipped, where the fissures and the burst burned; tier 3 is HIGHER, where the flat, the
fissures, the burst and the light past the tip all arrive. That is deliberate: the two ends move in opposite
directions so the middle stops being a second version of the top.

## Where the spec's words meet this family's own

**There are no runes on this weapon.** The spec says "runes still dark" at tier 2 and "the runes filled" at tier 3. This
family's glowing-crack language is the red fissures through the blade body and the cross-shaped burst at the guard
centre, so "the runes stay dark" is built as those two staying dark, and "the runes filled" as the fissures filled and
the burst burning. Building the word "runes" literally would add an ornament the weapon does not have.

**The ground spill is not in the sprite.** The spec asks for "a thin spill on the ground". A tier sprite is the weapon
alone on a plain ground with no floor plane, so a spill on the ground has nothing to fall on. The sprite carries the
pool of light past the tip; the ground spill belongs to the composited gameplay frame, where there is a floor, and it
is recorded here rather than dropped.

**The block says no aura.** A pool of red past the tip is cast light, not an aura around the weapon, and the distinction
is in the wording: the light falls past the tip rather than surrounding the blade. If the first draw comes back with a
halo rather than a pool, the wording is what to change.

**Tier 1's edge lines are new to the block.** The block's colour line names "the red through the blade body, the red
cross burst at the guard centre and thin red lines through the guard", and does not name a lit edge. Main's spec puts
the tier 1 light in the two edge lines, so the block needs that line added, or the tier 1 light moved into the fissures.
This is flagged rather than decided, because it is his description of the weapon.

## Stamps

tier 1 `848ea8a22983`, tier 2 `52c676975901`, tier 3 `4a0a87d9fa1b`, built from `NERO/tools/build_tier_prompts.py`
after the ladder above. The light-arrival declaration for this family moved from tier 2 to tier 1 with this change.
