# Block test: soul_reaper, 2026-12-09

Subject: `NERO/raws/soul_reaper/MASTER/block_test/01_raw.webp`, drawn 2026-12-09 from
`NERO/prompts/weapon_showcase/soul_reaper_t1.txt` with nothing attached, pushed as `98242e98`.
The prompt was verified before the draw: 4471 characters read back from the composer, all three
rewritten sentences present.

Judged against `NERO/reference/weapons/w_soul_reaper.jpg` at full size. Not against an accepted row
and not against the master it replaces; the previous master is kept as
`master_soul_reaper_prev_victory.png` and is a before-picture, not an authority.

Instruments: the pushed master re-run through `master_check.py` (PASS, 1 component, 146376 px, 14.0 %
of the canvas, matching the lane's own numbers), then pixel measurement on the 1600 px raw for blade
depth, taper and warm-tone pixels, plus inspection of 3x to 12x crops.

## 1 Construction: parts right, barbs wrong in number, shape and span

Present: one deep-curved blade; one jagged crown at the socket with a bright red core; a straight
dark haft; a spiked star ferrule at the butt.

Barbs: seven short scalloped barbs, all of them between the socket and mid-blade. From mid-blade to
the tip the spine is a plain ridge with no barb. The reference carries about ten long thin barbs
spaced along the whole spine, longest near the socket and shortening toward the tip, plus a few short
secondary barbs on the inner edge.

The crown's spikes are short where the reference's are long, and the reference's two crescent
counter-blades and trailing banner shards at the crown have no counterpart here. That is why the head
reads smaller than the reference's.

## 2 Silhouette: blade close, head undersized

Measured on the raw at full size: blade depth about 80 px over a 550 px chord, tapering 90 px to
53 px from socket to tip. Reference: about 70 px over a 500 px chord, tapering 77 px to 40 px. The
blade's own proportion and taper match.

What does not match is the head. The reference's crown throws long spikes and two crescent wings with
banner shards trailing, so the outline is spiky and winged at the top. Here the head is a compact
spiked collar and the outline is smooth. At a glance the family is right; the head is the undersized
part.

## 3 Ornament: came back right

Two chains, count exactly 2. A dagger charm on the left chain, a cross charm on the right chain, both
hanging clear of the body. Crimson ribbons spiralling and tattered along the haft. One collar above
the ferrule. This is the item that matched the block exactly, on count and on placement.

## 4 Glow: colour right, one material leak on the haft

Red core at the socket; red branching veining on the blade face; a bright red band along the cutting
edge. No violet, no purple, no aura.

Gold: none on the blade, the crown or the chains. On the lower haft there are two thin pale warm
lines, at x 798-807, y 1290-1310 and y 1330-1366 in the 1600 px raw, pixel values around rgb(105, 82,
69) to rgb(148, 132, 106); at 12x they are the same cream-gold tone as the armour's gold veins. The
reference's haft has no such line and the block forbade gold etching anywhere on the weapon, so this
is a leak, small and on the haft only.

## Verdict

The block is not a pass yet, and it is a revision of degree rather than a rethink: nothing invented,
every major part present, the ornament exact, the glow colour right. Three sentences to add, each
countable or shapeable:

1. Barbs: about ten backward-swept barbs spaced along the entire spine from the socket to within a
   short distance of the tip, longest near the socket and shortening toward it, the spine clean
   between them and never bare for half its length.
2. The crown: long thin spikes radiating past the blade's spine, each about a third as long as the
   blade is deep, and two crescent counter-blades, one sweeping back over the haft and one along the
   blade.
3. The haft: no gold, bronze or cream veining or etching anywhere on it; its only ornament is the
   crimson wrap and the torn ribbons.

Assembly stays on the bench until a drawing comes back with those three.

## Tooling

`prep_master.py` is not in this repo. `NERO/docs/MASTER_METHOD.md` line 52 and
`NERO/docs/BLOCK_TEST_PROTOCOL.md` line 21 both call `python3 /downloads/prep_master.py <family>`,
and the hardcoded `NERO/raws/<family>/MASTER/01_raw.png` is inside that file. Every `.py` on origin
main was searched for that path and for the name: nothing. The fix is one argparse change once the
file is pushed, and both doc lines should point at the repo copy instead of a downloads path.
