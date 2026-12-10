# The armour path, proved on one cut limb

Sample drawn 2026-12-11 01:16 EET. This is the piece the armour path was gated on: one armour piece,
drawn on a body that is cut at the elbow, to answer one question before five families are drawn at
three tiers each — does a component cut at a joint still read as armour worn on a limb.

The piece is `NERO/armor/shadow_hunter/t1/armor_shadow_hunter_t1_forearm_guard_near_cutlimb_v01.png`.
Its provenance is beside it in the `.fit.json`, and the exact prompt of all three draws is
`NERO/prompts/armor_samples/shadow_hunter_t1_forearm_guard_near_cutlimb_v01.txt`.

## Why this family, this tier, this piece

- **Shadow Hunter, tier 1**, because it is the plainest set of the five: no ornament, no fracture
  lines, no light of its own. A piece that reads here reads on the four richer sets.
- **The forearm guard**, because its joint is the elbow. The elbow is the hard case for a cut limb:
  a pauldron hides its cut behind the torso and a thigh guard hides its cut under the hip, and the
  forearm is the one component whose cut face is in open air with nothing behind it.

## What was drawn

One limb, elbow at the upper left, plated fist at the lower right, three-quarter, facing right. Above
the elbow there is nothing — no upper arm, no shoulder, no torso. At the cut the arm's own dark
wrapped under-layer shows as a flat oval face sitting just inside the leather rim, so the leather
stands proud of the limb and the opening is filled. The armour is a worn leather bracer in two strap
bands with blackened steel splints riveted along the outer side, tier 1: scuffed, no fracture lines,
no glow of its own, no gold. One key from the upper front, red rim on the near edge, violet on the far.

## The read, and the instrument it was made with

The read is the eye, at two scales, and it is named that way rather than dressed as a measure:

- **At full size:** the cut reads as a limb cut at the elbow, not as a hollow sleeve; the straps
  compress the leather and the splints throw a contact shadow onto the leather under them, so the
  piece sits on the body rather than lying on it; the light matches the set's convention.
- **At 128 px tall**, which is a normal enemy's size in this game, the bracer, the splints, the
  straps, the fist and the rim all still read. The fine ribbing on the leather turns into noise at
  that size; no shape is lost. The evidence is
  `NERO/armor/shadow_hunter/t1/armor_shadow_hunter_t1_forearm_guard_near_cutlimb_v01_sprite_scale.png`,
  which carries the piece at 128 px beside the same at 2x nearest-neighbour.

Two reservations are on the record rather than in a message only: the fist is heavy next to the
forearm, and the loose strap end reads as a small tail at 128 px. Both are prompt lines.

## It took three draws, and the two rejects are the useful part

- **v01** came back as an empty hollow cuff. The armour was right and there was no arm inside it, so
  it proved nothing about sitting on a body.
- **v02** put an angled dark ellipse in the opening, and at full size it still read as a sleeve with
  nothing in it, and the rendering had drifted photographic against the set's painted plate.
- **v03**, the delivered draw, is v02 edited with one instruction only: the arm visible inside the
  cut, filling the opening, the leather standing proud of it.

The mechanism, because it will come up again: the model will draw armour as an object on its own and
leave it hollow unless the limb inside is asked for explicitly, in the same sentence as the cut. A
negative ("not a hollow tube") on its own did not do it; the positive statement of what fills the
opening did.

## The key, stated plainly

The draw came back opaque on pure white at 1254x1254, not alpha-keyed at 1024x1024. A straight
white-distance key leaves the boundary antialiased white — measured on this file, all 4,574 partial
pixels are near-white — so a threshold key puts a halo on a dark background. That count is a pixel
count, not a verdict: the production key for this piece is the tree's matte pass, and until it runs
the sample is a draw to look at, not a component to composite.

## A defect in the component prompts this turned up

Every file under `NERO/prompts/armor_components/<family>/` opens "one isolated armor piece, drawn on
its own" and then, four paragraphs later, carries the character boilerplate "the whole figure from
the crown to the soles of both feet ... are inside the frame". On a component that sentence is wrong,
and it is the sentence that pulls a component draw back toward a full body. The component prompts are
generated, so the fix belongs in the generator and the files are rebuilt from it rather than edited.

## What this does and does not establish

It establishes that one armour piece reads as armour worn on a body cut at the elbow, at the size the
game draws it. It does not establish that the five families read at three tiers each, that the pieces
composite onto a gameplay sprite at the shared scale, or that the joint overlaps by the 24 px the
component contract asks for — those are separate checks and none of them has been run.
