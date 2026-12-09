# void_spear: lean prompt against the standard prompt, one draw each

Two draws, one weapon, one reference, one route, one send per fresh page load. Both from `c98e576b`.
Written because a single lean draw could not tell whether length or de-duplication did the work: the lean
prompt removed duplicated statements and the frame-stage gates as well as cutting length, so the comparison
needs both draws.

| | lean | standard |
| --- | --- | --- |
| prompt file | `NERO/prompts/weapon_showcase_lean/void_spear.txt` | `NERO/prompts/weapon_showcase/void_spear_t1.txt` |
| characters | 2643 | 8123 |
| vague-size words | 7 | 16 |
| pasted, read back | 2637 identical | 8112 identical |
| sends | 1 | 1 |
| raw | 1600x1600 webp | 1600x1600 webp |
| gate | **FAIL** | **FAIL** |
| handedness | not testable, the family declares no side | not testable, same |
| blade as a fraction of the spear's height | 0.32 | 0.32 |

## Why each one failed the gate

**Lean: the background is green.** The corner pixel is `#03AC3A` and 80.4 percent of the canvas is that green,
so the white key has nothing to remove: the fit sees one component covering 99.9 percent of the canvas. The
cause is in the prompt, not the model. The lean prompt's background sentence reads "a plain pure white studio
background, no gradient, no floor, no cast shadow, no vignette, no grid, no text and no border, lit so the
edges key cleanly to alpha." The standard prompt carries one extra clause the lean version dropped: "no green
screen and no dark backdrop, because green turns the black plate black-on-black and a dark key eats the
shadowed face and the torso." The word "green" appears zero times in the lean prompt and once in the standard
one. This is the one place where de-duplication removed a clause that was doing work: the sentence looked
like a restatement of "white background" and was in fact the instruction that stopped the model reaching for
a keying green.

**Standard: the figure and the weapon are clipped at both ends.** The subject box runs y 0 to 1599 of 1600,
with the blade's tip on the top edge and a foot on the bottom edge. That is clipped, not tight: those pixels
were never drawn. The lean draw is a hair away from the same fault, subject box y 3 to 1596, with the blade
tip three pixels from the top edge.

## Features, both draws, judged against the same list

The list is the one read off `w_void_spear.jpg` at 1:1, and the reference sheet itself is clipped at the top,
so the blade is judged as a fraction of the spear's height rather than in pixels.

| feature | lean | standard |
| --- | --- | --- |
| closed spire blade, pale lavender-pink, about a quarter of the spear's height | present | present |
| blade as a fraction of the spear's height, measured | 0.32 | 0.32 |
| long diamond window with glowing pink-red lightning cracks | present, as a jagged crimson crack column rather than a window with a rim | present, as a longer diamond window with a pale rim |
| two short flares at the blade base | partial, one clear short pale spur and one small nick | partial, the same, one clear spur and one small nick |
| two ravens facing inward, wings raised | present, both flanking the head | present, both perched on the collar filigree |
| dark violet openwork collar with a glowing core | present, core is a glowing pink keyhole | present, same keyhole core |
| thin mauve haft wrapped in a thorned vine with purple lotus blooms | present, blooms spread down the vine, four counted | present, five counted |
| violet-pink flame coil low | present | present |
| small spiked ferrule | present | present |

Both draws are short of the reference on one number and one shape: the blade is a third of the spear rather
than a quarter, and the base flares are one clear spur rather than two. Neither of those separates the prompts.

## What the comparison says

Neither prompt converged: "converged" here means gate PASS with the named features present, and both fail the
gate, one on the background and one on the frame. Each is a single text fix away from it, and the two fixes are
different sentences.

On features the two prompts are a tie. A prompt at 2643 characters, 22 percent of the soul_reaper prompt that
took twelve draws, produced the same eight features in one draw as the 8123-character prompt did. That is the
number main asked for, and it points at soul_reaper having been about soul_reaper rather than about length:
the feature set came back first time on a weapon whose block was not fighting the reference.

What the lean prompt did lose is the clause that prevented a green background, and the sentence it lost looked
exactly like duplication. Any further cut has to be checked clause by clause against what the long prompt
stopped happening, not just against what it said twice.
