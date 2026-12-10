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
