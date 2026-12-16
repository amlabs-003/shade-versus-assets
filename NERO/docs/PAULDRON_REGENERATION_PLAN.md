# Plan: what a pauldron change would touch, if he changes it

Written 2026-12-16. **This is a plan and nothing has been done.** No source line below has been
edited, no generator has been run, and the 1,090 generated prompt files are untouched. The decision
belongs to him, with this size in front of him.

## The six source lines

The pauldron sentence is not written 1,104 times by hand. It lives in six places, and everything else
is generated from them.

| # | file | line | what it holds |
|---|---|---|---|
| 1 | `NERO/tools/armor_model.py` | 24-31 | `CHARACTER` — the character block the armour component generator stamps into every component prompt |
| 2 | `NERO/tools/character_model.py` | 32-40 | `IDENTITY` — "Character identity, fixed by the canonical reference: ...", used by the frame and showcase generators |
| 3 | `NERO/tools/character_model.py` | 54-58 | `LOCK` — "CHARACTER IDENTITY LOCK. It is the same character in every family and every row: ..." |
| 4 | `NERO/tools/lean_prompt.py` | 62-66 | the lean showcase character block, first form |
| 5 | `NERO/tools/lean_prompt.py` | 104-108 | the lean showcase character block, second form |
| 6 | `NERO/docs/character_block.md` | 43, and the two quoted blocks at 55 and 63 | the plain-language lock and the two quoted versions of it |

One more line is documentation rather than source: `NERO/docs/identity_lock_2026-12-10.md` line 29,
the status row that reads "four long spikes on each pauldron | count silhouette peaks on each
pauldron's outer edge | measurable, not built". It would be corrected in the same commit so the lock
table does not describe a rule that no longer exists.

The four tool lines are the authority. `character_model.py` exists precisely so "a change to the
character cannot reach one prompt and miss another".

## The generators, in the order they run

All run from the repo root.

| generator | writes | files |
|---|---|---|
| `python3 NERO/tools/build_prompts.py` | `NERO/prompts/armor_components/` (365), `NERO/prompts/frames/` (640), `NERO/prompts/forms/` (6), `NERO/prompts/weapon_showcase/` (18), effects | ~1,029 |
| `python3 NERO/tools/build_armor_tier_prompts.py` | `NERO/prompts/armor_tiers/` (15); supports `--check` | 15 |
| `python3 NERO/tools/build_void_spear_redraw_prompts.py` | `NERO/prompts/redraw/` (50) | 50 |
| `python3 NERO/tools/lean_prompt.py` | `NERO/prompts/weapon_showcase_lean/` (2) | 2 |
| `python3 NERO/tools/build_master_prompts.py` | `NERO/prompts/masters/` | not in the four-spike set |

Two mechanics matter before anyone runs these:

1. **`build_prompts.py` refuses to write from uncommitted source.** It calls
   `limb_spec.assert_source_committed()` and will not run unless the source it is reading is the
   committed one, or `--allow-uncommitted-source` is passed. So the order is: edit, commit the
   source, then generate.
2. **Every prompt has a `.stamp.json` sidecar** recording the hashes of the files it was built from
   (`built_from`). Regeneration rewrites the sidecars too, so a single commit carries roughly twice
   the file count: about 1,090 prompts and about 1,090 stamps.

## What the regeneration touches, and what it does not

**Touched:** the 1,090 generated prompt files and their stamps, in one commit.

**Not touched:** any draw (`NERO/raws/`), any manifest, any placed component
(`NERO/armor/shadow_hunter/t1/components`), any delivered frame, any preview, and the hand-written
body-sheet prompts in `NERO/prompts/forms/armor_set_full_figure_v0*.txt` — those are authored, not
generated, so a change to the guard there is a revision 8 written by hand, not a regeneration.

**Also not touched:** the six lines stay as they are until he answers, and nothing in this plan runs
before then.

## Checks that must pass after a regeneration

Each of these already exists in `NERO/tools/`:

- `build_armor_tier_prompts.py --check`
- `build_prompts_compact.py --check`
- `check_prompt_numbers.py`
- `armor_ladder_check.py`
- `armour_negative_check.py`
- `prompt_weight.py` (report-only, but it is how the prompt sizes are watched)

The library's header check and its manifest field audit are also expected clean, as they were on
Dec 11. A regeneration that fails any of these is a regeneration that stops and reports, not one that
patches around the check.

## The two paths, and what each costs

- **He names the family reference.** The pauldron becomes a smooth dome with a rim band, the palette
  becomes cold blue-silver, and both change together in the same six lines. That is one draw for the
  piece (candidate B) and one regeneration commit.
- **He names the identity reference.** The pauldron keeps swept points but loses the crest-and-four-
  lames wording, which no reference shows, and the palette stays the character's. That is one draw
  (candidate A) and the same one regeneration commit.

Either way the body sheet stops carrying the shoulder at all: the pauldron becomes its own component,
drawn alone on white, where a count can be seen.
