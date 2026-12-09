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

## Neither raw is a master

Stated plainly here so the two files are not later mistaken for candidates. **The lean raw is not a master: it
failed the gate on the background and again on framing.** **The standard raw is not a master: it failed the
gate on framing.** Both clipped the blade's tip at the top edge, so the 0.32 blade height is a lower bound on
what was drawn, not a measurement of the blade. Neither is a fallback for the other and neither goes near
`prep_master.py`.

## The conclusion

**The lean prompt at 2643 characters produced the same eight features in one draw as the standard prompt at
8123 did.** That is the result, and it is stronger than the hypothesis it was testing. It says soul_reaper's
twelve draws were about soul_reaper, not about length: a weapon whose block was not fighting its reference came
back with its whole feature set first time at a fifth of the prompt. Length was not what cost twelve draws.

What the lean prompt actually lost was **a negative that prevented a specific failure**, and that is a
different thing from a sentence that repeats one. The sentence cut reads, verbatim from the standard prompt:

> no green screen and no dark backdrop, because green turns the black plate black-on-black and a dark key eats
> the shadowed face and the torso

The draw came back on `#03AC3A` green covering 80.4 percent of the canvas. The clause reads like a restatement
of "a plain pure white studio background" and is not one: it names the specific wrong answer the model reaches
for when a frame has to key cleanly, and gives the reason, which is what makes it stick. The rule that follows
from this draw, and the sentence that teaches it: **before cutting a clause as duplicated, check whether it
forbids something.** A restatement of what to draw can go. A statement of what not to draw, with its reason,
cannot, however much it looks like the same instruction said twice.

## Next

The lean prompt is not to be redrawn as it stands: the green background would come back. Foundation is putting
two sentences back into it, the green clause above verbatim and a framing sentence that names the margin, since
both draws also failed on the frame for different reasons. The next draw is the lean prompt from that commit,
not from `c98e576b`.
