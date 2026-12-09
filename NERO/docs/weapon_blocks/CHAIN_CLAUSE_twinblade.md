# Twinblade chain clause: the exact text, the numbers, and why it is not live

Recorded 2026-12-09 so the clause is not lost while it is held. The live text in `weapon_model.py` carries no
chain-length clause on purpose; this file is the record of the one that was written, measured and withdrawn.

## The clause as it was written

Commit `83c6b188`, 2026-12-09 16:39, in the `twinblade` connector rule in `NERO/tools/weapon_model.py` and in the
`POSE` entry in `NERO/tools/build_master_prompts.py`:

> the chain touches both blades in every frame and never trails into empty space, and its length is about one blade's
> own width: the two blades hang close together with the chain falling between them in a slack arc, never pulled
> straight across a wide gap, so the distance between the two blade boxes is under half a blade's width and the chain's
> arc from grip to grip, taken through its lowest point, is between 0.8 and 1.2 of one blade's width

It was taken back out the same afternoon. What stands in its place is the original rule, "the chain touches both blades
in every frame and never trails into empty space", with a comment recording that a numeric clause was written here at
16:39 and withdrawn, and `build_master_prompts.py` keeps the same note at the `POSE` entry.

## Why it was withdrawn

It carried the wrong number for the wrong reason. The user saw the delivered master and said the chain is too long. The
reference says the opposite of "about one blade's width".

Measured with the instrument defined in `NERO/manifests/twinblade_chain_proportion_2026-12-09.json`, which defines the
endpoints, the blade length, the path, the sag and the ratio before it reports anything:

| | reference | delivered sheet |
| --- | --- | --- |
| chain path / blade length | at least 11.0, a floor (the trace stopped at a gap after 243 of 601 links; the link count suggests about 27) | 0.71 |
| sag / chord | 1.24 | 0.28 |
| chord / blade length | 0.90 | comparable |

The chord is not the separating number: the reference lays the pair one above the other and the master lays them side
by side, so the same chain gives different chords. Path length and sag are properties of the chain itself, and on those
the reference's chain is long and hangs slack in loops while the delivered sheet's is a short span pulled almost
straight.

So the user's note is right in kind and his "about one blade length" is not the reference's proportion: it is shorter
than the reference by an order of magnitude. A clause that carried "about one blade length" as if the reference said it
would have been inventing a measurement, which is why the clause had to attribute the number to him as a composition
decision and carry the reference's own path and sag beside it. Written as it was, it read as though the reference had
been measured at that length, and it had not.

There is a second reason, and it is the one that makes a length clause hard to write at all: a chain pulled tight reads
long and a chain hanging in loops reads short at the same length. Length alone does not say what the eye sees.

## What is open, and who settles it

The redraw brief the measurement supports: the chain should hang slack rather than span a gap, and how much chain there
is, is a decision the user makes, not one the reference settles.

The question for him, in Main's words to him and not a prompt: does the redraw carry the reference's long slack chain,
or does he want a short chain because that is the look he wants regardless of the reference? Either answer can be
written as a clause. Neither can be written until he picks.

Not settled by the measurement either: the reference's total chain length, because the trace stopped at a gap (floor
3,290 px traced, about 8,200 px implied by the link count), and whether the reference's chain is one strand wound round
the pair or two lengths, which the loop crossings make hard to trace without a hand pass.

## Where the rest of it lives

- `NERO/manifests/twinblade_chain_proportion_2026-12-09.json`: the definitions, the reference measurement, the delivered
  sheet's measurement, and the list of what is not settled.
- `NERO/tools/weapon_model.py`, `twinblade` connector: the live rule and the comment that records the withdrawal.
- `NERO/tools/build_master_prompts.py`, `POSE["twinblade"]`: the composition sentence that asks for the chain extended
  and states neither a length nor a sag.
- Commit `83c6b188`: the clause as written, and the note that the rejected sheet measured 1.13 blade widths between the
  blades with a chain arc of 1.59.

The family is not blocked: `build_family_prompts.open_conflict("twinblade")` is None, so its prompts can be built. What
is missing is only the length, which the prompts do not state.

## Settled: the user picked the medium chain, 2026-12-09

Main put three options to him in metres on the rig's own scale (character 2.0 m at 450 px per metre, one kama blade
about 0.6 m wide), and he picked the middle one:

> B. Medium: about 1.0 m of chain, blades about 0.7 m apart. A visible arc between the blades and the far blade lags the
> lead by a beat, so the pair reads as one linked weapon. Fits the frame as drawn.

That is the delivered slot file's own proportion, measured on the block's definitions: gap 1.13 blade widths (0.72 m),
chain arc 1.59 blade widths (1.01 m), arc over gap 1.40. So the sheet that was called too long is the sheet he chose,
and the answer to the question this file has been holding since 16:39 is "the length it already is".

What this settles:

- No redraw is needed to answer the chain question. `paste_248ea815` is the sheet at the chosen length, it is delivered
  at `NERO/weapons/twinblade/master_twinblade.png`, it passed the gate at margins 24/24/24/24, and its read records the
  colour clause holding: lilac cord over a dark core, blue-white inner edge, blue tassels, no violet.
- The two defects recorded against the unplaced candidate `paste_c0cf7bb7` (the left blade's tip crossing the right
  blade's body, and a pale blue-grey grip cord at mean 99,124,145) do not exist on the delivered sheet: its two blade
  boxes are 530 and 550 px wide with a 611 px gap between them, and the cord was read at full size as lilac.
- The candidate stays unplaced and will not be placed. It was drawn before the answer and the answer is the sheet it
  was meant to replace.

What it does not settle, and is not a defect: the delivered sheet's right-hand star end weight reads as threaded on the
chain beyond the grip rather than set on the butt. `weapon_model.py` carries a `both_ends_rule` asking for the weight at
the butt on both blades, and Main ruled on 2026-12-09 that the delivered master is the stated deviation rather than a
redraw. That ruling stands; the only draw that would change it is one he asks for.

The clause text this supports, handed to foundation rather than written here, because the block is their file:

> the chain touches both blades in every frame and never trails into empty space, and it hangs as a short arc rather
> than a taut span or a coil: the two blade boxes stand about 0.7 m apart on the rig scale, and the chain's path from
> grip to grip, taken through its lowest point, is about 1.0 m, so the arc is about 1.4 times the gap
