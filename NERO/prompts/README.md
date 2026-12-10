# NERO generation prompts

Every prompt still owed by the library, as files ready to feed straight to the image model. Nothing
here is art; `tools/build_prompts.py` writes all of it from `nero_data.py` and the manifests, so the
prompts cannot drift from the contracts they serve.

- `armor_components/<family>/<slot>.txt` - 28 slots per set, 5 sets, 140 files. One isolated piece per
  prompt, scaled and lit to composite into that set's showcase master without a relight.
- `forms/<form>.txt` - the 5 form previews, each asking for the assembled pose and naming the layer order that the
  manifest records. They do not ask for a second image: the image route returns one image per creation, so a sentence
  asking for two cannot be honoured as written and a draw made from it half-satisfies it without saying which half.
- `weapon_showcase/<family>_t<tier>.txt` - front-facing showcase pose per tier, 6 families, 18 files.
  SHADOW BLADE and TWIN FANGS are the other weapons lane's, so they are not written here.
- `effects/<effect>.txt` - 46 effect layers, each carrying its anchor, z-order, blend and frame count
  from `weapon_manifest.json`, drawn to composite over the weapon without hiding it.
- `frames/<family>/<ANIMATION>_f<NN>.txt` - one prompt per frame, 80 per family, for the four families
  with no art yet: Doom Axe, War Hammer, War Claws, Twinblade. 320 files.
- `compact/frames/<family>/<ANIMATION>_f<NN>.txt` - the same frames under the composer's 1,812-character
  limit, for an image surface that cannot take the full prompt. Built from the full prompt files by
  `tools/build_prompts_compact.py`, which parses each frame's LIMB SPEC line instead of recomputing it,
  so the two cannot disagree; `tools/check_prompt_numbers.py` fails if one does.

  Twinblade has no compact set, and that is a decision rather than an omission. A twinblade frame cannot
  be said inside 1,812 characters without dropping a count, a colour or a part name: the two-object spec
  and the weapon sentence together need about 240 more than the composer allows, so the builder refuses
  instead of trimming a property away, and the set was deleted rather than left as a copy of superseded
  prompts. It would get one if the composer's limit rose above roughly 2,070 characters, or if a frame's
  prompt were split across two sends; neither is worth the cost to serve one family of eight.

Two rules are baked into every file because both cost a day to rediscover:

1. Plain pure white studio background. Never green, never dark: green turns the black plate black on
   black, and a dark key eats the shadowed face and torso.
2. One pose per generation for any wide-motion row. Rows that crowd produce overlapping neighbours and
   the split drags a second pair of legs into a frame, so wide-motion animation is written as single
   poses for `build_anim_sheets.py` to compose.
3. Every frame carries a LIMB SPEC line of numbers: shoulder raise, elbow flexion, wrist height above
   the ground line, hip and knee flexion, head pitch, front and back foot positions either side of the
   centre line, which foot carries the weight, and the weapon head position plus its travel in px from
   the previous frame. The numbers come from an arc profile per animation in `tools/limb_spec.py`, so
   every frame of every row carries different values. Mood-only frame text returns near-identical
   frames, which is a row that passes every static check and does not animate.

## Four things that will save you a day

**A count appears once, and everything else reads it.** `ARMOR_COMPONENTS` was a hand-written list beside
`SLOTS`, and after three slots came out it still named them while its length happened to land on the same number as
the slot count, so a manifest reported 25 component slots while the tree held a different 25. Nothing failed, because
the number looked right. It is derived from `SLOTS` now. If you find yourself writing the same fact down twice, one of
the two is going to be wrong and it will not be the one you are looking at.

**One slot change forces five builders.** `build_prompts.py`, `build_tier_prompts.py`,
`build_void_spear_redraw_prompts.py`, `build_manifests.py` and `build_docs.py` all read `nero_data.py`, so adding or
removing a slot makes every prompt and manifest built from it stale and the header check goes red on files you did not
touch. Run all five, then run a forced rebuild of all five and confirm it changes no file.

**A slot id and a rig bone can share a name.** Five do: `thigh_near`, `thigh_far`, `shin_near`, `shin_far`,
`upper_arm_near`. An edit aimed at one by pattern hits whichever comes first in `nero_data.py` - that is how a slot
removal once deleted a rig bone and failed nothing. Edit by line, then run:

```
python3 NERO/tools/slot_rig_guard.py --check     # fails if the bones moved or the collision set changed
python3 NERO/tools/slot_rig_guard.py --record    # re-record deliberately, in its own commit
```

A legitimate rig change is re-recorded with the new hash and the reason, in its own commit. A guard that fires on a
legitimate change is worse than no guard, because it teaches everyone to skip it.

**A cuirass is one object that fills five slots at tier 1.** `CUIRASS_ABSORBS` names what it covers and
`CUIRASS_ABSORB_REASONS` says why each one is in the list. Absorbed slots get no tier-1 prompt, and the piece is
judged as one piece on the body at 171 px. They separate again at tiers 2 and 3.

Every prompt carries its own provenance beside it rather than inside it, and the frames carry a different stamp on
purpose. A stamped
prompt names the sha256 of its body and the hash of each file it was generated from, so a holder can tell a
hand-edited file from a rebuilt one and a current prompt from a stale one; `tools/prompt_header_check.py`
checks all of them. The frames name the family's rendered weapon block rather than the weapon model file,
because that is the thing a frame actually consumes: a comment added to the model changes no frame, and
re-stamping 640 files for a comment teaches everyone to ignore the number. The stamped groups name the model
file, which does fire on a comment - that is the cheap side of the trade, and the other side is 640 frame
prompts quietly telling the model a clause that was changed hours earlier.
