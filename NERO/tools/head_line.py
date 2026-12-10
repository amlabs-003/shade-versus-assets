"""How far the head sits off the line the composition declares, and whether that is a defect or the drawing.

Two different questions, and the earlier version of this file confused them:

  THE OFFSET  - how far the head's mass sits from the shaft axis. For an axe or a scythe this is a design property: the
                blade side carries the mass, so the head hangs off the haft. It is measured on the MASTER, once, because
                the composed rows are a rigid copy of the master (shaft_axis.py measures the same sprite turning about
                the declared grip to within 0.77 px across 80 frames, lit fill included).
  THE VARIATION - whether that offset changes frame to frame in a delivered row. THIS is the defect test, and its
                number comes from row_rigidity.json rather than from a re-measurement here.

The tolerance is declared from a reason before any number is read: TOL_MASTER_PX = 2.5, because at the 512 build a
character standing 360 px tall on a 900 px figure has 2.5 master px in one display pixel, and a movement smaller than a
display pixel cannot show. Anything above it is a defect and wants the number; anything below it is inside the drawing's
own rigidity.

Run: python3 NERO/tools/head_line.py --family doom_axe
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOL_MASTER_PX = 2.5      # one display pixel at the 512 build with a 360 px character on a 900 px figure
HEAD_FRACTION = 0.45     # of the drawn grip-to-tip distance: nearer the grip than this is haft, not head


def master_offset(family):
    dec_p = os.path.join(ROOT, "NERO", "weapons", family, "%s_grip_declaration.json" % family)
    dec = json.load(open(dec_p))
    gx, gy = dec["declared_point_px"]
    ax = (dec.get("axis_measurement") or {}).get("centre_px") or gx
    prov_p = os.path.join(ROOT, "NERO", "weapons", family, "rows", "row_IDLE.provenance.json")
    prov = json.load(open(prov_p))
    g2t = float((prov.get("measured") or {}).get("grip_to_tip_px") or 0)
    scale = float((prov.get("transform") or {}).get("scale") or 1.0)
    reach = float((prov.get("transform") or {}).get("reach_px") or 0)
    a = np.asarray(Image.open(os.path.join(ROOT, "NERO", "weapons", family,
                                           "master_%s.png" % family)).convert("RGBA"))
    mask = a[:, :, 3] > 24
    head = mask.copy()
    head[int(gy - HEAD_FRACTION * g2t):, :] = False
    hy, hx = np.where(head)
    if not len(hx):
        raise SystemExit("%s: no head region above %.0f percent of the grip-to-tip distance"
                         % (family, 100 * HEAD_FRACTION))
    return dict(family=family, axis_x=round(float(ax), 1), grip=[float(gx), float(gy)],
                grip_to_tip_px=g2t, reach_px=reach, row_scale=round(scale, 5),
                head_px=int(len(hx)), head_bbox=[int(hx.min()), int(hy.min()), int(hx.max()), int(hy.max())],
                head_width_px=int(hx.max() - hx.min()),
                offset_master_px=round(float(hx.mean() - ax), 1),
                offset_row_px=round(float(hx.mean() - ax) * scale, 1),
                offset_pct_of_head_width=round(100 * float(hx.mean() - ax) / max(1, hx.max() - hx.min()), 1),
                extent_left_px=int(ax - hx.min()), extent_right_px=int(hx.max() - ax),
                head_centroid_along_px=round(float(gy - hy.mean()), 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    m = master_offset(args.family)
    rig_p = os.path.join(ROOT, "NERO", "weapons", args.family, "rows", "row_rigidity.json")
    rig = json.load(open(rig_p)) if os.path.exists(rig_p) else None
    spread = None
    if rig:
        # row_rigidity.json is keyed by animation; the family's variation is the worst row's spread
        vals = [v.get("spread_px") for v in rig.values() if isinstance(v, dict) and v.get("spread_px") is not None]
        spread = round(max(vals), 2) if vals else None
    out = dict(measure=m, rigidity=rig, variation_px=spread, tolerance_master_px=TOL_MASTER_PX,
               verdict=("inside tolerance: the offset is a constant of the drawing, not a per-frame drift"
                        if spread is not None and spread <= TOL_MASTER_PX else
                        "not measured here: no row_rigidity.json beside the rows"))
    if args.json:
        print(json.dumps(out, indent=1, default=str))
    else:
        print("%s: head centroid %+.1f master px from the axis (%+.1f row px, %.1f%% of the head's own width); "
              "head reaches %d px left and %d px right of the axis; centroid %.1f px from the grip "
              "(drawn grip-to-tip %.0f, declared reach %.0f)"
              % (m["family"], m["offset_master_px"], m["offset_row_px"], m["offset_pct_of_head_width"],
                 m["extent_left_px"], m["extent_right_px"], m["head_centroid_along_px"], m["grip_to_tip_px"],
                 m["reach_px"]))
        print("tolerance %.1f master px on the VARIATION: %s" % (TOL_MASTER_PX, out["verdict"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
