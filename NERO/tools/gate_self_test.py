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
import head_box as HB
import build_anim_sheets as BAS
import band_motion as BM
import weapon_gate as WG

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

    # head_box: good case is a delivered frame where the finder does fire, bad case is that same frame with the head
    # erased. A gate that only ever sees a good case proves nothing, so the pair is chosen by the good case existing.
    good_head = None
    for path in sorted(__import__("glob").glob(os.path.join(N, "anim", "*", "*.png"))):
        sheet = Image.open(path).convert("RGBA")
        f = sheet.size[1]
        for i in range(sheet.size[0] // f):
            a = np.array(sheet.crop((i * f, 0, (i + 1) * f, f)))
            r = HB.find(a)
            if r.get("box"):
                good_head = (path, a, r)
                break
        if good_head:
            break
    if good_head is None:
        cases.append(("head_box", "no delivered frame yields a head", "a good case exists", False, "none found"))
    else:
        path, a, r = good_head
        cases.append(("head_box", "delivered frame %s" % os.path.basename(path)[:24], "finds a head", True, r["method"]))
        ys, xs = np.where(a[:, :, 3] > 8)
        y0 = ys.min()
        h = ys.max() - y0
        d = a.copy()
        d[y0:y0 + int(h * 0.22), :, :] = 0
        rb = HB.find(d)
        cases.append(("head_box", "same frame, head erased", "reports no head",
                      rb.get("box") is None and bool(rb.get("reasons")), rb.get("reasons")))

    # build_anim_sheets.assert_content_edges: it used to be top-only, so content 2 px off the bottom of the cell passed
    # and nothing caught it. Good case inside both edges, bad case past the bottom edge, reported with the number.
    def edges(top, bottom):
        try:
            BAS.assert_content_edges("selftest", "IDLE", 1, top, bottom)
            return None
        except SystemExit as e:
            return str(e)

    cases.append(("edges", "content inside both edges", "no refusal",
                  edges(BAS.MARGIN, BAS.FRAME - BAS.EDGE) is None, "top %d bottom %d" % (BAS.MARGIN, BAS.FRAME - BAS.EDGE)))
    past = BAS.FRAME - BAS.EDGE + 2
    msg = edges(900, past)
    cases.append(("edges", "content 2 px past the bottom edge", "refuses and names the row",
                  msg is not None and str(past) in msg, (msg or "no refusal")[:60]))

    # The assembler must know which layer it is assembling. A weapon layer is placed by the pose transform and must be
    # refused with a non-zero exit; a figure layer is pinned to the declared ground, and JUMP and FALL are excluded by
    # name. Both are cheap to prove from a synthetic figure, so they are proved rather than assumed.
    import subprocess
    fig = os.path.join(OUT, "synth_figure.png")
    arr = np.zeros((1024, 1024, 4), np.uint8)
    arr[200:968, 470:560] = (200, 200, 200, 255)
    Image.fromarray(arr).save(fig)

    def assemble(anim, layer):
        cmd = [sys.executable, os.path.join(N, "tools", "build_anim_sheets.py"), "--family", "shadow_blade",
               "--anim", anim, "--frames", "1", "--raw", fig + ":1", "--layer", layer, "--dry-run"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        return r.returncode, (r.stdout + r.stderr)

    rc, out = assemble("WALK", "weapon")
    cases.append(("assembler", "weapon layer handed to it", "refuses, exit 2", rc == 2 and "pose transform" in out,
                  "exit %d" % rc))
    rc, out = assemble("WALK", "figure")
    cases.append(("assembler", "figure layer, grounded row", "pinned, sole_pin_px 0",
                  rc == 0 and '"sole_pin_px": 0' in out, "exit %d" % rc))
    rc, out = assemble("JUMP", "figure")
    cases.append(("assembler", "figure layer, JUMP", "excluded by name",
                  rc == 0 and '"pin_excluded": true' in out, "exit %d" % rc))
    cases.append(("assembler", "figure layer, soles on the declared ground", "sole row 1360, delta 0",
                  rc == 0 and '"sole_row_measured_px": 1360' in out and '"soles_above_ground_px": 0' in out,
                  "exit %d" % rc))

    # band_motion: the declared ground row is required, so a call that omits it must refuse rather than measure the ink.
    a_sheet = sorted(__import__("glob").glob(os.path.join(N, "anim", "*", "anim_*x1024_v01.png")))[0]
    cellarr = np.array(Image.open(a_sheet).convert("RGBA"))[:, :1024, 3]
    try:
        BM.support_x(cellarr)
        refused = False
    except TypeError:
        refused = True
    cases.append(("band_motion", "support_x with no ground row", "refuses", refused, "TypeError" if refused else "returned a number"))
    g = BM.declared_ground_row(a_sheet)
    cases.append(("band_motion", "declared ground row from the sheet name", "reads it", g > 0, g))
    cases.append(("band_motion", "declared reference on a delivered cell", "gives a support column",
                  BM.support_x(cellarr, ground_row=g) is not None, "ok"))

    # weapon_gate's angle wrap: an error of -5 degrees and an error of +355 degrees are the same error. The unwrapped
    # form reported 355 for one of them, which is how p90 came out at 284 degrees across the delivered set.
    cases.append(("weapon_gate", "angle -5 vs 0", "5 degrees", WG.angle_delta(-5, 0) == 5.0, WG.angle_delta(-5, 0)))
    cases.append(("weapon_gate", "angle 355 vs 0", "the same 5 degrees", WG.angle_delta(355, 0) == WG.angle_delta(-5, 0),
                  WG.angle_delta(355, 0)))
    cases.append(("weapon_gate", "angle 180 vs -180", "0 degrees", WG.angle_delta(180, -180) == 0.0, WG.angle_delta(180, -180)))

    bad = 0
    for gate, what, expect, ok, got in cases:
        print("%-11s %-32s %-28s %s  (got %s)" % (gate, what, expect, "PASS" if ok else "FAIL", got))
        if not ok:
            bad += 1
    print("\n%d of %d cases behave" % (len(cases) - bad, len(cases)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
