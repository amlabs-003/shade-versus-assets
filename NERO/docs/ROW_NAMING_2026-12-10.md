# What a row's filename says about which build it is

Written 2026-12-10, when two builds of the same row began to share one directory. The convention is
the only thing that separates them, so it has to be written down rather than remembered.

A cell in the filename (`row_ATTACK_1_6x1536.pre_rebuild.png`) means the row was built **before** the
per-row cell ruling and was composed at the cell in its name. No cell in the filename
(`row_ATTACK_1.png`) means the row was built **at its own cell**, and the exact cell is in the sidecar
beside it.

A rebuilt row does not carry a cell in its name even when its cell is the default 1536. The absence of
the cell is the signal that it is a rebuilt row; a 1536 in the name would make a rebuilt row look
pre-rebuild, which is the one thing the convention exists to prevent.

A sheet may also carry `.pre_rebuild` in its own name, as `row_IDLE_6x1536.pre_rebuild.png`, once its
rebuilt counterpart exists or is imminent. The marker is the stronger of the two statements: the cell
says which build composed the row, and `.pre_rebuild` says a live row is coming or already here. An
unmarked cell name is not evidence that a row is live.

As of this commit, thirteen sheets carry a cell and `.pre_rebuild` - HIT 3, BLOCK 4, FALL 4, GET_UP 5,
DEATH 6, VICTORY 6, RUN 8, IDLE 6, WALK 8, JUMP 6, ATTACK_1 6, ATTACK_2 8, SPECIAL_ATTACK 10 - and none
carry a cell without a marker. Thirteen rebuilt rows carry no cell at all, the same thirteen, each with its
cell in the sidecar beside it, so both builds of every row in the directory are recorded and a reader does
not have to read a name to know which one they have. That is a dated statement about the tree rather than a
rule. It went stale once, when the last seven rebuilt rows landed, and it will go stale again the moment
another row is rebuilt: that is the statement doing its job rather than a reason to stop writing it,
because the only version worth keeping is one a reader can check against the tree in front of them.

Beside the row:

- `shadow_blade_t3_<ANIM>.provenance.json` belongs to the current row of that name.
- `shadow_blade_t3_<ANIM>.pre_rebuild.provenance.json` belongs to the pre-rebuild row, and says so in
  its own name so the live name stays free and no swap is ever needed.
- `NERO/manifests/superseded/` holds files that are records of a run that was never delivered. A file
  there must not be paired with a delivered sheet or used as evidence about one; each carries a
  `superseded` block at the top of its JSON saying what it is and what replaced it.

The sidecar, not the filename, is the authority on the cell, the ground, the angle and the frame
count. A name is a label a person reads at a glance; the sidecar is what a gate reads.

## A record that names a path is making a claim about the tree

A file that points at another file has to be checked against the tree at the moment it is written, and
again whenever the tree moves. A pointer that reads as current and resolves to nothing is worse than no
pointer at all: a reader follows it and finds a gap where they expected a fact, and nothing in the
record says the pointer went stale. This is the same fault as a gate that discovers its inputs by
filename pattern and reports a pass after finding none of them. Where a record does name a path, it
carries the commit it was checked at and the result of the check beside the path.
