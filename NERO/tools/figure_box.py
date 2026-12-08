"""Two boxes per frame: the content box and the character's box.

The alpha bounding box is not the character's box, because the weapon sticks out of it.
On a long-blade family the spear tip sits up to 145 px above the head and the six raws
run 869 to 1114 px of ink-box height, a 28 percent spread, so a head band taken from the
top tenth of the content box is the spear and not the head. Any measurement of the
character taken from the content box is measuring the weapon on every long-blade family.

figure_box() is a row-mass measure instead of a bounding box. Count the alpha pixels in
each row; a spear shaft is tens of pixels wide and a torso is hundreds, so a row-count
threshold separates them without a locator, a skeleton or a per-family constant.

  MASS_FRACTION = 0.25 of the body's median row count.

The median is taken over the rows that carry any alpha at all, which is dominated by the
body because the body is the widest thing in the frame. A quarter of it keeps the head
(the head is narrow, but not shaft-narrow) and drops a blade edge, a shaft, a chain or a
floating effect.

The thresholded rows are bridged across gaps of up to BRIDGE_FRACTION of the frame
height, because a neck is narrower than a quarter of a torso and would otherwise cut the
head off from the shoulders. The run kept is the one containing the densest row.

What this would miss: a character whose arms are as thin as its weapon, a family where
the weapon is wider than the body, and any frame where the weapon crosses the body in a
mass wide enough to pass the threshold. It is a row-mass measure, so it says nothing
about the columns the character occupies; the returned box is the full content width
across the character's rows, weapon included.

Both boxes are returned and reported together so the two are never confused again.
"""
from __future__ import annotations

import numpy as np

MASS_FRACTION = 0.25
BRIDGE_FRACTION = 0.02
ALPHA_MIN = 24


def _mask(rgba):
    a = np.asarray(rgba)
    if a.ndim == 3 and a.shape[2] == 4:
        al = a[:, :, 3]
        # A four-channel raw whose alpha is fully opaque is a white-ground render with an
        # alpha channel along for the ride, not a keyed frame. Reading its alpha selects the
        # whole frame and every row passes the mass threshold, which is how a run raw came
        # back as a 1920x1280 character. Fall through to the white-ground rule instead.
        if float((al <= ALPHA_MIN).mean()) > 0.02:
            return al > ALPHA_MIN
    # white-ground RGB: figure is every pixel whose minimum channel is under 235
    return a[:, :, :3].min(axis=2) < 235


def boxes(rgba):
    """Return a dict with the content box, the figure box and the numbers behind them."""
    m = _mask(rgba)
    rows = m.sum(axis=1)
    nz = np.where(rows > 0)[0]
    if not len(nz):
        return {"content": None, "figure": None, "mass_threshold": None, "median_row": 0}
    top, bot = int(nz[0]), int(nz[-1])
    cols = np.where(m.any(axis=0))[0]
    content = (int(cols[0]), top, int(cols[-1]), bot)

    body = rows[nz]
    median_row = float(np.median(body))
    thr = MASS_FRACTION * median_row
    ok = rows >= thr

    # bridge short gaps so a narrow neck does not cut the head off the shoulders
    bridge = max(1, int(round(BRIDGE_FRACTION * (bot - top + 1))))
    runs = []
    start = None
    gap = 0
    for y in range(top, bot + 1):
        if ok[y]:
            if start is None:
                start = y
            gap = 0
        elif start is not None:
            gap += 1
            if gap > bridge:
                runs.append((start, y - gap))
                start = None
    if start is not None:
        runs.append((start, bot))
    if not runs:
        return {"content": content, "figure": None, "mass_threshold": thr,
                "median_row": median_row}
    densest = int(np.argmax(rows[top:bot + 1])) + top
    fy0, fy1 = next(r for r in runs if r[0] <= densest <= r[1])
    fcols = np.where(m[fy0:fy1 + 1].any(axis=0))[0]
    figure = (int(fcols[0]), int(fy0), int(fcols[-1]), int(fy1))
    return {
        "content": content,
        "figure": figure,
        "mass_threshold": round(thr, 1),
        "median_row": round(median_row, 1),
        "figure_is_shorter_by": content[3] - content[1] - (figure[3] - figure[1]),
    }


def figure_box(rgba):
    return boxes(rgba)["figure"]
