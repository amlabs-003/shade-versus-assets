# Derived hold: build spec for an IDLE row

Status: method approved 2026-12-09. No builder exists in the tree yet, so this is written before
the code. It is the whole of the design; midnight is meant to be execution against it, not design.

Authority: `NERO/docs/motion_and_identity_spec.md` section 5. That section says what a derived hold
is and why; this one says how to build one, in enough detail that two people building it separately
produce the same file.

## 1. What may be derived

IDLE for every family, and the held portion of BLOCK and VICTORY. Nothing with a force in it:
not ATTACK_1, ATTACK_2, SPECIAL_ATTACK, WALK, RUN, JUMP, FALL, DEATH, GET_UP or HIT. A derived row
is evidence about its master, not about the character, and it carries no new pose information.

## 2. The master

One cell, and it is the family's approved standing master:

    NERO/weapons/<family>/master_<family>.png

It is already placed. Measured 2026-12-09 on shadow_blade: 1024 square, alpha box x 200 to 923,
y 68 to 968, so the sole sits exactly on the row baseline of 968 and the figure is already at
family scale. Nothing in the derivation re-places it, re-scales it or re-centres it: any of those
would move the figure, which is the one thing a hold must not do.

If a family has no master at that path, its IDLE waits. There is no fallback to a frame of another
row, because a row's frame has already been normalised once and deriving from it compounds that.

Record the master's sha256 in the provenance. A master revision then shows every derived row stale.

## 3. The transform

Two parameters, one per row, both derived from the master rather than chosen:

- **travel**, the vertical movement of the crown, fixed at **3 px** with an allowed band of 2 to 4.
- **amplitude** `a = travel / (968 - crown_y)`, where `crown_y` is the topmost row of the **body**
  mask, weapon excluded. If the clamp to `[0.003, 0.006]` binds, report it and stop: a travel
  outside 2 to 4 px is not shipped silently.

The crown is measured on the weapon-removed body mask, `band_motion.body_mask(a, family=...)`, which
returns a `(mask, note)` pair rather than a bare array: read element 0. On `master_shadow_blade.png`
it gives crown y 68 and sole y 968, so the crown is 900 px above the baseline and the amplitude for a
3 px travel is `3 / 900 = 0.00333`, inside the 0.3 to 0.6 percent band. On this master the body crown
and the alpha top coincide at 68, which is a fact about the pose, not a rule: a family whose weapon
rises above the crown will differ, and the body mask is what settles it.

## 4. The endpoints

`p = 0` at `i = 1` and `p = 1` at `i = N` both give `s = 1`, so frames 1 and N are the master
scaled by exactly 1.0. Write the master's own pixels for both cells rather than round-tripping
through a resample, so the two cells are byte-identical and the check is `sha256(cell 1) ==
sha256(cell N)`, not a tolerance. The wrap step then plays as 0 px, which is what a hold should
show, and the row's direction-change count is exactly one.

## 5. What the builder does

Proposed `NERO/tools/derive_hold.py`, and it writes, never draws:

    derive_hold.py --family shadow_blade --frames 6 [--travel 3] [--dry-run]

1. Read the master, assert 1024 square, assert the sole row is within 1 px of `BASELINE = 968`.
2. Compute `crown_y` from the body mask, then `a` and the clamp. Refuse if the clamp binds.
3. Write `N` cells of 1024 at `s(i)`, phase as above, endpoints copied from the master.
4. Compose the sheet with the same writer `build_anim_sheets.py` uses, so placement, alpha floor
   (`ALPHA_MIN = 24`) and margin (`MARGIN = 20`) are identical to a drawn row.
5. Write `NERO/anim/<family>/anim_<family>_IDLE_<N>x1024_v01.provenance.json`:

        {"provenance": "derived", "drawn": false, "family": "...", "frames": N,
         "master": {"path": "...", "sha256": "..."},
         "transform": {"kind": "scale_about_support", "support": [x_sole, 968],
                       "travel_px": 3.0, "crown_y": 0, "amplitude": 0.00375,
                       "per_frame": [{"i": 1, "s": 1.0}, ...]},
         "measured": {"crown_travel_px": 3.0, "sole_row": 968, "endpoints_identical": true},
         "note": "a derived hold carries no new pose information, so it is evidence about the master and not about the character"}

6. Print the per-frame `s`, the measured crown travel, the sole row on every frame, and the endpoint
   hash comparison. `--dry-run` prints them and writes nothing.

## 6. What it must then pass

- **Travel**: measured crown travel inside 2 to 4 px, reported as a number. A row that passes the
  step limit by not moving has not passed; 0 px travel is a fail, not a quiet pass.
- **Endpoints**: cell 1 and cell N byte-identical, by sha256.
- **Placement**: every cell inside the 20 px margin, one connected component, sole on 968.
- **Bands**: the idle limits as they stand, with the instrument's measured repeatability beside them
  rather than the 0.006 convention quoted alone. That floor is 3.7 px worst case as measured on
  2026-12-09 and is provisional until frames are canonicalised to one pixel grid before any
  morphology, so a derived row reported as marginal should say which floor it was judged against.

## 7. Known failure modes

A wrong master, which a derived row cannot reveal. A crown taken off the alpha box instead of the
body, which silently under-moves the head on a family whose weapon rises above the crown. Reading
`body_mask`'s return value as an array when it is a `(mask, note)` pair, which raises inside whatever
consumes it rather than in `body_mask` itself. A master whose weapon is not the family's, which
makes the row weapon-generic while every number passes. A clamp that binds and is not reported. And
provenance that is claimed but absent: `void_spear` IDLE is the one derived row in the tree today and
it has no `.provenance.json` sidecar at all, so nothing in the repository records which master it
came from or what transform was applied.
