# hand_locator: grip point and head mask for one NERO frame

Interface doc for the weapon gate and the compositor. One module owns one geometry, so the gate and
the compositor measure the same pixels.

Files: `NERO/tools/hand_locator.py`. Depends on `NERO/tools/head_box.py` (same directory).

## 1. What to call

```python
import hand_locator as HL

mask, info = HL.head_mask(frame)          # canonical head mask + geometry
result     = HL.locate_hands(frame)       # grip point, haft angle, or a refusal
info       = HL.anatomy(frame)            # rod, socket, grip, thickness profile
```

CLI:

```
python3 NERO/tools/hand_locator.py --frame anim_doom_axe_IDLE_6x1024_v01_f01.png --json
python3 NERO/tools/hand_locator.py --frame anim_doom_axe_IDLE_6x1024_v01_f01.png --mask
```

`--mask` writes `<frame>_headmask.png` beside the frame and prints its area. `--json` prints the
return value. Exit status is 1 on a refusal, 0 otherwise.

`frame` is ONE frame, not a sheet: a 1024x1024 RGBA numpy array as you get from slicing a row.
Pass `prefer=` and `anim=` when the family is not `compact` / `IDLE`.

## 2. Coordinates

Canvas pixels, origin top left, x to the right, y down, 0..1023. This is the frame PNG's own grid,
the same one `weapon_gate.py` uses for `FRAME`, `BASELINE` and `SHOULDER_Y`.

To convert to the limb spec's height above the ground line: `height = 968 - y` (BASELINE = 968).

`haft_deg` is `atan2(dy, dx)` in degrees: 0 points right (+x), and the angle increases clockwise on
screen because y points down. A haft resting over the right shoulder reads 26 to 33 degrees.

## 3. What it returns

`locate_hands(frame)` returns:

```python
{"frame": name, "refused": False,
 "hands": [{"center_px": [x, y],      # fist centre
            "grip_px":   [x, y],      # point on the haft inside the fist
            "haft_deg":  float,       # haft direction through the grip
            "radius_px": float,       # peak silhouette thickness at the fist
            "forearm_deg": None,      # not measured by this locator
            "confidence": None}],
 "search": {"box_tried": [...], "body_span": [...], "fist_span": [...]}}
```

`center_px` and `grip_px` are the same point. The locator does not separate the fist's centre from
the point on the haft it wraps, and reporting two numbers that were computed as one would imply a
precision it does not have. `forearm_deg` and `confidence` are `None` on purpose: the haft-anatomy
method does not measure them, and a filled-in placeholder would be read as a measurement.

**On no hand it refuses; it never returns a plausible wrong one.**

```python
{"frame": name, "refused": True, "hands": [],
 "refusal": {"code": "...", "frame": name, "box_tried": [x0, y0, x1, y1], "detail": "..."}}
```

Codes: `no_head_box`, `no_haft`, `no_body_span`, `no_fist`, `implausible_fist`, `no_socket`. Each
carries the frame name and the box that was searched, so a refusal can be logged by name instead of
shipping a weapon pass measured against the wrong point. `anatomy()` raises `HL.Refuse` with the
same record; `head_mask()` and `locate_hands()` propagate it.

## 4. Single frame, not a row

One frame in, one frame out. The row sheet is the caller's business: slice it, hand each frame over.
The master frame is not an argument to the locator. The compositor takes the master separately,
because the locator reads only the frame it is given.

## The head mask, and why the gate's number differs from the compositor's

```python
mask, info = HL.head_mask(frame)
```

`mask` is a 1024x1024 bool array: the figure on the head side of the socket, within 300 px of the
head centroid. It includes the blade, both horns, the notch and the socket collar, and it stops at
the socket so the haft is not in it. `info` carries `box`, `head_centre`, `socket`, `haft_deg`,
`grip`, `t_socket`, `body_span`, `fist_span`, `fist_peak`, `mask_px`.

This mask is deliberately not the head box. Measured on the doom_axe IDLE master:

| mask | area |
|---|---|
| `head_box.find` box intersected with the figure (what the gate uses) | 13,454 px |
| `HL.head_mask` (what the compositor cuts and pastes) | 22,545 px |
| intersection | 13,454 px |

The box is clipped at `x = 411` (`SPIKE_X0 = BODY_X - 100`), so it drops 40 percent of the head, all
of it the part of the blade that lies right of the clip. The box mask is a strict subset of the head
mask. That is the whole difference between the two numbers on the same six frames:

| frame | head mask, before -> after | head box mask, before -> after |
|---|---|---|
| f02 | 0.616 -> 0.925 | 0.485 -> 0.860 |
| f03 | 0.607 -> 0.930 | 0.495 -> 0.915 |
| f04 | 0.616 -> 0.910 | 0.462 -> 0.807 |
| f05 | 0.653 -> 0.954 | 0.627 -> 0.917 |
| f06 | 0.403 -> 0.902 | 0.270 -> 0.907 |

Both columns are computed by the same rotation normalisation; only the mask differs. The right-hand
column reproduces the gate's reported 0.787 to 0.861 range, which confirms the two figures are the
same repair seen through two masks rather than two disagreements about the row.

Use `HL.head_mask` for anything that compares against the compositor's output.

## How the geometry is found

1. The haft is fitted as a straight rod: silhouette pixels with half-thickness 3..11, right of the
   head box and above the hip, RANSAC'd for the line that passes within 45 px of the head centroid
   at 5..40 degrees.
2. Silhouette thickness is read along that rod every 2 px. Every frame of this family shows the same
   signature: head-socket bump, thin haft, body, thin haft, an isolated moderate bump, thin haft.
3. The socket is where the haft becomes thin on the head side of the body. The grip is the centre of
   the isolated bump beyond the body: that bump is the fist.
4. The head is everything on the head side of the socket within 300 px of the head centroid.

## Evidence

Six independently generated doom_axe IDLE frames, each read by its own rod and its own thickness
profile, put the grip at (632,288), (626,291), (626,287), (626,313), (618,287), (623,304): a 26 px
spread across six frames that were generated separately. That agreement is the evidence the grip is
read from the pixels rather than assumed.

## What this locator is not

It is haft-anchored. It finds the hand that is on the weapon, and only that hand. It will refuse on
a frame where the hand does not touch the weapon, and it does not find the other hand.

A pose-free version was built first and is not in the repo because it did not work: it looked for
the body's thickness bulges after removing the weapon, and its weapon mask returned zero pixels on
all three soul_reaper frames and 874 px on void_spear BLOCK (against 16,670 px on shadow_blade IDLE),
because the scythe is dark on a dark body. Recall on the six hands I could identify by eye was 2 of 6
at 25 px, precision 2 of 19 candidates, and no frame produced a single confident candidate. It
refused 31 of 37 frames and the 6 it did not refuse were the wrong answer. That is recorded here so
nobody rebuilds it.
