#!/usr/bin/env python3
"""Where the weapon head actually is on the render, horizontally, to compare with the derived value.

Neither existing locator works for this. head_box.find in rest mode reads the quadrant outboard of the
shoulder spikes, which on a walk frame is the back of the figure, and in blade-tip mode it takes the
silhouette point farthest from the body core, which can be a hair spike or a pauldron spike. Both
return a box that is not the axe.

The axe head is the one large saturated-red mass in a NERO frame. The plate carries red rim light and
gold fracture lines, but they are thin: the head is a blob of thousands of pixels, so the largest glow
component is the head. The centre of that component's box is the measured horizontal.

usage:  python3 NERO/tools/weapon_pos.py <strip or frame> [frames_expected]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

FRAME = 1024
BODY_X = 512
GLOW_MIN_R = 110
GLOW_RATIO = 1.55
MIN_AREA = 1500


def glow_head(a):
    """Box of the largest saturated-red mass, or None."""
    rgb = a[:, :, :3].astype(int)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    glow = (r >= GLOW_MIN_R) & (r >= GLOW_RATIO * g) & (r >= GLOW_RATIO * b)
    if glow.sum() < MIN_AREA:
        return None, 0
    lab, n = ndimage.label(glow, structure=np.ones((3, 3), dtype=int))
    if n == 0:
        return None, 0
    sizes = ndimage.sum(glow, lab, index=range(1, n + 1))
    k = int(np.argmax(sizes)) + 1
    ys, xs = np.where(lab == k)
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())), int(sizes[k - 1])


# a second head is the defect the prompt is told not to make and keeps making, so it gets a count rather
# than a wording: the head is a saturated-red mass of thousands of pixels, and a rim-light artefact or a
# fracture line never reaches this floor. A double-headed axe shows two masses of comparable size.
GLOW_HEAD_FLOOR = 800


def glow_masses(a, floor=GLOW_HEAD_FLOOR):
    """Every saturated-red mass at or above `floor`, largest first: (area, cx, cy)."""
    rgb = a[:, :, :3].astype(int)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    glow = (r >= GLOW_MIN_R) & (r >= GLOW_RATIO * g) & (r >= GLOW_RATIO * b)
    if not glow.any():
        return []
    lab, n = ndimage.label(glow, structure=np.ones((3, 3), dtype=int))
    out = []
    for k in range(1, n + 1):
        ys, xs = np.where(lab == k)
        if len(xs) >= floor:
            out.append((int(len(xs)), int(xs.mean()), int(ys.mean())))
    out.sort(reverse=True)
    return out


def centre_x(a):
    box, area = glow_head(a)
    if box is None:
        return None, None, area
    return (box[0] + box[2]) / 2.0, box, area


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    im = Image.open(argv[1]).convert('RGBA')
    n = im.width // FRAME
    for i in range(n):
        a = np.array(im.crop((i * FRAME, 0, (i + 1) * FRAME, FRAME)))
        cx, box, area = centre_x(a)
        print(f"f{i+1}: glow centre x={cx if cx is None else round(cx)} box={box} area={area} "
              f"offset from body centre={None if cx is None else round(cx - BODY_X)}")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
