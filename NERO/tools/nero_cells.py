#!/usr/bin/env python3
"""The two cells, declared once, in a module both the measuring code and the prompt code can read.

They live here rather than in limb_spec because weapon_model renders canvas sentences and limb_spec imports weapon_model,
so a constant in either would be a circular import or a second copy. A cell is declared as inputs - canvas, ground line,
figure height, centre line, edge margin - and every number a prompt states is computed from those. No fractions: a share
of the canvas that exists only to produce a px number is the defect this module replaces, because the share and the px
then disagree the first time the cell moves and nobody can see which one the drawing obeyed.
"""

# The gameplay cell: the weapon needs the room, so the figure is 900 px with its soles on a ground line at 1360, leaving
# 460 px above the crown for a 620 px reach to swing through, and 176 px below the soles. The centre line is 758 and it is
# NOT canvas/2, which is 768 - ten pixels that would have been quietly wrong in every frame of the library.
CELL_DEFAULT = {"canvas": 1536, "ground": 1360, "figure": 900, "centre": 758, "edge": 40}

# The showcase cell, kept deliberately at the numbers the showcase sprites were drawn and approved at. A showcase is not a
# gameplay frame and is not rebuilt when the gameplay cell moves.
CELL_SHOWCASE = {"canvas": 1024, "ground": 968, "figure": 717, "centre": 512, "edge": 40}


def limits(cell):
    """The pose limits a cell allows: centre line to edge margin, and ground line to edge margin."""
    return cell["centre"] - cell["edge"], cell["ground"] - cell["edge"]
