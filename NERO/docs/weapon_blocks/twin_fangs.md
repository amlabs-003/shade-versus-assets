# Weapon prompt block, Twin Fangs

Written from the region-by-region read of `w_twin_fangs.jpg` in `NERO/docs/REFERENCE_READS.md` (section
"twin_fangs, read region by region"), not from a description. Every count below traces to a line in that read; a count the read
marks UNSETTLED is marked UNMEASURED here. Crops and method: `twin_fangs_ref_handle_crop.png` in this folder, 3x on the left dagger's handle, read by eye; the blade shape and the pair arrangement are read at the sheet's own 1x.

## The block

Construction:

> two matched daggers, the same dagger twice with the second turned half a way round, one dagger in each hand: each an S-shaped double-curved blade, white-hot with a pale core, an orange-yellow flame band along its edges, a sharp point and a few small flame tongues off the edge and the tip; at the blade base a round gold boss holding one large swirled blue cabochon, with a flared gold guard curl sweeping up beside it and one small gold spur pointing away from the blade, and gold scroll engraving creeping a short way onto the blade base; a gold filigree handle curved like a crescent, set with small blue enamel inlays of varying size and shape scattered unevenly through the scrollwork; the handle ends in a gold beast or bird head with a small crest and one blue eye

Colour and glow:

> Molten white, orange and yellow blades, warm bright gold on the fittings, deep blue enamel and one blue cabochon on each dagger. The flame is the blade's own light. No red, no violet, no teal, no dark steel, no white metal, no aura and no background.

Ornament vocabulary, allowed: S-shaped flame blade, flame band along the edges, round gold boss with one blue cabochon at the blade base, flared gold guard curl and small spur, gold scroll engraving on the blade base, crescent-curved gold filigree handle with blue enamel panels, gold beast or bird head with a blue eye at the handle end.

Ornament vocabulary, forbidden: **gold fracture veins, not gold filigree metal** (main's ruling 2026-12-10: the explanation below already says the negative has to name the veins and not the metal, so this line was the one that was wrong), red, violet or teal light, a single deep belly curve with a hooked tip, a gem at the pommel, a third blade, wrapped cord grips, dark steel, left-right mirroring of the pair.

Tier progression (same core construction at every tier; tiers raise material, finish and restrained effect
only, and the tier wording below is unmeasured: the reference shows one tier):

- **tier 1**: the same two daggers with less flame and plainer gold. UNMEASURED: the reference shows one tier.
- **tier 2**: the same daggers with fuller flame. UNMEASURED.
- **tier 3**: the same daggers with full flame and the blue enamel clear. UNMEASURED.

Identity test: two S-shaped flame daggers with a gold crescent handle ending in a beast head, a blue cabochon in a gold boss at the blade base, one pointing up and one down, is this weapon; a plain dagger pair is not, and a pair mirrored left to right is not.

## Counts and where each comes from

- Pair: the same dagger twice, one turned half a way round (one blade up, one down): read, "Glow". The old block said "mirrored"; they are not left-right mirrors.
- Blade shape: S-shaped double curve: read, "Blade or head". The old block said a single belly curve with a hooked tip; that was wrong.
- Cabochon: one per dagger, in a gold boss at the blade base, not at the pommel: read, "Crown or socket" and "Ferrule or butt". The old block put it at the pommel; that was wrong.
- Flared gold guard curl and one small spur: read, "Crown or socket".
- Blue enamel inlays on the handle: **irregular, no count** (class ruling 2026-12-09). The reference shows
  inlays of varying size and shape scattered unevenly with bare gold between them; eight equal panels is the
  regular version and the block now forbids it. The one large round cabochon in the boss is a single object
  and stays..
- Beast or bird head with a small crest and one blue eye at the handle end: read, "Ferrule or butt".
- Flame tongues off the edge and tip, a handful, UNSETTLED how many.

## Why gold on the armour is not a contradiction, and why "no gold" is not the whole rule here

Gold fracture veins are the armour's identity in this set: thin glowing cracks that make a NERO suit read as
NERO. That is not this weapon's gold. This weapon's gold is filigree metal: solid, warm, ornamental, not
glowing and not cracked. So the armour block requires glowing gold veins and this block forbids them on the
blade, while allowing gold filigree fittings, which the reference plainly shows. A blanket "no gold on the
weapon" would delete this family's actual ornament, so the negative sentence has to name the veins and not
the metal.

## Side: none, and the absence is the declaration

This family's master prompt carries no handedness sentence, and that is a declaration rather than a missing
clause: one dagger in each hand: the pair has no single side, and a mirror of the pair is the same pair.

A lane reading the prompt should not treat the missing sentence as an omission to be repaired. Adding one
would put a side into the prompt that the gate cannot measure on a weapon-alone sheet, which is the failure
these sheets exist to catch. The field is stated as unmeasurable here rather than left empty and silent
about why.

## Wording change: the blade's point and its small flame tongues restored to the model

The construction has said since it was written that each blade carries "a sharp point and a few small flame tongues off
the edge and the tip". `NERO/tools/weapon_model.py` did not, so the generated master prompt asked for an S-shaped flame
blade and never for its point or its tongues. Found on 2026-12-09 by the check the shadow_blade sheet provoked, and
restored in the model in the same pass, worded against the handle rather than the page: the blade narrows to a sharp
point at its end away from the handle, with the small tongues standing off the edge and off that point.


## Wording change: the beast head's crest and the dark steel negative

Found by reading the generated prompt back before the draw rather than after it, which is the check the shadow_blade
sheet provoked. The construction quote above carries three sentences the model had not carried: the blade's point and its
flame tongues, restored first, and the beast head's **small crest**, which the same pass missed. On the tree as it stood
at 17:01 on 2026-12-09 the model read "a gold beast or bird head with one blue eye at the handle end" and the prompt
therefore asked for two of the three.

The crest was repaired upstream while this pass was in flight: commit `eb706d03`, the audit of parts the prompts never
asked for, puts "a small crest" into the model in the same wording. So the model now carries it once, the prompt asks
for all three, and the conflict was resolved in upstream's favour. Recorded this way because the order matters: the gap
was found here and closed by foundation, and a note claiming the repair would hide that the audit had already caught it.

The block's colour sentence also forbids dark steel and white metal, and the family's negative list carried neither. That
one is the weaker of the two and is recorded as such: a missing negative is a weaker class than a missing part, because
it does not delete a feature so much as leave a plausible wrong sheet open. It was added anyway, on the ground that a
pair of daggers coming back in dark steel is exactly what a negative is for and the change costs nothing. This is the
part of the pass that is this lane's own.

Measured after both changes: prompt 2168 characters raw, sha1 `de2653ef`; as pasted, flattened to 2160 characters, sha1
`058b5702`, which is the form the archive records for every family. All eight regenerated with twin_fangs the only file
that differs from origin.
