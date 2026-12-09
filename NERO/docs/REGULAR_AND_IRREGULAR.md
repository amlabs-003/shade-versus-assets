# Count the regular, describe the irregular

Main's ruling, 2026-12-09, after the fifth soul_reaper block test.

A number in a prompt turns an irregular feature into a regular one. The soul_reaper spine is the proof: the
reference has barbs of clearly varying size, unevenly spaced, with smaller ones between the larger ones. The
read summarised that as "roughly eighteen to twenty", the block carried the number, and the drawing came back
as a regular comb of about 29 even teeth. The count was wrong and so was the shape, and correcting the number
would not have fixed the shape: "twelve to fifteen" would have produced another comb with fewer teeth.

So:

- **A regular repeated element carries a count.** Four lames, four pauldron spikes, eight spikes on a star
  head, five chain strands. A count has worked on these and it is the right instruction.
- **An irregular feature carries a description of its irregularity and a negative, and no number.** The
  variation is the thing being drawn, so the prompt has to state the variation: varying size, uneven spacing,
  where the largest sit, and what the regular version looks like so it can be refused.

For the soul_reaper spine that reads: barbs of clearly varying size along the whole top edge, larger ones
with smaller ones between them, unevenly spaced, the largest near the root; and the negative: not an even
comb, not evenly spaced, not a row of similar teeth. No count.

## Audit before any family is drawn

Every block written before this ruling needs the same question asked of each counted feature: is this feature
actually regular in the reference, or was the count a summary of something irregular?

- **shadow_blade**: two horns, about four short spikes between them, about four oval holes in the crown,
  diagonal red streaks. The spikes and the holes are the suspects; the horns are two and are regular.
- **twin_fangs**: about eight blue enamel panels, flame tongues. Both suspects.
- **void_spear**: five lotus blooms (looks regular), two claw hooks (regular), crack lines and thorns
  (irregular, already marked unsettled and should carry no number), nicks (irregular).
- **soul_reaper**: spine barbs (irregular, fixed), haft star clusters and chain strands (regular, counted),
  ribbons (irregular).
- **war_hammer**: four spikes on the cap, one red gem, flanges. The spikes look regular; the relief faces on
  the centre block are irregular and uncounted.
- **doom_axe**: skulls (two, regular), flame tongues (irregular), scrollwork (irregular).
- **war_claws**: four claws (regular), two horns (regular), seam outlines and branching cracks (irregular).
- **twinblade**: eight star-head spikes (regular), chains (regular), the floral engraving (irregular).

A feature that is irregular in the reference and carries a number in a block is a defect of this class even
if the number happens to be right.

## Audit result, 2026-12-09

Each suspect was opened on the reference at full size and the feature judged by eye. The verdict is what the
picture shows, not what the block said.

| family | feature | verdict | action |
| --- | --- | --- | --- |
| shadow_blade | two long horns | regular, two | count kept |
| shadow_blade | short spikes between the horns | **irregular**: a dense crest of many curved spikes of varying length, unevenly spaced | count withdrawn; described; negatives added (no even row, no symmetric pair) |
| shadow_blade | openwork voids in the crown | **irregular**: pierced voids of varying size and shape, not four equal ovals | count withdrawn; described as voids of irregular size; the one central diamond stays, it is a single object |
| twin_fangs | blue enamel inlays on the handle | **irregular**: varying size and shape, scattered unevenly with bare gold between | count withdrawn; described; negative added (no regular row of identical panels) |
| twin_fangs | flame tongues off the edge | irregular, already uncounted | no change |
| void_spear | lotus blooms on the vine | regular, five, positions described | count kept |
| void_spear | nicks on the upper left edge | **irregular**: uneven in size and spacing | count withdrawn; described; negatives added (no saw edge, no repeating notch) |
| void_spear | thorns, crack lines, flame coil loops | irregular, already uncounted | no change |
| war_hammer | four cap spikes | regular arrangement, and the block names each one's size and direction | count kept |
| war_hammer | relief faces on the centre block | irregular, uncounted | no change |
| doom_axe | flame tongues | irregular, uncounted in the construction | no change |
| doom_axe | two skulls, cut-outs, keyhole notch | regular, single objects | count kept |
| war_claws | four claws, two horns | regular, and the claw lengths differ by description | count kept |
| war_claws | hexagonal seams with branching cracks | irregular, uncounted | no change |
| twinblade | eight star-head spikes | regular, counted on both heads at 6x | count kept |
| soul_reaper | spine barbs | irregular | count withdrawn and the block rewritten, 4b9947b1 |
| soul_reaper | haft star clusters, chain strands | regular | counts kept (five clusters, five strands) |

Three families carried a defect of this class beyond soul_reaper: shadow_blade twice, twin_fangs once and
void_spear once. All four are corrected in the block and in weapon_model.py, which is what the prompts are
built from, and every prompt in the tree was rebuilt from it.

