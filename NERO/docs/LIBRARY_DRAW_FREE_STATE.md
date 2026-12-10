# What needs an image token and what does not

Read on 2026-12-11 by walking the tree rather than by asking. It is written down because the next person will otherwise
rediscover it, or assume the effects are cheap.

## Needs a token

| what | why | count |
| --- | --- | --- |
| effects | `NERO/prompts/effects` holds 46 prompts and `NERO/effects` holds no PNGs at all. The only effect art in the tree is five ability effects under `NERO/ability/effects` | 46 |
| the five forms | every form is a full-body showcase draw. The base body, the hair and the head_face exist as side-view PNGs only, so there is no layer set to compose the advanced forms from | 5 |
| character animation rows | the 129 PNGs in `NERO/anim` are weapon and ability sheets; the character's own rows are prompts with no frames behind them | 13 rows per family |
| armour components | 355 of 365 rows in `NERO/manifests/component_state.json` are `no_raw`. The cuirass is at the head of the queue | 355 |

## No token

| what | how |
| --- | --- |
| ability previews | `build_previews.py` composes strips from the ability anim sheets and the ability effect PNGs, both of which exist |
| skill tree previews | 79 PNGs and an icon set in the tree; `build_skill_tree.py` lays them out |
| the assembled side figure | `assemble_side_preview.py` composes the base body, the identity layers and every fitted component for one family and tier. Nothing drawn |
| documents, manifests, prompt sets | everything in `NERO/docs`, `NERO/manifests` and `NERO/prompts` |

## The assembled side figure

```
python3 NERO/tools/assemble_side_preview.py --family shadow_hunter --tier 1
```

One call writes three files, so nobody has to argue about which one was looked at: the 1024 inspection render, the
figure at 171 px exactly as it ships, and the same sprite enlarged with nearest-neighbour. It prints every layer it
composited, in order, with the file it came from - a preview that does not say what went into it is a picture, not
evidence.

Layer order is declared in `SLOT_Z`, not inferred from a filename sort, because a preview that stacks in glob order
lies about depth. A fitted component of the same name as a base identity layer wins and the base layer is not
composited twice.

Today it assembles Shadow Hunter tier 1 from the body plus ten fitted components, with no chest, because the cuirass
does not exist yet.

## Not free, though it looks it

Mirroring a near piece into its far slot is a transform, and main's ruling is no. A mirror claims the piece is
symmetric and that the far limb's pose is the mirror of the near one's; the pose spec gives the far leg its own numbers,
so the claim is false before anyone checks it. It is the same mistake in miniature as the far arm slots: something that
looks like it saves a draw and quietly puts a wrong asset in the tree. A far slot that ever reads gets its own draw.

## The draw queue

1. `shadow_hunter` / `cuirass` / tier 1 - prompt `NERO/prompts/armor_components/shadow_hunter/cuirass_t1.txt`. One worn
   object filling the chest, the throat, the near shoulder, the far shoulder and the scarf; gameplay side view; judged as
   one piece at 171 px on the assembled side preview.
2. `shadow_hunter` / the rest of tier 1, in the order of `NERO/docs/REDRAW_LIST_shadow_hunter_t1.md`.
3. Shadow Hunter tiers 2 and 3, then the other four families.

The first token that exists goes to the cuirass, so that it is not spent on deciding what to spend it on.
