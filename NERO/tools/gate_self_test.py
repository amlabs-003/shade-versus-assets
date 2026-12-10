#!/usr/bin/env python3
"""Both directions for the clipping and sizing gates.

A gate that has never rejected anything is a formality. This builds, from a delivered frame, a known-good case and a
deliberately broken one, and requires the gate to pass the first and report the second. The bad case is the point: it is
the only evidence that the gate is measuring what its proxy line says it measures.

    python3 NERO/tools/gate_self_test.py            # prints one line per case, exits 1 if any case misbehaves

Case construction is on pixels, not on a tolerance: the good case is the delivered frame untouched, the clip case slides
the ink until it touches an edge, and the squash case scales the figure to 60% about the ground line.
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clip_gate as CG
import figure_box as FB

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(N, "anim", "shadow_blade", "anim_shadow_blade_JUMP_6x1024_v01.png")
OUT = "/tmp/gate_self_test"
SQUASH = 0.60


def cell(src, index=0):
    im = Image.open(src).convert("RGBA")
    f = im.size[1]
    return im.crop((index * f, 0, (index + 1) * f, f))


def ink(rgba):
    return np.array(rgba)[:, :, 3] > 8


def slide_to_edge(rgba, edge="left"):
    """Move the ink so it touches the named edge, which is exactly what the gate must catch."""
    a = np.array(rgba)
    ys, xs = np.where(a[:, :, 3] > 8)
    if not len(xs):
        raise SystemExit("gate_self_test: source frame is empty")
    dx = -xs.min() if edge == "left" else (a.shape[1] - 1 - xs.max())
    out = np.zeros_like(a)
    if dx >= 0:
        out[:, dx:] = a[:, : a.shape[1] - dx]
    else:
        out[:, : a.shape[1] + dx] = a[:, -dx:]
    return Image.fromarray(out)


def squash(rgba, k=SQUASH):
    a = np.array(rgba)
    ys, xs = np.where(a[:, :, 3] > 8)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    fig = Image.fromarray(a[y0:y1, x0:x1])
    w = max(1, int(round(fig.size[0] * k)))
    h = max(1, int(round(fig.size[1] * k)))
    fig = fig.resize((w, h), Image.LANCZOS)
    out = Image.new("RGBA", (a.shape[1], a.shape[0]), (0, 0, 0, 0))
    cx = (x0 + x1) // 2
    out.paste(fig, (cx - w // 2, y1 - h), fig)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    good = cell(SRC)
    gp = os.path.join(OUT, "good.png")
    good.save(gp)

    cases = []

    # clip_gate: good case must report nothing, clipped case must name the edge.
    clipped = slide_to_edge(good)
    cp = os.path.join(OUT, "clipped_left.png")
    clipped.save(cp)
    g = CG.cells_clipping(gp)
    b = CG.cells_clipping(cp)
    cases.append(("clip_gate", "delivered frame", "no clipping", not g, g))
    cases.append(("clip_gate", "ink slid to the left edge", "reports left", bool(b) and "left" in b[0][1], b))

    # figure_box: good case must reproduce the source height, squashed case must come out shorter by the scale.
    h_good = FB.figure_box(good)[3] - FB.figure_box(good)[1]
    sq = squash(good)
    sp = os.path.join(OUT, "squashed.png")
    sq.save(sp)
    h_bad = FB.figure_box(sq)[3] - FB.figure_box(sq)[1]
    ratio = h_bad / float(h_good) if h_good else 0.0
    cases.append(("figure_box", "delivered frame", "height measured", h_good > 0, h_good))
    cases.append(("figure_box", "figure squashed to %d%%" % int(SQUASH * 100), "height reports the squash",
                  abs(ratio - SQUASH) < 0.06, "%.3f of source" % ratio))

    bad = 0
    for gate, what, expect, ok, got in cases:
        print("%-11s %-32s %-28s %s  (got %s)" % (gate, what, expect, "PASS" if ok else "FAIL", got))
        if not ok:
            bad += 1
    print("\n%d of %d cases behave" % (len(cases) - bad, len(cases)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
