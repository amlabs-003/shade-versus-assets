# NERO modular asset library

Modular production assets for NERO, the SHADE VERSUS hero. Built to PROMPT 00 of the
production brief archived at `NERO/NERO_modular_asset_prompts.md` in the
`amlabs-003/shade-versus-prompts` repo, alongside the approved reference
`NERO_reference_approved.jpg`.

The library is assembled at runtime from shared layers. There is one rig, one canvas and one
naming scheme, and no full character is redrawn per combination.

## What is in here

```
NERO/
  README.md                     this file
  reference/                    the approved reference library, with the family mapping
    README.md                   which reference image anchors which family, and what is authored
  manifests/                    the five manifests (generated, do not hand-edit)
    asset_manifest.json         every asset, its path, size, frame count and status
    rig_manifest.json           bones, pivots, attachment points, origin, baseline, scale
    armor_manifest.json         five families x three tiers, components and covered regions
    weapon_manifest.json        eight families x three tiers, grips, choreography, sheets
    compatibility_matrix.json   all 600 form x armor x weapon combinations
  schemas/                      JSON Schema for each manifest
  docs/                         component breakdowns and production specs
    generation_routes.md        browser generator verdict, and the limb-level frame prompt standard
  base/body/                    base body, face layer, hair layer
  armor/<family>/t<tier>/       showcase pose per set, component PNGs when built
  weapons/<family>/t<tier>/     weapon sprite per tier
  anim/<family>/                one horizontal sheet per animation, per weapon family
  effects/<family>/             weapon and impact effects
  previews/                     assembled previews and overviews
  tools/                        generators and the validator
```

## Status right now

- Manifests: all five written and schema-validated.
- Assets contracted in `asset_manifest.json`: 197.
- Delivered and measured: 85.
- Planned: 112 (animation sheets, effect layers, armor component PNGs, form previews).

Delivered means the file exists at the declared path and its width, height, colour mode,
alpha coverage and SHA-256 are measured and stored in the manifest. Planned means the path and
frame count are fixed but the art does not exist yet. Nothing in this repo is marked delivered
on the strength of intent.

## Canonical rig

- Canvas 1024x1024, origin top-left, +X screen right, +Y screen down, sRGB, straight alpha.
- Character height 900 px, 7.5 heads of 120 px.
- Ground baseline y=968; crown y=68; body centre line x=512.
- Scale 450 px per metre, character 2.0 m tall.
- Gameplay view is a side view, NERO faces +X. Showcase view is front-facing, full body.
- `near` means the character's right side (camera-near in the side view); `far` means his left.
  `left_asset` / `right_asset` on paired weapons means the character's left and right hand.

## Layer order

Draw order is fixed by `rig_manifest.json`. Back to front:

| z | slot |
|---|---|
| 0 | cape_back |
| 5 | hair_back |
| 10 | back_attachment |
| 12 | pauldron_far |
| 14 | arm_far_upper |
| 16 | arm_far_forearm |
| 18 | glove_far |
| 20 | leg_far |
| 24 | torso_underlayer |
| 28 | skirt_back |
| 32 | belt |
| 36 | chest_plate |
| 40 | collar |
| 44 | leg_near |
| 48 | skirt_front |
| 52 | head_face |
| 56 | hair_front |
| 60 | helmet |
| 64 | arm_near_upper |
| 68 | arm_near_forearm |
| 72 | glove_near |
| 76 | pauldron_near |
| 80 | fx_aura_back |
| 84 | weapon_far |
| 88 | weapon_near |
| 92 | fx_weapon_front |
| 96 | scarf_front |

## Naming conventions

```
nero_<slot>_<variant>_v01.png                       character layers
armor_<family>_t<tier>_<slot>_v01.png               one armor component
armor_<family>_t<tier>_showcase_front_v01.png       front-facing showcase pose for that set
weapon_<family>_t<tier>_sprite_v01.png              weapon sprite
anim_<family>_<ANIMATION>_<frames>x1024_v01.png     one horizontal sheet, frames x 1024 wide
fx_<family>_<effect>_v01.png                        one effect layer
form_<form>_assembled_front_v01.png                 assembled preview for a form
```

Family ids: shadow_hunter, iron_reaper, night_stalker, infernal, void_sovereign (armor);
shadow_blade, twin_fangs, void_spear, soul_reaper, war_hammer, doom_axe, war_claws, twinblade (weapons).

Form ids: base, awakened, ascended, elite, eclipse.
Animation ids: IDLE, WALK, RUN, BLOCK, HIT, ATTACK_1, ATTACK_2, SPECIAL_ATTACK, JUMP, FALL, GET_UP, DEATH, VICTORY.

Version suffix is `_v01`, `_v02` and so on. A new version is a new file; published files are
never overwritten in place.

## Import settings

Unity: Texture Type Sprite (2D and UI), Sprite Mode Single for component layers and Multiple
with a one-row grid for sheets, Pixels Per Unit 450, Pivot Custom at the frame corner (0,0) and
the rig pivot applied per bone in the prefab, Filter Mode Bilinear, Compression None,
sRGB on, Alpha Is Transparency on, Mip Maps off, Max Size 2048.

Godot: import as Texture2D, filter on, mipmaps off, and slice sheets with AtlasTexture regions
of 1024 px per frame. Compress to Lossless.

Unreal: import as Texture with Compression Settings UserInterface2D, alpha channel as
transparency, Mip Gen Settings NoMipmaps, Filter Bilinear.

Everywhere: premultiplied alpha off, one sprite per layer, no atlasing across z layers that
have to interleave with the weapon.

## Assembly

1. Load the form's base body, face and hair layers (`base/body/`).
2. Load the armor set's present components from `armor_manifest.json`, in `layer_order` z order.
3. Parent each component to the bone named in `part_pivots`; do not parent to the bone's parent.
4. Apply the compatibility overrides from `compatibility_matrix.json` for this form, armor set
   and weapon: `glove_far` suppressed for sealed gauntlets on two-handed weapons, gloves
   replaced by the War Claws brace, Infernal ember channels recoloured on the Eclipse form.
5. Attach the weapon to `grip_near` (plus `grip_far` for two-handed and paired weapons) at
   z 88 in front of the body or z 84 behind it. The weapon is never merged into the hand layer.
6. Play the animation sheet for the weapon family; effects draw at z 92 in front of the weapon.

## Identity

The approved reference is the only authority for NERO's identity. The identity anchors the rig
and every layer must preserve:

- spiky black hair with a violet edge light
- face held in shadow under the fringe, no readable facial features
- layered matte black plate with thin gold fracture lines
- red rim light on the near side, violet on the far side
- ragged waist wrap and torn skirt of cloth strips
- spiked pauldron on the right shoulder
- spiked shin and boot plates
- long straight blade with a red glowing edge in the right hand

The face layer keeps the silhouette and the shadow; it does not invent facial features, because
the reference does not show any.

## Known limitations

- Bone pivots are declared from canonical proportions and are not yet hand-fitted to a painted
  layer set. The contract is fixed; the fit is still to be verified against real layers.
- Weapon grip anchors are declared nominal per family. The exact grip pixel is measured when a
  family's sheets are cut, and then written back into `weapon_manifest.json`.
- No effect layer, armor component PNG or assembled form preview exists yet. All of them are
  contracted with fixed paths and marked planned.
- Animation sheets are model-authored rows, not hand-animated frames: the image model draws the
  row and build_anim_sheets.py keys it, splits it and normalises every frame onto the rig.
  Identity is anchored to the reference images, but the in-between motion is the model's.
- Wide-motion rows are the known failure: the model draws neighbouring figures overlapping, so
  the split drags a limb or cloak from the next pose into a frame. Void Spear ATTACK_1, ATTACK_2
  and SPECIAL_ATTACK are held back for that reason. The next attempt generates one pose per
  generation and composes the row.
- The limb-spec stamp hashes all of `limb_spec.py`, so any edit to that module, a comment
  included, re-stamps every prompt in the library: the carry-class change moved 670 files, 658
  of them on the stamp line alone. The fix is one line's shape: hash the per-family frame
  numbers the spec emits instead of the module bytes, so a gate change cannot move a stamp. Not
  done yet because it redefines what every existing stamp means, which is a decision to take
  deliberately rather than inside another change.
- doom_axe IDLE was delivered with one hand on the haft and the rear hand free, which is what its
  prompt asked for at the time, while PROMPT 08 of the brief calls the axe family two-handed: both
  hands grip the handle for leverage. The stance now records two hands and the prompts are
  rebuilt, so the six delivered frames are superseded and wait in the draw queue behind the rows
  already ahead of them. Read the old strip as superseded, not as correct. It was the only
  one-hand stance in the manifest, so no other family is affected.

## Where the raws live, and when they move

The raw renders are in git, one file per frame, under `NERO/weapons/<family>/raw/`, with no
LFS. LFS would add a tool the owner has to install before he can clone his own project, and the
failure this project has actually hit is a sandbox lost mid-run, not repository size. So the
raws stay in the working tree until one of two triggers fires:

1. The repository passes one gigabyte of history, or
2. a family is accepted and its re-cut is signed off.

When a trigger fires for a family, that family's raws move out of the working tree into a
release asset. The tree keeps the box files, the sheets and a pointer naming the release. The
trigger is per family, so an accepted family's raws can move while a family still being drawn
keeps its raws where the drawing tools expect them. Nothing moves on a family that has not been
accepted.

Size as measured on 2026-12-09: 1.4 GB of history and 386 MB of working tree, so trigger 1 is
met. The move is deliberately delayed while four lanes are pushing, because moving raws out of
the tree mid-flight would break them. It is the first chore once tonight's rows have landed,
not a question of whether the repository will get there.

## What a pasted row must show

Every pasted row is judged on these, in this order:

1. No cell touches the 1024 cell edge; the brief asks for a 20 px margin and a frame that crops
   is a brief-level failure, not a tolerance question.
2. No detached fragments near the weapon. A component counts as a fragment when it is not part
   of the figure's own mass, it sits at least 10 px clear of that mass, and its centroid lies
   within 200 px of the blade's tip in the pasted cell. The radius is measured from the tip and
   along the swing, and 200 px is the number to change if a family's reach makes it wrong. A
   frame carrying a fragment is redrawn, not argued about.

   OPEN, NOT YET ENFORCED: the rule above is stated and is not an automated check. The tip's
   position per frame comes from the limb spec in its own coordinate space, and mapping that
   onto the builder's placement in the pasted cell is not pinned down yet. Until it is, a row
   is judged on this rule by hand, and the whole-cell count printed per cell is context only.
   Do not read this section as a gate that runs. When the check is built it is first tested on
   shadow_blade SPECIAL_ATTACK f08 as it was drawn at 358d265f, which carries a real spray: a
   gate that cannot fail a frame known to carry a fragment is not a gate.

   What this cannot see: it catches fragments thrown off the weapon and it will not catch one
   thrown off a fist or a boot. No row has produced that yet; if one does, the clause gets
   widened then rather than now.

   Do not use a whole-cell connected-component count as the test. It was tried: a tattered cape
   reads as a dozen components in any pose where the strips come apart, so the count measures
   the costume and not the effect. The count is still printed per cell as context, not as a gate.
3. Every frame on the row's ground baseline, and the row's scale from the family scale in the
   stance manifest, never a per-frame rescale.

## The brief

`docs/NERO_modular_asset_prompts.md` is the brief itself, 478 lines, copied into this
repository because every number in this project comes from it and a lane that cannot open
it is one step removed from the source. It is the authority. A summary of it, a record of
it, or a lane's restatement of a number from it is not the authority, and a number quoted
anywhere else must name the line it came from.

The motion and identity measures, and what each one would miss, are in
`docs/motion_and_identity_spec.md`.

## Record and disk

One rule, because the same disagreement happened four times in one night and each time it was treated as
an incident:

**Anything that names a file is checked against the tree when it is written and again when the tree
changes, and anything generated is regenerated rather than edited.**

In practice:

- A path written into a record, a manifest or a doc is verified with an existence check at the moment it
  is written. Not remembered, not inferred from a previous file.
- When a file is renamed or replaced, every reference to it is swept in the same change: `git grep` for
  the old basename across the tree, then each hit either repointed or marked as measuring what it
  measured. A reference that pointed at the old file and would silently point at the new one is the
  dangerous case, so it is repointed to the renamed file and annotated, never left to resolve by luck.
- A generated artifact is regenerated from its source, never hand-edited. Where the generator cannot be
  rerun (a retired instrument, a superseded measure), the artifact is annotated with what it measured and
  which commit produced it, and that annotation says the numbers do not describe the current file.
- A record that has to keep a delivered-but-superseded file names the path that still holds those frames,
  and says what the canonical path means now. `superseded` means the delivery is not the current state of
  the row, never that the file is gone.
- A row, sheet or artifact whose status cannot be established is marked unknown with the reason. A field
  that says honestly unknown is worth more than a field that says measured because measured was the
  default.

The four that produced this rule: a `no_frames` filler row that shadowed a sheet which landed later; a
canonical path pointing at a version that was not the row; measurements of drawn sheets that stayed
readable as measurements of the row after the drawn sheets became comparison material; and a generator
whose cache re-inserts keys for files that no longer exist.

## Instrument verdict and human verdict

**Where an instrument's verdict and a human verdict disagree, the human verdict governs the row's state
and the instrument result is recorded beside it, with its limits named.** Never instead of it, and never
erased by it. An instrument that cannot see the defect does not overrule the verdict that saw it, and it
does not get to hide its own number either. A library that quietly flips rejected rows back to pass because
the gate cannot see the defect is worse than one with no gates at all.

In the record that means a row can carry both: `row_state` is what the row is, `instrument_result` is what
the measure said, and a `read_this_first` line says which one a skimming reader is looking at.

**Two measurements of the same row.** The governing artifact is authoritative for the number it carries.
Where another measurement of the same row disagrees with it, the artifact records its own number and names
the other with where it came from and the fact that they differ. A discrepancy is information. A
discrepancy resolved by picking the friendlier number is how a record starts lying. The row carries it as a
`disagreements` block, generated by comparing the artifact's own numbers against every other record that
measures the same row, so it cannot go stale by being forgotten.

## One authority per fact

Every fact in this repository has exactly one authoritative copy, and everything else is generated from it or
does not exist.

- A row's state is the governing artifact's. A table, a summary or a lane note that restates it is a copy, and
  a copy is regenerated, never hand-patched. If it cannot be regenerated it is marked as a dated reading of
  the artifact at a commit, and it says so at the top.
- A cache is a copy. A cache that is not in the tree drifts from the tree, and a second record always wins
  eventually because it is the one that is already there. The governing artifact is its own cache.
- A path in a record is checked against the tree when it is written and again when the tree changes.
- A generated artifact is regenerated rather than edited, and refuses to write a record that disagrees with
  the tree.
- Where two records of the same fact disagree, both numbers stay and the disagreement is named with its
  sources. Where a human verdict and an instrument verdict disagree, the human verdict governs the row's state
  and the instrument result sits beside it.

This has now been the same failure four different ways in one night: a `no_frames` filler that outlived its
row, a canonical path pointing at the wrong version, measurements of drawn sheets that stayed readable as
measurements of the row after the drawn sheets became comparison material, and a `/tmp` cache that came back
after a rename. Each looked like its own bug. It is one bug: a second copy of a fact.

## Regenerating

```
python3 NERO/tools/build_manifests.py    # manifests + schemas from nero_data.py
python3 NERO/tools/build_docs.py         # this README and the docs
python3 NERO/tools/validate.py           # schema + file + alpha audit -> docs/validation_report.md
```
