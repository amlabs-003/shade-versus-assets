#!/usr/bin/env python3
"""Station-anchored feature checks on a frame, for the features that can be measured there.

Why this exists. blockread.py checks the prompt's words, and the words can be right while the drawing is
wrong: the war_claws eighth draw passed twelve phrase requirements and came back with the claw row mirrored
and the claws off the fist. So a feature is measured in the frame, at a station, and a failure carries the
station it was measured in and the number it failed on.

Every measure here was defined on the reference before it was run on a draw, so it cannot be tuned to fit a
verdict we already hold. A measure that could not be defined on the reference is not here: it stays a read,
and the reason is recorded in NERO/docs/MASTER_READS.md.

war_claws, measured: the claws' attachment at the knuckle.
    Station: the claw row (the crystal cluster at the fingertip end) and the dark plate mass directly above
    it, which is the fist.
    Reference number: the claw row's x-range sits 100 percent inside the fist's x-range, claws x 300-436
    over fist x 205-505, which is what hanging from the fist looks like when measured.
    Criterion: at least half the claw row's width overlaps the fist's x-range. Half is stated rather than
    derived from the reference because the reference gives 100 percent and a draw with the claws off the
    fist gives 0, so the line sits between two states and is not a fit to any draw.
    Draws on 2026-12-09, from the reads: the sixth at 47 percent and the eighth at 0, both recorded as the
    claws coming off the shell's rim; the seventh at 72 percent, which is the accepted master.
"""
import numpy as np
from PIL import Image
from scipy import ndimage


def _masks(rgb):
    a = np.asarray(rgb).astype(np.int16)
    hsv = np.asarray(Image.fromarray(np.asarray(rgb).astype(np.uint8)).convert("HSV")).astype(np.float32)
    h = hsv[:, :, 0] * 360 / 255
    s = hsv[:, :, 1] / 255
    v = hsv[:, :, 2] / 255
    crystal = (v > 0.85) & ((a[:, :, 2] - a[:, :, 0]) > 25)
    cyan = (s > 0.3) & (h > 150) & (h < 205) & (v > 0.35)
    dark = (v < 0.55)
    return crystal, cyan, dark


def knuckle_attachment(rgb, alpha=None, min_overlap=0.50):
    """dict(ok, number, station, reason). ok None means the station itself was not found."""
    crystal, cyan, dark = _masks(rgb)
    if alpha is not None:
        solid = np.asarray(alpha) > 0
        crystal &= solid; cyan &= solid; dark &= solid
    ys, xs = np.where(cyan)
    if len(ys) == 0:
        return dict(ok=None, number=None, station="the weapon",
                    reason="no cyan in the frame, so there is no weapon station to measure in")
    wy0, wy1, wx0, wx1 = ys.min(), ys.max(), xs.min(), xs.max()
    H = max(1, wy1 - wy0)
    band = crystal.copy()
    band[:int(wy0 + 0.80 * H), :] = False
    lab, n = ndimage.label(band)
    if n == 0:
        return dict(ok=None, number=None, station="the claw row",
                    reason="no crystal in the lowest fifth of the weapon's cyan, so the claw row is not where this weapon puts it")
    sz = ndimage.sum(band, lab, range(1, n + 1))
    row = (lab == int(np.argmax(sz)) + 1)
    cy, cx = np.where(row)
    fist = dark.copy()
    fist[:max(wy0, int(cy.min()) - int(0.35 * H)), :] = False
    fist[int(cy.min()):, :] = False
    fist[:, :wx0] = False
    fist[:, wx1:] = False
    lab2, n2 = ndimage.label(fist)
    if n2 == 0:
        return dict(ok=None, number=None, station="the fist above the claw row",
                    reason="no dark plate mass above the claw row to measure the claws against")
    sz2 = ndimage.sum(fist, lab2, range(1, n2 + 1))
    fist_m = (lab2 == int(np.argmax(sz2)) + 1)
    fy, fx = np.where(fist_m)
    row_w = max(1, cx.max() - cx.min())
    overlap = max(0, min(cx.max(), fx.max()) - max(cx.min(), fx.min()))
    frac = overlap / float(row_w)
    station = ("the claw row x %d-%d against the fist x %d-%d, claws top y %d, fist bottom y %d"
               % (cx.min(), cx.max(), fx.min(), fx.max(), cy.min(), fy.max()))
    ok = frac >= min_overlap
    if ok:
        reason = ("claws hang from the fist: %d of the claw row's %d px sit over the fist (%.0f%%, floor %.0f%%)"
                  % (overlap, row_w, 100 * frac, 100 * min_overlap))
    else:
        reason = ("claws do not hang from the fist: only %d of the claw row's %d px sit over the fist (%.0f%%, floor %.0f%%)"
                  % (overlap, row_w, 100 * frac, 100 * min_overlap))
    return dict(ok=ok, number=frac, station=station, reason=reason)


CHECKS = {"war_claws": [("claws at the knuckle", knuckle_attachment)]}


def check(family, rgb, alpha=None):
    out = []
    for label, fn in CHECKS.get(family, []):
        r = fn(rgb, alpha)
        out.append(dict(label=label, ok=r["ok"], number=r["number"], station=r["station"], reason=r["reason"]))
    return out
