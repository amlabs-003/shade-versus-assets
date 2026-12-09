# soul_reaper master, draw at 35ca8910: gate PASS, NOT clean, and the drift measured

> Correction, added after the reference was measured against this draw: this master cleared the frame
> gate and the handedness check and it is not clean. Its barbs read 1.0 to 1.5 blade widths at the far
> end where the reference stands 0.33 to 0.55, and it carries four haft clusters where the block states
> five. See `../MASTER_READS.md`. The drift numbers below stand; they measure the body, and the barbs
> are on the weapon.

Draw: `NERO/raws/soul_reaper/MASTER/paste_35ca8910/01_raw_rgba.png`, 1600x1600 transparent PNG,
pasted from the prompt set at 35ca8910. First master of this family to clear the gate: barbs continuous
with the back edge, no comb, handedness on the declared side.

## Gate, measured here rather than taken from the lane's report

- `master_check`: PASS. Prompt set 560 full prompts, 0 mismatches. Frame 1600x1600, 13 components,
  figure 591390 px = 23.1 percent of the canvas, edge margins 88/137/20/47 px against an 8 px floor,
  3 specks under the 200 px second-object floor, whitened in the clean copy.
- `handedness_check`: PASS. Body axis x 787.4, blade glow x 1072 to 1286 (214 px wide, 4171 px of glow),
  reach left -284.6, right 498.6, blade on the right, which is the side the block declares. The side is
  stated in the prompt in frame terms, and this is the second independent draw to come back on the
  declared side without the check being loosened: the three older masters still read as they did.

## Drift, five marks a person placed

Marks: `35ca8910_manual_marks.json`. Read at 1:1 on two grid crops with a 10 px grid
(`35ca8910_read_up.png`, `35ca8910_read_down.png`; a gamma lift is applied to those two crops for
viewing only, so the black armour's edges can be seen, and every coordinate was placed on the unlifted
grid). Overlay: `35ca8910_manual_drift_overlay.png`. `manual_drift.py` decides; `character_drift.py` is
a convenience and is recorded beside it, not instead of it.

| ratio | baseline (war_hammer master) | e83924e5 attempt | this master | this vs baseline |
| --- | --- | --- | --- | --- |
| head_width | 0.134 | 0.149 (+11.2%) | 0.163 | +21.6% OUT |
| head_height (crown to shoulder) | 0.175 | 0.188 (+7.4%) | 0.211 | +20.6% OUT |
| waist_span | 0.189 | 0.158 (-16.4%) | 0.118 | -37.6% OUT |
| leg_length (waist to sole) | 0.578 | 0.594 (+2.8%) | 0.633 | +9.5% ok |

Body height 1505 px, crown to shoulder 318 px, jaw to crown 283 px (not compared), tolerance 12 percent
relative. Waist row y=600 at 648 to 826; the narrowest torso row in the band is also y=600, so unlike the
e83924e5 attempt the sash row and the narrowest row are the same row here and the ratio does not depend on
which one is marked.

Convenience instrument beside it, same frame: head width 0.114, head height 0.247, waist 0.100, leg 0.601.
It disagrees with the marks on the two head measures, which is expected because a silhouette mask cannot
tell hair from pauldron spikes. It agrees with the marks on the two that matter here: waist far under the
baseline, leg length slightly over.

## What this does and does not settle

Two draws now sit on the same side of the baseline on all four ratios: head wider, head taller, waist
narrower, legs slightly longer. That is the direction that would make the baseline the outlier.

They do not agree with each other on the size. The waist is 0.158 in one draw and 0.118 in the other, a
third apart, and the head height is 0.188 against 0.211, which is at the edge of the tolerance. Main's
rule needs the two clean draws to agree with each other before the baseline becomes the outlier, and on
the waist they do not agree yet.

Two things keep this from being a verdict, and they are held apart on purpose:

1. The e83924e5 draw failed the gate on detached barbs, so whether it counts as a clean draw for this test
   is a person's call, not this file's. This master is the first one that is clean by the gate.
2. Every mark here is placed by a person, and the baseline was measured on a different drawing, the
   war_hammer master. If the crown, shoulder or waist row conventions differ between that measurement and
   this one, the difference shows up as drift. The rows are the soft spot and are named in the marks file
   for that reason.

So: the waist difference repeats and the head measures repeat in direction, and the size of the waist
difference does not repeat. A third clean draw, measured the same way, is what separates the two
possibilities. Until then the baseline stands and this table stands beside it.

## Correction after the head was read at 3x, and the waist measured both ways

The skull is not drawn in this master. The head is hair from the crown to the collar, with no jaw, no
cheekbone and no face edge that is skull rather than hair, so the mark that was called a chin at (770,330)
is hair and shadow. Both head ratios are therefore hairstyle measures and are reported, never compared.
Main's ruling: dropped from the drift test, not redefined.

Waist, both columns, same row y=600: torso only 648 to 826, 179 px, 0.119 of body height; arms included 491
to 956, 466 px, 0.310. The arms are separate runs at that row in this pose, which is what makes a torso-only
column possible here at all.

That is the crux of the baseline comparison. In the war_hammer master the forearms cross in front of the
waist, so at the waist row y=500 the only run in the row is 348 to 507, which is the crossed arms and the
torso merged: the torso's own side edges are not visible anywhere in the waist band (y 460 to 520). The
baseline's 0.189 is therefore an arms-included measure and has no torso-only counterpart to compare with.
The gap between 0.198 and 0.119 is a difference of pose and of which thing was measured, not a difference
between two characters, and no tolerance makes those two columns comparable.
