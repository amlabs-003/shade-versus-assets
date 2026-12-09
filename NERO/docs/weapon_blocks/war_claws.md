# Weapon prompt block, War Claws

Written from `NERO/reference/weapons/w_war_claws.jpg`, which `NERO/reference/README.md` names as the
authority for construction, plate shapes, glow colour and ornament.

Status: draft for main's review. Not wired into `NERO/tools/nero_data.py` yet.

## The disagreement, and how it resolves

Corrected 2026-12-09 from the drawing lane's read: the claw end is a **pincer of two claws**, a long
sweeping upper claw and a shorter lower hook closing toward each other, plus a horn at the elbow end. That
is a silhouette difference, not a finish difference, so it is written into the construction, the ornament
list and the identity test rather than left to the word "claws", which would draw three straight spikes.

The manifest and the reference describe different objects. `NERO/tools/nero_data.py` has
`"hands": "two"`, `"construction": "matched pair of hand-mounted claw assemblies"`, `"grip": "no handle:
each assembly mounts to its hand and forearm, both hands move independently"`, and tier summaries that
count blades "per assembly" and "per hand". The reference shows **one** gauntlet: a single forearm shell
ending in a clawed hand, drawn on its own, with no second piece anywhere in the image.

Main's ruling, 2026-12-09: the reference wins. It is a single forearm gauntlet, and the manifest's pair
assumption changes to match the image.

So this block describes one assembly, worn on one arm. The far hand carries no claw assembly and is the
same black plated gauntlet the rest of the costume wears.

## What the reference shows, read off the image

- **One piece**, forearm and hand: a plated forearm shell of overlapping scale-like plates, tapering at
  the wrist and flaring into a clawed hand.
- **Horns**: two large swept horns rising from the elbow end of the shell, the taller one behind, both
  curving up and back to a fine point.
- **Claws**: a **pincer of two claws**, not a row of spikes: a long sweeping upper claw and a shorter lower
  hook closing toward it, both crystal, translucent, lit from within, tapering to points. They read as
  crystal, not as steel. The gauntlet carries one pincer, at the fingertip end.
- **Seams**: jagged branching glow lines running along the plates and around the knuckles, bright at the
  joins. They are the object's own light, not an aura.
- **Colour**: deep cobalt and near-black navy plate; cyan to teal glow in the seams and in the claw
  crystals. There is no gold, no red, no violet and no white metal rim anywhere on it.
- **Edge atmosphere**: painted ink or smoke wisps trail off the outer edge of the gauntlet. That is
  atmosphere in the reference plate, not part of the weapon: it does not go into a frame.
- No figure, no background, no ground shadow.

## The block

Construction:

> a single forearm gauntlet: a cobalt-blue plated forearm shell of overlapping scale plates, tapering at
> the wrist and flaring into a hand carrying a pincer of two claws, a long sweeping upper claw and a
> shorter lower hook closing toward each other, both crystal, translucent and lit from within; one large
> swept horn at the elbow end of the gauntlet; jagged branching glow seams running along the plates and
> around the knuckles

Colour and glow:

> The plate is deep cobalt and near-black navy, the glow cyan to teal, in the seams and inside the claw
> crystals. There is no gold, no red, no violet, no white metal rim, no smoke, no ink wisps, no aura, no
> background and no cast light. The only light the object carries is its own seams and the crystals.

Ornament vocabulary, allowed: overlapping scale plates on the forearm, a swept horn at the elbow, jagged
branching seams, a two-claw pincer (upper sweeping claw, lower hook), a flared wrist plate.

Ornament vocabulary, forbidden: gold fracture lines or gold etching, red edges, violet light, steel claws,
a row of three straight spikes in place of the pincer, a matching second gauntlet, a handle or haft of any
kind, chains.

Tier progression, on the `w_shadow_blade.jpg` model (same core construction, growing mass and detail,
restrained effect escalation):

- **tier 1**: the same gauntlet: cobalt plate, the two-claw pincer, one short elbow horn, a few
  unbranched seams.
- **tier 2**: fuller seam branching across the forearm and knuckles, a longer pincer, a taller elbow horn,
  a second smaller horn behind it.
- **tier 3**: dense seam network over the whole shell, the longest pincer, the elbow horn plus secondary
  spikes, and restrained teal motes at the claw tips with no aura.

The identity test for tier 1 is main's, not a detail count: a single forearm gauntlet carrying a two-claw
pincer with an elbow horn is the same weapon; a bare hand with claws is not, a row of straight spikes is
not, and neither is a pair.

## What has to change in the manifest, and in the generated prompt text

The reference ruling is not only a colour fix, so these lines have to move with it:

- `hands`: `"two"` becomes `"one"`. `construction` and `grip` are rewritten from the block above; the grip
  line must not say "two-handed" while also saying "no handle", which is what it says today.
- Choreography lines that assume a pair: IDLE "both claws visible", ATTACK_1 "rapid rake with one hand
  then the other", ATTACK_2 "crossing slash with distinct left and right paths", JUMP "both claws tucked
  to the chest", FALL "both claws pulled back", DEATH "claws splayed", VICTORY "both claws shown". Each
  becomes a single-arm action with the far hand free.
- Effects `war_claws_left_trail`, `war_claws_right_trail` and `war_claws_cross_slash` are pair-shaped.
  They need replacing, not renaming.
- The generated frame prompt emits `Grip: two-handed, no handle: ...` today, and its LIMB SPEC line says
  "hands a forearm apart on the haft" for a weapon with no haft at all. Both come from the same shared
  template, which assumes a hafted weapon. That template line is a second source of truth about the
  weapon and has to be derived from the block for a hand-mounted family, or removed.

## Why gold on the armour is not a contradiction

Gold fracture veins are the armour's identity in this set: they are what makes a NERO suit read as NERO.
They are not the weapon's language, and a weapon's language comes from its own reference. So the armour
block requires gold veins and this block forbids them on the weapon. That is two different objects with
two different rules, not one fact stated twice. The same paragraph belongs in the armour block so the
next person does not "fix" one of them.
