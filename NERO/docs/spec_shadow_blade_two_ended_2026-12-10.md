# Shadow Blade: the two-ended ladder

Main's spec, 2026-12-10 02:45, corrected at 02:46 and built the same night. Both ends move, because the shipped pair
stopped at the blade at both tiers and at arm's length read as the same picture. The colour is constant across the
three tiers; what changes is how many places on the weapon carry light and whether any of it leaves the weapon.

The ladder starts where his weapon already is. His colour line names the red through the blade body, the red cross burst
at the guard centre and thin red lines through the guard, and no lit edge, so tier 1 lights the fissures and the guard
lines and the block gains no line.

| | tier 1 | tier 2 | tier 3 |
|---|---|---|---|
| **lit** | the red fissures in the lower third of the blade nearest the guard only, the thin red lines through the guard | the fissures the full length of the blade body, the thin red lines through the guard, the fuller groove, the cross burst at the guard centre | the whole flat of the blade, with the fissures, the guard lines and the fuller, and the burst burning |
| **dark** | the upper two thirds of the blade and the whole flat, the fuller, the cross burst | the flat between the fissures | nothing on the blade or the guard |
| **leaves the weapon** | no | no | yes: a visible pool of red past the tip |
| **tier line** | T1 simple forged construction, matte dark steel, plain iron fittings, the red fissures lit only in the lower third of the blade nearest the guard and the thin red lines lit through the guard, the upper two thirds of the blade and the whole flat stay dark, the fuller and the cross burst stay dark, and none of the red leaves the blade | T2 the fissures lit the full length of the blade body with the thin red lines lit through the guard, the fuller groove lit red down the blade and the cross burst burning red at the guard centre, the flat between the fissures still dark, and still no light leaving the blade | T3 layered black steel, violet-grey etched fuller, severe ornate guard, the whole flat of the blade lit with the fissures and the guard lines, the cross burst burning red at the guard centre, and the light leaving the weapon past the tip in a visible pool |
| **light sentence** | red, and at this tier it is a small patch of the blade and the guard lines: the red runs only in the lower third of the blade nearest the guard and in thin lines through the guard, the upper two thirds of the blade and the whole flat stay dark, and nothing else on the weapon is lit | red, and at this tier it is the full length of the blade: the fissures run the whole blade body, the fuller groove lights red down it and the cross burst burns at the guard centre, the flat between them stays dark, and still none of it leaves the blade | red, and at this tier it fills the blade and leaves it: the whole flat is lit with the fissures, the guard lines and the fuller, the burst burns, and the light falls past the tip in a visible pool |

Tier 2 is LOWER than what shipped, where the fissures and the burst already burned; tier 3 is HIGHER, where the flat
lights and the light leaves the weapon. No place loses light going up.

## The bottom end came down a second time, 02:54

The ladder as first built was flat at both steps on the frames: `tier_step_ink.py` measured the delivered set at +1.2
points from tier 1 to tier 2 and +0.2 from tier 2 to tier 3, against a bar of 20, which is the same defect the user
found by eye in twin_fangs. Tier 1 was carrying too much: the fissures ran the whole blade body at the bottom of the
ladder, so the only thing tier 2 could add was the fuller and the burst, a small patch.

Main's correction, applied to tier 1 and tier 2 only: move the bottom end down rather than the top end up. Tier 1 now
lights the fissures in the lower third of the blade nearest the guard and the guard lines; tier 2 runs the fissures the
full length of the body and adds the fuller and the burst; tier 3 is unchanged. That makes the first step a small patch
becoming a large area, and the second a large area becoming the whole weapon and out.

Stamps: tier 1 `22026a40bd79`, tier 2 `40a40744e702`, tier 3 `27af09ae6418`. The frames the new tiers will produce do
not exist yet, so the two steps cannot be measured until they are drawn: the measure reads delivered frames and nothing
else. The expectation recorded with the stamps is that the first step repeats the shape of twin_fangs tier 1 to tier 2,
which measured +38.3 points.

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
