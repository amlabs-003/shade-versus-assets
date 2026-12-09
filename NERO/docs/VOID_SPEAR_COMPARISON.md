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

## Third draw: the lean prompt with the two sentences back, from 83a47fd9

Prompt 3148 characters, sha1 `68e02613` on the file. Composer checked against the text before the click: read
back identical at 3141 characters and the composer's own sha1, `7a91cf36d5e44b417b75ef7b8302ba850e01e381`,
equals the sha1 of the flattened file text. One send on a fresh page load.

**Gate PASS.** White background, margins 511/474/13/13 px (l/r/t/b), five components, figure 15.7 percent of the
canvas. Handedness is not testable: this family declares no side.

### The frame, against the 40 px the prompt asks for

| edge | asked | delivered |
| --- | --- | --- |
| left | 40 px | 511 px |
| right | 40 px | 474 px |
| top | 40 px | 13 px |
| bottom | 40 px | 13 px |

The clause did stop the clipping: the two earlier void_spear draws came back with the subject box on the top
edge (y 0 and y 3), and this one sits 13 px clear at both ends. It did not deliver the number it named. On the
vertical axis the pose is what sets the frame: a spear held upright with the blade tip above the head is the
tallest thing in the frame, and the drawing gives it the whole frame with 13 px to spare. Horizontally there is
no such pressure and the margins are enormous. Read against the earlier draws, a stated margin buys clearance
from the floor, not a composition.

### The blade, a real number at last

The blade runs from y 14 to y 526, **512 px**. The figure runs from the crown at y 283 to the soles at y 1586,
**1303 px**, so the blade is **0.39 of the figure's height**. The spear runs from y 13 to the ferrule at
y 1542, **1529 px**, so the blade is **0.33 of the spear's height** against the prompt's and the reference's
"about a quarter". Not clipped this time, so these are measurements and not lower bounds.

### The twelve points

| # | feature | state |
| --- | --- | --- |
| 1 | closed spire blade, pale lavender-pink | agrees |
| 2 | blade about a quarter of the spear's height | **deviation: 0.33 of the spear, 0.39 of the figure** |
| 3 | long diamond window with glowing pink-red lightning cracks | agrees |
| 4 | edges mostly smooth, a few small nicks of uneven size, never a repeating notch | agrees |
| 5 | two short pointed flares where the blade meets the collar | agrees, one each side |
| 6 | dark violet openwork filigree collar with a glowing pink-red keyhole core | agrees |
| 7 | one curved claw hook at each side of the collar | agrees |
| 8 | two ravens perched on the collar, one each side, facing inward, wings raised and spread | agrees |
| 9 | thin straight mauve haft | agrees |
| 10 | thorned vine wrapped round the haft | agrees, thorns visible down its length |
| 11 | purple lotus blooms on the vine | **partial: two blooms counted above the flame coil, against five spread down the vine in the reference.** The lean prompt left the count and the placement free on purpose |
| 12 | violet-pink flame coil low | agrees |
| 13 | small spiked ferrule | agrees |

Eleven of thirteen agree outright, one is a number (the blade's fraction) and one is a count the prompt
deliberately left free. Every feature the prompt named came back, including the two the previous lean draw got
only partly: the flares are now two clear points and the window is a window with a rim rather than a crack
column.

### What this draw says about the two sentences

The green clause is the one that mattered. It was cut as a duplicate of "plain pure white studio background",
and with it cut the draw came back on #03AC3A green; put back verbatim, the background is white. That is the
cheapest demonstration of the rule recorded above.

The margin clause is the weaker of the two. It stopped the clipping but delivered 13 px against 40 asked, so
what it bought is a floor rather than a composition. If the remaining six weapons are written with a stated
margin, expect clearance and not the number.
