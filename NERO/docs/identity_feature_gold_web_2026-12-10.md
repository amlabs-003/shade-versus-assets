# The gold fracture web: present on every row, and the band that said otherwise

**Status: the earlier finding is withdrawn.** No redraw is queued, and the two-row failure this document was written to
record does not exist. What replaced it is a narrower and more defensible claim: the web is on every delivered row of
every family, and its gold is not held at one saturation across rows.

## The finding that was withdrawn

The first version of this document recorded that soul_reaper BLOCK and VICTORY had lost the gold web, reading 0.17 and
0.01 gold per 1000 figure pixels against ATTACK_1's 5.61, with the lines visibly running violet instead. Both halves of
that are wrong, and both were found by looking at the frames rather than by reading the table.

**BLOCK has the web.** Frame 1 carries gold fracture lines across the pauldron and the chest. The band read 0.17 because
it required blue below 95 and BLOCK's web is a paler gold: on that frame the warm pixels inside the figure have a mean
RGB of (189,168,112), blue 112. Only 34 pixels of the whole frame satisfy the band, against 2327 that satisfy a warm
line test. The feature was never missing. The band accepted one saturation of gold and reported the paler one as absent,
which is the fault named in MASTER_METHOD as an instrument that defaults to the most specific rule it has.

**Violet is not the web.** The violet band was measuring the character's rim light. Eroding the figure mask 12 px inward
collapses violet from 32.94 to 1.40, from 9.35 to 0.69, from 22.51 to 1.08 on three families, while gold survives the
same erosion almost intact, 5.61 to 3.30 and 2.64 to 2.12. A count that vanishes when the silhouette is removed is a
silhouette count. VICTORY frame 2 does carry the web: it is drawn in a pale, desaturated gold with a mean of (154,125,97),
and the violet on that frame is the rim light and the hair underlayer.

The one genuinely wrong-hue web line found by eye is a single pauldron crack on doom_axe WALK frame 1, running violet
where the rest of that frame's web is orange-gold.

## The measure that replaced it

A warm line is a pixel satisfying R>140, R>G, G>B, R-B>30, inside `head_box._mask`'s figure mask with the weapon mask
dilated 4 px and removed, then eroded 6 px in from the silhouette. The weapon is removed so that the doom_axe's red-hot
head and the soul_reaper's red chains cannot be counted as armour; the erosion is there because the rim light is on the
silhouette and the web is not. The count is per 1000 armour pixels, with the mean RGB of the counted pixels beside it,
because the count alone cannot tell a saturated gold from a bone-gold.

**Known answer.** Run with the old band, this instrument reproduces the published soul_reaper table exactly, row for row,
5.61 down to 0.01. That reproduction is what identified the band rather than the drawings as the source of the earlier
finding: the instrument was agreeing with a table that was itself wrong in the same way.

**Both directions.** A frame with the web reads non-zero warm lines in every family (the lowest is soul_reaper JUMP at
1.09). A frame with the web erased reads zero, and `identity_scan --self-test` proves the band fires inside the mask on a
painted patch, 578 px, on a frame that otherwise reads 0.013.

## The numbers

**soul_reaper**

| row | warm line per 1000 armour px | mean RGB of those pixels |
|---|---|---|
| ATTACK_1 | 21.15 | (187, 114, 78) |
| RUN | 19.41 | (187, 64, 40) |
| BLOCK | 16.21 | (189, 168, 112) |
| DEATH | 15.77 | (190, 121, 76) |
| WALK | 9.80 | (189, 95, 63) |
| ATTACK_2 | 9.54 | (195, 120, 75) |
| GET_UP | 9.12 | (190, 124, 80) |
| FALL | 8.25 | (182, 122, 88) |
| IDLE | 4.27 | (172, 113, 77) |
| SPECIAL_ATTACK | 3.33 | (180, 124, 73) |
| HIT | 2.61 | (185, 123, 77) |
| VICTORY | 2.40 | (154, 125, 97) |
| JUMP | 1.09 | (164, 100, 68) |

**doom_axe**

| row | warm line per 1000 armour px | mean RGB of those pixels |
|---|---|---|
| IDLE | 11.84 | (184, 163, 117) |
| WALK | 5.20 | (190, 139, 92) |

**shadow_blade**

| row | warm line per 1000 armour px | mean RGB of those pixels |
|---|---|---|
| BLOCK | 11.93 | (169, 152, 118) |
| FALL | 9.45 | (160, 132, 96) |
| RUN | 8.60 | (194, 143, 86) |
| SPECIAL_ATTACK | 8.49 | (193, 139, 85) |
| ATTACK_2 | 7.82 | (192, 136, 85) |
| ATTACK_1 | 7.30 | (197, 138, 82) |
| HIT | 6.84 | (188, 128, 76) |
| IDLE | 6.66 | (190, 115, 61) |
| WALK | 6.26 | (191, 126, 71) |
| JUMP | 5.78 | (160, 127, 99) |
| GET_UP | 2.80 | (158, 131, 101) |
| VICTORY | 2.67 | (157, 133, 100) |
| DEATH | 2.62 | (160, 126, 98) |

**twin_fangs**

| row | warm line per 1000 armour px | mean RGB of those pixels |
|---|---|---|
| IDLE | 9.07 | (167, 157, 116) |
| RUN | 7.69 | (193, 128, 84) |
| BLOCK | 3.83 | (177, 95, 49) |

**void_spear**

| row | warm line per 1000 armour px | mean RGB of those pixels |
|---|---|---|
| IDLE | 12.19 | (200, 125, 72) |
| VICTORY | 8.94 | (202, 151, 96) |
| BLOCK | 8.88 | (200, 150, 97) |
| ATTACK_1 | 8.75 | (203, 149, 89) |
| ATTACK_2 | 7.72 | (204, 149, 93) |
| GET_UP | 7.62 | (200, 149, 91) |
| SPECIAL_ATTACK | 7.12 | (202, 148, 91) |
| FALL | 6.90 | (199, 151, 100) |
| DEATH | 6.74 | (202, 148, 94) |
| JUMP | 6.35 | (191, 140, 100) |
| WALK | 6.18 | (195, 143, 93) |
| RUN | 5.85 | (199, 150, 102) |
| HIT | 4.83 | (190, 143, 99) |

## What the eye confirmed, row by row

Six rows were opened as crops and read against the lock: soul_reaper BLOCK frame 1 (gold web on pauldron and chest),
soul_reaper VICTORY frame 2 (web present, pale desaturated gold), soul_reaper ATTACK_1 frame 1 (orange-gold on the
forearm and skirt), doom_axe ATTACK_1 frame 1 (full gold web across pauldron, chest and gauntlet), doom_axe WALK frame 1
(one pauldron crack violet, the rest of the web orange-gold), twin_fangs RUN frame 1 (gold web on pauldron and chest),
void_spear IDLE frame 1 (gold crack on the pauldron). The measure and the eye agreed on every one of them.

## The limits, beside the number

- It counts any warm pixel inside the armour mask. Lit skin and a warm rim light both land in it, so it is a warm-line
  count, not a gold count, and it does not separate a fracture line from a warm highlight on a plate edge.
- It cannot tell a crack from a scratch or a warm reflection. The web's identity is its shape, and this measure does not
  read shape.
- The colour it reports is a mean over every warm pixel on the armour, so a row with a few bright orange lines over a
  large pale web reports the mixture, not the lines.

## What is still open, and it is a ruling rather than a measurement

The web's gold is not held at one value across rows. Hue stays warm on all 44 rows, but saturation runs from
(187,64,40), which is nearly orange-red, to (189,168,112), which is bone-gold. The lock states "thin gold fracture lines
... each line running gold at the edge of the crack and warmer orange where it crosses". Whether a bone-gold web is
inside that sentence or outside it is the character lane's call. This document records the spread and does not rule on
it.

Nothing here gates. The measure has a defined instrument, a known answer it reproduces, a case in both directions and its
limits written beside its number, and that makes it eligible to be a gate, not a gate.
