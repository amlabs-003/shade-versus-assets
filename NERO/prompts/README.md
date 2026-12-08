# NERO generation prompts

Every prompt still owed by the library, as files ready to feed straight to the image model. Nothing
here is art; `tools/build_prompts.py` writes all of it from `nero_data.py` and the manifests, so the
prompts cannot drift from the contracts they serve.

- `armor_components/<family>/<slot>.txt` - 28 slots per set, 5 sets, 140 files. One isolated piece per
  prompt, scaled and lit to composite into that set's showcase master without a relight.
- `forms/<form>.txt` - the 5 form previews, each asking for the assembled pose and the layer breakdown.
- `weapon_showcase/<family>_t<tier>.txt` - front-facing showcase pose per tier, 6 families, 18 files.
  SHADOW BLADE and TWIN FANGS are the other weapons lane's, so they are not written here.
- `effects/<effect>.txt` - 46 effect layers, each carrying its anchor, z-order, blend and frame count
  from `weapon_manifest.json`, drawn to composite over the weapon without hiding it.
- `frames/<family>/<ANIMATION>_f<NN>.txt` - one prompt per frame, 80 per family, for the four families
  with no art yet: Doom Axe, War Hammer, War Claws, Twinblade. 320 files.
- `compact/frames/<family>/<ANIMATION>_f<NN>.txt` - the same 320 frames under the 1,550-character limit,
  for an image surface whose composer cannot take the full prompt. Built from the full prompt files by
  `tools/build_prompts_compact.py`, which parses each frame's LIMB SPEC line instead of recomputing it,
  so the two cannot disagree; `tools/check_prompt_numbers.py` fails if one does.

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
