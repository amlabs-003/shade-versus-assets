# What each master actually is

One line per master, and the line says what it passed and what it did not. A frame gate is a set of
mechanical checks: alpha, framing, specks, prompt-set agreement, handedness against the declared side. It
does not judge whether the drawing matches the reference. "Cleared the gate" and "clean" are different
claims and this file never lets one stand in for the other.

From 2026-12-09, a commit that records a master says in its title which of the two it is: "gate only" or
"clean".

Two ids per entry, never one. The **prompt commit** is the text that was drawn; the **draw commit** is the commit that added the raw and the read. They are different commits and a reader needs both. A raw directory is named for the prompt commit (`paste_<prompt commit>/`), which is a convention, not an identity: the drawing is the commit, not the directory.

## A master is never accepted on an eye read of a feature that can be measured

Ruled 2026-12-09, twice in one day, both times by the person who was sure. The reference's barbs were called
short and measured at a third to a half of a blade width: the impression was wrong and the measurement was
right. Then this master's barbs were called in proportion and measured at 1.5 to 2.1 blade widths: the
impression was wrong again and the measurement was right.

So the acceptance rule: if a feature has a number, the acceptance waits for the number, and the crop is taken
before the verdict rather than after it. An acceptance made on an eye read is not an acceptance, it is a
guess with a signature on it.

The line that matters more than either the pass or the fail: the acceptance was withdrawn, not argued with,
and the crop that withdrew it is in the same directory as the master.

## The drift test: two ratios, advisory, and why the other two went

Ruled 2026-12-09, after the head was read at 3x and 4x on the war_hammer master and both soul_reaper
masters. The skull is not drawn in any of them: the head is hair from the crown to the collar, with no jaw
line, no cheekbone and no face edge that is skull rather than hair. A mark up there measures a hairstyle,
and a hairstyle difference between the baseline drawing and a new draw is not drift. The two head ratios,
head_width and head_height, are dropped from the drift test, not redefined. The hair silhouette is a style
measure if anyone ever wants one, and it never becomes a tolerance.

Then, later the same day, the body-ratio drift test was retired altogether: waist_span and leg_length
stop being compared to anything. Three artifacts in one morning, none of them a drifted drawing, made
the instrument the problem rather than its calibration. `manual_drift.py` is a measurement report now,
with no verdict, and the baseline keeps its numbers as description only. The rule that replaced it is in
`../MASTER_METHOD.md`: a check compares the drawing to the reference image, never to a ratio carried
over from another drawing.

## Torso-only waist, and why the baseline cannot supply it yet

Measured on 2026-12-09 with the arms included and, where the pose allows, torso only:

| drawing | waist row | torso only | arms included | body height |
| --- | --- | --- | --- | --- |
| war_hammer master | y=500 | UNMEASURED | 160 px, 0.198 | 806 px |
| soul_reaper paste_35ca8910 | y=600 | 179 px, 0.119 | 466 px, 0.310 | 1505 px |
| soul_reaper paste_e83924e5 | y=660 | 239 px, 0.158 | UNMEASURED | 1513 px |

In the war_hammer pose the forearms cross in front of the waist, so every row in the waist band (y 460 to
520) carries the crossed arms and the torso as one run: the torso's own side edges are not visible, and no
torso-only number exists for the baseline drawing. In the two soul_reaper draws the arms hang clear and the
torso is its own run. The recorded baseline ratio of 0.189 is therefore an arms-included measure. The gap
between it and 0.119 is mostly a difference of pose and of what was measured, and comparing the two columns
is what produced a 37 percent "drift" that is not drift. For e83924e5 the arms-included span is unusable
because the weapon and chains are in the same row, which is why that cell is UNMEASURED rather than a number.

What settles it: a baseline drawing whose waist is unobstructed, or an agreed convention that measures the
torso between its own side edges at a row where they are visible. Until one of those exists the waist
comparison is between unlike things and this file says so.

## soul_reaper

**`NERO/raws/soul_reaper/MASTER/paste_35ca8910/01_raw_rgba.png`, draw commit 018086e2, prompt commit
35ca8910. Gate only, not clean.**

- Passed: frame gate (1600x1600, 13 components, figure 23.1 percent of canvas, edge margins 88/137/20/47 px,
  3 specks under the 200 px floor), prompt set, handedness on the declared side (body axis x 787.4, blade
  glow x 1072-1286, blade right).
- Not clean on the barbs: they read 1.0 to 1.5 blade widths at the far end of the blade, where the
  reference stands 0.33 to 0.55, and they bunch toward the tip instead of running the whole back edge with
  the longest near the root. That is a streamer, not a barb.
- Not clean on the cluster count: four spiked star clusters on the haft where the block states five.
- Why the title of 9dfba5b2 says "first clean": that title was wrong when it was written, before the
  barbs and the clusters were measured against the reference. It is left in the history rather than
  rewritten, and this file is the correction.

**`NERO/raws/soul_reaper/MASTER/paste_9b21ea3a/01_raw_rgba.png`, draw commit 5fa9dbd8, prompt commit
9b21ea3a. GATE ONLY, NOT CLEAN. Acceptance withdrawn.**

> The acceptance was made on an eye read of the barbs and withdrawn when the back-edge crop was measured.
> The file stays as the best draw of this family so far, nothing is reverted, and the deviation list now
> carries the barbs as well as the clusters.

- Passed: frame gate (1600x1600, edge margins 9/117/26/34 px, and the left margin of 9 px is one pixel above
  the 8 px floor, so this master sits at the edge of the framing rule rather than comfortably inside it),
  prompt set, handedness (body axis x 730.3, blade glow x 1113 to 1356, 243 px wide, blade on the right).
- Barbs, MEASURED and NOT in proportion. Read on a tight 2x crop of the back edge with the crown and its
  long spike excluded, x 1220 to 1480, tips and roots named, blade width taken from the back-edge notch to
  the red cutting edge at the same station, precision about 5 px. Crop:
  `weapon_blocks/9b21ea3a_backedge_measured.png`.

  | barb | tip | root | length | blade width at the station | ratio |
  | --- | --- | --- | --- | --- | --- |
  | A | (1287,188) | (1258,330) | 145 px | about 95 px | 1.5 |
  | B | (1347,228) | (1330,420) | 193 px | about 100 px | 1.9 |
  | C | (1420,300) | (1400,500) | 202 px | about 95 px | 2.1 |

  The reference stands at 0.33 to 0.55 of a blade width. These are streamers, the same defect as the
  aa39a3be draw, on the first master drawn from the prompt that deleted "long" and stated the proportion at
  the front. So the deletion did not fix it on this draw either.
- Clusters: four on the haft where the block states five. Recorded as the known deviation on an accepted
  master, not a defect to fix.

**Hair, and what the prompt actually says.** The prompt does describe the hair, twice, in the character
identity: "spiky black hair with a violet underlayer along the fringe and the outer spikes, reading as spikes
in silhouette and never as a smooth cap", with "the face in deep shadow under the fringe". The canonical
reference at `NERO/reference/character/canonical_base_form.png` shows exactly that: spiky black hair with a
violet underlayer, spikes in silhouette, a violet fringe over a shadowed face, the hair reaching about the
collar. It is not long flowing hair past the shoulders. The drawing matches the description: a spiky crown
with a violet fringe over the face. So this is not a prompt failure of the described-wrong kind.

What the prompt never states is the hair's LENGTH, and the drawing's spikes radiate further out than the
canonical's, which is the part the prompt leaves open. That is a style note, not a tolerance: the frame stage
has to pin the hair's length and fringe reach, because nothing in the prompt does.

The drawing also carries a metal brow plate across the forehead. Neither the prompt nor the canonical
reference has one, so it is an ornament the model added on its own. It is small, it does not touch the
silhouette rules, and it is recorded here rather than treated as a defect.

**`NERO/raws/soul_reaper/MASTER/paste_aa39a3be/01_raw_rgba.png`, draw commit 5ef9dd0d, prompt commit
aa39a3be. Gate only, not clean.**

- Passed: frame gate (1600x1600, edge margins 237/69/22/26 px, clear of the 8 px floor), prompt set,
  handedness (body axis x 758.4, blade glow x 1117 to 1438, 321 px wide, blade on the right).
- Not clean on the barbs: they are streamers, 90 to 120 px above the back edge on a blade about 110 px wide
  at the same stations, so 0.8 to 1.1 blade widths where the reference stands 0.33 to 0.55. That prompt
  carried "long" at the front and "none longer than the blade's width at the station it grows from" three
  clauses later, and the cap did not hold: the drawing came back above the cap the prompt itself stated.
  This is the controlled case for the removal rule.
- Not clean on the cluster count: four haft clusters where the block states five.
- Measurement note: the automatic top-edge profile could not measure these barbs. The streamers are the
  topmost ink for most columns, so a median-detrended back edge follows them and reports zero protrusion.
  The numbers above are read off the 1:1 crop by eye with the grid, tips and roots named, precision about
  5 px. An instrument that reports 0.0 protrusion on a drawing full of streamers is a failed instrument,
  and this is the record of it failing.

**`NERO/raws/soul_reaper/MASTER/paste_e83924e5/01_raw_rgba.png`. Neither gate nor clean.** Failed the
frame gate on detached barbs; the four body ratios are recorded in
`weapon_blocks/ATTEMPT_RESULT_soul_reaper_e83924e5.md` and are usable as a drift measurement because the
barbs are on the weapon, not the body.

**`NERO/weapons/soul_reaper/master_soul_reaper_blocktest2.png`, `..._blocktest3.png`,
`..._pair_attach.png`. Older masters, mirrored.** The blade is on the wrong side of the declared one in all
three. They stay on disk as history and are named in every handedness run so nobody mistakes them for
current.

## Others

No other family has a master recorded here yet. `NERO/weapons/war_hammer/master_war_hammer.png` is the
baseline drawing the four drift ratios were taken from; it is a master, not a baseline measurement, and the
drift ratios taken off it are being re-measured by hand because the original measurement was made by a
different hand with conventions nobody has checked.

## Region read: soul_reaper master, prompt commit 9b21ea3a, draw commit 5fa9dbd8

Raw: `NERO/raws/soul_reaper/MASTER/paste_9b21ea3a/01_raw.png`.

**Gate only, not clean. Acceptance withdrawn 2026-12-09 13:08.**

Main accepted this draw at 13:04 on the strength of a read that said the barbs were in proportion, then withdrew the acceptance at 13:08 after foundation measured the masked back-edge crop: the barbs are 1.5, 1.9 and 2.1 blade widths at three stations, against 0.33 to 0.55 in the reference. They are streamers, the same defect as the draw before it.

The error was mine, in item 2 below. I wrote "a third to a half of the blade's width" because that is what the prompt says, not because I had measured anything, and I called it "in proportion" from a 2x crop where the barbs read as stout. Main's eye agreed with mine and was wrong the same way. A proportion is a number or it is nothing: crop, measure the tip and root of each barb, measure the blade width at that station, and only then say whether it matches. I tried to reproduce the measure afterwards with a quick script and it was unusable (the mask bled into the blade's own thin crescent and returned blade widths of 0 and 1 px), so foundation's numbers stand and mine do not exist.

What the draw still did, and why it stays as the best soul_reaper master we have: handedness on the declared side for the fourth draw running, the flash as a highlight rather than a hub, the ribbon showing in every gap between the clusters, the barbs continuous with the back edge rather than detached, and everything else in the read below.

Gate PASS, handedness PASS (blade right, block declares right). Drawn past a blockread STOP on main's explicit authority; the stop was a false positive, recorded in the provenance file.

1. **Blade.** One component, deep curve to a fine point, black with red veining and a red cutting edge along the inner curve. Agrees.
2. **Spine.** **Wrong as first written, corrected here.** The first version of this line said the barbs were in proportion at a third to a half of a blade width. Measured afterwards on the masked crop they are 1.5, 1.9 and 2.1 blade widths: long thin curved spikes standing clear of a narrow blade. What is right about the region is the class and the continuity: sparse, unevenly spaced, varying length, longest near the root, bare stretches between, every one continuous with the back edge, and the flash a highlight on the blade rather than a hub with needles round it. The proportion is the failure.
3. **Crown / socket.** Four-pointed red star core, long spike up and away, short spikes round the core, two crescents both on the left of the socket. Agrees.
4. **Haft.** **Known deviation: four spiked star clusters, not five.** One just below the lower hand, two at mid-haft, one at the butt with the tapering ferrule below it; nothing between the upper hand and the socket. Ribbons run in every gap between them, so the ribbon clause landed where the count did not. Recorded rather than drawn again, per main's ruling.
5. **Ferrule.** Tapering point below the lowest cluster. Agrees.
6. **Chains.** Strands hanging from the head with rings and four-pointed star pendants. Agrees.
7. **Charms.** Star pendants only, no dagger, no cross. Agrees.
8. **Ribbons.** Wound at the socket, hanging in torn ends, running between the clusters down the haft. Agrees.
9. **Glow.** Red cores on the clusters and the crown, red edge along the inner curve. Agrees.

## Region read: soul_reaper master attempt, prompt commit bbddc888, draw commit 12c68062

Raw: `NERO/raws/soul_reaper/MASTER/paste_bbddc888/01_raw.png`. Gate PASS, handedness PASS. **Not accepted. Structure landed, proportion did not.** The positive-form spine was written to fix one defect and it fixed that defect and nothing else; the two halves are kept separate here so a reader can see which half of the sentence did which half of the work.

1. **Blade.** A solid crescent of black metal with red veining and a bright red cutting edge along the inner curve; the outer edge runs unbroken from socket to tip. **Agrees**, and this is what the rewrite was for: two draws before it, the back edge dissolved into detached streamers with the flash acting as a hub.
2. **Spine, structure.** A fringe stands along the outer edge with bare blade showing between the teeth, longest near the root, shorter toward the tip, every one continuous with the edge, nothing detached, the flash a highlight on the blade surface. **Agrees.**
3. **Spine, proportion and density.** **Fails.** Measured on a 1:1 gridded crop, crown excluded, tooth tip and root per station, blade width read at the same station from the back edge to the leftmost red cutting edge: y550 81/60 = 1.35, y650 58/81 = 0.72, y750 41/83 = 0.49, y850 25/136 = 0.18, y950 15/116 = 0.13, y1050 14/94 = 0.15, y1150 16/79 = 0.20. Median tooth height between y700 and y1000 is 13 px over 184 teeth. The target is a third to a half of the blade width; the drawing runs over it near the root and collapses to a fine saw at a seventh of the blade width along the lower two thirds. The reference has a sparse fringe, not 184 teeth. The withdrawn master measured 1.5, 1.9 and 2.1 at three stations, so the direction changed and the target is still missed from the other side.
4. **Crown / socket.** Four-pointed red star core, one long thin spike up and away, short spikes round the core, two crescent counter-blades both on the left of the socket. Agrees.
5. **Haft.** Four spiked star clusters with glowing red cores, counted on the 2x haft crop: one at the head end under the upper hand, two at mid-haft, one at the butt. The block asks for five. Same deviation as the two draws before it. Count is a visual count on the crop, not a measurement.
6. **Ferrule.** Tapering point below the lowest cluster. Agrees.
7. **Chains.** Four strands hanging with rings and four-pointed star pendants; the block asks for five. Counted visually on the chain crop. Recorded as a deviation.
8. **Charms.** Star pendants only, no dagger, no cross. Agrees.
9. **Ribbons.** Wound at the socket, torn ends hanging, a ribbon running between the clusters. Agrees.
10. **Glow.** Red cores on the clusters and the crown, red edge along the inner curve. Agrees.

What the draw is good for: it is the first draw where the blade's outline is whole and the fringe is part of the blade, so it is the better of the two soul_reaper masters on structure. What it is not: the proportion, the density, the fifth cluster and the fifth chain.

## Region read: soul_reaper master attempt, prompt commit f560e3d2, draw commit = the commit that adds `NERO/raws/soul_reaper/MASTER/paste_f560e3d2/` (see `git log -- NERO/raws/soul_reaper/MASTER/paste_f560e3d2`)

Raw: `NERO/raws/soul_reaper/MASTER/paste_f560e3d2/01_raw.png`, 1600x1600 as served. Composer read back identical at 11254 characters before the one send. Gate PASS, margins 88/134/32/26 px, 3 components, one 33 px speck at [299,913,306,920] whitened in the clean copy. Handedness tool REFUSED: the widest lit-edge component is 186 px wide against a 200 px floor, so the tool cannot read a side on this draw; by the same reaches the blade is right of the body axis (axis x 807, glow x 1096-1341, right reach 534 against left 289). The floor is a horizontal-width test and this draw's edge band is 137 px wide and 634 px tall, so the refusal is the floor, not the drawing. Not retuned.

1. **Blade.** Solid crescent of black metal with red veining and a bright red cutting edge along the inner curve, outer edge unbroken from socket to tip, no streamers, no hub, no detached part. **Agrees.** Third draw in a row where the crescent holds.
2. **Teeth, count.** **Five, and five is the reference's count.** Measured on the blade's own contour: tips at (1375,408), (1414,478), (1441,553), (1461,673), (1462,798), with four deep notches between them and bare edge on both sides of the run. No serration, no comb, no small repeated teeth.
3. **Teeth, positions and heights.** Full numbers in `teeth_read.json`. Positions as a fraction of the edge from the socket: **0.15, 0.24, 0.36, 0.48, 0.59**. Heights as a fraction of the blade width at each station: **0.34, 0.20, 0.28, 0.23, 0.19**. The edge is smooth from 0.59 to the tip, so the last 41 percent carries no teeth.
   Against the reference: positions 0.06, 0.39, 0.49, 0.56, 0.73, two of them about half a blade width and three about a tenth, last quarter smooth.
   So the count agrees and the distribution does not. The five teeth here are one evenly spaced row of five similar hooks, each between a fifth and a third of the blade width, sitting in the first 59 percent of the edge. The reference is two long teeth among three short ones, unevenly spaced, out to 0.73. **Fails on distribution, not on count.**
4. **Tooth shape.** Each tooth is a hook curving backward along the edge rather than a spike standing off it. That shape is why the protrusion measures small against the blade width while the teeth read large at a glance; the measure above is the protrusion, and it is the one comparable to the reference's.
5. **Crown / socket.** Four-pointed red star core at the blade root, one very long thin spike sweeping up and away, short spikes round the core, two crescent counter-blades left of the socket, one large hook below and one smaller above. **Agrees.**
6. **Haft.** Plain black shaft with crimson ribbon wrapped along it. **No spiked star clusters anywhere on it**: the cluster count on this draw is zero, against the block's five. The large crescent counter-blade that the block puts at the socket appears instead at the butt end as a hook opening down and right. The ferrule is that crescent, not a tapering point below the lowest cluster.
7. **Chains.** Hanging from the socket and from strands along the haft, not from the crown. Nine star pendants counted across three gridded crops; each is a four-pointed spiked star in red and black with a ring link above and one long tapering spike below. Pendant shape **agrees**; the arrangement does not, and the pendant count is a visual count on crops, not a measurement.
8. **Charms.** Star pendants only, no dagger, no cross. **Agrees.**
9. **Ribbons.** Crimson, torn, wrapped at the socket and along the haft, torn ends hanging. **Agrees.**
10. **Glow.** Red cores, red edge along the inner curve, no second colour on the weapon. **Agrees.**

What this draw is: the first soul_reaper master with the reference's count of teeth on the outer edge, and the first with the teeth in a row of one size. What it is not: the reference's distribution of two long among three short, the haft's clusters, or the chains' arrangement.

### Deviation list for f560e3d2 against the corrected block (reference corrections of 3d2e54fe)

The draw was made from f560e3d2, which predates these corrections, so it is judged here against the corrected block rather than against the one it was written to. Each line: what the reference now says, what this draw has.

| feature | corrected block (3d2e54fe) | f560e3d2 draw | state |
| --- | --- | --- | --- |
| teeth count | five along the whole edge and no others | five | agrees |
| teeth positions | 0.06, 0.39, 0.49, 0.56, 0.73 of the edge from the socket | 0.15, 0.24, 0.36, 0.48, 0.59 | deviation: one even row in the first 60 percent, no long bare run near the socket, nothing as far as 0.73 |
| teeth heights | three about a tenth of the blade width, two a third to a half | 0.34, 0.20, 0.28, 0.23, 0.19 | deviation: five of one size, none small, none at a half |
| smooth run | last quarter of the edge bare | bare from 0.59 to the tip | deviation in degree only, longer than the reference |
| haft clusters | five, the first at the socket inside the collar spikes, four clear below, tightening toward the butt | none on the haft at all | deviation: absent, not short |
| chain strands | five, cascading at five depths, one of them ending in a point with two small star ornaments and no pendant | chains hang from the socket and along the haft, nine star pendants counted on crops, no point-ended strand seen | deviation on count, on placement and on the point-ended strand |
| ferrule | the lowest cluster, spiked star with a red core and a tapering point below it | the haft ends in a large crescent hook at the butt | deviation: no cluster, no ferrule |
| counter-blades | one large hook below the socket and one smaller above it, both left | both present and correct, plus a third large crescent at the butt end | agrees at the socket, extra feature at the butt |
| blade | unbroken crescent, red cutting edge on the inner curve | agrees | agrees |
| crown | four-pointed star core, one long thin spike up and away, short spikes round it | agrees | agrees |
| charms, ribbons, glow | star pendants only, torn crimson ribbons, red glow | agrees | agrees |
| frame | whole figure and whole weapon inside the frame with margin | 1600x1600, margins 88/134/32/26 | agrees, square this draw |

What the twelve draws come to, on the record rather than as a verdict: each attempt satisfied a different subset of a prompt that grew to 11762 characters, and this one traded the haft for the teeth. That is a prompt at capacity. The next family's prompt is expected to be much shorter, and the measure of it is whether it converges in one or two draws rather than twelve.

## Accepted master: soul_reaper, draw c6704d9d, prompt commit f560e3d2

**Accepted by main 2026-12-09 13:24. Gate only, not clean.** The acceptance is for the weapon's identity, which
this draw has and no earlier one did: a solid crescent whose outer edge runs unbroken from socket to tip, with
five teeth standing on that edge and no serration. Drawing on this family stops here.

Raw: `NERO/raws/soul_reaper/MASTER/paste_f560e3d2/01_raw.png`. Gate PASS, margins 88/134/32/26 px, 3
components, one 33 px speck at [299,913,306,920] whitened in the clean copy. Handedness PASS, blade right,
which is the declared side.

The deviations, in full and not as a summary:

1. **Teeth, distribution.** Five teeth, which is the reference's count, and the count is not the deviation.
   Positions 0.15, 0.24, 0.36, 0.48 and 0.59 of the edge, against the reference's 0.06, 0.39, 0.49, 0.56 and
   0.73. Heights 0.34, 0.20, 0.28, 0.23 and 0.19 of the blade width at each station, against a reference of two
   about half a blade width and three about a tenth. So this is one evenly spaced row of five similar backward
   hooks sitting in the first 59 percent of the edge, where the reference is two long teeth among three short
   ones, unevenly spaced, out to 0.73 with the last quarter of the edge smooth.
2. **Haft clusters: none.** Zero spiked star clusters anywhere on the haft, against the block's five. The haft
   is a plain black shaft with crimson ribbon wrapped along it.
3. **Counter-blade crescent at the butt, not at the socket.** The large crescent that the block puts left of the
   socket appears at the butt end as a hook opening down and right. The ferrule is that crescent, not a
   tapering point below the lowest cluster.
4. **Chains hang from the socket and from strands along the haft, not from the crown.** Pendant shape agrees:
   a four-pointed spiked star with a ring link above and one long tapering spike below.
5. **Nine star pendants**, against the block's five strands, four of which end in a pendant and one in a point.
   The pendant count is a visual count on gridded crops, not a measurement.

In one line, because it is the shape of the whole failure: **the star motif migrated from the shaft onto the
chains.** The haft lost its five clusters and the chains gained nine pendants, so the weapon still reads as
starred, just in the wrong place. That is what a full prompt does: it keeps the motif and moves it.

### Handedness on this draw: the floor was wrong, the drawing was not

The tool refused this master before acceptance: the widest lit-edge component is 137 px wide against a 200 px
floor. The band is 137 px wide and 634 px tall, and the reaches were unambiguous (axis x 807, glow x
1204-1341, left reach -397, right reach 534, blade right of the axis). A width floor is a horizontal test, so
it refuses any blade held vertically, and the fix is not a retune of the number: the floor now reads the
band's extent along its own long axis (`MIN_BLADE_EXTENT`, 200 px along either axis), and the tool records
which axis it used. Checked against the same run before the change: soul_reaper's verdict went from REFUSED to
PASS, every older master still measures on the right and none of them was rebuilt, and doom_axe was already
UNTESTABLE for the same reason before the change, so nothing was retro-failed and nothing was tuned to pass.

## Region read: void_spear master, prompt commit 83a47fd9, draw commit 030a8ef2

Raw: `NERO/raws/void_spear/MASTER/paste_lean2_83a47fd9/01_raw.png`, 1600x1600. Prompt 3148 characters, sha1
`68e02613`; composer checked in the page against the file before the single send. Gate PASS, margins
511/474/13/13 px, five components, figure 15.7 percent of the canvas. Handedness is not testable: this family
declares no side. **Accepted by main on 2026-12-09 13:39, with the two deviations below recorded rather than
redrawn.**

1. **Blade.** A long narrow closed spire, pale lavender-pink, with a long diamond-shaped window down its centre
   filled with glowing red-pink lightning cracks. The edges are mostly smooth with a few small nicks of uneven
   size and spacing and no repeating notch. Agrees.
2. **Blade height.** Measured, not a lower bound: the blade runs from y 14 to y 526, **512 px**. The figure runs
   from the crown at y 283 to the soles at y 1586, **1303 px**, so the blade is **0.39 of the figure's height**.
   The spear runs from y 13 to the ferrule at y 1542, **1529 px**, so the blade is **0.33 of the spear's
   height**. **Deviation:** the prompt and the reference both state about a quarter, and this is a third. This
   is the first void_spear draw whose tip sat inside the frame with margin, so it is the first honest number
   for the feature; the three earlier draws clipped the tip and could only give lower bounds.
3. **Flares.** Two short pointed flares where the blade meets the collar, one each side. Agrees.
4. **Collar.** Dark violet openwork filigree of swirling vine-like curls with a glowing pink-red keyhole core at
   its centre, and one curved claw hook at each side. Agrees.
5. **Ravens.** Two, perched on the collar one each side, facing inward with their wings raised and spread,
   purple-black with a violet sheen. Agrees.
6. **Haft.** Thin straight mauve haft, capped at the top where it meets the collar, held in both gloved hands
   at spaced positions. Agrees.
7. **Vine.** A thorned vine wrapped the length of the haft, thorns visible down its run. Agrees.
8. **Blooms.** Purple lotus blooms on the vine. **Deviation:** two counted, at (740,965) and (700,1085), against
   five spread down the vine in the reference. The lean prompt left both the count and the placement free, so
   the count is what went. The flame coil covers the lower third of the vine, so a third bloom could be behind
   it, but two are what the drawing shows.
9. **Flame coil.** Violet-pink flame coiling low round the haft, bright magenta at its core. Agrees.
10. **Ferrule.** Small spiked ferrule at the butt, a short spiked star with a point below it. Agrees.
11. **Frame.** Whole figure and whole weapon inside the frame: subject box x 511-1125, y 13-1586, so 511 and 474
    px clear at the sides and 13 px clear at the top and bottom. The prompt asked for 40 px on every side and
    got 13 vertically, which is the pose setting the frame rather than the clause; see the comparison doc.
12. **Character.** Bare head with the face in shadow, spiky black hair with a violet underlayer, cap plate and
    layered pauldrons with four long spikes, matte black plate with thin gold fracture lines, plated gauntlets,
    high collar with red near and violet far lining, torn skirt, red near and violet far rim light. Agrees.

Two deviations, both recorded above and neither redrawn: the blade's fraction (0.33 of the spear against about
a quarter) and the bloom count (two against five).

## Accepted master: void_spear, draw paste_lean2_83a47fd9, prompt commit 83a47fd9

**Accepted by main 2026-12-09 13:39. Gate only, not clean.** Gate PASS, white ground, and eleven of the
thirteen block points agree: the closed spire blade, the diamond window with its lightning cracks, the collar's
keyhole core, both claw hooks, two ravens facing inward with wings raised, the mauve haft, the thorned vine,
the flame coil and the spiked ferrule. This is the first void_spear master and it came from the lean prompt on
its second draw, against soul_reaper's twelve.

The deviations, both named:

1. **Blade fraction 0.33 of the spear's height, against the reference's 0.25.** This is the first blade
   measurement on this weapon that means anything, because the tip is inside the frame with margin for the
   first time: the two comparison draws both had clipped tips, and the reference sheet is itself clipped at
   the top. It is a measurement of a whole blade against a lower bound, so the direction is reliable and the
   size of the gap is not.
   Note on denominators: the lane's read of the same draw gives 0.39 of the figure's height. Blade over spear
   and blade over figure are different measures and neither is the other; the block's spec is a fraction of
   the spear, so 0.33 is the number that compares to it.
2. **Two lotus blooms, against the reference's five.** The lean prompt left the bloom count and its placement
   free on purpose. The drawing kept two. That is the fit rule with a cost attached, and it is written up in
   `MASTER_METHOD.md`.

Margins on this draw, recorded because they are the evidence for the margin finding in the method: 13 px on
the vertical axis against 40 asked, and 511 and 474 px horizontally. The 40 px clause stopped the clipping
that killed the two comparison draws, and the pose set the vertical margin, not the number in the clause.

## Region read: war_claws draw, prompt commit 4267db42, draw commit = the commit that adds `NERO/raws/war_claws/MASTER/paste_lean_4267db42/` (see `git log -- NERO/raws/war_claws/MASTER/paste_lean_4267db42`)

Raw: `NERO/raws/war_claws/MASTER/paste_lean_4267db42/01_raw.png`, served 1600x1600 webp, 258960 bytes, from
`gallery/image_20261209_134345.webp`. Prompt 3017 characters, sha1 `7d91098f`; flattened 3010 characters, sha1
`22674f2e`, and the composer text hashed inside the page at `22674f2e30ed43514991065b38e0787296951b3c` before
the single send. One send, on a fresh page load. **This raw cannot be a master: the frame gate fails.** Gate
margins 415 left, 368 right, 1 top, 0 bottom against the 8 px floor; one component, figure 657776 px, 25.7
percent of the canvas.

1. **Shell.** An armoured forearm gauntlet running from the elbow end to a closed knuckled fist, dark navy-black
   plate with a cobalt-blue scale texture, the scales reading as surface colour and not as glow. Agrees.
2. **Seam.** One long angular hexagonal outline of glowing cyan runs down the length of the shell, joined by thin
   branching cracks that fork off it. Measured, the seam runs y 526 to y 959, 434 px. Agrees.
3. **Horns.** Two, at the elbow end, in the stated places: the tall one's cyan edge spans x 1077-1218 with its
   top at y 277, the smaller one spans x 913-988 with its top at y 547. The tall horn stands 270 px above the
   smaller and both curve up and inward. This is a position read, and the positions agree.
4. **Claws, count.** Four crystal claws, all on the near hand, none on the far hand. The hooked claw is x
   958-1054, y 858-986, 96 by 128 px. The three long ones are separate tips at y 1129, y 1139 and y 1151, so
   241, 251 and 263 px from the knuckle line at y 888: different lengths, as asked. Count agrees.
5. **Claws, arrangement. Deviation: mirrored.** The hooked claw sits on the inner side of the claw row, toward
   the body midline, and the three long ones sweep down on the outer side. The reference and the prompt both put
   the hooked claw on the right and the three long ones on the left and middle fingers, so the row came back
   handed the other way round. The count is right and the sides are wrong, which makes this the same class as
   the horn question and not the same class as a lost claw. Recorded, not redrawn.
6. **Far hand.** A plain black plated fist with no claw assembly and no bare skin. The only crystal in the frame
   is the claw row at x 958-1228. Agrees.
7. **Colour on the weapon.** Cyan to teal glow in the seam, the horn edges and the claw crystal; deep cobalt and
   near-black plate. Measured inside the gauntlet box: 13 gold pixels, 0 violet pixels. **Deviation: red.** 2431
   red pixels sit on the weapon, along the tall horn's outer edge at x 1195-1221, y 434-573 and in patches down
   the shell's outer edge to y 869. This is the figure's near-side red rim light landing on the weapon, and the
   prompt's colour clause says no red on the weapon.
8. **Background.** Clean pure white. Zero pixels at any luminance between 140 and 245 anywhere in the frame, so
   there is no grey anywhere the white should be; corners read 253 to 255; no cast shadow beside either boot.
   **The named prevention held:** the reference carries grey smoke and a ground shadow behind the weapon, the
   prompt forbids both by name, and neither came back. This is the second test of a named prevention against a
   reference that contains the thing being forbidden, and unlike the green clause it was never cut and never had
   to be restored.
9. **Frame. Gate fail.** Subject box x 415-1231, y 1-1599. The crown reaches y 1 and the near boot's sole is cut
   by the bottom edge, 15 px of boot in the last row, so the figure stands on the frame floor with nothing under
   it. The prompt asks for at least 40 px on every side; delivered 415 and 368 horizontally and 1 and 0
   vertically. Third case for the margin finding: 40 asked and 13 delivered on void_spear, 40 asked and 0 to 1
   delivered here. The clause is not what sets the vertical margin, the pose is.
10. **Character.** Bare head with the face in shadow, spiky black hair with a violet underlayer, cap plate with a
    raised crest and layered lames, four long spikes along each pauldron's outer edge with the right pauldron
    larger, matte black plate with thin gold fracture lines and no gold on the weapon, high collar with red
    lining near and violet far, ragged waist wrap and torn skirt, red rim light near and violet far. Agrees.

**The background clause is the contrast case for the green clause, and it is the cleaner one.** The green
clause was cut from the lean prompt as a duplicate of "white background" and the draw came back a green screen
at 80.4 percent of the canvas; restored verbatim, it came back white. So the green case shows a prevention
clause being removed and the failure arriving. This draw shows the other half of the same rule, which is what
makes the pair an argument and not an anecdote: the reference for war_claws carries grey smoke and a ground
shadow, the prompt forbids both by name, the clause was never cut and never needed restoring, and the frame
came back pure white with zero pixels between 140 and 245 luminance anywhere in it. The thing being forbidden
was present in the reference and absent from the drawing, which is the only form of evidence that shows a
clause working rather than a prompt being lucky.

**What this draw says about the count-and-station rule.** The hex seam was described as structure rather than
counted, and it came back as structure: one long angular hexagonal outline down the shell with branching cracks
forking off it, measured at 434 px. The horns were stated with stations, tall at the upper right and smaller at
the upper left, and came back in both places with 270 px between their tops. The claws were stated as a count
with fingers, and the count held at four with three of them at different lengths. The one thing that failed was
the thing stated as a side without a frame reference, and that is now the third sentence being changed.

One gate failure and two deviations, all three recorded and none redrawn: the frame clip, the mirrored claw row,
and the red rim light on the weapon's outer edge.

## Region read: war_claws redraw, prompt commit 0b4f8557, draw commit = the commit that adds `NERO/raws/war_claws/MASTER/paste_lean2_0b4f8557/` (see `git log -- NERO/raws/war_claws/MASTER/paste_lean2_0b4f8557`)

Raw: `NERO/raws/war_claws/MASTER/paste_lean2_0b4f8557/01_raw.png`, served 1600x1600 webp, 254868 bytes, from
`gallery/image_20261209_135920.webp`. Prompt 3319 characters, sha1 `3fd6f872`; flattened 3312, sha1 `2692244b`,
and the composer text hashed inside the page at `2692244babf0b2555caac3c250b96e4e4a28be69` before the single
send. One send on a fresh page load. **Gate PASS:** margins 263 left, 352 right, 10 top, 19 bottom, nothing cut,
three components of which the two small ones are glow slivers between the claws rather than separate objects,
figure 633314 px, 24.7 percent of the canvas, border ring 100 percent white.

1. **The frame.** Subject box height 1571 px, **98.2 percent of the canvas height**, with 10 px above it and
   19 px below. The prompt asks for about 85 percent. **Deviation: the fraction clause was not obeyed**, and the
   gap is 13 points. The clause did the job it was given, which is not the same as being obeyed: nothing is cut,
   so there are pixels for prep to key. Two draws now sit above the clause, this one at 98.2 and void_spear's
   accepted master at 98.4, and the clause has not moved either of them.
2. **The claw row.** Four claws, all on the near hand. Hooked claw x 529-635, y 773-951, 107 by 179 px, on the
   **right of the claw row**. Three long claws x 257-561 with tips at y 1213, 1246 and 1234, so 278, 311 and
   299 px from the knuckle line at y 935. **The row's internal order now matches the reference**: hook on the
   right, three long sweeping down on the left. The previous draw had it the other way round, so the frame-terms
   sentence moved the row.
3. **The arm. Deviation: mirrored.** The whole figure is mirrored, not just the arm. The weapon and its glow sit
   at x 261-631, on the left of the image, against the family's declared right. The near-side red rim light is on
   the left as well (red centroid x 741 against a body spanning 263 to 1247, violet centroid x 1012), so the
   near side itself moved. The sentence that fixed the row states two things that are true together only on the
   declared side: "worn on the arm at the right of the image" and "the hooked claw on the right of the row, the
   outer side away from the body". The drawing satisfied the row's right and broke the arm's right, and because
   the arm is on the left the hook now sits on the **inner** side, against "the outer side away from the body".
   Frame terms beat body terms, exactly as the character clause beat the weapon clause on the red rim light.
4. **The rim light. Measured, and it held.** Inside the weapon box on this draw: **red 499 px, against 2431 px
   on the previous draw measured on the same station**. This is a fair comparison because the weapon is on the
   near red side again, so the light had every reason to land on it. Violet 22 px, gold 0 px. The sentence that
   names where the light stops did better than the prohibition it replaced, and it is the only one of the three
   fixes that shows a number moving in the right direction.
5. **Horns.** Two at the elbow end, the tall one's glowing edge spanning x 496-545 with its top at y 322, the
   smaller x 385-458 with its top at y 413, so 91 px apart, both curving up and inward. Count and relative
   position agree.
6. **Shell and colour.** Navy-black plate with a cobalt scale texture reading as surface and not as glow, one
   long angular hexagonal seam running down the shell with thin branching cracks forking off it. Agrees.
7. **Background.** Clean pure white again, 0 pixels at any luminance between 140 and 245, both side bands white
   beside the boots, no cast shadow. Third draw in a row where the smoke and ground-shadow clause held against a
   reference that carries both.
8. **Character.** Bare head, face in shadow, spiky black hair with a violet underlayer, cap plate with crest and
   layered lames, four long spikes on each pauldron, matte black plate with gold fracture lines on the armour and
   none on the weapon, high collar with red lining near and violet far, ragged wrap and torn skirt. Agrees, with
   the whole figure mirrored as noted in point 3.

One gate pass, one handedness failure and two deviations, all recorded and none redrawn: the mirror, the
unobeyed fraction, and the hook on the inner side. The rim light is the one fix with a measurement behind it.


## Known gaps against a family, and what would close each one

A gap here is a stated block feature the family's master does not carry, or a declaration with no test
behind it. It is not a defect in a delivered row and it is not a tolerance to adjust: the feature gets drawn
or the gap stands.

| family | gap | evidence | what closes it |
| --- | --- | --- | --- |
| doom_axe | the master does not carry the block's outer edge: "its outer convex edge a broad glowing cream-white-cyan band with teal-cyan flame tongues standing off it". The head on the master is dark steel with one short pale highlight. Its declared side is therefore UNTESTABLE: no lit edge reaches the 200 px floor, and the test is right to refuse. | `NERO/docs/evidence/2026-12-09_doom_axe_master_head_3x.png`, the head at 3x with a 20 px grid. Measured on the 1024 sheet: largest pale run 53 px long and desaturated, 711 pale px in the head window, 257 px for the cyan rule over the whole canvas. By mass the head sits at x 530-605, centroid 566.8, 60 px right of the body axis at 506.6, and the haft 7 px left of it. | a doom_axe draw that carries the band and the flame. Then the existing glow test reads the side on the drawn feature, with nothing changed in the tool. A mass-based fallback was considered and refused: measuring the head's mass instead of its edge would let a master pass on a substitute for the feature the block asks for. | Measured on the reference 2026-12-09: the band is the blade's own outer edge, 11,426 px of the pale family, 18 px thick at its widest, running from the head's lower tip at (260,633) through (140,409) and the top of the arc at (356,161) to (447,184); the flame is one connected mass of 22,426 px touching that band at 2 px and reaching out to (681,290), 256 px from it. Stations and the second plume are in the block doc. The feature check now measures it and the master fails it in the gate's own verdict: the largest pale component is 19 px running 11 px, 1 percent of the frame height, against a floor of 19 percent that is half the reference's 0.374. So the gap is no longer an eye read; it is a failing line in the gate.
| war_claws (prep) | the clean copy whitens glow slivers inside the weapon's own glow: 18 artefacts under the 200 px second-object floor, largest 31 px, removed by the clean path. Between the claws those slivers are real glow, so whitening them takes the glow away. | Muse's read of the 35cfe981 draw, `g_claws.png` and the clean copy beside it. | check the clean copy against the raw before any draw is used as a master: a whitened sliver inside the weapon's glow is a defect to look for, not a stray to accept. |
| war_claws (frame language) | the prompt did not speak one language: the weapon paragraph and the light were image-relative while the character paragraph still named body sides | two body-side phrases, "the right pauldron larger" and "four long spikes along each pauldron's outer edge" | CLOSED 2026-12-09 after the master, in one pass: "the edge of each pauldron away from the head, the pauldron at the left of the image the larger". The conversion is by what each fact is about, not by the word, and the base form's left pauldron is the larger one, plate edge x 100 against x 275 |
| war_claws (light) | draw seven's rim light is mirrored: red on the right of the body axis and violet on the left, against the canonical arrangement of red left and violet right | re-measured on the raw as red centroid x 977.4 (50,595 px) and violet x 748.1 (58,584 px) against an axis of 777.2. The prep swap was attempted and rejected: the light's core runs to hue 245 under the family's 250 edge so it lands as a navy blotch, and widening the band to 235 takes 39,579 px of armour shadow with it, 58,584 to 98,163 violet px and gold 1 to 267 | closed by main's ruling 2026-12-09: draw seven is the master with the light as a stated deviation, because the flip reads only beside another family at master size and is gone at pack scale. No prep route closes it on this raw |
| war_claws (coin flips) | the claw-row sentence and the knuckle-end anchor both land about three times in five, and no wording has moved either. Neither is a sentence that works, and neither is broken | the row, judged image-relative with no body, matched the reference on draws 1, 2, 3, 5 and 7 and came out mirrored on 4, 6 and 8 through four separate rewordings; the anchor held on draw seven and failed on draw eight with the same sentence in the prompt both times | nothing on the prompt side closes these. Accept the toss at the gate, or change what decides the side; another reword is the one thing the eight draws have already ruled out |
| war_claws (horns) | the prompt asks for "two curved horns with glowing cyan edges" and nothing about where they go, so count and edges are the only checkable parts left | the placement sentence went out with the arm clause; both of the last two draws gave three horn points | deliberate omission, recorded the way the claw lengths are. It closes only if a horn sentence is written that carries a station and does not contradict the count |
| soul_reaper | the accepted master's haft: no star clusters, chains from the socket rather than the crown, a counter-crescent at the butt, nine pendants. The blade is accepted as it stands. | the read at the acceptance above, and the master itself. | a haft redraw, or the row stays accepted gate only with the deviation named. |


## Region read: war_claws third draw, prompt commit 35cfe981, draw commit = the commit that adds `NERO/raws/war_claws/MASTER/paste_lean3_35cfe981/`

Raw: `NERO/raws/war_claws/MASTER/paste_lean3_35cfe981/01_raw.png`, served 1600x1600 webp, 225298 bytes, from
`gallery/image_20261209_140612.webp`. Prompt 3261 characters, sha1 `e1e31532`; flattened 3254, sha1 `61ad7dbe`,
composer hashed inside the page at `61ad7dbea14df199740a486beb424521415ad504` before the single send. One send
on a fresh page load. **Gate PASS:** margins 337 left, 471 right, 26 top, 23 bottom, nothing cut, border ring 100
percent white, figure 22.9 percent of the canvas, and 18 artefacts under the 200 px second-object floor, largest
31 px, all of them in the weapon's glow region and whitened in the clean copy.

1. **The arm, which is the headline. The weapon is on the image's LEFT.** Body axis 777.0 px, the mean x of the
   figure's lower 55 percent band. The weapon's cyan is 19683 px and **every one of them is left of the axis**;
   the largest cyan component spans x 346-451, so the reach is **431 px left against 326 px right**. On the same
   measure: soul_reaper 472 right against 286 left, void_spear 182 against 88, war_claws' own first draw 434
   against 202. This draw is that first draw mirrored, and the arm sentence "the gauntlet arm is the arm on the
   right of the image" did not move it.
2. **Why it did not move: the prompt contradicts itself, and the arm sentence lost.** The same prompt says the
   figure is "wearing the War Claws on the near hand and forearm", that "the far hand wears the same plain black
   plated gauntlet ... and carries no claw assembly", and that "the gauntlet arm is the arm on the right of the
   image". Two of those three statements put the weapon on the near hand and one puts it on the right. In this
   draw the character is canonical, so the near hand is the image's left: red 3634 px centroid x 664, left of the
   axis, violet 8707 px centroid x 989, right, against `canonical_base_form`'s red 2317 at 100 percent left and
   violet 8139 at 91 percent right. The draw put the weapon on the red-lit near side and left the violet far hand
   plain, which is two statements obeyed and one dropped.
3. **The consequences follow the arm, so nothing else needs a new clause.** The hooked claw is at x 525-652 on
   the right of the row, and with the arm on the left that is the inner side, so the hook is the innermost claw
   rather than the outermost, against the arm sentence's own second half. The horns are the same way round: the
   taller one's edge at x 351-449 with its top at y 364 is on the outer side and the smaller at x 422-558 with its
   top at y 508 on the inner side, against "a tall one at the upper right ... and a smaller one at the upper left".
   Every frame-relative clause in the prompt flipped together, which is what makes this one decision and not four.
4. **Composition.** Subject height 1551 px, 96.9 percent of the canvas, 26 px above and 23 px below, against the
   85 percent asked. Reported and not judged, on main's instruction: nothing is cut, and the fraction has now
   moved the figure by less than two points across two phrasings.
5. **Colour on the weapon.** Red 907 px inside the weapon box, violet 0 px, gold 129 px. The box's inner edge
   touches the body where the character's gold fracture lines and red rim light live, so the tail of the red and
   gold counts is the character rather than the weapon. The red count has run 2431, then 499, then 907 across the
   three draws, and the weapon's side has flipped twice, so the count is tracking the side rather than the clause.
6. **Background.** Clean pure white, 0 pixels at any luminance between 140 and 245. Fourth draw running where the
   smoke and ground-shadow clause held against a reference that carries both.
7. **Character.** Canonical lights as noted in point 2, bare head with the face in shadow, spiky black hair with a
   violet underlayer, cap plate with crest and layered lames, four long spikes on each pauldron, matte black plate
   with gold fracture lines on the armour and none on the weapon, high collar with red lining near and violet far,
   ragged wrap and torn skirt. Agrees.

One gate pass and one contradiction. The contradiction is the finding: the near-hand clause and the arm clause
cannot both be satisfied in a canonical character, and the drawing obeyed the two statements that agreed with the
character's own lighting rather than the one that named a side.

**Do not whiten this draw's artefacts if it is ever promoted.** The 18 artefacts the gate reports are glow
slivers between adjacent claws, not debris. The clean copy whitens them and that removes real glow from the
weapon. Flag them and leave the pixels alone (ruled 2026-12-09).
## Region read: war_claws fourth draw, prompt commit a22295b9, draw commit = the commit that adds `NERO/raws/war_claws/MASTER/paste_lean4_a22295b9/`

Raw: `NERO/raws/war_claws/MASTER/paste_lean4_a22295b9/01_raw.png`, served 1600x1600 webp, 232444 bytes, from
`gallery/image_20261209_143530.webp`. Prompt 3271 characters, sha1 `1345f2be`; flattened 3264, sha1 `c6256d63`,
composer hashed inside the page at `c6256d6326adfbbc19f034cc2f1de7fc67f0deac` before the single send. One send
on a fresh page load. **Gate FAIL, one reason:** a second object at or above the 200 px floor, 323 px at box
[1084, 1202, 1111, 1273], which is the tip of one of the long claws cut off from the claw above it by a band of
pure white 252 to 255 at x 1097. That is a break in the drawing, not a glow threshold artefact, so this draw
cannot be a master as it stands. Eleven specks outside the figure, largest 25 px, sit in the same claw region.

1. **The arm. RIGHT, for the first time in four draws.** Body axis 840.0 px, the mean x of the figure's lower 55
   percent band. The weapon's cyan is 22746 px and **every one of them is right of the axis**; the largest cyan
   component spans x 1117-1225, so the reach is **385 px right against 277 px left**. On the same measure:
   soul_reaper 472 right against 286 left, void_spear 182 against 88, war_claws' first draw 434 against 202. With
   near and far taken out of the gauntlet sentences, the arm sentence is the only thing left choosing, and it
   chose right. That is the experiment main called for and it answered.
2. **The lights stay canonical, so the weapon is on the far side.** Red 7322 px centroid x 558, violet 7992 px
   centroid x 972, against an axis of 840. The character did not flip to follow the arm; the arm moved instead.
   That is the same arrangement void_spear's accepted master has, and it is the first time this family's arm and
   its lighting have agreed with the family convention at once.
3. **The claw row did not follow. Deviation.** Three long claws at x 1084-1228, y 925-1283, sweeping down on the
   outer side, and the hooked claw at x 950-1000 on the **inner** side toward the body. The row is the
   reference's arrangement mirrored, and the hook is the innermost claw against "the hooked claw is the
   outermost claw, away from the body". The cause is not the wording and not the arm: a right fist seen from the
   knuckles has its thumb on the inner side, which is what the drawing shows. The clause as written asks for the
   palm to be presented instead of the knuckles, and that is a pose decision, not a phrasing one.
4. **The horns agree, for the first time in four draws.** The tall one's edge x 1150-1234 with its top at y 342 on
   the outer side, the smaller x 1149-1200 with its top at y 605 on the inner side, 263 px apart. Once the arm
   was right, the frame-relative horn clause was satisfied without being changed.
5. **Colour on the weapon.** Red **0 px across the whole weapon column**, x 940-1260 by y 330-1300, which covers
   the horns, the shell, the fist and the claws; every one of the frame's 7322 red pixels sits at x 448-685 on
   the character's own near side. Violet 39 px in the lower box, gold 0 px. The zero is a fact about the lighting
   geometry rather than about the clause: the weapon is on the far, violet-lit side, so red had no route to it.
   **The whole-weapon red count measures where the light is, not whether the clause held.** The clause has to be
   judged on the gauntlet's own pixels, with the box written down, because the count has already moved from 2431
   to 499 to 907 to 0 across four draws mostly by moving the box and the side. A number without its box is not a
   measure. And with the arm and the near side now deliberately different, a draw with the weapon on the near
   side and the arm on the right may never arrive, so this number should not be read as a standing failure.
6. **The frame.** Margins 326 left, 349 right, 10 top, 16 bottom, nothing cut. Subject height 1574 px, 98.4
   percent of the canvas. Reported only.
7. **Background.** Clean pure white, 0 pixels at any luminance between 140 and 245. Fifth draw running.

One gate failure on a broken claw tip, one deviation in the row, and the two things this draw was built to test
both came back the right way: the arm followed the arm sentence, and the horns followed the arm.

## Region read: war_claws fifth draw, prompt commit ded5970a, draw commit = the commit that adds `NERO/raws/war_claws/MASTER/paste_lean5_ded5970a/`

Raw: `NERO/raws/war_claws/MASTER/paste_lean5_ded5970a/01_raw.png`, served 1600x1600 webp, 254452 bytes, from
`gallery/image_20261209_144059.webp`. Prompt 3455 characters, sha1 `ab02094d`; flattened 3448, sha1 `48122c85`,
and the composer text hashed inside the page at `48122c852425af8e4fc6df875157616870d6f4d3` before the single
send. One send, on a fresh page load. **This raw cannot be a master: the frame gate fails twice.** The drawing
reaches the bottom edge, so both shins and the near boot are cut off by the frame floor; margins 268 left, 369
right, 0 top, 0 bottom against the 8 px floor, and the border ring is 96.6 percent white against the 99.5
percent required. Two components, the second 1 px at x 948 y 181, figure 712822 px, 27.7 percent of the canvas.
**No second object at or above the 200 px floor**, so the broken claw tip that failed the fourth draw is gone:
all three long claws run continuous to their tips.

1. **The arm. LEFT, against the declared right, and the arm sentence was stated three times.** Body axis 735.6
   px, the mean x of the figure's lower 55 percent band. The weapon's cyan is 12534 px and **every one of them is
   left of the axis**; the glow spans x 274-599, so the whole weapon sits 136 to 461 px left of the axis and
   nothing at all sits right of it. On the same measure: soul_reaper 472 right against 286 left, void_spear 182
   against 88, war_claws' first draw 434 against 202, the fourth draw 385 right against 277 left. This prompt
   says the arm is the arm on the right in the pose line, in its own sentence at the start of the weapon block,
   and again inside the presentation clause, and the draw put it on the left. The fourth draw obeyed the same
   sentence with one statement of it. **The difference between the two prompts is the presentation clause, and
   the clause contains a third statement of the arm's side.** That is the only change, so either the repetition
   added nothing or the conditional form it took in the clause ("because it is the hand of the arm at the right
   of the image") weakened the plain sentence it was attached to.
2. **The claw row. Deviation, and the clause asks for two things that cannot both hold.** Three long claws at
   x 275-413, y 930-1310, tips at y 1283, y 1307 and y 1298, so 343, 367 and 358 px from the knuckle line at
   y 940: different lengths, all three continuous. The hooked claw is x 500-600, y 783-1000, springing from the
   fist's edge toward the body. In frame terms the row is the reference's arrangement, three long on the left and
   the hook on the right, which is the second draw to hold that order (the second draw held it too). With the arm
   on the left the hook is the innermost claw, against "the hooked claw springs from the outside edge, away from
   the body".
   **The presentation half of the clause was obeyed and it is what put the hook there.** The fist is knuckles-on:
   the scaled knuckle plates face the viewer and the fingers curl away, which is exactly what the clause asks
   for. A hand presented knuckles-on has its thumb on the inner side, and the hook springs from that side. So the
   clause's two halves cannot both be satisfied by any drawing of a hand: "knuckles toward the viewer" fixes the
   thumb on the inner edge, and "the hook springs from the outside edge" asks it to be on the outer one. The
   fourth draw reached the same reading from the arm being on the right; this draw reaches it with the arm on the
   left and the same result, which makes it a fact about the hand and not about the arm. **The row is not a
   wording problem. It needs a pose decision: either the palm is presented, or the hook is declared a gauntlet
   blade that springs from the shell's outer edge rather than a thumb that springs from the hand.**
3. **The horns.** Two at the elbow end. The curved one on the outer side, cyan edge x 354-409 with its top at
   y 372; the straight blade on the inner side, cyan edge x 458-497 with its top at y 372 and its dark tip
   reaching about y 340, taller than the curved one. Taller on the inner side is the upper right in frame terms,
   so the horn clause reads satisfied, as it did on the fourth draw and against the third. Count agrees, and the
   horns followed the frame rather than the arm on both draws, which is what a frame-relative clause does.
4. **Colour on the weapon.** Weapon station x 275-600 by y 340-1310, the gauntlet's own column, clear of the
   body whose left edge is x 628 at every row sampled: **red 1976 px, violet 0 px, gold 2 px.** 1360 of the 1976
   red pixels sit in one band on the shell's inner edge at x 340-400, y 600-850, and the claw region x 270-420 by
   y 930-1310 carries **0 red**. The band is the near-side rim light landing on the shell where the light meets
   the weapon's inner edge, and the lights stayed canonical: red 6076 px centroid x 582, violet 16035 px centroid
   x 967, against an axis of 735.6. **The count has now run 2431, 499, 907, 0, 1976 across five draws and has
   followed the side every time**, because the weapon is on the red-lit near side on four of the five. It
   measures where the light is, not whether the clause held, and it is not a standing failure.
5. **Shell and seam.** Navy-black plate with a cobalt scale texture reading as surface and not as glow, one long
   angular hexagonal seam of glowing cyan running down the shell with thin branching cracks forking off it.
   Agrees.
6. **The far hand.** Plain black plated fist with no claw assembly and no bare skin, at the image's right. The
   frame's only cyan is the weapon's, 0 px at x above 900. Agrees.
7. **Background.** Clean pure white. Outside the figure's own box there are 0 near-neutral pixels between 140 and
   245 luminance in either side band, so no grey smoke and no cast shadow; the 11886 neutral mid-tones in the
   frame are specular highlights on the armour. Sixth draw running where the smoke and ground-shadow clause held
   against a reference that carries both.
8. **The frame.** Not a composition reading this time, because the figure is cut: subject box y 0-1599, 100.0
   percent of the canvas height, both shins and the near boot running off the bottom edge and a hair spike
   touching the top. The 85 percent fraction is far from what arrived, and the fourth draw's 98.4 percent with
   10 px of headroom is the best this clause has done across five draws.
9. **Character.** Bare head with the face in shadow, spiky black hair with a violet underlayer, cap plate with a
   raised crest and layered lames, four long spikes along each pauldron's outer edge, matte black plate with thin
   gold fracture lines and no gold on the weapon, high collar with red lining near and violet far, ragged waist
   wrap and torn skirt, red rim light near and violet far. Agrees.

**What this draw settles.** The row came back the same way it has on four of five draws with the presentation
clause in, and the clause's own two halves are the reason: a knuckles-on hand has its thumb inner, so "hook on
the outside edge" and "knuckles toward the viewer" cannot both be drawn. The arm went left as well, which is the
third draw out of five to drop a sentence stated three times in the prompt, and the only change since the draw
that obeyed it was the clause carrying a fourth mention of the side in conditional form. Two gate failures and
one deviation, recorded, nothing redrawn.

## Region read: war_claws sixth draw, prompt commit 8340d79d, draw commit = the commit that adds `NERO/raws/war_claws/MASTER/paste_lean6_8340d79d/`

Raw: `NERO/raws/war_claws/MASTER/paste_lean6_8340d79d/01_raw.png`, served 1600x1600 webp, 232758 bytes, from
`gallery/image_20261209_144913.webp`. Prompt 3430 characters, sha1 `ee9bcaab`; flattened 3423, sha1 `b25f3056`,
and the composer text hashed inside the page at `b25f3056e3856eb276900f794186564093705d93` before the single
send. One send, on a fresh page load. **Gate PASS:** margins 229 left, 404 right, 16 top, 19 bottom, nothing
cut, border ring 100 percent white, three components with the two small ones under the 200 px second-object
floor, figure 575130 px, 22.4 percent of the canvas.

1. **The row, which is the thing this draw was built to test. It came back the reference's arrangement for the
   first time.** The hooked claw is x 229-330, y 747-850, springing from the outer edge of the shell away from
   the body and curving down and out: it reads as a blade on the gauntlet, not as a thumb, which is what the
   rewording asked for. The three long claws hang from the shell's lower rim at x 290-431, tips at x 300 y 1203,
   x 370 y 1183 and x 430 y 1135, 68 px between the longest and the shortest. **The hook is the outermost claw
   and the three long ones are inboard of it**, so on the body axis the hook sits 414 to 515 px from the midline
   and the claw tips 313 to 454 px, and the clause "the hooked claw is the gauntlet's own blade ... springing
   from the outer edge of the shell away from the body, with the three long claws hanging from the inner side"
   is satisfied on a drawing for the first time in six.
2. **What the rewording cost.** The three long claws no longer emerge from the fingers. They hang from the
   shell's lower edge, and the closed fist at x 445-540 by y 740-860 carries no claws at all, where the
   reference's three long claws grow out of the fist itself. The block still says "at the fingertip end, four
   claws of glowing cyan-white crystal", and the draw put the three long ones on the shell's rim instead. So the
   count is right at four and the row is right, and the claws' attachment moved from the hand to the shell: one
   fact fixed, one fact moved, and the second was not asked for. This is the sentence to look at before the next
   draw, not the arm.
3. **The arm. LEFT again, and this prompt states the side once.** Body axis 744.3 px. The weapon's cyan is 10557
   px and every one of them is left of the axis; the glow spans x 231-619, so the weapon sits 125 to 513 px left
   of the midline and nothing at all is right of it. The pose line no longer names a side and the weapon block
   states it once, "the gauntlet arm is the arm on the right of the image". **With one plain statement it went
   left, as it did with three and with four.** On the same measure: soul_reaper 472 right against 286 left,
   void_spear 182 against 88, war_claws' first draw 434 against 202, the fourth draw 385 right against 277 left.
   So the single statement is not what carried the fourth draw, and repetition is not what broke the fifth.
4. **Composition, both numbers.** Asked about 65 percent of the canvas height, delivered 97.8 percent: 1565 px
   in a 1600 px frame, 16 px above and 19 px below. **The offset is 32.8 points, and it grew when the number
   came down.** The clause has now asked 85 and 65 and drawn 96.9 to 100.0 and 97.8, so the number in the
   sentence is not the number the route reads; what changed is that at 65 the answer is further from the ask
   than at 85.
5. **The horns.** Three points where the block asks for two curved horns. The tall curved one at the elbow end,
   edge x 440-580 with its tip at y 360, curving up and inward, which is upper right in frame terms and so reads
   satisfied; a small straight point at its base on the inner side at x 500-560, y 460-530; and a small barb on
   the outer edge above the hook at x 365-405, y 690-760. Count and shape deviate; the tall one's place agrees.
6. **Colour on the weapon.** Weapon station x 229-620 by y 360-1210, the gauntlet's own column clear of the body
   whose left edge is x 625 at every row sampled: **red 1712 px, violet 0 px, gold 7 px.** The red sits in 25
   small patches along the shell's inner-upper edge at x 558-600, y 372-520, where the shell meets the arm, and
   the claw region carries 0 red and 0 violet. It is the near-side rim light again, and the lights stayed
   canonical: red 6294 px centroid x 634, violet 10906 px centroid x 1011 against an axis of 744.3. The count
   has run 2431, 499, 907, 0, 1976, 1712 across six draws and has followed the side every time.
7. **Shell and seam.** Navy-black plate with a cobalt scale texture reading as surface and not as glow, long
   angular hexagonal outlines of glowing cyan running down the shell with thin branching cracks forking off them.
   Agrees.
8. **The far hand.** Plain black plated fist at the image's right with no claw assembly and no bare skin; the
   frame's only cyan is the weapon's.
9. **Background.** Clean pure white: 0 near-neutral pixels between 140 and 245 luminance in the left band, 2 in
   the right band, 0 in the top and bottom bands, so no grey smoke and no cast shadow. Seventh draw running
   where the smoke and ground-shadow clause held against a reference that carries both.
10. **Character.** Bare head with the face in shadow, spiky black hair with a violet underlayer, cap plate with a
    crest and layered lames, four long spikes along the right pauldron's outer edge, matte black plate with thin
    gold fracture lines and no gold on the weapon, high collar with red lining near and violet far, ragged waist
    wrap and torn skirt, red rim light near and violet far. Agrees.

**One gate pass, the row satisfied for the first time, and the arm still left with a single plain statement.**
The row fix worked by moving the claws' attachment from the hand to the shell, which is a change to the object
and not only to its wording, and that is the next thing to read. The composition offset grew when the number
came down, so the fraction clause is measuring something other than the number it states. Nothing redrawn.

## Region read: war_claws seventh draw, prompt commit 6b9122c3, draw commit = the commit that adds `NERO/raws/war_claws/MASTER/paste_lean7_6b9122c3/`

Raw: `NERO/raws/war_claws/MASTER/paste_lean7_6b9122c3/01_raw.png`, served 1600x1600 webp, 222038 bytes, from
`gallery/image_20261209_145423.webp`. Prompt 3021 characters, sha1 `1df4a42d`; flattened 3014, sha1 `916dfecd`,
and the composer text hashed inside the page at `916dfecd89d43c3aee4e0f9c5d81f827f575bec2` before the single
send. One send, on a fresh page load. **Gate PASS:** margins 365 left, 418 right, 14 top, 21 bottom, nothing
cut, border ring 100 percent white, three components with the two small ones under the 200 px second-object
floor, figure 576082 px, 22.5 percent of the canvas.

1. **The single sentence did not restore the arm, and it did not restore the row.** Body axis 777.2 px. The
   weapon's cyan is 9391 px and every one of them is left of the axis; the glow spans x 375-613, so the weapon
   sits 164 to 402 px left of the midline and nothing is right of it. The arm is LEFT, as it was on the fifth
   and sixth draws with three statements and with one. On the same measure: soul_reaper 472 right against 286
   left, void_spear 182 against 88, war_claws' first draw 434 against 202, the fourth draw 385 right against 277
   left.
2. **The row went back to mirrored.** The hooked claw is x 520-610, y 845-975, springing from the fist's inner
   side and curving down and inward; the three long claws are at x 365-465 with tips at y 1104, y 1114 and
   y 1114, outboard of the hook. So the hook is the innermost claw against the sentence's "the hooked claw on the
   outer side away from the body and the three long claws on the inner side". The sixth draw had this the other
   way round, so the row has now come back correct once and mirrored five times, and it moved between two
   consecutive draws whose row sentence said the same thing in different words.
3. **The knuckle-end half of the sentence did hold.** The three long claws grow out of the fist's outer-lower
   edge at x 365-485 and the closed fist sits at x 490-590 by y 780-900, so the claws are attached to the hand
   again rather than hanging from the shell's rim as they did on the sixth draw. That was the cost the sixth draw
   paid and it is repaid.
4. **A feature went out with the clause: the claw lengths.** Tips at y 1104, 1114 and 1114, so 10 px between the
   longest and the shortest, against 68 px on the sixth draw and 24 on the fifth. This prompt no longer carries
   "the three long claws are of different lengths"; it was dropped along with the presentation clause. So the
   near-equal lengths are a recorded omission, not a drawing failure: the prompt stopped asking and the drawing
   stopped doing it. The reference's three long claws differ, so the sentence needs to come back before the row
   is judged on lengths again.
5. **The horns are mirrored in frame terms.** Two curved horns at the elbow end plus a small barb: the tall one at
   x 430-520 with its tip at y 330 on the outer side, which is upper left in frame terms; a second curved one at
   x 415-470 with its tip at y 500; and a small barb at x 545-580, y 540-600 on the inner side. The block asks for
   "a tall one at the upper right curving up and inward, and a smaller one at the upper left", which this draw has
   the wrong way round, as the third draw did.
6. **The lighting flipped, which is new.** Red 9916 px centroid x 1014, violet 10939 px centroid x 648, against an
   axis of 777.2. Draws one to six all read red left and violet right, matching the canonical character; this one
   reads the other way round, so the figure's own near-red and far-violet lighting is mirrored even though the arm
   is on the left. The weapon therefore sits on the violet-lit side, and the colour station x 365-630 by y 320-1120
   reads **red 0 px, violet 2585 px, gold 0 px**: the first draw in seven with violet on the weapon, and it arrived
   the draw the light moved rather than the draw the clause changed. The claw region x 360-470 by y 830-1120 holds
   0 red and 96 violet. Red on the weapon has run 2431, 499, 907, 0, 1976, 1712, 0 and violet 0, 22, 0, 39, 0, 0,
   2585 across seven draws: both counts track the side and the light, and neither is a standing failure.
7. **Shell and seam.** Navy-black plate with a cobalt scale texture reading as surface and not as glow, long
   angular hexagonal outlines of glowing cyan down the shell with thin branching cracks forking off them. Agrees.
8. **The far hand.** Plain black plated fist at the image's right, no claw assembly, no bare skin; the frame's only
   cyan is the weapon's.
9. **Background.** Clean pure white: 0 near-neutral pixels between 140 and 245 luminance in the left band, 2 in the
   right band, 0 top and bottom, so no grey smoke and no cast shadow. Eighth draw running where the smoke and
   ground-shadow clause held against a reference that carries both.
10. **Character.** Bare head with the face in shadow, spiky black hair with a violet underlayer, cap plate with a
    crest and layered lames, four long spikes along the right pauldron's outer edge, matte black plate with thin
    gold fracture lines and no gold on the weapon, high collar, ragged waist wrap and torn skirt. Agrees, with the
    lighting mirrored as in point 6.

**One gate pass, the row mirrored again, and the arm left under the sentence that was built to fix both.** The
knuckle-end clause worked and the claw lengths went out with the presentation clause, which is the same
removal pattern the green clause and the claw-tip sentence showed: a sentence that stops naming a fact takes the
fact with it. The arm and the row have now moved between draws whose sentences said the same thing, so on this
route neither is being decided by the sentence that names it.

## The war_claws handedness pairing across seven draws, and which draw a mirror would fix

Measured off the raws, arm side from the cyan against the body axis and the hook's side from its
distance to the same axis. The hook has been inboard of the three long claws on six of seven draws and
outboard on one, and the arm has been left on six of seven and right on one, and the two exceptions are
different draws:

| draw | arm | hook | hook against the body |
| --- | --- | --- | --- |
| 1 `4267db42` | left | inboard | wrong |
| 2 `0b4f8557` | left | inboard | wrong |
| 3 `35cfe981` | left | inboard | wrong |
| 4 `a22295b9` | **right** | inboard | wrong |
| 5 `ded5970a` | left | inboard | wrong |
| 6 `8340d79d` | left | **outboard** | **right** |
| 7 `6b9122c3` | left | inboard | wrong |

**The pair has never occurred: no draw has had the arm on the right and the hook outboard at once.** The
arm came right once with the hook inboard, and the hook came outboard once with the arm left, and the two
never met. Draw 7 is draw 4 mirrored whole: both are hook inboard with the three long claws outboard, and
only the arm differs. Draw 6 is the other combination, arm left with the hook outboard.

**A mirror preserves which side of the fist the hook sits on relative to the body**, so a whole-figure
mirror moves the arm and leaves the row exactly where it was. Mirroring draw 7 therefore returns draw 4,
which is the draw already ruled out as mirrored. Mirroring draw 6 returns arm right with the hook
outboard and the three long claws inboard, which is the reference's arrangement under the convention that
the reference's arm is on the right. So if a mirror is the plan, draw 6 is the draw to mirror. What that
costs, from draw 6's own read: its horns satisfy the frame-relative horn clause (tall one inner, upper
right) and a mirror would put them tall and outer, against it, and its three long claws hang from the
shell's rim rather than from the fist.

**Claw lengths, measured along each claw's own axis from the line where the three separate at y 960, on
draw 7:** 145 px outer, 155 px middle, 154 px inner, so the outer claw is 6.5 percent short and the other
two are equal within a pixel. Read by eye the three tips are one short and two equal, not a set that
steps down. At pack scale the claw row is 54 by 67 px when the 1600 frame is shown at 256 px, and the
three are indistinguishable at that size. The reference's three step visibly: tips at y 1076, y 1128 and
y 1165 at x 200, 250 and 300 of the 736x1196 sheet, 89 px across three claws. Draw 6, the only draw whose
prompt still carried "the three long claws are of different lengths", measured 68 px between longest and
shortest.

## Decision: the claw-length sentence stays out, and the tip fan is the thing to state instead

Ruled by main on 2026-12-09, recorded here so nobody re-adds the sentence later thinking it was lost by
accident when the presentation clause came out.

"the three long claws are of different lengths" came out of the war_claws lean prompt in `6b9122c3` and it
stays out. The measurement behind the ruling: at pack scale the claw row is 54 by 67 px when the 1600 px
frame is displayed at 256 px, and the three claws are indistinguishable at that size. A 10 px spread, like
the seventh draw's, is under a pixel there, and even the 68 px spread the sixth draw delivered would be
about 5 px. So a length sentence buys nothing visible at the size the row is actually seen at.

What does read in the reference is the tip fan: its three tips reach y 1076, y 1128 and y 1165 at x 200,
x 250 and x 300 of the 736x1196 sheet, so 89 px across three claws, and the fan is a shape difference and
not only a length difference. If the fan is ever chased it has to be stated as where the tips end, with
stations, and not as how long the claws are.

The seventh draw's near-equal lengths (145, 155 and 154 px along each claw's axis) are therefore a
recorded omission and not a failure: the prompt stopped asking and the drawing stopped doing it, and the
omission is now the intended state until a tip-fan sentence replaces it.

## Region read: war_claws eighth draw, prompt commit eff14d91, draw commit = the commit that adds `NERO/raws/war_claws/MASTER/paste_lean8_eff14d91/`

Raw: `NERO/raws/war_claws/MASTER/paste_lean8_eff14d91/01_raw.png`, served 1600x1600 webp, 243402 bytes, from
`gallery/image_20261209_150521.webp`. Prompt 2913 characters, sha1 `ec79d023`; flattened 2906, sha1 `1fd8707b`,
and the composer text hashed inside the page at `1fd8707bc8922aa8461059daa959a699c4138b3a` before the single
send. One send, on a fresh page load; the first paste attempt returned no contenteditable because the composer
had not rendered, the page was read, the composer appeared, and the paste ran once on the same page session
before the click. **Gate FAIL, one reason, by one pixel:** top margin 7 px against the 8 px floor, margins 343
left, 162 right, 7 top, 15 bottom. Nothing touches an edge, so nothing is cut, but the floor is a floor.

1. **The row, image-relative, and it came back reflected.** The hooked claw is x 1100-1250, y 740-825, on the
   LEFT of the row, its tip at (1220, 822) curving back toward the claws; the three long claws are x 1290-1430
   with tips at y 862, y 858 and y 835. The block asks for the three long claws on the left of the row and the
   hooked claw on the right, as the reference shows, so the tip-curving half held and the sides are swapped.
   This is the first draw judged on a statement that names no body, and it is the cleanest failure the row has
   produced: no arm, no midline, no near or far, and the row still came back the other way round.
2. **The knuckle-end attachment did not hold.** The three long claws emerge from the gauntlet's plated rim at
   x 1290-1440, y 600-660 and the closed black fist at x 1200-1290, y 670-750 carries no claws. That is the
   sixth draw's cost back again, and the sentence that repaid it on the seventh draw is still in the block
   ("At its knuckle end four claws of glowing cyan-white crystal emerge"), so it held once and failed once.
3. **The light is canonical, and the left/right rewording worked first time.** Red 7880 px centroid x 558,
   violet 12507 px centroid x 908, against a body axis of 780.8: red on the left, violet on the right. That is
   the arrangement of the canonical base form and of draws one to six; the seventh draw was the only flip. The
   prompt now says the collar lining is red on the left and violet on the right, and the rim light runs red
   along the left edge and violet along the right, which replaced the near and far wording that the seventh
   draw reversed. **This is the one sentence in eight draws that changed a measured fact in the direction it
   asked for.**
4. **The arm is on the right, and it is a measurement now, not a declaration.** Body axis 780.8 px, the
   weapon's cyan 10781 px with every one of them right of the axis, the glow spanning x 961-1435, so 180 to 654
   px right of the midline. The family declares no side any more, and `master_check.py` now reports the family
   as SKIP rather than MIRRORED, so this number is recorded without a pass or a fail attached to it.
5. **Colour on the weapon.** Station x 1100-1440 by y 520-880, the gauntlet below the pauldron: red 0 px, violet
   288 px, gold 0 px; widened to x 961-1440 by y 320-880 it reads red 0, violet 937, gold 0. The small violet is
   the right-edge violet rim light where the shell meets the arm, and the weapon is on the violet-lit side, so
   red had no route to it. The seventh draw's 2585 violet was the visible symptom of the flipped light and it is
   gone with it.
6. **The horns.** Two curved horns with glowing cyan edges at the elbow end, count agrees; their cyan edges sit at
   x 980-1217 with tips between y 354 and y 415. The block no longer states their placement, so the count and the
   cyan edges are the only checkable parts and both hold. That placement sentence came out with the arm clause
   and is a recorded omission, not a loss.
7. **Shell and seam.** Navy-black plate with a cobalt scale texture reading as surface and not as glow, long
   angular hexagonal outlines of glowing cyan down the shell with thin branching cracks forking off them. Agrees.
8. **The far hand.** Plain black plated fist at the image's left, no claw assembly, no bare skin; the frame's only
   cyan is the weapon's.
9. **Background.** Clean pure white: 0 near-neutral pixels between 140 and 245 luminance in the left band, 0 in
   the right band, 0 in the top band, 3 in the bottom band, no grey smoke and no cast shadow. Ninth draw running
   where the smoke and ground-shadow clause held against a reference that carries both.
10. **Character.** Bare head with the face in shadow, spiky black hair with a violet underlayer, cap plate with a
    crest and layered lames, four long spikes along each pauldron's outer edge with the right larger, matte black
    plate with thin gold fracture lines and no gold on the weapon, high collar with red lining on the left and
    violet on the right, ragged waist wrap and torn skirt, red rim light along the left edge and violet along the
    right. Agrees.

**One gate fail by one pixel, the row reflected against the first statement that names no body, and the light
held.** The row has now been judged every way the block can state it, and this draw is the cleanest case yet:
with no arm, no midline and no near or far in the sentence, the row still came back the other way round, so the
row is not being decided by how it is written.

## The war_claws claw row, image-relative, across eight draws

Reference, image terms, from the sheet: three long claws x 181-440 on the left of the row, the hooked claw
x 385-500 on the right. Judged that way, with no body and no midline, the row has come back:

| draw | prompt commit | row, image-relative |
| --- | --- | --- |
| 1 | `4267db42` | matches |
| 2 | `0b4f8557` | matches |
| 3 | `35cfe981` | matches |
| 4 | `a22295b9` | mirrored |
| 5 | `ded5970a` | matches |
| 6 | `8340d79d` | mirrored |
| 7 | `6b9122c3` | matches |
| 8 | `eff14d91` | mirrored |

Five matches, three mirrors, and **from draw four onward it alternates: mirrored, matches, mirrored, matches,
mirrored.** The wording changed four times across those five draws, from a frame-relative sentence to a split
pair of sentences to a joined one to an image-relative one, and the row alternated through all of it. The one
correlation that survives is with the arm: both draws with the arm on the right, 4 and 8, are mirrored, and the
six with the arm on the left split four matches to two mirrors. So the row is not tracking the wording, and the
image-relative statement is the right way to record it because it is the only form that can be measured without
the arm, but on this evidence the statement is not what decides the drawing.
## Accepted master: war_claws, draw paste_lean7_6b9122c3, prompt commit 6b9122c3, gate pass with the light as a stated deviation

**Accepted by main 2026-12-09. Gate PASS, and the light is a stated deviation rather than a clean master.** Draw
seven is the only one of eight with the claw row correct, the hook pointing the way the reference's does, the
claws attached to the fist and a clean frame. The row is a fact about the weapon's design; the rim light is a fact
about the scene. Trading a correct weapon for a correct rim light on a route where the row is a coin toss would be
trading the visible thing for the invisible one.

Why the light is carried rather than chased. Muse's unannotated comparison reads the flip plainly at 1024 px per
figure, is findable at 512 if you already know what to look for, and is gone at 256 and below. So the deviation
shows when two masters are held side by side at master size and does not show at pack scale. It is also
self-consistent inside the family, because every war_claws frame derives from this one master: the only place it
could ever read is beside another family, which is the size where it does not.

**The deviation, with both pairs.** On the raw, with the family recipe, red centroid x 977.4 (50,595 px) and violet
x 748.1 (58,584 px) against a body axis of 777.2, so red on the right and violet on the left; the pair carried in
the earlier ruling, 1014 and 648, comes from a variant of the recipe and gives the same direction. On the master
frame: body axis x 519.0, red centroid x 617.5 (13,195 px), violet centroid x 497.9 (14,706 px), the same way
round. Canonical is red left and violet right, so this is the one feature of the master that is mirrored.

It is not correctable in prep on this raw, and that is why it stands as a deviation rather than a fix. The attempt,
its numbers and its crops are under `NERO/raws/war_claws/MASTER/paste_lean7_6b9122c3/prep_lights_swap/` with the
frame committed as `_REJECTED`: the violet light and the character's violet shadow are the same colour, the light's
core runs to hue 245 under the family's 250 edge, and widening the band to catch it takes 39,579 px of armour
shadow with it.

**The master frame.** `NERO/weapons/war_claws/master_war_claws.png`, 1024x1024 RGBA, sha256
`fd02a43007b8bbc6`, produced by `prep_master.py` from the untouched raw at `paste_lean7_6b9122c3/01_raw.png`
(sha256 `77b3446a`), no edits. Scale 0.51464, body height 804 px, which is the convention exactly, so no
scale-down for margins was needed; body y 164-968, alpha x 302-722, y 164-968, margins 302 left, 301 right, 164
top, 55 bottom against the 8 px floor. One component, figure 154,732 px, 14.8 percent of the canvas, subject box
height 805 px.

**It is a normalisation and not a repair, checked rather than assumed.** Rebuilding the frame from the same raw
through the recorded procedure reproduces the saved master pixel for pixel: maximum channel difference 0, zero
differing pixels, and the two arrays hash the same (`ba3b3652`). The alpha keying is the recorded luminance
function applied to the raw and then resampled with it, so no pixel was painted. Family masses land where the
resampling puts them, red 13,195 against 13,400 expected at this scale, violet 14,706 against 15,516, cyan 2,724
against 2,487.

What this master passes: the claw row the right way round image-relative, the hook's tip curving back toward the
three long claws, the claws at the knuckle end, two horns with cyan edges, the navy-black plate with cobalt scale
texture reading as surface and not glow, the hexagonal cyan seams with branching cracks, the far hand plain and
bare of claws, and a clean white ground. What it does not pass: the rim light's side, recorded above, and the claw
lengths, which are a recorded omission and not a failure.


## Draw seven, the prep light swap: attempted, measured, rejected

Draw seven carries the row the right way round image-relative and the edge light the wrong way round, so the
plan was to swap the light in prep rather than draw again. It was attempted on the untouched raw and it does not
come out clean. The attempt, its numbers and its crops are kept under
`NERO/raws/war_claws/MASTER/paste_lean7_6b9122c3/prep_lights_swap/`, and the frame it produced is kept there
named `_REJECTED` so nobody runs it again by mistake.

This section answers the ruling directly above: the prep swap it assumes was attempted and it does not
come out clean, so the corrected light the ruling expects is not available from this raw.

The ruling carries the flipped pair as red 1014, violet 648, and that pair came from a variant of the recipe.
Measured again on the untouched raw with the recipe used on every draw, the pair is red 977.4, violet 748.1, and
a value floor on the family moves it only as far as 994/661, so 1014/648 is not reproducible from this raw with
the recipe as written. The direction, and therefore the deviation, is the same either way, and the pair used
from here on is red 977.4, violet 748.1.


Method, tool `NERO/tools/swap_rim_lights.py`: masks from the same recipe every draw is measured with (red
`S>0.35` and `H<25` or `H>340`; violet `S>0.35` and `250<H<310`, PIL uint8 HSV), then one rotation by the
median-hue difference between the families, red 355.8 degrees and violet 259.8 degrees, delta -96 degrees,
applied in float HSV so saturation and value are carried through unchanged. Measured on the output: 0 px
changed outside the two masks, max change in S 0.0, max change in V 0.0, raw untouched at
sha256 `77b3446a`.

What the swap does get right. Red centroid x 977.4 (50,595 px) to 729.8, violet centroid x 748.1 (58,584 px) to
945.2, against an axis at 777.2, so red lands left of the axis and violet right, the way the canonical base form
and both masters show it. Cyan 9,391 px before and after, 9,386 of it in the weapon station box both times.
Gold 1 px before, 4 px after. Subject box, margins 365/418/14/21 and the border ring (25,536 px) identical to
the raw. The shoulder rim shows no banding or posterising at 3x.

Why it is rejected, two reasons.

The violet light and the character's violet shadow are the same colour. The light's own core runs to hue 245,
below the family's 250 edge, so the core stays unrotated and comes out as a navy blotch inside the new red rim,
which the 6x crop shows plainly. Widening the band to 235 does catch the core, and it also catches 39,579 px of
armour shadow, taking the violet family from 58,584 to 98,163 px and the gold count from 1 to 267: that is a
repaint of the armour, not a light swap. There is no hue or saturation cut that separates the light from the
shadow, and the light's dim falloff cannot be told apart from shadow at all, so the residue is not a threshold
to tune, it is the frame.

The hair's violet underlayer is design, not light: the canonical base form carries it violet on both sides of
the head. A literal family rotation repaints it red. Excluding it, 11,233 px lying above the collar line, keeps
the hair right, and that exclusion is itself a spatial edit rather than a colour operation.

So draw seven keeps its flipped light, and the light is recorded as a stated deviation on the master: red
centroid x 977.4 on the right of the axis and violet x 748.1 on the left, against the canonical's red left,
violet right. **Draw seven is the war_claws master with that deviation stated**, ruled by main on 2026-12-09.
The reasoning: the row is a fact about the weapon's design and the light is a fact about the scene, and on a
route where the row is a coin toss, the weapon right and the rim wrong is the better trade. The row on this draw
is unaffected and stays as read above. How the deviation was judged is the size ladder at the end of this file.

This section's earlier verdict, that the draw was not a master, was the measurement's recommendation and not the
close; the master entry above is the close. The split is written once in `MASTER_METHOD.md`, "A lane's verdict on a
frame is a recommendation, and the close is the ruling".

## How a master-size deviation is judged: the size ladder

Ruled by main on 2026-12-09, out of the war_claws light, and it is the test for every future deviation rather
than an argument each time.

**A deviation that is visible at master size and gone at pack scale is a number and not a defect.** Measure it
on the ladder, from the family's own pack scale upward, and record the smallest size at which it reads.

The ladder as measured on the war_claws light, three figures side by side, one recipe on all three (red centroid
right of its axis on draw seven, left on both accepted masters): plain at 1024 px per figure, findable at 512 px
if you already know it is there, gone at 256 px and below. 256 px is pack scale.

Why the instrument is a comparison and never a single master. A flip inside one family is self-consistent,
because every frame of that family derives from the one master, so it can only ever read against another
family. The pack-scale comparison is the right instrument for that reason, and a master looked at on its own
cannot answer the question at all.

Evidence: `NERO/docs/evidence/cmp_master1024.png`, `cmp_pack256.png`, and `cmp_series.png`, which is the same
three at 512, 256, 128 and 96 px per figure from the top down, with nothing annotated.

## The feature check: one measure landed, two went back, and the numbers that sent them

Built 2026-12-09 after the phrase check proved it measures the sentence and not the frame: the war_claws eighth
draw passed twelve text requirements while its drawing came back with the claw row mirrored and the claws off the
fist. `NERO/tools/feature_check.py` measures a feature in the frame at a named station, and `master_check.py` folds
its result into the same verdict as the geometry and the background, so a frame with clean margins and the wrong
claw row fails once and not twice.

**Landed: the claws' attachment at the knuckle.** Station: the claw row, the crystal cluster at the fingertip end,
against the dark plate mass directly above it. Defined on the reference first, where the claw row x 300-436 sits
100 percent inside the fist x 205-505. Criterion: at least half the claw row's width overlaps the fist. Run on the
four draws afterwards, it reproduces the reads exactly: draw four 100 percent, pass; draw six 47 percent, fail;
draw seven 72 percent, pass; draw eight 0 percent, fail. The accepted master measures 69 percent and passes, with
the station and the number printed in its notes.

**Went back: the hook's side in the claw row.** The obvious measure, taking the shallowest of the four claws and
asking which side of the row it sits on, gives the right answer on the reference by 4 px: the hook bottoms at
y 1143 against the three long claws at 1156, 1164 and 1165. A measure whose separation on the reference is 4 px on
a 1196 px sheet is noise, and run on the draws it was right on four, six and seven and wrong on eight. It stays a
read, and the reason is that the reference itself does not separate the two states by more than the measurement
error.

**Went back: the horn count at the elbow end.** Counting separate cyan edge runs in the top quarter of the weapon
gives six on the reference, where the read counts two horns, and two to seven across the draws. The seams are the
same colour as the horn edges, so the components do not correspond to horns, and the count stays a read. A count
that comes out six where the reference has two is not a measure of the horns.

So the instrument answers one question today, and the two it cannot answer are recorded rather than approximated.

## Region read: doom_axe master draw, prompt commit 0c143faa, draw commit = the commit that adds `NERO/raws/doom_axe/MASTER/paste_e3bd2682/`

Raw: `NERO/raws/doom_axe/MASTER/paste_e3bd2682/01_raw.png`, served 1600x1600 webp, 256006 bytes, from
`gallery/image_20261209_153506.webp`. Prompt `NERO/prompts/weapon_showcase/doom_axe_t1.txt`, 8374 characters,
sha1 `e6c2d480`; flattened 8364, sha1 `e3bd2682`, and the composer text hashed inside the page at
`e3bd2682c018d3e260b2d9d2fd3d63b3d4fec675`, equal to the flattened file, before the single send. One send on a
fresh page load, send clicked 15:34:28, image landed 15:35:06. **Gate FAIL, two reasons:** the top margin is 7 px
against the 8 px floor (margins 244 left, 226 right, 7 top, 9 bottom), and there is a second object of 2999 px at
box [244, 517, 364, 600].

1. **The edge band is in the frame, and it runs the whole outer arc.** The pale cream-white family's largest
   component is 54136 px, x 589-1310 by y 60-1056, running from the head's lower tip up round the top of the arc
   to where the edge meets the winged head. The measure reads **0.634 of the frame height** against the
   reference's 0.374 and a floor of 0.19, so it clears the floor by more than three times. This is the feature the
   committed master does not carry, and this is the first doom_axe drawing where it is present.
2. **The band number is the band plus a halo, so it says the band is there and not that it is a band.** Measured
   across the arc the component is 15 px thick at x 700, 32 px at x 900, and 52 px at its widest, against a
   reference band of 18 px on a 1308 px sheet, which scales to about 22 px here. The excess is a cream-white glow
   that merges with the band on the inner side of the upper arc, the wedge visible in `mask_pale.png`. A later
   draw whose band is right and whose halo is not would read lower without being worse, so the number is evidence
   of presence and not of width.
3. **The flame is one continuous sheet, and it reaches as far as the reference's does.** The teal-cyan family
   resolves into 738 components, of which the largest is one connected mass of 62858 px, x 711-1372 by y 9-955,
   span 1154 px, and its farthest point is **259 px from the band** against the reference's 256. It is a
   continuous sheet with tongues and deep notches between them, not discrete spikes with white gaps. The 738 is
   not a tongue count: the small components are edge pixels, the blade's own cyan rim and the butt gem, so the
   tongue count stays a read, by the rule that sent the war_claws horn count back.
4. **The back wing's flame came off the wing, and it is the second object.** The wing's flame is at x 328-485 by
   y 578-786 and is attached, 10919 px. A separate wisp of 2722 px sits at x 245-363 by y 518-599 in white space,
   in contact with nothing, and it is the gate's second object at 2999 px on the non-white mask. The block asks
   for the back wing with its own flame curling off it, and the flame arrived in two pieces.
5. **The frame: 7 px at the top is the flame's own tip, 9 px at the bottom is a boot.** The topmost pixels are
   38 px at x 1319-1328, teal at mean RGB (141,185,179), so the outer flame's upper tip is what comes inside the
   floor. The bottom 9 px is a boot sole at x 797-800. Nothing crosses an edge and nothing is cut, so this is the
   margin failure of the same 1 px class as the war_claws eighth draw, not a clipped drawing.
6. **Handedness: PASS.** The crescent opens to the right, its broad glowing edge on the right and the pointed back
   wing with its pedestal and skull on the left, which is the declared side; `master_check.py` measures it on the
   right.
7. **Skulls, cut-outs, collar boss, wrap and butt.** Two skulls, one on the pedestal under the spiked finial at
   the head's left above the blade's top edge and one in the spiked collar boss below the head at the centre. One
   three-lobed cut-out on the blade side and one arched keyhole notch below the centre. Spiral wire wrap with
   ribbed rings in the lower half of the shaft, and the winged butt cap with the bright cyan diamond gem pointing
   down between the feet (cyan 1095 px at x 784-813 by y 1480-1549). Pale blue scrollwork fills the blade face.
   All agree.
8. **Colour and background.** No gold on the weapon: 31 gold pixels in the whole frame, 1 of them more than
   150 px right of the body axis at 810, the rest on the armour where the character block puts them. Clean white
   ground, R1 passed. 16 holes inside the drawing, 18 specks outside it, and 2 artefacts under the 200 px floor
   whitened in the clean copy and logged in `ARTEFACT_LOG.md`.

**The gap is closed and the draw is not a master.** The band and the flame are the two features the committed
master lacks and this drawing carries both, the flame as one mass at the reference's reach, so the instrument that
could not answer the doom_axe question now answers it. Two composition failures keep it from being a master: the
outer flame's tip stands 7 px from the top edge, and the wing flame floats free of the wing as a second object.
Both are answered by a sentence about the frame and about the flame staying attached, not by moving the floor. If a
draw clips, it clips, and the answer is a composition sentence or another draw. Recommendation, not a close: do
not take this as the master, write the two sentences and draw once more.

## Withdrawn: doom_axe `master_doom_axe.png`, 2026-12-09

Withdrawn as a weapon master at main's ruling. Not deleted, not hidden, and no measure was moved to make it
pass. Three numbers, in the order they were found:

- **Band:** the largest pale component is 19 px, 2 px thick, at x 502-513 y 350-351, so the edge band runs
  11 px and 1 percent of the frame height against a floor of 19 percent (194 px on 1024).
- **Head:** the whole head measures 199 px on the 1024 frame, one pixel under the chord measure's 200 px
  floor. The band requirement asks the band alone for 194 px, so the band cannot fit inside this head. That
  contradiction is the finding: the requirement was written against a weapon-only reference and this sheet is
  a portrait, so the sheet fails on composition before any measure reaches it.
- **Side:** the head is the reference mirrored. The reference's band centroid is 209 px left of its haft at
  the band's own height (fit x = -0.1056y + 481.7, 36 strict rows, median run 12 px); the master's steel face
  sits 70 to 85 px right of its haft with the back wing on the left, and the reference's back wing is on the
  right. The declaration says left.

The gate now fails it on the band feature and on handedness, with both numbers in the failing lines. The
family's master is the next draw the lane lands. Block record: `NERO/docs/weapon_blocks/doom_axe.md`,
including the minimum head size derived from the band requirement.

Also recorded here, from the same audit: the chord measure was validated twice on the painted reference that
day, 203.9 px left at 18.8 degrees from the pale band and 201.5 px left at 20.7 degrees from an independent
low-chroma mask. Two masks agreeing to 2.4 px and 1.9 degrees is the only cross-check the chord has.
## Region read: doom_axe master draw 2, prompt commit 4fb96fd, draw commit = the commit that adds `NERO/raws/doom_axe/MASTER/paste_9332d46d/`

Raw: `NERO/raws/doom_axe/MASTER/paste_9332d46d/01_raw.webp`, served 1600x1600, 206060 bytes, sha256
`0e7756c7f561d0bc1f3a347184f5b8402cb4ff1dfb7f01d20ee78c49273f0301`. Prompt
`NERO/prompts/weapon_showcase/doom_axe_t1.txt`, 8702 characters, flattened 8692, sha1 `9332d46d`; the composer
text hashed inside the page at `9332d46d0dd232550c2922c747b620bb16afeb7d`, equal to the flattened file, before
the single send. One send on a fresh page load, send clicked 15:44:30, image landed 15:44:53, page
`https://www.meta.ai/prompt/634544d5-e426-4833-9f46-36e53bcceabb`. **Gate FAIL, two reasons:** the top margin is
0 px against the 8 px floor (margins 485 left, 485 right, 0 top, 37 bottom), and there is a second object of
294 px at box [1096, 288, 1109, 321].

1. **The side is right, and it is the chord measure that says so.** Chord (792,57)-(602,791), 14.5 degrees off
   vertical, bulge (488,423) **202.6 px left of the chord**, against the reference's 203.9 px left at 18.8
   degrees. The two numbers sit 1.3 px apart. This is the first doom_axe draw the chord measure has been applied
   to, and the distinction that matters all day is that it agrees with the reference and not only with the
   declaration: the previous draw measured 476.1 px on the other side of the same instrument, so the instrument
   separates the two drawings rather than passing whatever it is given.
2. **The band is in the frame, and it comes apart in the middle.** The pale family's largest component is 17,743
   px, x 516-833 by y 223-813 (the gate's own mask reads 17,242 px, 31 px thick). Across the arc it measures 42
   px at y 300, 32 px at y 420, then **two runs, 10 px and 14 px, at y 500**, 12 and 9 at y 600, 9 and 13 at y
   700, and 47 px again at y 780: the band's own edge and the cream halo beside it separate over the middle of
   the arc. The floor is on the arc's length, so this does not move the reading, and it is worth recording that a
   later draw could lose the band's middle and still clear the floor on its ends.
3. **The flame is attached, and it is shorter than the reference's.** The teal-cyan family is 95 components, of
   which the largest is 43,753 px, x 486-847 by y 1-828, span 827, **touching the band (0 px) and reaching 222
   px off it**. The reference's reach is 256 px on a 1308 px sheet, which scales to about 313 px here, so this
   flame is roughly 70% of the reference's proportional reach. It reads as a continuous sheet with tongues, not
   as separate spikes.
4. **The wing's flame came apart again, and this time the gate counts it.** The attached part is 14,312 px, x
   1002-1111 by y 325-653. A detached fleck of 243 px sits at x 1096-1108 by y 290-321, in white space, and it
   is the gate's second object at 294 px on the non-white mask. A third fleck of 49 px sits at x 813-816 by y
   32-48 beside the top flame, under the 200 px floor and logged in `ARTEFACT_LOG.md`. The finish sentence asking
   for one continuous attached plume with no free-floating wisp did not hold on this draw either.
5. **The frame: the flame crosses the top edge.** Row 0 carries 7 ink px at x 798-804, mean RGB (143,236,228),
   which is the outer flame's own tip arriving at the edge rather than stopping short of it. Subject box height
   1563 px, 97.7% of the canvas. Two draws in a row have now landed at 7 px and at 0 px, so the headroom sentence
   as written is not producing headroom, and the next answer is a sentence that puts a named gap above the tip,
   not a third draw with the same words.
6. **Colour, gem and ground.** No gold on the weapon: 5 gold pixels in the whole frame, all on the armour at
   x 616-646 by y 1294-1503. The butt cap's cyan diamond is 315 px at x 785-814 by y 1436-1499. Border white
   0.9989, ground clean.
7. **What agrees by eye, against the reference.** The crescent's mass and its broad glowing edge lie left of the
   haft with the crescent opening right; the winged gothic head carries the skull and the spiked finial on the
   back wing; the collar boss skull sits below the head; the shaft has its spiral wire wrap and ribbed rings in
   the lower half; the winged butt cap holds the cyan diamond; pale blue scrollwork fills the blade face.

**The side is fixed and the draw is still not a master.** The chord measure puts it on the declared side, 1.3 px
from the reference's own number, which is the first time this family has drawn on the right side. Two hard gates
still refuse it: the outer flame's tip sits on the top edge at 0 px, and the wing's flame has a 294 px piece
floating free of it in white space. Both are composition, both take a sentence, and neither takes a floor.
Recommendation, not a close: do not take this as the master, put a named white gap above the flame's tip and say
the wing's flame may only leave the wing where the wing ends, then draw once more.

## Region read: doom_axe master draw 3, prompt commit = the commit that adds the flame sentence and the wing-flame sentence, draw commit = the commit that adds `NERO/raws/doom_axe/MASTER/paste_de7eb712/`

Raw: `NERO/raws/doom_axe/MASTER/paste_de7eb712/01_raw.webp`, served 1600x1600, 220608 bytes, sha256
`153991cecb69adf3980368582dd74e708dd095c829c49d7c47c0fb55e5aea50a`. Prompt sha1 `de7eb712`, 9195 characters
flattened, composer read back identical, one paste and one send on a fresh page, page
`https://www.meta.ai/prompt/86793b43-c8d1-4c36-a468-0d63dd6681a3`. This is the draw with the approved composition
sentence (five sixths of the image height) and the approved wing-flame sentence. **Gate FAIL, two reasons:** the top
margin is 7 px (margins 435 left, 468 right, 7 top, 29 bottom) and there are two second objects, 1388 px at box
[472, 657, 531, 734] and 503 px at [526, 730, 556, 762].

1. **The composition sentence did not move the subject.** Subject box height is 1563 px, 97.7% of the canvas, the
   same number as draws 1 and 2 under different composition words. The sentence moved the top margin by 7 px and
   nothing else. Three draws at one subject height is the evidence that the words are not the lever on this route.
2. **The side is on the declaration, and the chord number is not comparable with the reference's.** Chord
   (639,9)-(570,810), 5.0 degrees off vertical, bulge (437,489) 160.1 px left of the chord. The caveat is load
   bearing: this draw's flame core is white-hot, the pale family swallowed it, and the chord's upper tip is the
   flame's tip at y 9 rather than the crescent's. So 160.1 is a measurement of a different shape than the
   reference's 203.9 px left, and the two numbers must not be quoted against each other.
3. **The free-floating pieces moved from the flame to the band.** The two second objects are pieces of the
   crescent's glowing band fringe on its lower-left arc, not flame wisps, and the wing-flame sentence held on the
   large plume (four small flecks of 113, 16, 15 and 5 px remain off the wing at x 1065-1103, y 297-449).
4. **Why the band fragments, with the reference as the control.** The gate's ink predicate is (max channel < 245)
   or (chroma > 26), so a near-white low-chroma pixel is ground. Applied to the band's own pixels: the reference's
   band is 15333 px and the gate keeps 13971 of them, 91%, as ONE piece of 13954 px. Draw 2 keeps 61% as one piece
   of 10792 px. This draw keeps 57% and splits into SEVEN pieces at or above 200 px: 3654 px at [467,418,693,822],
   2525, 2393, then 748 px at [472,657,531,734] and 320 px at [557,751,597,780], which are the gate's two objects.
   The cause is the band's colour: mean RGB (189,240,218) on the reference, (220,253,234) in draw 2 and (219,244,229)
   here, with near-white pixels inside the band at 0.0%, 0.3% and 1.0%. The reference does not trip the same boxes,
   so the fringe is a draw defect and the lever is the band's colour, not a gate tolerance.
5. **The flame is at the reference's proportion on this draw.** Flame top y 13, band top y 125, so the flame rises
   112 px above the crescent's top, against the reference's 97 px on a 1308 px sheet. Against the weapon head's
   height, hand-read from the finial's tip (y 275) to where the head's mass ends (y 560), that is 112/285 = 0.39,
   against the reference's 97/302 = 0.32 and draw 2's 222/395 = 0.56. So this draw's flame is not oversized, and
   the flame is not the mechanism behind the band fringe.
6. **Band, colour and ground.** Band runs 696 px, 44% of the frame height (floor 19%), largest pale component
   17204 px, 28 px thick. No gold anywhere on the frame (0 gold pixels). The butt cap's cyan diamond is 595 px at
   x 772-798, y 1413-1474. Nine artefacts under the 200 px floor, logged in `ARTEFACT_LOG.md`.

**Refused, and the two failures are different in kind.** The frame failure is a route property: three draws, one
subject height, and the words do not touch it. The band failure is this draw's own: its band is whiter than the
reference's and the gate's white predicate cuts it into pieces, where the reference stays in one piece at 91%.
Recommendation: do not take this as the master; the band's colour is the lever for the fringe, and the frame needs
a different mechanism than a composition sentence.


## Region read: doom_axe master draw 4, draw commit = the commit that adds `NERO/raws/doom_axe/MASTER/paste_123ae5ec/`

Raw: `NERO/raws/doom_axe/MASTER/paste_123ae5ec/01_raw.webp`, served 1600x1600, 257680 bytes, sha256
`b8c842f7e847e2a13018bdec8bca2ee51d6be84c0df663b2e81089442d0f3447`. Prompt sha1 `123ae5ec`, 8989 characters
flattened, composer read back identical, one paste and one send on a fresh page, page
`https://www.meta.ai/prompt/1552d65b-d8a8-4f11-990d-b8af4a5ccb4d`. This draw carries the approved sentence "The
flame stays inside the head's silhouette and does not rise above the crescent's highest point" in place of the
headroom sentences, with the wing-flame sentence kept. **Gate FAIL, one reason, plus a mirrored side:** it clips at
0 px on the right (margins 281 left, 0 right, 21 top, 53 bottom), and the chord puts the weapon on the right of the
declaration.

1. **The new sentence worked at the top and the frame moved its failure to the right.** Top margin went from 7 px
   to 21 px and the subject box came down from 1563 px to 1525 px, 95.3% of the canvas, so the topmost ink is no
   longer the flame. The clip is now the weapon's own outer point on the right edge at 0 px.
2. **The side flipped, and it is the haft that moved.** Chord (1247,280)-(904,852), 31.0 degrees off vertical,
   bulge (1322,677) 268.5 px RIGHT of the chord, against a declaration of left. The haft runs diagonally across the
   body with the head at the top right, which is also why the chord sits 31 degrees off vertical: inside the 45
   degree limit, so the measure answered rather than refused, and the answer is right and the drawing is wrong.
3. **No second object.** One speck of 11 px at box [1203, 774, 1207, 777], under the floor and logged. Band runs
   666 px, 42% of the frame height, largest pale component 23570 px, 30 px thick.
4. **The character's head is covered.** The figure wears a spiked helm or hood with the face hidden, against the
   identity lock's bare head. That is `character_drift.py`'s measure and foundation's lane, recorded here because
   it is on this sheet and it is not the weapon's failure.

**Refused on the side and on the frame.** The side was settled on draw 2 and a composition change moved it, so on
this route the side is not stable across composition changes and every draw has to be measured rather than assumed.
Recommendation: do not take this as the master.
