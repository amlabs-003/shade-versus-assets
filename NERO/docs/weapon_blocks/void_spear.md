# Weapon prompt block, Void Spear

Written from the region-by-region read of `w_void_spear.jpg` in `NERO/docs/REFERENCE_READS.md` (section
"void_spear, read region by region"), not from a description. Every count below traces to a line in that read; a count the read
marks UNSETTLED is marked UNMEASURED here. Crops and method: `void_spear_ref_head_crop.png` (source box 150,0 to 590,600, 2x) and `void_spear_ref_shaft_crop.png` (source box 200,480 to 560,1308, 1.5x) in this folder, read by eye.

## The block

Construction:

> one spear held in both hands on the haft at spaced positions with the full length visible: a long narrow closed spire blade, pale lavender-pink, about a quarter of the spear's height, carrying a long diamond-shaped window down its centre filled with glowing red-pink lightning-crack lines, its edges mostly smooth with a few small nicks on the upper left edge, uneven in size and spacing and two short pointed flares at the blade base; a dark violet openwork filigree collar of swirling vine-like curls below the blade, with a glowing pink-red keyhole-shaped core at its upper centre and one curved claw-hook hanging at each lower side; two ravens perched on the collar one each side, facing inward, wings raised and spread, purple-black plumage with a violet sheen; a thin straight mauve haft with a small ornate silver ring sleeve at its top, wrapped the whole way down in a thorned vine carrying five purple lotus-like blooms, three close together near the top, one in the middle and one low near the butt; a small ornate spiked ferrule low on the haft inside the flame

Colour and glow:

> Pale lavender-pink blade, dark violet filigree, mauve haft, purple-black ravens. Glow is violet, with a red-pink glow in the blade window and in the collar's keyhole core, and a translucent violet-pink flame coil of two or three loops spiralling round the lower third of the haft. No gold, no orange or red-orange flame, no teal, no background and no floating sparkles.

Ornament vocabulary, allowed: long narrow spire blade with a diamond window of red-pink crack lines, openwork filigree collar with a keyhole core, two curved claw hooks below the collar, two inward-facing ravens with raised wings, silver ring sleeve at the haft top, thorned vine, purple lotus-like blooms, spiked ferrule, violet-pink flame coil.

Ornament vocabulary, forbidden: **gold fracture veins or gold etching anywhere on the weapon**, an openwork lattice blade, a plain flat butt cap, a winged spearhead, a crossguard, orange flame, teal light, the reference sheet's floating sparkles.

Tier progression (same core construction at every tier; tiers raise material, finish and restrained effect
only, and the tier wording below is unmeasured: the reference shows one tier):

- **tier 1**: the same spear with the blade window dull and the flame coil small. UNMEASURED: the reference shows one tier.
- **tier 2**: the same spear with the blade window lit red-pink and the flame coil at the haft. UNMEASURED.
- **tier 3**: the same spear with the collar core lit and the flame coil full. UNMEASURED.

Identity test: a narrow spire blade with a lit diamond window, a filigree collar carrying two ravens and two claw hooks, and a thin haft wrapped in a thorned vine with purple lotus blooms is this weapon; a blade of open lattice is not, and a broad leaf-shaped blade is not.

## Counts and where each comes from

- Blade: one, about a quarter of the spear's height (about 330 px of 1308): read, "Blade or head".
- Blade window: one long diamond, filled with crack lines, UNSETTLED how many: read, "Blade or head".
- Nicks on the upper left edge: **irregular, no count** (class ruling 2026-12-09). Two were seen but a count
  of an irregular feature is the defect; the block describes them as uneven in size and spacing and forbids a
  regular saw edge or a repeating notch. Read, "Spine or edge"..
- Pointed flares at the blade base: two, one each side: read, "Spine or edge".
- Claw hooks below the collar: two, one each side: read, "Crown or socket".
- Ravens: two, one each side, facing inward, wings raised: read, "Crown or socket".
- Silver ring sleeve at the haft top: one: read, "Haft".
- Lotus-like blooms on the vine: five, three near the top, one in the middle, one low: read, "Haft".
- Thorns on the vine: small and frequent, UNSETTLED how many: read, "Haft".
- Flame coil loops: two or three, UNSETTLED which: read, "Ribbons".
- Butt: hidden in the flame coil over the lowest ten percent of the sheet, UNSETTLED: read, "Ferrule or butt".

## Why gold on the armour is not a contradiction

Gold fracture veins are the armour's identity in this set: thin glowing cracks that make a NERO suit read as
NERO. They are not this weapon's language, which is violet with a pink-red core. So the armour block
requires gold veins and this block forbids them on the weapon, and both blocks say so in those terms so
nobody "fixes" one of them.

## The reference sheet is clipped at the top

`w_void_spear.jpg` is 736x1308 and the blade's tip runs off the top edge of the sheet, so the blade's height
cannot be measured on it: the 330 px read above is a **floor, not a measurement**, and "about a quarter of the
spear's height" is a floor for the same reason. Nothing in this block should be tightened against that number
until a sheet with the whole tip is available. Recorded 2026-12-09 at main's instruction so the next person to
read this block knows which numbers here are measurements and which are lower bounds.

## The blade's drawn height is a lower bound, not a comparison

Both void_spear draws put the blade at 0.32 of the figure's height, against a reference read of about a
quarter. That is not a comparison and it must not be used to tighten the spec: both drawings had their tips
clipped, so neither measured a whole blade, and the reference sheet is itself clipped at the top. Three lower
bounds in a row are not a measurement. The spec stays at "about a quarter of the spear's height" until a draw
exists whose tip is inside the frame with margin.

## Two prompts, one feature list, both drawn from c98e576b

Main ordered both prompts drawn on this weapon, one each, same reference and same commit, so the comparison
answers a question instead of producing an anecdote: lean is 2643 characters and 7 vague-size words, standard
is 8123 and 16, and soul_reaper's was 11762 and 23 over twelve draws. Lean removes duplication as well as
length, so a lean win on its own could not say which of the two did it. Two draws can.

Both reads use this list, and no other, so the two results are comparable:

| # | feature | what a pass looks like |
| --- | --- | --- |
| 1 | blade | one long narrow closed spire, pale lavender-pink, tip present and inside the frame |
| 2 | blade window | one long diamond window down the blade's centre, lit red-pink with crack lines |
| 3 | blade base | two short pointed flares, one each side, where the blade meets the collar |
| 4 | collar | dark violet openwork filigree of vine-like curls, a glowing pink-red core at its centre |
| 5 | claw hooks | one curved hook at each lower side of the collar |
| 6 | ravens | two, perched on the collar one each side, facing inward, wings raised and spread |
| 7 | haft | thin, straight, mauve, a small ornate silver ring sleeve at its top |
| 8 | vine and blooms | the haft wrapped the whole way down in a thorned vine carrying purple lotus-like blooms |
| 9 | flame coil | a translucent violet-pink coil of loops on the lower haft |
| 10 | ferrule | a small ornate spiked ferrule low on the haft |
| 11 | colour discipline | no gold on the weapon, no orange, no teal |
| 12 | grip and count | both hands on the haft at spaced positions, one weapon only, full length visible |

Bloom placement and count are deliberately free in the lean prompt, so a different arrangement is not a
deviation; a missing raven, window, vine or collar is. When both reads are in, the comparison says which
prompt converged, and if one converged and the other did not, whether the failing one missed a feature the
longer text described at all or described the same feature worse. That distinction is the point of drawing
both: a feature only the long prompt named says length carries content, a feature both named where the long
one drew it better says length carries precision.

## Side: none, and the absence is the declaration

This family's master prompt carries no handedness sentence, and that is a declaration rather than a missing
clause: a long narrow closed spire blade, symmetric about its own axis, and a weapon-alone sheet has no body axis for a side to be taken against. The 11,298 px of pale blade mass left of the body axis in the gate's notes is a carried-weapon measurement against a figure, not a property of the weapon, so it cannot become a declaration.

A lane reading the prompt should not treat the missing sentence as an omission to be repaired. Adding one
would put a side into the prompt that the gate cannot measure on a weapon-alone sheet, which is the failure
these sheets exist to catch. The field is stated as unmeasurable here rather than left empty and silent
about why.
