# Three wording changes for the builders, 2026-12-10

Each one is written as the exact text to use. None of them is a drawing change, and none of them was made by
editing a generated file: the prompts are generated, so the change belongs in the source that generates them.

---

## 1. twinblade: the chain clause carries two numbers and they contradict each other

Current sentence in the master prompt:

    The chain is far longer than the space between the two blades, about eleven times that gap, so it cannot
    run straight across: it falls into several overlapping loops that hang below the pair by about the length
    of one blade, the way a long chain hangs when it is gathered to be thrown and reeled back.

It asks for two different lengths in one breath: eleven times the gap between the blades, and a drop of one
blade length. The draw followed the larger number. On the master drawn tonight the chain hangs about 700 px
below the blade region against a blade of 205 px, roughly 3.4 blade lengths of drop in four loops, and a chain
that long cannot be kept inside a gameplay frame whose prompts assume it stays between the blades.

Replace the sentence with:

    The chain is slack and hangs in four overlapping loops that fall below the pair by no more than the length
    of one blade, the way a chain hangs when it is gathered to be thrown and reeled back: the blades sit close
    together with about one blade length of chain between them, the loops stay shallow, and the chain never
    trails away below the weapon.

And in the sentence that follows it, the phrase `never a short chain that only crosses the gap` has to go,
because it pulls the other way. Keep `never a taut span between the blades`.

---

## 2. twinblade: the grip cord reads blue-violet on two draws in a row

Current wording, in the construction and in identity part 4:

    a short grip of lilac cord wrapped over a dark core on each blade

Two consecutive draws have come back blue-violet. That is not a bad roll, it is the word: "lilac" is a
pale purple that the model resolves to the adjacent blue-violet when nothing stops it. Name the colour and
close the neighbour.

Replace with:

    a short grip of lilac cord, a pale pink-violet and never a blue-violet, wrapped over a dark core on each
    blade

Add to this family's negatives:

    blue-violet or periwinkle cord on the grips, which is the adjacent colour and not lilac

---

## 3. void_spear tier 1: the tier line contradicts the identity list on the head's colour

Current tier 1 line:

    T1 plain dark shaft, matte iron head, single thin red edge.

Identity part 1 is `long narrow closed spire blade, pale lavender-pink`, and that is the user's own
description of the weapon. By main's rule of 2026-12-10 02:41, our ladder never overrides his description:
the head is pale lavender-pink at every tier, and tier 1's plainness has to come from finish and from the
window being dark, not from recolouring his blade to iron.

The draw made from the current text tonight shows the conflict rather than resolving it: the head came back
pale lavender-pink, as the identity list requires, against a tier line that asked for matte iron. It also came
back with the diamond window reading as a red-lit window rather than as dark cracks, because the tier line says
nothing about the window and the general "no light" sentence is not enough against an identity colour that
prints at every tier.

Replace the tier 1 line with:

    T1 plain dark shaft, the head in its own pale lavender-pink held matte, the diamond window and the keyhole
    core dark and unlit so their crack lines read as dark cracks rather than as light, a single thin red edge,
    and no glow anywhere on the weapon.

This is the same rule as the shadow_blade and twin_fangs fixes: the amount lives in the sentence that carries
the amount, and a field that prints at every tier must not carry one. Here the identity list carries his colour,
correctly, and the tier line has to say what is dark rather than what the colour is.

---

## 1b. twinblade chain: the number, so the next pass carries it instead of rediscovering it

Main's ruling of 2026-12-10 02:49: the master drawn at v03 is accepted as drawn and goes in front of the user,
and the chain is deliberately not redrawn for the number. The exact figure still belongs in the prompt so the
next pass starts from it.

Measured on the accepted v03 sheet: the blade runs about 290 px on the 1072 raw, and the chain's lowest point
sits about 460 px below the lowest point of the blades, which is about 1.6 blade lengths of drop in three loops.
The previous draw was 3.4. The clause asks for no more than one.

So the sentence to carry is:

    the chain's lowest point sits no more than one blade length below the lowest point of the two blades, and
    the whole chain between them is about one blade length long.

The measurement, for anyone checking the next draw: take the blade as the kama's own longest extent and the drop
as the vertical distance from the lowest point of either blade to the lowest point of the chain. On v03 that
ratio is 1.6 and the target is 1.0.

---

## 4. soul_reaper tier 3: the arc is thin and the motes are in the text, 2026-12-10 03:02

Main's ruling after two draws: the arc comes back as a thin white line with red dots along it, so it reads as a
scratch on the air rather than as the blade's own red light trailing where the blade has been. The two things
he asked for are both in the generated text, which is why two draws delivered them:

- the text says "a **thin** red arc", so the draw gives a line rather than a smear of light;
- the text says "restrained red **motes** at the edge", so the draw gives dots, and a redraw will keep giving
  dots however faint they are.

### Change 1. The arc is a smear of light, not a line

In the TIER line, replace:

    a thin red arc trailing behind the curve of the blade, outside the weapon's outline

with:

    a soft red smear of light trailing behind the curve of the blade, outside the weapon's outline, red rather
    than white, thicker than the blade's own edge line and fading outward as it goes, so it reads as light the
    blade has left behind rather than a line drawn behind it

In the tier's light sentence, replace:

    a thin red arc trails behind the curve of the blade, outside the weapon's outline

with:

    a soft red smear of light trails behind the curve of the blade, red rather than white and fading outward,
    outside the weapon's outline

### Change 2. No motes

In the TIER line, delete "restrained red motes at the edge, " entirely. Nothing replaces it. Main's words: no
dots at all, not even faint ones, because the test is whether the arc looks like something the weapon did or
like a line drawn behind it, and a dusting of dots reads as neither.

## 5. The five NERO form prompts: the breakdown sheet and the word "labelled", 2026-12-10 03:30

Two changes, both ruled by main at 03:29, neither drawn yet. Foundation owns the builders; this section is
the exact wording, not an edit to any generated file.

### Change 1. The second image comes out of the form prompt

Every form prompt (`NERO/prompts/forms/base.txt`, `base_side.txt`, `awakened.txt`, `elite.txt`,
`ascended.txt`, `eclipse.txt`) ends with a paragraph asking for a second image in the same request:

    Second image in the same request: a breakdown sheet of the same form, showing the layers separated
    and labelled by position only (no text in the image): base body, head in shadow, hair mass, chest
    plate, pauldrons, arms, gauntlets, waist wrap, skirt, legs, shins, boots. The breakdown
    exists to prove the layers are modular, so no layer may be fused into another.

Delete that whole paragraph. The image route returns one image per creation, so the sentence cannot be
honoured as written and a draw made from it half-satisfies it without saying which half. If layer breakdowns
are wanted they are their own prompt and their own draw, which is a spend main puts to the user, not something
folded into an existing prompt.

### Change 2. The parts are in a fixed order, and the order lives in the manifest

The same paragraph is the only place the word "labelled" appears, and it contradicts itself: "labelled by
position only (no text in the image)". Main's ruling is that no text in the image wins, and position labels
belong where a machine reads them rather than where a viewer is distracted by them. So where the layer order
is still wanted, the wording is:

    The layers are arranged in a fixed order, recorded in the manifest and not written on the image.

and the word "label" does not appear. Do not carry "labelled" into any replacement sentence: a replacement
that keeps the word keeps the contradiction available.

### Applied, 2026-12-10 04:10

Both changes are in `build_prompts.py` and in the six generated prompts, which were rebuilt and rebuilt again with no
file changed. The second-image paragraph is gone from the form prompt and from the profile form prompt; the sentence that
replaced it names the fixed layer order, says the order lives in the manifest, and says nothing on the image carries a
word. The canvas line no longer mentions a second image either - `weapon_model`'s `second_image` tail now reads "One
figure only in the image", because a sentence asking for two images cannot be honoured by a route that returns one, and a
prompt should not carry a sentence that is false.

The word "labels" survives in exactly one place, the negative list ("no text, no labels, no watermark"), and that is
deliberate: the ruling was about the positive instruction that said the layers are "labelled by position only (no text in
the image)", which contradicted itself. A prohibition is prevention, and prevention is never cut to satisfy a wording
rule.

### Also recorded here, because it decides how the five are judged when they are drawn

The brief calls them forms and the prompts call them a progression: every form carries a "Progression for this
form" line, an "Energy" line and a "Silhouette delta against the base form" line, and the deltas differ at
every rung (base baseline; awakened one extra pauldron plate; elite broader shoulders and a two-layer skirt;
ascended a taller collar and a longer skirt panel; eclipse an eclipse ring behind the shoulders). Main ruled at
03:29 that R7 applies to them at 6% for that reason: they are one ladder in the pictures whether or not the
manifest calls them tiers. The order is base first, judged on its own against the canonical reference, then
each of the other four against the form below it. The manifest must say both words - the brief's "forms" and
the text's "progression" - so nobody later reads tiers into a brief that never asked for them.

Gold is not a conflict and is not to be escalated as one. The form's gold fracture lines are the character's own
energy showing through the bare body; the armour families carry their own light, and the armour's surface is what
shows when it is on. The armour prompt's ban on gold is what stops the armoured state carrying two identities at
once. The one open taste question, for the user and not for tonight: whether a trace of gold should survive at
the armour's joints where the body shows through.
