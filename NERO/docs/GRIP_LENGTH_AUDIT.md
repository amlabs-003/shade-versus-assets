# Where each family's grip length lives

Written 2026-12-09, because a missing grip length silently blocks hand containment for a family that is not in
conflict, and the check that would notice it reports it only when the family's prompts are built.

The quantity is the length of the part a hand closes on, in the family's own manifest: `haft_px` in
`NERO/manifests/stance_manifest.json`, or a `hilt` record in `NERO/weapons/<family>/<family>_manifest.json`.
It is what `check_prompt_numbers.py` uses to decide whether a hand sits inside the segment it is holding.

| family | where it lives | value | derivation beside it | containment |
| --- | --- | --- | --- | --- |
| doom_axe | stance_manifest `haft_px` | 412 px | yes, plus the note on the inherited grip line | measured on the haft |
| void_spear | stance_manifest `haft_px` | 946 px | yes, `haft_px_derivation` gives the pixel run it came from | measured on the haft |
| shadow_blade | weapon manifest `hilt` | anchor, tip, guard, blade width | yes, a `derivation` key | measured on the hilt, 4 grip anchors |
| twin_fangs | weapon manifest `hilt` | near and far records | a `note`, not a derivation | measured on the hilt, 2 grip anchors |
| war_hammer | none | - | - | NOT MEASURED: inherits doom_axe's grip line unverified, and the manifest says so |
| soul_reaper | none | - | - | NOT MEASURED |
| twinblade | none | - | - | NOT MEASURED, and it is the refinement taken off the first accepted master |
| war_claws | none, exempt by name | - | - | exempt: the claw assemblies mount on the hand, so there is no segment to contain a hand inside |

## What this means

Two families that are not in conflict have no grip length: **war_hammer** and **soul_reaper**. Both currently
report NOT MEASURED, and neither is blocked from being drawn, but neither can have its hand containment
checked when it is drawn, which is the class of failure the gate exists for. war_hammer's WALK row also
inherits doom_axe's grip line, which its manifest already marks unverified.

Closing either one is a measurement, not a decision about design: take the haft's drawn length off a sheet for
that family and record it with the derivation beside it, exactly as void_spear's 946 px was recorded with the
pixel run it came from. The only question is which sheet is the basis, because the recorded numbers so far come
off delivered row sheets, and neither of these two has one yet. A master would do it, at the master's scale,
provided the entry says so.
