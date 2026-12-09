# Raw coverage: which shipped rows can be rebuilt from source

Measured 2026-12-09 from the tree at commit 9ed4a285. This is a file audit. No instrument was run
and no verdict changes because of it.

A row is counted from the newest animation sheet present, `NERO/anim/<family>/anim_<family>_<ANIM>_<N>x1024_v0*.png`.
A raw is a per-frame PNG under any `raw` directory in the tree, outside the `_pre_` backups, whose
path names both the family and the animation. Sheets are all exact multiples of 1024 wide, so every
cell is recoverable by slicing.

Three tiers, because "rebuildable" is not one thing:

- **A, native raws.** At least one raw per frame exists. The row can be rebuilt from the renders
  that came out of the generator, which is the only way to change family scale or the common
  baseline without resampling pixels that have already been normalised once.
- **B, sheet only.** No raws. The cells survive in the sheet and can be sliced back exactly, so the
  row can be re-assembled and re-keyed, but it cannot be re-normalised at full fidelity: a change of
  scale or baseline resamples cells that were already placed.
- **C, nothing.** Not present here. No shipped row is in this tier.

## The table

| family | animation | frames | raws | tier | raw location |
|---|---|---|---|---|---|
| doom_axe | IDLE (v03) | 6 | 12 | A | `NERO/anim/doom_axe/raws/IDLE_v0{2,3}_f*.png` |
| doom_axe | WALK (v01) | 8 | 8 | A | `NERO/anim/doom_axe/raws/WALK_v01_f*.png` |
| shadow_blade | IDLE | 6 | 6 | A | `NERO/weapons/shadow_blade/raw/` |
| shadow_blade | SPECIAL_ATTACK | 10 | 10 | A | `NERO/weapons/shadow_blade/raw/` |
| shadow_blade | WALK | 8 | 8 | A | `NERO/weapons/shadow_blade/raw/` |
| shadow_blade | ATTACK_1 | 6 | 6 | A | `NERO/weapons/shadow_blade/raw/` |
| shadow_blade | ATTACK_2 | 8 | 8 | A | `NERO/weapons/shadow_blade/raw/` |
| shadow_blade | RUN | 8 | 8 | A | `NERO/weapons/shadow_blade/raw/` |
| shadow_blade | HIT | 3 | 3 | A | `NERO/weapons/shadow_blade/raw/` |
| shadow_blade | BLOCK | 4 | 4 | A | `NERO/weapons/shadow_blade/raw/` |
| twin_fangs | RUN | 8 | 8 | A | `NERO/weapons/twin_fangs/raw/` |
| void_spear | ATTACK_1 | 6 | 6 | A | `NERO/raws/void_spear/ATTACK_1/` |
| void_spear | ATTACK_2 | 8 | 8 | A | `NERO/raws/void_spear/ATTACK_2/` |
| void_spear | BLOCK | 4 | 4 | A | `NERO/raws/void_spear/BLOCK/` |
| void_spear | DEATH | 6 | 6 | A | `NERO/raws/void_spear/DEATH/` |
| void_spear | FALL | 4 | 4 | A | `NERO/raws/void_spear/FALL/` |
| void_spear | GET_UP | 5 | 5 | A | `NERO/raws/void_spear/GET_UP/` |
| void_spear | HIT | 3 | 3 | A | `NERO/raws/void_spear/HIT/` |
| void_spear | JUMP | 6 | 6 | A | `NERO/raws/void_spear/JUMP/` |
| void_spear | RUN | 8 | 8 | A | `NERO/raws/void_spear/RUN/` |
| void_spear | SPECIAL_ATTACK | 10 | 10 | A | `NERO/raws/void_spear/SPECIAL_ATTACK/` |
| void_spear | VICTORY | 6 | 6 | A | `NERO/raws/void_spear/VICTORY/` |
| void_spear | WALK | 8 | 8 | A | `NERO/raws/void_spear/WALK/` |
| void_spear | IDLE | 6 | 0 | **B** | none, the sheet is the only copy |
| soul_reaper | IDLE | 6 | 0 | **B** | none |
| soul_reaper | WALK | 8 | 0 | **B** | none |
| soul_reaper | RUN | 8 | 0 | **B** | none |
| soul_reaper | BLOCK | 4 | 0 | **B** | none |
| soul_reaper | HIT | 3 | 0 | **B** | none |
| soul_reaper | ATTACK_1 | 6 | 0 | **B** | none |
| soul_reaper | ATTACK_2 | 8 | 0 | **B** | none |
| soul_reaper | SPECIAL_ATTACK | 10 | 0 | **B** | none |
| soul_reaper | JUMP | 6 | 0 | **B** | none |
| soul_reaper | FALL | 4 | 0 | **B** | none |
| soul_reaper | GET_UP | 5 | 0 | **B** | none |
| soul_reaper | DEATH | 6 | 0 | **B** | none |
| soul_reaper | VICTORY | 6 | 0 | **B** | none |

37 rows, 235 frames, after five shadow_blade rows were assembled from raws that were drawn and never
built. Tier A is 23 rows and 149 frames; tier B is 14 rows and 86 frames with no raw at all. All 155
raw files in the tree now belong to a shipped row: the 29 that had no sheet (shadow_blade ATTACK_1,
ATTACK_2, RUN, HIT and BLOCK) are those five rows. Against the brief's 640 frames that is 36.7
percent, up from 32.2, at zero image cost.

## What this costs

**soul_reaper is the whole family in tier B.** All 13 of its shipped rows exist only as sheets. It is
the only family that has been drawn out in full and the only one that cannot be rebuilt from its
renders. Any change to family scale, common baseline, canvas or keying has to resample
already-normalised cells there, and a defect in the drawing method cannot be fixed by re-assembling
the same cells: it needs the frames drawn again, which is a full family's image budget.

**void_spear IDLE is tier B by construction.** It is the one row recorded as a derived hold, built
straight to the sheet, so it never had raws. That is consistent with the method and not a loss,
provided the provenance record exists. It does not: there is no `.provenance.json` sidecar anywhere
in the tree, so the derived row carries no master path, no master sha256 and no transform values,
which is exactly what `motion_and_identity_spec.md` says a derived row must carry.

**doom_axe IDLE has two raw sets, v02 and v03.** The v03 sheet is rebuildable from v03. The v01 and
v02 sheets have no matching raw set of their own, so they are tier B in isolation; they are history
and that is fine, but a reader should not assume every doom_axe sheet is rebuildable.

**No row is in tier C.** Nothing shipped is missing entirely.

## Reconciling 206 with the published 218

`NERO/manifests/frame_counts_2026-12-09.json` totals 218 frames over 34 rows. This audit totals 206
over 32. Both are correct and they count different populations:

- 218 counts **every sheet file in the tree**, including superseded versions.
- 206 counts **the current version of each row**, which is what this audit reports.

The 12 frame difference is exactly two files: `anim_doom_axe_IDLE_6x1024_v01_drawn_rejected_comparison.png`
and `..._v02_drawn_comparison.png`, six frames each, both superseded by v03 at the time of this audit.
Every other row had one version.

**Correction, 2026-12-09, after the doom_axe IDLE rename.** Those two paths were renamed when the derived
sheet took the canonical `anim_doom_axe_IDLE_6x1024_v01.png` path; the drawn sheets are now
`_v01_drawn_rejected_comparison`, `_v02_drawn_comparison` and `_v03_drawn_comparison`, and the row is the
derived v01, which was built from the master rather than drawn and therefore has no raw frames at all. So
the two files this audit counted as superseded versions are comparison material now, and the row itself is
covered by the master's provenance (`NERO/weapons/doom_axe/IDLE_row_note.md`), not by raws. Map:
`NERO/manifests/drafts/doom_axe_IDLE_rename_2026-12-09.json`.

Counted in the tree on 2026-12-09 08:03 rather than inferred: 50 sheet files holding 296 frames, of which
43 sheets and 268 frames are current versions of rows and 7 sheets and 28 frames are comparison sheets
(the three doom_axe IDLE drawn sheets plus four other comparison files). The audit's own 206 and 218 were
correct for the tree it measured; both are stale now and are kept as the record of that reading.

Which to publish depends on the question. For "how much of the library exists", the denominator is
the brief's 640 frames (8 families x 80), and the numerator should be 206, because a superseded
sheet is not a second row of the library: it is a previous attempt at the same row, and counting it
inflates completion by 1.9 points of the brief. For "what has ever been drawn", 218 is the number.

Confirmed by row name, which is what the earlier inference was missing. The 29 shadow_blade raw
files that belonged to no shipped row were five animations with no sheet at all: ATTACK_1 6,
ATTACK_2 8, RUN 8, HIT 3, BLOCK 4. They contributed nothing to either total then; all five are
assembled as of 70a7f518 and are counted now. The whole 12 frame gap in the earlier audit was the two
doom_axe IDLE sheets above.

**Rule that follows: a row is rebuildable only from the raw set matching its sheet version.** For
doom_axe IDLE that means v03's sheet comes from `IDLE_v03_f01..06.png` and not from the v02 set
sitting beside it, and the v01 and v02 sheets have no raw set of their own at all.

## What follows

A raw-availability rule is cheap and it is not being applied: a row is not finished until its raws
are in the tree beside the sheet. twin_fangs and shadow_blade already follow it, void_spear follows it
for twelve rows, doom_axe follows it per version. soul_reaper cannot, and that is a decision about
whether that family is ever re-drawn rather than a gap to close by copying.
