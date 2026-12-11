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

## Shadow Hunter tier 1: what it would take

Twenty slots make the tier once the cuirass absorbs five and the bodysuit is the shared base layer. Three of those are
not drawn at tier 1: `helmet` is absent on all fifteen sets, `cape` is a tier-3 piece in this family, and
`back_attachment` is not in the family's identity.

**Seven slots have no raw at all:** cuirass, glove_near, belt, skirt_front, skirt_back, hip_tasset_near, hip_tasset_far.

**Six have a raw that fails the 171 px judgement:** boot_near and boot_far (the pale cuff is the brightest mark on the
leg), forearm_guard_near (a sliver with no silhouette), shin_near and shin_far (the same cuff line at the top edge), and
thigh_far (value delta 10.8 and only 4 px of ink outside the body's silhouette).

**Two are re-derived, not drawn:** head_face and hair exist as side-view art in `NERO/base/body` already, so their
components are refitted from that art instead of redrawn. Two draws saved, and no new art.

**Passing as they are:** thigh_near and upper_arm_near.

So the tier costs **13 pieces of work**. In draws, since a piece that fails twice costs two: 13 if every one lands first
time, about 20 at one and a half draws per piece, 26 at the cap of two. Tonight's 14 first draws produced one usable
piece, but all fourteen were drawn in the wrong view, so that rate is not the rate going forward and it is not a rate
anyone should plan from. The view defect is fixed in the prompt now, and the first draw made in the right view is what
tells us the real rate.

## What the allowance records say

- Free weekly limit: 98 per cent used at close on 2026-12-10, at 100 per cent since, and it resets on **2026-12-16 at
  22:41 EET**. It is a weekly quota, so the reset is a full week's worth rather than a trickle.
- The size of that weekly quota is not recorded anywhere in the tree as a count. The only anchor is Muse's own
  accounting that an 8-second video render cost 2 to 3 percentage points of it, which makes a week roughly 33 to 50 such
  renders.
- **No image draw's token cost is recorded anywhere.** Until one draw is made and its cost read off Muse's own message,
  nobody can say how many of the 13 to 26 draws fit in a week. That is the number to capture on the first draw.
- Additional tokens: untouched, 852M left at 15 per cent used, which puts the pool at about 1.0B. His to spend.
