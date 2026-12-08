"""Matte gate: did processing punch holes in the figure that were not there in the raw render?

The defect this exists for: a lane keyed frames on a bare luminance ramp, which removed the figure's
own highlight planes along with the background. The count that showed it was interior removal,
raw 2 px against processed 144. Two things made that count hard to use as a gate, and both are
handled here.

First, the committed matte punches enclosed pockets on purpose (the crescent hollow is the case it
was written for), so a bare interior-removed count fails on correct work. The matte reports what it
punched as pocket_px, and that is subtracted before anything is called a fault.

Second, a frame that arrives with its own alpha was never composited on white and never keyed, so
its processed frame cannot be evidence about the matte at all. Every frame therefore records its
route, source_alpha or white_composited, and the gate says which route it judged. A source-alpha
frame reported as a keying fault, or the other way round, is the kind of silent defect that costs
a night.

A frame with no raw render beside it cannot be gated, only counted. That is a named failure here,
because a count nobody can check is how the first bad row got delivered.
"""

import os
import numpy as np
from PIL import Image
from collections import deque

HOLE_TOLERANCE_PX = 50          # absolute slack for rescale and antialiasing
HOLE_TOLERANCE_SHARE = 0.002    # plus this share of the figure's own pixels


def _solid(path):
    a = np.asarray(Image.open(path).convert('RGBA'))
    return a[..., 3] > 16


def interior_holes(path):
    """Transparent pixels that are enclosed by the figure rather than connected to the border."""
    solid = _solid(path)
    h, w = solid.shape
    open_ = ~solid
    seen = np.zeros_like(solid, dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if open_[y, x] and not seen[y, x]:
                seen[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if open_[y, x] and not seen[y, x]:
                seen[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and open_[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                q.append((ny, nx))
    holes = open_ & ~seen
    return int(holes.sum()), int(solid.sum())


def check(raw_path, proc_path, pockets_px=0, route='white_composited'):
    """Compare a processed frame's enclosed holes against its raw render's."""
    out = dict(raw=str(raw_path), processed=str(proc_path), route=route,
               pockets_subtracted=int(pockets_px), ok=True, why=[])
    if not raw_path or not os.path.exists(raw_path):
        out['ok'] = False
        out['why'].append("cannot measure: no raw render kept beside this frame, so interior removal "
                          "can only be counted, not attributed")
        return out
    raw_holes, raw_solid = interior_holes(raw_path)
    proc_holes, proc_solid = interior_holes(proc_path)
    tol = max(HOLE_TOLERANCE_PX, HOLE_TOLERANCE_SHARE * max(proc_solid, 1))
    unexplained = proc_holes - raw_holes - int(pockets_px)
    out.update(raw_holes=raw_holes, proc_holes=proc_holes, tolerance_px=round(tol, 1),
               unexplained_px=unexplained)
    if route == 'source_alpha':
        # the frame kept its own alpha; the committed matte never ran, so holes here are the
        # render's own and are compared the same way, with pockets always zero
        out['note'] = ("source alpha: the committed matte did not run on this frame, so a hole here "
                       "is the render's own, not a keying fault")
    if unexplained > tol:
        out['ok'] = False
        out['why'].append(
            f"{unexplained} px of interior removal are not explained by the raw render "
            f"({raw_holes}) or by the pockets the matte punched ({int(pockets_px)}), over a "
            f"{tol:.0f} px tolerance, on a {route} frame")
    return out


def line(reports):
    if not reports:
        return "matte: nothing to measure"
    bad = [r for r in reports if not r['ok']]
    routes = sorted({r['route'] for r in reports})
    measured = [r for r in reports if 'raw_holes' in r]
    if not measured:
        return f"matte: cannot measure, no raw renders kept ({len(reports)} frames, route {', '.join(routes)})"
    worst = max(measured, key=lambda r: r['unexplained_px'])
    state = 'pass' if not bad else 'FAIL'
    return (f"matte: {state} over {len(measured)} frames on route {', '.join(routes)}; worst "
            f"unexplained interior removal {worst['unexplained_px']} px "
            f"(raw {worst['raw_holes']}, processed {worst['proc_holes']}, "
            f"pockets {worst['pockets_subtracted']})")
