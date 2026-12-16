# The armour family references, read at full size

The weapon families have had a read like this since 2026-12-09 (`REFERENCE_READS.md`). The armour
families never did, which is how a count got argued about for six draws without anyone opening the
picture. One entry per family, read from `NERO/reference/armor/` at full size.

## shadow_hunter, `armor_ref_08_shadow_hunter.jpg`, 736 x 1308

Read 2026-12-16, the night the spike count was questioned. Crops in
`NERO/docs/reference_crops/`: `armor_ref_08_full.png`, `armor_ref_08_shoulders_2x.png`,
`armor_ref_08_pauldron_4x.png`.

**The near pauldron carries no spikes. None.** It is a rounded domed cap of engraved plate with a
raised rim band carrying a fine lattice engraving, and two or three narrow overlapping lames below
the dome, their outer ends pointed. Every pointed thing around the shoulder in this image is torn
cloth from the hood and the cloak, or the barbed guard of the sword, or the knuckle spikes on the
near gauntlet. The shoulder plate itself is smooth at the top.

What else the reference does that our draws do not:

- **The pauldron is a dome with a rim band**, not a two-plate angular guard with a hard edge. Our
  body-sheet prompt asks for "a shoulder guard made of two overlapping curved plates"; the reference
  has no such guard.
- **The finish is blue-black engraved steel with a silver lattice**, cold blue in the highlight and
  dark violet in the shade. There is no red rim light anywhere in this reference and no matte black.
- **The character is hooded.** A torn black hood covers the head and hangs over the inner half of
  both shoulders, and the cloak's rags stream off the shoulder and the hip. Our character is
  bare-headed by identity lock, so the rags in our early draws are the one thing the reference
  supplies and the identity lock forbids.
- **Spikes live on the gauntlet and the blades, not on the shoulder.** The near fist carries a row
  of short spikes over the knuckles; both swords carry barbed spikes at the guard.
- The pose is a twisted three-quarter with both swords drawn, so the far pauldron is hidden. Nothing
  in this reference can be counted on the far shoulder.

## The canonical identity reference, `NERO_reference_approved.jpg`, 853 x 1280

In `shade-versus-prompts`. Front view, full body, silhouette-dark with a red near rim and a violet
far rim, gold fracture lines on the plate, torn cloth skirt, spiked boots, two-handed sword.

- The pauldrons here **do** carry spikes: swept, blade-like points along the upper and outer edge of
  the layered cap. Crops: `nero_identity_ref_shoulders_4x.png`,
  `nero_identity_ref_pauldron_near_7x.png`.
- **The count is not readable.** The pauldron is about 150 px across in an 853 px image, and the
  points overlap the dark of the cloak behind them. Read at 7x with the brightness lifted, the near
  pauldron shows four to five points along the edge and the top, and the difference between a fourth
  point and a fold of the plate is not something this file can settle. This reference cannot be used
  to fix a count; it can only be used to say the pauldron is spiked and swept.

## What the library itself records

The identity lock inside the component prompts states the pauldron in full:

> a cap plate with a raised crest and four layered lames below it on each shoulder, each pauldron
> carrying four long spikes along its outer edge with the outermost pointing away from the body, the
> character's right shoulder carrying the larger pauldron

That text is in 73 of the shadow_hunter armour component prompts and in all 640 NERO frame prompts.
So the count is recorded in our own spec, and it says four long spikes along the outer edge, on a cap
plate with a crest and four layered lames.

Three sources, three answers: the armour family reference says no spikes, the identity reference says
swept spikes at a count it cannot resolve, and the identity lock says four long spikes on a crest and
four lames. They do not agree, and none of them has ever been reconciled with the body-sheet prompt,
which asks for two overlapping curved plates and no crest.

Until a pauldron is drawn on its own on white from the identity reference and the count is settled at
full size, the body sheet should not be cut for its spikes: a cut from draw 05 would ship five, which
matches none of the three.
