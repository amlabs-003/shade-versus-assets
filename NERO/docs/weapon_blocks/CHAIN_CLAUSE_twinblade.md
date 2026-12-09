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
