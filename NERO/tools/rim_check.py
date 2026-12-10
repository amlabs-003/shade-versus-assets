"""Does the pale rim that makes a near-black weapon readable survive a downscale?

The question is not whether the rim is pretty but whether it is in the MASTER and whether it is still there at the build
resolution. A pale one or two pixel edge is exactly what an eye forgives at small size and what an area-average downscale
eats, so it is measured rather than looked at.

Method
------
Take the weapon's largest connected component. The rim is the outer edge: the pixels the component has that survive no
erosion. The body is what is left after eroding by BODY_PX, and its median luminance is the reference. A boundary pixel is
RIM if its luminance exceeds the body's by RIM_RISE. The rim's thickness is the largest inward depth (from the distance
transform inside the component) at which the mean luminance of the boundary pixels is still above that threshold.

Then the same measurement on the export, with the depths scaled so both are reported in MASTER pixels. A rim that reads
the same in master pixels at both scales survives; a rim whose thickness collapses below one export pixel does not.

Run: python3 NERO/tools/rim_check.py --image <master.png> --factor 0.7075
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

BODY_PX = 8        # how far inside the silhouette the body's own luminance is read
RIM_RISE = 40.0    # luminance above the body's median that reads as the pale rim rather than the body
# THE TWO CRITERIA ARE DECLARED FROM A REASON, NOT FROM THE SPREAD THEY JUDGE.
# LEGIBLE: the rim's luminance is at least CONTRAST_MIN times the body's. 3:1 is the minimum contrast a large graphic
# element needs to be separable from what it sits on (WCAG 2.2, non-text contrast), and the weapon goes onto a dark HUD,
# so the rim's job is contrast against the background rather than fidelity to the master's own rim value.
# SURVIVES: the rim is at least MIN_EXPORT_PX thick in the export's own pixels. A bilinear sample needs more than one
# source pixel for an edge to still read as an edge; below that the rim is smeared into the body and the silhouette goes.
CONTRAST_MIN = 3.0
MIN_EXPORT_PX = 1.5
MAX_DEPTH = 8      # depths walked inward, in the image's own pixels


def measure(img, label):
    a = np.asarray(img.convert("RGBA"))
    alpha = a[:, :, 3]
    mask = alpha > 24
    lab, n = ndimage.label(mask)
    if n == 0:
        raise SystemExit("%s: no ink" % label)
    sizes = ndimage.sum(mask, lab, index=range(1, n + 1))
    comp = lab == (int(np.argmax(sizes)) + 1)
    L = 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]
    body = ndimage.binary_erosion(comp, iterations=BODY_PX)
    if not body.any():
        raise SystemExit("%s: no body after erosion" % label)
    Lbody = float(np.median(L[body]))
    edge = comp & ~ndimage.binary_erosion(comp, iterations=1)
    dist = ndimage.distance_transform_edt(comp)
    depths = []
    for d in range(0, MAX_DEPTH + 1):
        sel = edge & (dist >= d) & (dist < d + 1.5)
        if sel.sum() < 20:
            break
        depths.append((d, float(L[sel].mean()), int(sel.sum())))
    rim = [d for d, m, _c in depths if m > Lbody + RIM_RISE]
    thick = (max(rim) + 1) if rim else 0
    return dict(label=label, size=[int(img.width), int(img.height)], body_lum=round(Lbody, 1),
                edge_lum=round(depths[0][1], 1) if depths else 0.0,
                rim_rise=round((depths[0][1] - Lbody), 1) if depths else 0.0,
                rim_thickness_px=thick, depths=[(d, round(m, 1)) for d, m, _c in depths])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--factor", type=float, default=0.7075,
                    help="export scale relative to the master (1.41509 row scale x 0.5 build = 0.7075)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    m = Image.open(args.image).convert("RGBA")
    master = measure(m, "master 1:1")
    f = args.factor
    small = m.resize((max(1, int(round(m.width * f))), max(1, int(round(m.height * f)))), Image.BOX)
    export = measure(small, "export x%.4f" % f)
    # both thicknesses in master pixels
    for d in (master, export):
        d["thickness_master_px"] = round(d["rim_thickness_px"] / (f if d is export else 1.0), 2)
    contrast = export["edge_lum"] / export["body_lum"] if export["body_lum"] else 0.0
    out = dict(master=master, export=export, factor=f,
               export_contrast=round(contrast, 2), contrast_min=CONTRAST_MIN, min_export_px=MIN_EXPORT_PX,
               legible=bool(contrast >= CONTRAST_MIN),
               survives=bool(export["rim_thickness_px"] >= MIN_EXPORT_PX))
    if args.json:
        print(json.dumps(out, indent=1))
    else:
        for d in (master, export):
            print("%-16s %-11s body L %5.1f  edge L %5.1f  rise %+5.1f  rim %d px (%.2f master px)"
                  % (d["label"], "%dx%d" % tuple(d["size"]), d["body_lum"], d["edge_lum"], d["rim_rise"],
                     d["rim_thickness_px"], d["thickness_master_px"]))
            print("   depths: " + " ".join("%d:%.1f" % (dd, mm) for dd, mm in d["depths"]))
        print("export rim contrast %.2f:1 against the body (minimum %.1f): %s"
              % (out["export_contrast"], CONTRAST_MIN, "PASS" if out["legible"] else "FAIL"))
        print("export rim thickness %d px (minimum %.1f px): %s"
              % (export["rim_thickness_px"], MIN_EXPORT_PX, "PASS" if out["survives"] else "FAIL"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
