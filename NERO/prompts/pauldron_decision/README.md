# Pauldron decision: two prompts, one draw, held until he answers

Written 2026-12-16. Both files here are **drafts. Neither has been sent.** Do not draw from this
directory until the question below is answered.

## The question that is out

Which reference is the Shadow Hunter armour: the armour family reference
(`NERO/reference/armor/armor_ref_08_shadow_hunter.jpg`, a smooth engraved dome with no points on the
shoulder) or the canonical identity reference (`NERO_reference_approved.jpg`, swept points along the
pauldron's edge)? See `NERO/docs/ARMOUR_REFERENCE_READS.md` for what each one shows.

## The two candidates

| file | for the answer | the pauldron it asks for |
|---|---|---|
| `pauldron_near_t1_candidate_A_spiked.txt` | the identity reference | cap plate with a raised crest, three lames below, four swept points out of the cap's outer rim, outermost longest |
| `pauldron_near_t1_candidate_B_dome.txt` | the armour family reference | smooth rounded dome with a raised rim band, two lames below, a fine engraved lattice, crown smooth and closed |

Both are the same subject, the same view and the same material, so whichever he picks is one draw and
not two. Both are drawn on white at full size, where a count is visible and can be corrected in the
next draw rather than guessed at in a full-figure paint.

## What is deliberately different from the shipped component prompts

- **The count is stated once and bound to the structure.** Candidate A says the points rise out of the
  cap's outer rim as one row with the outermost longest, and states the number in that same sentence.
  It does not repeat the number in a second sentence and it does not name any other number in a
  negative.
- **Candidate B never uses the word for a spike in its positive text.** Its crown is described as
  smooth and closed, and the only mention of the shape of the top is in the negative, phrased as a
  place that stays closed rather than as an object to avoid. Naming an object invites it; four
  prompts of "no ragged cloth strips" produced a ragged cloth skirt in every draw.
- **The silhouette is written as a shape, not as an instruction.** The dome's curve, the rim band and
  the lames are described by where they are and what they do, not by "level", "centred" or
  "parallel". Three prompts of "face level" and "chin parallel to the ground" never moved a head;
  describing the silhouette moved it in one draw.
- **One piece, on white, nothing else in the frame.** The shoulder is load-bearing for a whole paint
  (`NERO/docs/PAINT_DRIFT_RULES.md`): adding a rivet row to the guard in a full-body prompt repainted
  the hand, the hair, the build and the pauldron itself. A piece drawn alone cannot drag anything.

## After the answer

Draw once, judge only the pauldron's form and, if candidate A, its count. Then the body sheet's
cuirass slot takes this piece and the body sheet stops carrying the shoulder at all.

## The palette split, and why the candidates differ in colour too

Candidate A carries the identity palette (matte black plate, red near rim, violet far rim) because it
comes from the identity reference. Candidate B carries the family palette, sampled from
`armor_ref_08_shadow_hunter.jpg` and recorded in `NERO/docs/ARMOUR_REFERENCE_READS.md`: slate
blue-grey plate at #596772, silver rim band at #c1c1c2, near-white lattice hairlines at #f0f5f9, and
no warm colour anywhere in the frame (14 warm-red pixels in 962,688).

His answer therefore settles shape and palette together, and whichever way he answers it is one draw
and not two. If he names the family reference but wants the character's rim lights kept, that is a
third variant and it should be asked before it is drawn, not discovered afterwards.
