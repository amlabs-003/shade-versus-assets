#!/usr/bin/env python3
"""Find the weapon head in a NERO frame, as a box that holds the head and nothing of the body.

Used by the composite reference template (the bottom half is this box) and by the weapon gate (the
head is compared inside it). The box is found from the frame itself, never from a fixed crop, because
every row puts the head somewhere else.

Method: locate the weapon's glow, the brightest saturated region, on the weapon side of the body,
then expand that seed to the whole head silhouette inside it. Refuse when the result reaches the
shoulder or the pauldron, because a reference that shows shoulder spikes beside the head invites
spikes on the head.
"""
import numpy as np

ALPHA_MIN = 24
BODY_X = 512
BASELINE = 968
SHOULDER_Y = BASELINE - 740
CELL = 16
TORSO_HALF = 105


def _mask(a):
    return a[:, :, 3] >= ALPHA_MIN


def _body_centre(mask):
    ys, xs = np.where(mask)
    core = (np.abs(xs - BODY_X) < 90) & (ys > BASELINE - 520) & (ys < BASELINE - 120)
    if core.sum() < 200:
        return float(BODY_X), float(BASELINE - 350)
    return float(xs[core].mean()), float(ys[core].mean())


def _glow_cells(rgb, mask):
    """Dense cells of bright saturated pixels, scored so a red and ember glow wins over a rim light."""
    h, w = mask.shape
    r = rgb[:, :, 0].astype(int)
    g = rgb[:, :, 1].astype(int)
    b = rgb[:, :, 2].astype(int)
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = mx - mn
    glow = mask & (mx >= 130) & (sat >= 70)
    cells = []
    for y0 in range(0, h, CELL):
        for x0 in range(0, w, CELL):
            blk = glow[y0:y0 + CELL, x0:x0 + CELL]
            n = int(blk.sum())
            if n < 12:
                continue
            sub_r = r[y0:y0 + CELL, x0:x0 + CELL][blk]
            sub_g = g[y0:y0 + CELL, x0:x0 + CELL][blk]
            sub_b = b[y0:y0 + CELL, x0:x0 + CELL][blk]
            red_share = float(np.mean((sub_r > sub_g + 25) & (sub_r > sub_b + 25)))
            cells.append((x0 + CELL // 2, y0 + CELL // 2, n, red_share))
    return cells


def _cluster(cells, join=2):
    """Group cells that touch, so a glow is one blob rather than a scatter of cells."""
    parent = list(range(len(cells)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(cells)):
        for j in range(i + 1, len(cells)):
            if (abs(cells[i][0] - cells[j][0]) <= join * CELL
                    and abs(cells[i][1] - cells[j][1]) <= join * CELL):
                pi, pj = find(i), find(j)
                if pi != pj:
                    parent[pj] = pi
    groups = {}
    for i in range(len(cells)):
        groups.setdefault(find(i), []).append(cells[i])
    return list(groups.values())


def find(a, prefer="weapon"):
    """Return the head box for one RGBA frame.

    dict(box=(x0, y0, x1, y1), method, glow_box, area, touches_body, reasons)
    """
    mask = _mask(a)
    rgb = a[:, :, :3]
    if mask.sum() < 500:
        return dict(box=None, method="none", reasons=["frame is nearly empty"], touches_body=True)
    cx, cy = _body_centre(mask)
    cells = _glow_cells(rgb, mask)
    groups = _cluster(cells) if cells else []
    scored = []
    for grp in groups:
        n = sum(c[2] for c in grp)
        red = sum(c[2] * c[3] for c in grp) / max(1, n)
        gx = sum(c[0] * c[2] for c in grp) / max(1, n)
        gy = sum(c[1] * c[2] for c in grp) / max(1, n)
        dist = ((gx - cx) ** 2 + (gy - cy) ** 2) ** 0.5
        scored.append((n * (0.4 + red) + 0.02 * dist, gx, gy, n, red, dist))
    method = "glow"
    seed = None
    seed_radius = None
    if scored:
        scored.sort(reverse=True)
        _, gx, gy, n, red, dist = scored[0]
        seed = (gx, gy)
        grp = groups[0]
        seed_radius = max(CELL, max(((c[0] - gx) ** 2 + (c[1] - gy) ** 2) ** 0.5 for c in grp))
    if seed is None:
        # no glow: the head is the silhouette far from the body
        ys, xs = np.where(mask)
        d = (xs - cx) ** 2 + (ys - cy) ** 2
        i = int(np.argmax(d))
        seed = (float(xs[i]), float(ys[i]))
        method = "silhouette"

    # grow the seed into the head: the silhouette within a radius of the glow, not the whole window
    ys, xs = np.where(mask)
    if seed_radius is None:
        seed_radius = 60.0
    reach = float(np.clip(1.7 * seed_radius, 55.0, 210.0))
    cx0 = max(0, int(seed[0] - reach))
    cx1 = min(mask.shape[1], int(seed[0] + reach) + 1)
    cy0 = max(0, int(seed[1] - reach))
    cy1 = min(mask.shape[0], int(seed[1] + reach) + 1)
    gy, gx = np.mgrid[cy0:cy1, cx0:cx1]
    near = ((gx - seed[0]) ** 2 + (gy - seed[1]) ** 2) <= reach ** 2
    region = mask[cy0:cy1, cx0:cx1] & near
    if region.sum() < 200:
        return dict(box=None, method=method, reasons=["no silhouette around the glow"], touches_body=True)
    rys, rxs = np.where(region)
    bx0, bx1 = int(rxs.min()) + cx0, int(rxs.max()) + cx0
    by0, by1 = int(rys.min()) + cy0, int(rys.max()) + cy0

    reasons = []
    # the box must not reach the torso column at shoulder height
    torso_hit = bx1 >= BODY_X - TORSO_HALF and by1 >= SHOULDER_Y - 40
    if torso_hit:
        reasons.append(f"box reaches the torso at shoulder height (x {bx0}-{bx1}, y {by0}-{by1}, "
                       f"torso edge x={BODY_X - TORSO_HALF}, shoulder y={SHOULDER_Y})")
    # and it must not carry much of the body with it
    sub = mask[by0:by1 + 1, bx0:bx1 + 1]
    body_cols = np.abs(np.arange(bx0, bx1 + 1) - BODY_X) < TORSO_HALF
    body_px = int(sub[:, body_cols].sum()) if body_cols.any() else 0
    box_px = max(1, int(sub.sum()))
    if body_px / box_px > 0.10:
        reasons.append(f"{body_px / box_px:.0%} of the box is body, over the 10 percent limit")
    return dict(box=(bx0, by0, bx1, by1), method=method, seed=seed,
                area=box_px, touches_body=bool(reasons), reasons=reasons)
