# Where each family's grip length lives

Written 2026-12-09, because a missing grip length silently blocks hand containment for a family that is not in
conflict, and the check that would notice it reports it only when the family's prompts are built.

The quantity is the length of the part a hand closes on, in the family's own manifest: `haft_px` in
`NERO/manifests/stance_manifest.json`, or a `hilt` record in `NERO/weapons/<family>/<family>_manifest.json`.
It is what `check_prompt_numbers.py` uses to decide whether a hand sits inside the segment it is holding.

| family | where it lives | value | derivation beside it | containment |
| --- | --- | --- | --- | --- |
| doom_axe | stance_manifest `haft_px` | 412 px | **no**: nothing is recorded beside it in the manifest, and it is not reconstructed here. The audit table said yes until 2026-12-09; a grep of docs and manifests finds no derivation for it | measured on the haft |
| void_spear | stance_manifest `haft_px` | 946 px | yes, `haft_px_derivation` gives the pixel run it came from | measured on the haft |
| shadow_blade | weapon manifest `hilt` | anchor, tip, guard, blade width | yes, a `derivation` key | measured on the hilt, 4 grip anchors |
| twin_fangs | weapon manifest `hilt` | near and far records | a `note`, not a derivation | measured on the hilt, 2 grip anchors |
| war_hammer | stance_manifest `haft_px` | 509 px, PROVISIONAL | yes, `haft_px_derivation`: 455 px off the master at 1:1, scaled 900/805 for the master's 805 px standing body. The basis is a master, not a delivered row sheet | measured on the haft |
| soul_reaper | stance_manifest `haft_px` | 999 px, PROVISIONAL TWICE | yes, `haft_px_derivation`: hypot(399, 699) = 805 px off the fifth master at 1:1, scaled 900/725 for its 725 px standing body. The basis is a master, and that master (a133b8b7) is not accepted | measured on the haft |
| twinblade | none | - | - | NOT MEASURED, and it is the refinement taken off the first accepted master |
| war_claws | none, exempt by name | - | - | exempt: the claw assemblies mount on the hand, so there is no segment to contain a hand inside |

## What this means

All eight families now have a place to look. Four carry a measured length (doom_axe 412, void_spear 946,
war_hammer 509, soul_reaper 999), two carry a `hilt` record with its own anchors (shadow_blade, twin_fangs),
one is exempt by name (war_claws), and one has no length by design until a master is accepted (twinblade, where
`haft_px` is a refinement taken off the first accepted master, not something the draw waits for).

Three of those numbers are not the same kind of thing, and the table keeps them apart on purpose:

- void_spear's 946 px comes off a **delivered row sheet**, the strongest basis in the tree.
- war_hammer's 509 and soul_reaper's 999 come off **masters**, so each is provisional and each says so in its
  own derivation. soul_reaper's is provisional twice over because the fifth master is not an accepted master.
- doom_axe's 412 px was **delivered but underived**, and it is now **superseded by 528 px** measured off its own
  master with a grid. Main ruled that an untraceable number does not outrank a traceable one because it came
  first. Rows built before the change were derived from the 412 and are not retro-failed; they are marked as
  needing re-validation the next time the family is built. war_hammer's WALK row still inherits doom_axe's grip line, which
  its manifest marks unverified, so the missing derivation is the one real debt left in this table.

Closing that debt is a measurement, not a decision about design: take the haft's drawn length off doom_axe's
delivered sheet and record the pixel run beside it, the way void_spear's was recorded. Neither new number
replaces a delivered one, so neither can retro-fail a row: they only give two families a length they did not
have, and a delivered sheet supersedes both when one lands.

## What the two new numbers changed on the spot

`limb_spec.py` is the only consumer whose behaviour moved: it reads `haft_px` for hand containment, so
war_hammer and soul_reaper stop reporting NOT MEASURED. No prompt template reads `haft_px` (a grep of
`NERO/tools` finds it only in `limb_spec.py`, `two_object.py` and `haft_probe.py`), so no prompt set is owed a
rebuild from this change.

**soul_reaper** now evaluates clean: measured on the haft, 999 px long, one gauntlet 45 px inset at each end,
no complaint from any of its rows.

**war_hammer now fails containment against its own recorded stance, and this is reported rather than fixed:**

    war_hammer IDLE f1: rear hand sits 514 px along a 509 px haft, inside the 45 px gauntlet inset at the haft's outer end

514 px along a 509 px haft puts the rear hand past the haft's far end, on every IDLE frame (514, 515, 514, 514,
514, 514). The stance was derived from geometry before any haft length existed, so a disagreement is expected;
what matters is that it is not resolved by moving the number. The two candidate reads of the master are:

- 455 px raw, pommel spike tip at y 400 to the collar where the shaft enters the head at y 855, which is what is
  recorded: 509 px in frame units. Rear hand at 514 sits 5 px past the end.
- 550 px raw, pommel tip at y 400 to the head's outer face at y 950, i.e. counting the part of the shaft that is
  inside the head block: 615 px in frame units. Rear hand at 514 would sit 101 px inside the end and the check
  would pass.

The second read is not taken, because the only thing that recommends it is that it makes the row pass. The
first read follows what `haft_px` means everywhere else in this file: void_spear's 946 px is the head to butt
run, not the tip to butt run. The decision this leaves open is a design one for war_hammer's grip pair: either
the rear hand moves in along the haft, or the family's haft is longer than the master shows. It does not
retro-fail a row, because no war_hammer row has been delivered; its stance is marked in the manifest as derived
and not yet validated by a generated row.

## war_hammer: re-deriving the grip alone breaks the carry, measured

Main's ruling was to re-derive war_hammer's grip pair from its own haft_px rather than hold the haft against
a pair set independently of it. Tried it, and it does not work on its own. The record used was the ratio
doom_axe's delivered pair uses: 297 px along a 412 px haft is 0.721 of the haft, so war_hammer's lower hand
goes at 0.721 x 509 = 367 px from the head.

Result: containment passes (the rear hand is 367 px along a 509 px haft, 97 px clear of the butt inset) and
the family's own carry check fails on all six IDLE frames:

    war_hammer IDLE f1: head at 117 px is not below both hands (lead 63, rear -2)

The cause is that the stance geometry was built around the inherited 297 px. lead_anchor, wy, wy_min and floor
were all set so that a hand 297 px along the haft leaves the head below both hands, which is this family's
recorded carry class (`head_below_hands`). Lengthen the grip distance alone and the hands move 70 px toward
the butt, so the head is left above them and the pose the words describe is gone.

So the re-derivation is a whole-carry job, not a grip job: the grip distance, the lead anchor, the head
height and the floor move together, and the number that has to be satisfied is the head-below-hands relation
in the family's own record. That is a design decision on war_hammer's carry, and it is with main rather than
taken here. The grip record was reverted rather than shipped, so the tree is where it was: war_hammer's IDLE
frames still fail containment with the rear hand 5 px past the end of a 509 px haft. Main ruled it stays that
way as a recorded marginal case: 5 px on a haft scaled from a master read with about 3 px precision is inside
the error of the measurement, and re-deriving a carry class to close it is the mask mistake in another form.
The test is what a drawn frame looks like; if the hand lands off the shaft in a drawing, it is fixed then.

The code change that came out of it is kept, because it is right on its own: `limb_spec.grip_geometry` now
lets a family's own grip record beat a line resolved from another family, so a family that records its own
measurement cannot be overridden by the stance it inherits. Nothing uses it yet.
