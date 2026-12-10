"""Does the row's ink stay inside its own cell, and does every declared tip lie inside it?

This is not a clever instrument. It is the check that was missing: the weapon gate was asked whether the blade reaches
its declared length and answered, while on one rebuilt row the blade tip was falling off the bottom of the image. A row
can pass every measure of the weapon's shape and still be clipped.

For every row in the tree, every frame:
  * no ink may touch any cell edge (the outer EDGE_PX rows and columns must be empty, because the cell is sized to the
    row's ink plus a declared edge);
  * every declared tip_est must lie inside the cell, with the same edge margin.

Run: python3 NERO/tools/cell_containment.py [root]
"""
import json
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EDGE_PX = 1        # the outermost pixel row/column of a cell must be empty; the declared edge is larger, this is the floor
ALPHA = 24


def rows_in(root):
    for fam in sorted(os.listdir(os.path.join(root, "NERO", "weapons"))):
        for base, dirs, files in os.walk(os.path.join(root, "NERO", "weapons", fam)):
            # res/ holds build-resolution exports of a row, not rows: they have no sidecar of their own
            dirs[:] = [d for d in dirs if d != "res"]
            for f in sorted(files):
                if f.startswith("row_") and f.endswith(".png") and "pre_rebuild" not in f:
                    yield fam, os.path.join(base, f)


def check(path):
    side = path.replace(".png", ".provenance.json")
    if not os.path.exists(side):
        # shadow_blade's sidecars are named shadow_blade_t3_<ANIM>.provenance.json
        # shadow_blade's sidecars are named <family>_<tier>_<ANIM>.provenance.json beside the row
        d = os.path.dirname(path)
        fam = os.path.basename(os.path.dirname(os.path.dirname(d)))
        tier = os.path.basename(os.path.dirname(d))
        anim = os.path.basename(path)[len("row_"):-4]
        for cand in ("%s_%s_%s.provenance.json" % (fam, tier, anim), "%s_%s.provenance.json" % (tier, anim)):
            alt = os.path.join(d, cand)
            if os.path.exists(alt):
                side = alt
                break
        else:
            side = None
    prov = json.load(open(side)) if side else {}
    cw = prov.get("cell_w") or (prov.get("cell") or {}).get("canvas")
    ch = prov.get("cell_h") or (prov.get("cell") or {}).get("canvas")
    img = Image.open(path).convert("RGBA")
    a = np.asarray(img)
    if not cw or not ch:
        return dict(path=path, error="no cell in the sidecar")
    n = img.width // cw
    if n == 0:
        return dict(path=path, error="cell %dx%d wider than the sheet %dx%d" % (cw, ch, img.width, img.height))
    tips = [f.get("tip_est") for f in (prov.get("per_frame") or [])]
    bad = []
    for i in range(n):
        cell = a[:ch, i * cw:(i + 1) * cw]
        m = cell[:, :, 3] > ALPHA
        ys, xs = np.where(m)
        if not len(xs):
            bad.append((i + 1, "empty frame"))
            continue
        edges = []
        if ys.min() < EDGE_PX: edges.append("top")
        if ys.max() >= ch - EDGE_PX: edges.append("bottom")
        if xs.min() < EDGE_PX: edges.append("left")
        if xs.max() >= cw - EDGE_PX: edges.append("right")
        if edges:
            bad.append((i + 1, "ink touches the %s edge (ink y %d..%d of %d, x %d..%d of %d)"
                        % ("/".join(edges), ys.min(), ys.max(), ch, xs.min(), xs.max(), cw)))
        t = tips[i] if i < len(tips) else None
        if t and not (EDGE_PX <= t[0] < cw - EDGE_PX and EDGE_PX <= t[1] < ch - EDGE_PX):
            bad.append((i + 1, "declared tip %s is outside the cell %dx%d" % (t, cw, ch)))
    return dict(path=path, cell=[cw, ch], frames=n, bad=bad,
                layer_origin_offset_px=prov.get("layer_origin_offset_px"))


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else ROOT
    fails = 0
    checked = 0
    for fam, path in rows_in(root):
        r = check(path)
        checked += 1
        rel = os.path.relpath(path, root)
        if r.get("error"):
            print("ERROR %-58s %s" % (rel, r["error"])); fails += 1; continue
        if r["bad"]:
            fails += 1
            print("FAIL  %-58s cell %dx%d frames %d" % (rel, r["cell"][0], r["cell"][1], r["frames"]))
            for i, why in r["bad"][:4]:
                print("        f%d: %s" % (i, why))
            if len(r["bad"]) > 4:
                print("        ... %d more frames" % (len(r["bad"]) - 4))
    print("\n%d rows checked, %d failed" % (checked, fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
