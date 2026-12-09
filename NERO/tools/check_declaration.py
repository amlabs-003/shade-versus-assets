#!/usr/bin/env python3
"""Check a family's declaration against the reference it was measured on, before a draw.

Why this exists
---------------
A side or a pair is stated in a prompt, and until 2026-12-09 the only thing that tested it was a
drawing: the sheet came back mirrored, or with one part on the wrong end, and the declaration was
corrected afterwards. That spends a sheet to find out what the reference already said. This tool reads a
declaration file, re-measures the reference with the same algorithm the declaration was written from, and
prints a verdict per number, so the declaration is checkable before the draw.

It also checks the code's own state against the declaration, because the declaration and the prompt text
are two copies of one fact: BLADE_SIDE decides whether handedness_check.py tests a side at all, and
handedness_clause decides whether the frame prompts assert one. A declaration of "no side" with a side
entry in either place is the one-authority leak this catches.

It does not draw, write a prompt, or change anything. Read-only, and its exit code is the verdict.

Usage:
  python3 NERO/tools/check_declaration.py void_spear [--json]
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import weapon_model  # noqa: E402

INK = 30          # mean of the three channels; the ground is near-black and the sparkles are excluded by the component


def measure_reference(path):
    """The reference's own numbers, by the algorithm the declaration was written from.

    Segmentation: ink is a channel mean above INK, and the weapon is the largest connected component, so the
    violet sparkles in the air and the flame coil's detached wisps are not part of it. The haft axis is fitted
    on the shaft's own rows only (narrow rows with the midpoint inside the shaft's column band), because a fit
    over every row is dominated by the collar and the flame.
    """
    a = np.array(Image.open(path).convert("RGB")).astype(np.int16)
    lum = a.mean(axis=2)
    ink = lum > INK
    lab, n = ndimage.label(ink, structure=np.ones((3, 3), bool))
    sizes = ndimage.sum(ink, lab, index=np.arange(1, n + 1))
    sub = lab == (int(np.argsort(sizes)[-1]) + 1)
    ys, xs = np.where(sub)
    L, R = {}, {}
    for y in range(ys.min(), ys.max() + 1):
        xr = np.where(sub[y])[0]
        if len(xr):
            L[y] = int(xr.min())
            R[y] = int(xr.max())
    haft_rows = [y for y in L if 620 <= y <= 1300 and (R[y] - L[y]) <= 50
                 and 300 <= (L[y] + R[y]) / 2.0 <= 400]
    Y = np.array(haft_rows, float)
    X = np.array([(L[y] + R[y]) / 2.0 for y in haft_rows])
    slope, icept = np.polyfit(Y, X, 1)
    resid = np.abs(X - (slope * Y + icept))

    def axis(y):
        return slope * y + icept

    blade = [y for y in L if y <= 300]
    offs = [(L[y] + R[y]) / 2.0 - axis(y) for y in blade]
    left = sum(int(np.sum(sub[y][:int(round(axis(y)))])) for y in blade)
    right = sum(int(np.sum(sub[y][int(round(axis(y))):])) for y in blade)
    wide = max(((R[y] - L[y]), y) for y in L if 300 <= y <= 560)
    wy = wide[1]
    return dict(
        size=[int(a.shape[1]), int(a.shape[0])], components=int(n), weapon_px=int(sub.sum()),
        box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        haft_rows=len(haft_rows), haft_slope=float(slope), haft_intercept=float(icept),
        haft_median_residual_px=float(np.median(resid)), haft_max_residual_px=float(resid.max()),
        blade_rows=len(blade), blade_centre_offset_mean_px=float(np.mean(offs)),
        blade_centre_offset_max_px=float(np.max(np.abs(offs))),
        blade_mass_left=left, blade_mass_right=right, blade_mass_ratio=left / float(right),
        blade_top_row=dict(left_x=L[0], right_x=R[0], centre_x=(L[0] + R[0]) / 2.0, axis_x=axis(0)),
        collar_widest_row=int(wy), collar_left_of_axis=float(L[wy] - axis(wy)),
        collar_right_of_axis=float(R[wy] - axis(wy)),
        collar_side_difference_px=float(abs((L[wy] - axis(wy)) + (R[wy] - axis(wy)))),
        left_edge_steps=[(int(y), int(L[y] - L[y - 1])) for y in blade[1:] if L[y] - L[y - 1] >= 2],
        right_edge_steps=[(int(y), int(R[y] - R[y - 1])) for y in blade[1:] if R[y - 1] - R[y] >= 2],
        left_deepest_run_px=_deepest_run(L, blade, +1),
        right_deepest_run_px=_deepest_run(R, blade, -1),
    )


def _deepest_run(edge, rows, inward):
    """The deepest excursion inwards of one edge over the given rows, in px.

    A notch is not one row's step: the twin of this on void_spear is a 3 px notch spread over three rows of one
    pixel each, so a per-row maximum reads it as 1 px and calls a stated feature absent. So consecutive rows that
    step inwards are one run, and the run's depth is the edge's position at its last row minus its position just
    before the run began.

    `inward` is +1 for an edge that runs down the left of the subject, where inwards is toward larger x, and -1 for
    the right edge, where inwards is toward smaller x. Getting that sign wrong measures the edge's outward taper and
    reports a clean taper as a 6 px notch, which is what this function did on its first run.
    """
    best = 0
    i = 1
    while i < len(rows):
        y = rows[i]
        if inward * (edge[y] - edge[y - 1]) > 0:
            start = y
            while i + 1 < len(rows) and inward * (edge[rows[i + 1]] - edge[rows[i]]) > 0:
                i += 1
            best = max(best, inward * (edge[rows[i]] - edge[start - 1]))
        i += 1
    return int(best)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("family")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    path = os.path.join(ROOT, "NERO", "manifests", "%s_declaration_2026-12-09.json" % args.family)
    if not os.path.exists(path):
        sys.exit("check_declaration: no declaration for %r at %s. A family with no declaration has nothing "
                 "to check before a draw, and defaulting one is how a side gets invented."
                 % (args.family, os.path.relpath(path, ROOT)))
    dec = json.load(open(path, encoding="utf-8"))
    ref = os.path.join(ROOT, dec["reference"]["file"])
    m = measure_reference(ref)
    tol = dec["handedness"]["tolerances"]
    claimed = dec["handedness"]["measure"]
    rows = []

    def check(name, ok, detail):
        rows.append(dict(check=name, ok=bool(ok), detail=detail))

    check("reference size", m["size"] == dec["reference"]["size"],
          "measured %s, declared %s" % (m["size"], dec["reference"]["size"]))
    check("haft slope", abs(m["haft_slope"]) <= tol["haft_slope_abs_max"],
          "x = %.5f y + %.2f over %d rows, floor %.3f" % (
              m["haft_slope"], m["haft_intercept"], m["haft_rows"], tol["haft_slope_abs_max"]))
    check("haft residual", m["haft_median_residual_px"] <= tol["haft_median_residual_px_max"],
          "median %.2f px, max %.2f px, floor %.1f px" % (
              m["haft_median_residual_px"], m["haft_max_residual_px"], tol["haft_median_residual_px_max"]))
    check("blade on the axis", m["blade_centre_offset_max_px"] <= tol["blade_centre_offset_max_px"],
          "centre minus axis over %d rows: mean %+.2f, max |%+.2f| px, floor %.1f" % (
              m["blade_rows"], m["blade_centre_offset_mean_px"], m["blade_centre_offset_max_px"],
              tol["blade_centre_offset_max_px"]))
    lo, hi = tol["blade_mass_ratio_range"]
    check("blade mass about the axis", lo <= m["blade_mass_ratio"] <= hi,
          "%d left / %d right = %.3f, range %.2f-%.2f" % (
              m["blade_mass_left"], m["blade_mass_right"], m["blade_mass_ratio"], lo, hi))
    pt = dec["pairs"]["collar_band_measured"]["tolerances"]
    check("collar pair, both sides present",
          abs(m["collar_left_of_axis"]) >= pt["each_side_min_px"]
          and abs(m["collar_right_of_axis"]) >= pt["each_side_min_px"],
          "widest row %d: left %+.1f, right %+.1f of the axis, floor %.0f each side" % (
              m["collar_widest_row"], m["collar_left_of_axis"], m["collar_right_of_axis"],
              pt["each_side_min_px"]))
    check("collar pair, near-symmetric", m["collar_side_difference_px"] <= pt["side_difference_max_px"],
          "the two sides differ by %.1f px, floor %.0f" % (
              m["collar_side_difference_px"], pt["side_difference_max_px"]))
    nt = dec["blade_edge_nicks"]["tolerances"]
    check("a notch on the left edge", m["left_deepest_run_px"] >= nt["left_deepest_run_px_min"],
          "the left edge's deepest inward run is %d px over rows 0-300, floor %d: the reference states its nicks on "
          "the upper left edge" % (m["left_deepest_run_px"], nt["left_deepest_run_px_min"]))
    check("no notch on the right edge", m["right_deepest_run_px"] <= nt["right_deepest_run_px_max"],
          "the right edge's deepest inward run is %d px, floor %d: a notch there is a side the reference does "
          "not state" % (m["right_deepest_run_px"], nt["right_deepest_run_px_max"]))

    declared = dec["handedness"]["declared_side"]
    code_side = weapon_model.blade_side(args.family)
    clause = weapon_model.handedness_clause(args.family)
    check("code agrees with the declaration", code_side == declared,
          "declared %r, BLADE_SIDE says %r" % (declared, code_side))
    check("prompt text agrees with the declaration", (clause == "") == (declared is None),
          "declared %r, handedness_clause is %s" % (
              declared, "empty" if clause == "" else "%d characters" % len(clause)))

    ok = all(r["ok"] for r in rows)
    if args.json:
        print(json.dumps(dict(family=args.family, declaration=os.path.relpath(path, ROOT),
                              measured=m, checks=rows, ok=ok), indent=2, default=str))
    else:
        print("declaration %s, reference %s" % (os.path.relpath(path, ROOT), dec["reference"]["file"]))
        for r in rows:
            print("%s %s: %s" % ("PASS" if r["ok"] else "FAIL", r["check"], r["detail"]))
        print("%s %s, %d checks" % ("PASS" if ok else "FAIL", args.family, len(rows)))
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
