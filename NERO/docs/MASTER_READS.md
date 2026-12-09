# What each master actually is

One line per master, and the line says what it passed and what it did not. A frame gate is a set of
mechanical checks: alpha, framing, specks, prompt-set agreement, handedness against the declared side. It
does not judge whether the drawing matches the reference. "Cleared the gate" and "clean" are different
claims and this file never lets one stand in for the other.

From 2026-12-09, a commit that records a master says in its title which of the two it is: "gate only" or
"clean".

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
