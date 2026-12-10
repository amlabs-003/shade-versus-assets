# What a row's filename says about which build it is

Written 2026-12-10, when two builds of the same row began to share one directory. The convention is
the only thing that separates them, so it has to be written down rather than remembered.

A cell in the filename (`row_ATTACK_1_6x1536.png`) means the row was built **before** the per-row cell
ruling and was composed at the cell in its name. No cell in the filename (`row_ATTACK_1.png`) means the
row was built **at its own cell**, and the exact cell is in the sidecar beside it.

A rebuilt row does not carry a cell in its name even when its cell is the default 1536. The absence of
the cell is the signal that it is a rebuilt row; a 1536 in the name would make a rebuilt row look
pre-rebuild, which is the one thing the convention exists to prevent.

Beside the row:

- `shadow_blade_t3_<ANIM>.provenance.json` belongs to the current row of that name.
- `shadow_blade_t3_<ANIM>.pre_rebuild.provenance.json` belongs to the pre-rebuild row, and says so in
  its own name so the live name stays free and no swap is ever needed.
- `NERO/manifests/superseded/` holds files that are records of a run that was never delivered. A file
  there must not be paired with a delivered sheet or used as evidence about one; each carries a
  `superseded` block at the top of its JSON saying what it is and what replaced it.

The sidecar, not the filename, is the authority on the cell, the ground, the angle and the frame
count. A name is a label a person reads at a glance; the sidecar is what a gate reads.
