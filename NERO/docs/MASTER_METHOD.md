# How a family master is drawn

A master is the full-body showcase drawing a family's hold classes derive from, so a defect on a
master is copied into every frame of every row derived from it.

## The reference is the authority, and it is never a row

Draw every master against its own family's weapon image under `NERO/reference/weapons/`, named in
`NERO/reference/README.md` as supplied by the user and authoritative for construction, plate
shapes, glow colour and ornament.

Never draw a master against an accepted row of the family. A row is downstream of the reference and
can itself be drifted, so a master drawn from a row copies whatever drift the row carries. This is
how soul_reaper's master inherited VICTORY's plain violet blade instead of the reference's barbed
red one: the reference was skipped in favour of a row that had passed its gates.

## What a reference gives, and what it does not

From the reference, into the master: construction, silhouette, plate shapes, ornament, and the
colour of the weapon's glow.

Not from the reference, never into the master: the aura. Flame, painted background and cast light
belong to the effects pass, which owns per-weapon trail, charge, arc, impact, special_burst and
block. Three reasons, in order of weight. A glow baked into the weapon in every frame leaves the
effects pass nothing to add. A flat sprite on a transparent ground cannot carry a painted aura: it
fights the keying and reads as a second component to the frame gate. And the aura in a painted
reference exists to make a still image read as alive, where in a game the weapon's glow comes from
the effects layer at runtime and can animate, pulse and switch off.

So a reference that is an illustration with a background and lighting is the weapon stripped of its
presentation: skull at the socket, scrollwork in the blade face, spiked collar, gem and pointed butt
all go in; flame, background and cast light do not. Reading that difference is the job.

The glow's colour is still identity even though the glow is not in the sprite. Record it per family
in `NERO/manifests/master_glow_colours.json`.

## Two clauses appended to the prompt at send time

- The head is bare, the face in deep shadow with no readable features: no eyes, no nose, no mouth.
- Any chain stays attached to the hand or the weapon. A chain resting beside the character reads as
  a separate component and fails the frame gate for a reason that has nothing to do with the drawing.

These are appended to the prompt text when it is sent, not written into the prompt files, which
belong to the writer that generates them. Each master's provenance records that they were appended
at send time and that the prompt file is unchanged.

## Procedure

1. Attach the family's weapon reference, send the tier-1 showcase prompt, one send per fresh page
   load, never a second send in the same page session.
2. Save the raw the moment it lands, under `NERO/raws/<family>/MASTER/`.
3. `python3 NERO/tools/prep_master.py <family> --raw <path to the drawing>`: key the ground, fit the
   body to 804 px, sole on the 968 baseline, centred at 512, write
   `NERO/weapons/<family>/master_<family>.png`. Without `--raw` it falls back to the convention path
   `NERO/raws/<family>/MASTER/01_raw.png`; pass `--raw` whenever the drawing lives anywhere else, which a
   test drawing does.
4. Read the placement line before any pixel work. An alpha box that starts at y 0, or comes within a few
   pixels of any canvas edge, means the weapon is clipped: that is a failed draw, and it is reported rather
   than prepared and pushed. The frame gate does not catch clipping, so this is a hand check every time.
5. Inspect at full size before anything else, then run
   `python3 NERO/tools/master_check.py --frame NERO/weapons/<family>/master_<family>.png`.
6. Write the provenance beside the master: method line, reference path, glow colour, appended
   clauses, check result, placement numbers.
7. Push each master as its own commit.
8. Where a master replaces one already on disk, put the new one beside the old at matched scale and
   report the comparison before anything is replaced.

## The gold-veins tell

A weapon that comes out carrying gold fracture veins is the model copying the armour's texture onto it. It happened on soul_reaper with a reference attached and without one, so it is a missing sentence in the prompt block rather than a bad drawing. Every master drawn for this set records in its provenance whether the weapon came back with gold veins, so the block can be fixed rather than the image redrawn.

`NERO/tools/prep_master.py` is the script that is actually run, kept in the repo rather than in a downloads
folder so a documented build step cannot go missing. It takes the drawing it prepares from `--raw`, and the
convention path is only the default, never an assumption about where a drawing was saved.

## Filling the composer on the Muse route

`form-input` with `mode=value` does not work on this editor. It reads back empty, falls back to its own
keystroke re-entry, and leaves a duplicated tail: on the fourth block test that put the opening
paragraph into the prompt twice and pushed the composer to 8118 characters against a 7248-character
file. It was recorded at the time as the page restoring a draft. It was not.

The supported way, found on the fifth block test:

- Type with `mode=keystrokes`, in chunks of about 430 characters.
- After every chunk, read the composer's innerText length and compare it to the expected cumulative
  length. Abort if it disagrees; a partial chunk is recoverable because the composer holds an exact
  prefix, so the next run continues from the length it actually reached.
- Keep each bash call to about five chunks. Typing runs at roughly ten seconds a chunk, so a 8500
  character prompt is two or three calls and one call of twenty will be killed at the time limit.
- Clear with an empty `mode=value` fill and confirm the length reads zero before the first chunk.
- A whole prompt of this size lands at exactly its file length. Anything else is a defect in the fill,
  not a rounding difference, and the draw must not be sent.
