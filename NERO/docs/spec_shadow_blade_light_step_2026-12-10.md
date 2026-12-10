# Shadow Blade: the t2 to t3 light step, re-specced

Written 2026-12-10 at main's order after the user looked at the three tiers side by side and said there is no
difference between tier 2 and tier 3. He is right, and the measurement agrees with him.

## What the delivered pair actually measures

Bright-red area and mean luminance of the weapon's own ink, on the delivered 1024 sprites:

| tier | ink px | mean luminance | p95 luminance | red-hot fraction | bright fraction |
|---|---|---|---|---|---|
| t2 v03 (e9c74ce363e2) | 87475 | 50.6 | 147.1 | 0.0375 | 0.0343 |
| t3 v03 (ebaa5db06070) | 89528 | 49.8 | 149.0 | 0.0311 | 0.0360 |

Tier 3 is not a bigger light than tier 2. By red-hot area it is very slightly smaller, and by mean luminance it is
0.8 lower. Two tiers of a ladder that only differ inside one clause measure the same, because that is what they are.

These are reports, not gates, and red-hot area is not extent: a bloom will raise it without the weapon growing.

## Why it happened: the light sentence is the same at every lit tier

`build_tier_prompts.py` writes the light paragraph from `weapon_model.glow()`, which returns the bare word for the
family: for shadow_blade, `red`. So tier 2 and tier 3 both receive the identical sentence

    The weapon's own light is red.

The only thing separating the two drawings was one clause inside the TIER line, and that line is a single sentence
that also carries material and finish. The light gets the least of the sentence's attention, and the two tiers come
out with the same amount of it. Moving both ends of the range has to happen in the sentence that carries the amount.

## Tier 2: the first light

Replace the tier summary `fuller groove, red fracture lines on the steel` with:

    fuller groove, the red fracture lines lit but only just, a deep red glow lying low inside the cracks of the
    blade body, no bloom and no halo around them, and the cross burst a faint red ember rather than a burning cross

Replace the light sentence for tier 2 with:

    The weapon's own light is red, and at this tier it is barely there: a deep red glow lying low inside the
    fracture cracks, with no bloom, no halo around the cracks, and nothing lit on the guard beyond a faint red
    ember in the cross burst.

Tier parts for tier 2 keep their gates but lose the amount:

    the red fissures through the blade body
    the cross-shaped burst at the guard centre carrying red light

The second one is the single word that had to change. It reads `burning red` today, and "burning" is tier 3's
amount. In the identity list, which the prompt says overrides other construction wording, that word was pushing
tier 2 toward the brightness the user just called indistinguishable. The gate stays, the amount moves to the tier
line where it belongs.

## Tier 3: the metal itself

Replace the tier summary `layered black steel, violet-grey etched fuller, severe ornate guard, the red light escapes
the fissures and bleeds through the plating in thin seams across the blade face and onto the guard` with:

    layered black steel with visible bevels running down both sides of the blade and visible plate edges, the
    violet-grey etched fuller carrying a continuous molten red line along its whole length, severe ornate guard,
    the blade's edges running molten red along both bevels, the guard's openwork voids lit from inside, and the
    light spilling as a visible red bloom onto the steel around every lit surface

Replace the light sentence for tier 3 with:

    The weapon's own light is red, and at this tier it is no longer only inside the cracks: the molten red runs
    along both bevels of the blade as a continuous edge, the fuller carries one continuous molten line rather than
    a broken crack, the guard's openwork voids are lit from inside, and a visible red bloom spills onto the steel
    and the guard around each lit surface.

Tier parts to add at tier 3:

    the blade edges molten red along both bevels
    the fuller carrying a continuous molten red line down its length
    the guard openwork voids lit from inside
    a visible red bloom on the steel around the lit edges

and keep `the cross-shaped burst at the guard centre burning red` at tier 3, where "burning" is true.

The finish step main allowed, and it is the one thing that makes the molten edges legible: give the blade visible
bevels down both sides and visible plate edges on the layered steel. A bevel is a change of cross-section and a
plate edge is a change of surface. Neither changes the outline: the blade stays straight, toothless, narrowing to
the same point, the guard keeps its wings, its voids and its horn-and-crest silhouette, and no identity part moves.

## One question for main, with a pick

The tier 3 line carries `violet-grey etched fuller`, which main set at 02:34:43 as the replacement for the gold
etching. The new instruction says the fuller becomes a continuous molten line. Those meet on the same part.

My pick, and what the clauses above do: the fuller keeps its violet-grey etched metal as the steel's finish, and the
molten red line runs along the groove inside it. A groove holding a line of light is coherent, and it keeps the
accent main chose while giving tier 3 the continuous line it needs. If main reads the molten fuller as replacing the
violet-grey etching instead, drop `violet-grey etched` from the summary and the fuller is molten metal.

## After the stamps arrive

Redraw tier 2 and tier 3 only, tier 1 untouched. Then put the three side by side and judge it by whether tier 2 and
tier 3 can be told apart in one second. If they cannot, report that rather than sending it.

---

# Addendum, second round: the pool past the tip (main's 02:48 order)

The first rebuild of tier 3 lit the whole flat and the guard, but no light crossed the boundary of the object:
the fitted subject box at tier 3 came back 271x968 against tier 2's 275x976, and the tip was dark. The model
found a way to add light without leaving the weapon, by lighting the guard's openwork voids from inside, which
the spec never asked for. Two changes to the tier 3 text.

## 1. Give the pool somewhere to go

Add to the tier 3 line, or to the framing sentence if the builder prefers one place for size:

    the whole weapon drawn at about four fifths of the canvas height, with clear white space above the tip and
    around the whole weapon, so that light leaving the tip has room to fall into.

The clipping that killed the second attempt was the weapon filling the frame: a light that has to leave the
object cannot do it in a frame the object already fills.

## 2. Say the pool concretely, and close the wrong answer by name

Replace the tier 3 clause `the light leaving the weapon past the tip in a visible pool` with:

    the light leaving the weapon past the tip as a soft red glow hanging in the air just beyond the point,
    entirely outside the weapon's outline and brighter than any light on the weapon itself; and no new light
    inside the guard's openwork, which is a hole and not a light source, so the voids stay dark and the light
    does not gather in them.

The second half matters more than the first. The model solved "more light" by lighting a hole, and a prompt that
does not name that answer will get it again somewhere else.

---

## Addendum 2, 2026-12-10 02:57: main's ruling on the delivered t3, and the exact text to carry it

The t3 drawn on 27af09ae6418 crosses the boundary - there is light off the weapon, and the guard voids stay dark -
and it is still not readable at arm's length. Main's words: what t3 adds is a pale pink oval below the tip, which
reads as a smudge rather than as light, and the blade itself looks the same as tier 2. Tier 1 and tier 2 are
accepted as delivered and are not touched. Two changes, tier 3 only, both in the text.

### Change 1. The flat of the blade itself has to read as lit

The tier sentence asks for "the whole flat of the blade lit with the fissures and the guard lines". The draw
delivers fissures again: a dark blade with bright lines on it. The flat has to be deep red between the fissures.

In the TIER line, replace:

    the whole flat of the blade lit with the fissures and the guard lines

with:

    the whole flat of the blade burning deep red between the fissures, lit from within so the blade reads as a
    red blade rather than a dark blade with bright lines on it, and the fissures and the guard lines brighter
    still inside that red

### Change 2. The pool past the tip has to be red and unmistakable

A soft glow at low opacity over white comes out pink, and pink reads as a smudge. The colour has to be said, and
so does the size.

In the TIER line, replace:

    the light leaving the weapon past the tip as a soft red glow hanging in the air just beyond the point,
    entirely outside the weapon's outline and brighter than any light on the weapon itself

with:

    the light leaving the weapon past the tip as a saturated red glow hanging in the air just beyond the point,
    unmistakably red rather than pale or pink, large enough to be seen from across a room, entirely outside the
    weapon's outline and brighter than any light on the weapon itself

In the tier's light sentence, replace:

    the light leaves the tip as a soft red glow hanging in the air just beyond the point, brighter than anything
    on the weapon

with:

    the light leaves the tip as a saturated red glow hanging in the air just beyond the point, unmistakably red
    and large enough to be seen from across a room, brighter than anything on the weapon

### What is not changed

Nothing else in the family. Tier 1 and tier 2 stay on 22026a40bd79 and 40a40744e702 and their delivered files are
final. The guard-openwork sentence stays as it is: it worked, the voids are dark.

### The third thing, which is not shadow_blade's

twin_fangs t3 clipped at the top of the frame on three consecutive draws, and void_spear t3 clipped on its first.
Both texts ask the top tier's light to grow past the weapon and neither leaves room for it. shadow_blade t3 already
carries the clause that prevents this: "the whole weapon drawn at about four fifths of the canvas height, with clear
white space above the tip and around the whole weapon, so that light leaving the tip has room to fall into." Every
family whose top tier grows past the weapon needs the same clause, in its own words:

    the whole weapon drawn at about four fifths of the canvas height, with clear white space above the tip and
    around the whole weapon, so that the light leaving it has room inside the frame.
