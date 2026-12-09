# Artefacts removed from masters

A second component under the 200 px floor in `GATE_RULES.md` R2 is an artefact: it is whitened by the
clean path, and it is recorded here so the removal is visible rather than silent. A component at or
above 200 px is a second object and fails the frame; it is not logged here, it is refused.

| date | master | area | box (x0, y0, x1, y1) | action |
| --- | --- | --- | --- | --- |
| 2026-12-09 | `NERO/weapons/twin_fangs/master_twin_fangs.png` | 6 px | 463, 644, 464, 646 | whitened by the clean path |
| 2026-12-09 | `NERO/weapons/twin_fangs/master_twin_fangs.png` | 1 px | 285, 699, 285, 699 | whitened by the clean path |
| 2026-12-09 | `NERO/weapons/twin_fangs/master_twin_fangs.png` | 1 px | 561, 187, 561, 187 | whitened by the clean path |
| 2026-12-09 | `NERO/weapons/twin_fangs/master_twin_fangs.png` | 1 px | 580, 165, 580, 165 | whitened by the clean path |
| 2026-12-09 | `NERO/raws/doom_axe/MASTER/paste_e3bd2682/01_raw.png` (draw, not a master) | 9 px | 567, 1102, 570, 1104 | whitened by the clean path |
| 2026-12-09 | `NERO/raws/doom_axe/MASTER/paste_e3bd2682/01_raw.png` (draw, not a master) | 5 px | 502, 524, 503, 526 | whitened by the clean path |

Nine pixels in total, all of them outside the figure. The figure's own pixels are unchanged: the cleaned
file differs from the delivered one at exactly those nine pixels, and its alpha channel is kept, so the
ground is still transparent. The row is not retro-failed for an artefact.
| 2026-12-09 | `NERO/raws/doom_axe/MASTER/paste_9332d46d/01_raw.png` (draw, not a master) | 169 px | 1081, 261, 1091, 282 | whitened by the clean path |
| 2026-12-09 | `NERO/raws/doom_axe/MASTER/paste_9332d46d/01_raw.png` (draw, not a master) | 49 px | 813, 32, 816, 48 | whitened by the clean path |
