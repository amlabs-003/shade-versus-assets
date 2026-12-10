# Shadow Blade: the two-ended ladder

Main's spec, 2026-12-10 02:45, corrected at 02:46 and built the same night. Both ends move, because the shipped pair
stopped at the blade at both tiers and at arm's length read as the same picture. The colour is constant across the
three tiers; what changes is how many places on the weapon carry light and whether any of it leaves the weapon.

The ladder starts where his weapon already is. His colour line names the red through the blade body, the red cross burst
at the guard centre and thin red lines through the guard, and no lit edge, so tier 1 lights the fissures and the guard
lines and the block gains no line.

| | tier 1 | tier 2 | tier 3 |
|---|---|---|---|
| **lit** | the red fissures through the blade body, the thin red lines through the guard | those places, plus the fuller groove and the cross burst at the guard centre | the whole flat of the blade, with the fissures, the guard lines and the fuller, and the burst burning |
| **dark** | the fuller, the cross burst | nothing on the blade or the guard | nothing on the blade or the guard |
| **leaves the weapon** | no | no | yes: a visible pool of red past the tip |
| **tier line** | T1 simple forged construction, matte dark steel, plain iron fittings, the red fissures lit through the blade body and the thin red lines lit through the guard, the fuller and the cross burst still dark, and no light leaving the blade | T2 the fuller groove lit red down the blade and the cross burst burning red at the guard centre, with the fissures and the guard lines lit as below, and still no light leaving the blade | T3 layered black steel, violet-grey etched fuller, severe ornate guard, the whole flat of the blade lit with the fissures and the guard lines, the cross burst burning red at the guard centre, and the light leaving the weapon past the tip in a visible pool |
| **light sentence** | red, and at this tier it is the fissures and the guard lines: the red runs through the blade body and in thin lines through the guard, and nothing else on the weapon is lit | red, and at this tier it is those places and two more: the fuller groove down the blade and the cross burst at the guard centre light with them, and still none of it leaves the blade | red, and at this tier it fills the blade and leaves it: the whole flat is lit with the fissures, the guard lines and the fuller, the burst burns, and the light falls past the tip in a visible pool |

Tier 2 is LOWER than what shipped, where the fissures and the burst already burned; tier 3 is HIGHER, where the flat
lights and the light leaves the weapon. No place loses light going up.

## Where the spec's words meet this family's own

**There are no runes on this weapon.** The spec's first draft said "runes still dark" at tier 2 and "the runes filled"
at tier 3. This family's glowing-crack language is the red fissures through the blade body and the cross-shaped burst at
the guard centre, so those are the places the ladder fills. Building the word "runes" would add an ornament the weapon
does not have. Main accepted the read.

**The ground spill is not in the sprite.** A tier sprite is the weapon alone on a plain ground with no floor plane, so
"a thin spill on the ground" has nothing to fall on. The sprite carries the pool past the tip; the ground spill is a
composited-frame effect, recorded here rather than dropped.

**The block says no aura.** The pool past the tip is cast light, not a halo, and the wording is what keeps it that way:
the light falls past the tip rather than surrounding the blade. If a draw comes back as a halo, the wording is the thing
to change.

**The tier 1 lit edge the first build invented is gone.** Main's first version put the tier 1 light in the two edge
lines, which his block does not name; the corrected version starts from his own three places and the block gains
nothing.

## Stamps

tier 1 `9983f98fdce5`, tier 2 `1dadd6e7cac9`, tier 3 `7ede6238a7d6`, built from `NERO/tools/build_tier_prompts.py`.
The family's light-arrival declaration is tier 1.

## Instruments run after the rebuild

- `light_step_audit.py`: 0 of 8 families give their lit tiers an identical light sentence.
- `light_step_check.py`: 0 of 8 families step by difference without an increase. shadow_blade reads t2 adding the
  fuller and the burst, t3 adding the fissures and the pool past the tip.
- `negative_reader_check.py`: 9 of 9 known answers agree.

None of the three reads a drawing. They check text, and the drawing is still the draw lane's measurement.
