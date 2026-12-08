# Weapon repair kit: put the master's weapon head on a frame's own haft

Three files plus two docs. Everything here is measured on the doom_axe IDLE row (six frames) and the
numbers in this README come from that row.

| file | what it is |
|---|---|
| `hand_locator.py` | the geometry: haft rod, socket, grip, canonical head mask, refusals |
| `axe_repair.py` | the compositor: cut the master's head, rotate and pin it, erase, paste |
| `repair_harness.py` | the assertions, the metrics, the outputs and the sheet |
| `HAND_LOCATOR.md` | interface doc for the gate and the foundation lane |
| `README.md` | this file |

## Run it

```
python3 NERO/tools/repair_harness.py --frames DIR --master <master frame name> --out DIR
```

Writes every frame repaired, the master untouched, a `sheet_3x2.png` and `metrics.json` into `--out`.
Exit status is 1 if any frame refused or any assertion failed, 0 otherwise. A refusal names the
frame and the box it tried, and that frame is copied through unrepaired rather than guessed at.

Single frame:

```
python3 NERO/tools/hand_locator.py --frame F.png --json        # grip point, haft angle, or a refusal
python3 NERO/tools/hand_locator.py --frame F.png --mask        # writes F_headmask.png
```

```python
import hand_locator as HL
mask, info = HL.head_mask(frame)                  # canonical head mask
g = HL.locate_hands(frame)                        # grip + haft angle, or a refusal
r = HL.head_mask_for(frame, master)               # mask + socket + master socket + dtheta
```

## The pipeline

1. Read the frame's haft as a straight rod, and the grip as the isolated bulge on it beyond the body.
2. Cut the master's head: everything on the head side of the master's socket.
3. Rotate it by the difference in haft angle and pin the master's socket onto this frame's socket.
4. Erase this frame's own head to white ground.
5. Paste the master's head with bilinear alpha.

The frame's own haft, pommel and hand are not touched. The head is the only part of the weapon that
sits over white ground, so it is the only part that can be replaced without inventing pixels; the
haft crosses the coat and passes through the fist.

## Assertions, and what each one proves

| assertion | proves |
|---|---|
| **A1 ground_clearance** | the erased head region is at least 2 px from any body pixel, so filling it white is provably ground and not an invented patch of coat. Measured 12.1 to 12.2 px on all five frames. This is the assertion that stops a white notch appearing at the coat edge. |
| **A2 untouched** | every pixel outside the erase mask and the paste mask is bit-identical to the input, so "everything else untouched" is a fact about the pixels rather than a claim about the method. |
| **A3 head_landed** | the head centroid recomputed from the finished frame sits within one haft width (8 px) of the warped master head's centroid, so the paste landed where the locator says the head is. Measured 1.6 to 2.4 px. The mask IoU is also reported (0.921 to 0.930) but is not the assertion: the head mask is defined by the socket, and the socket is refitted from the repaired pixels, so a few percent of mask disagreement is the definition moving, not the paste moving. |
| **A4 one_head** | the finished frame's head region is a single connected mass, so no fragment of the frame's own head survived beside the master's. |

A1 and A2 are the two that make the row trustworthy. A1 is the one that would have caught the
phantom plate in the earlier attempt, and A2 is the one that catches any accidental edit outside the
weapon.

## Measured on the doom_axe IDLE row

| frame | grip read | haft vs master | head mask IoU before -> after | area ratio after |
|---|---|---|---|---|
| f02 | (626.4, 290.6) | +0.12 deg | 0.616 -> 0.925 | 0.990 |
| f03 | (626.5, 286.9) | -0.32 deg | 0.607 -> 0.930 | 0.978 |
| f04 | (625.6, 312.7) | +2.18 deg | 0.616 -> 0.910 | 0.999 |
| f05 | (618.1, 287.1) | -3.06 deg | 0.653 -> 0.954 | 0.980 |
| f06 | (623.2, 303.7) | +3.58 deg | 0.403 -> 0.902 | 0.979 |

Six separately generated frames, each read by its own rod and its own thickness profile, put the
grip inside a 26 px spread. All five repaired frames clear the compact_head gate threshold of 0.85.
0 refused, 0 assertion failures.

The same repair measured through the gate's own head box instead of the canonical head mask reads
0.807 to 0.917, because the box is clipped at x = 411 and drops 40 percent of the head. Use
`HL.head_mask` and the two numbers become one number. Detail in `HAND_LOCATOR.md`.

## Two things the row needs from the matte, not from this kit

**Enclosed white.** The crescent's hollow is white ground enclosed by the blade, the haft and the
pauldron, so a matte that floods white from the border leaves it opaque and it reads as a white
pocket against a dark ground. The master carries 5,759 px of enclosed white in 42 regions. The
repaired frames carry the master's hollow (about 3,300 px near the head) because the pasted head
brings it, and 0 px of it lies inside the head mask, so the paste neither covers it nor creates it.
`HL.ground_pockets(frame)` returns those pockets so the matte can punch them. Checked over a dark
ground with the pockets punched: the hollow reads as ground in all six frames. Without punching it
reads white in the master too, so it is a property of the source frames, not of the repair.

**Antialiased edges.** The boundary between white ground and the figure is grey (around 159, 139,
143 on the blade edge), not pure white, so a binary white-threshold matte keeps it opaque and it
reads as a faint light outline over a dark ground. Present in the master and in every source frame.
A luminance-based alpha at the boundary is the fix; it is not a repair problem.

## Limits

The locator is haft-anchored: it finds the hand that is on the weapon and only that hand. It refuses
rather than guessing, and it names the frame and the box. A pose-free version was built first and did
not work; the numbers are in `HAND_LOCATOR.md` so nobody rebuilds it.

The repair replaces the head, not the whole weapon. Replacing the haft would mean reconstructing the
coat behind it and the hand over it, which the ground rule forbids; the repair refuses that trade
rather than guessing.
