#!/usr/bin/env python3
"""The governing verdict table: bands on registration-aligned frames, head box, foot slide.

usage: python3 NERO/tools/verdict_aligned.py --family soul_reaper --out /tmp/va_soul_reaper.json
"""
import argparse, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import band_motion as BM

ART = os.path.join(ROOT, "NERO", "manifests", "motion_verdicts_2026-12-09_head_box.json")
LOOPING = {"walk", "run", "idle"}
HOLDS = {"idle", "block", "victory"}


def foot_length(frame):
    """Column extent of the frame's lowest ground contact group, in px."""
    from scipy import ndimage as ndi
    alpha = frame[:, :, 3]
    fig = alpha >= BM.ALPHA_MIN
    if not fig.any():
        return None
    rows = np.where(fig.any(axis=1))[0]
    y_low, y_top = int(rows.max()), int(rows.min())
    band = max(BM.CONTACT_BAND_MIN_PX, int(round(BM.CONTACT_BAND_FRACTION * (y_low - y_top + 1))))
    m = np.zeros_like(fig)
    m[max(0, y_low - band + 1):y_low + 1, :] = fig[max(0, y_low - band + 1):y_low + 1, :]
    lab, n = ndi.label(m)
    if not n:
        return None
    widths = []
    for k in range(1, n + 1):
        cols = np.where((lab == k).any(axis=0))[0]
        if len(cols):
            widths.append(int(cols.max() - cols.min() + 1))
    return max(widths) if widths else None


def head_box_on_aligned(aligned):
    import figure_head as FH
    cxs = []
    for fr in aligned:
        try:
            b = FH.find(fr)
            box = b.get("box")
            if not box:
                return {"available": False, "why": "head finder returned no box"}
            cxs.append((box[0] + box[2]) / 2.0)
        except Exception as e:
            return {"available": False, "why": "head finder refused (%s)" % type(e).__name__}
    steps = [round(b - a, 1) for a, b in zip(cxs, cxs[1:])]
    signs = [(1 if v > 0.5 else -1 if v < -0.5 else 0) for v in steps]
    rev = sum(1 for p, q in zip(signs, signs[1:]) if p and q and p != q)
    wrap = round(cxs[0] - cxs[-1], 1)
    return {"available": True, "centre_x_px": [round(v, 1) for v in cxs], "steps_px": steps,
            "wrap_step_px": abs(wrap), "reversals": rev,
            "worst_step_px": max(abs(v) for v in steps) if steps else 0.0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    rows = [r for r in json.load(open(ART))["rows"] if r["family"] == a.family]
    if a.only:
        keep = {x.strip().upper() for x in a.only.split(",") if x.strip()}
        rows = [r for r in rows if r["animation"].upper() in keep]
    out = []
    for r in rows:
        n = int(os.path.basename(r["strip"]).split("_")[-2].split("x")[0])
        cls = r["row_class"]
        loop = cls in LOOPING
        res = BM.report_aligned(r["strip"], n, r["family"], loop=loop)
        # no truncation, held in this file because band_motion.py is foundation's: a band whose series
        # is shorter than the row has a frame missing, so it is unavailable rather than judged on the
        # surviving frames. stats() in the shared instrument still steps between the survivors.
        for name, _, _ in BM.BAND_FRACTIONS:
            st = res.get(name) or {}
            ser = st.get("series_px")
            if ser is not None and len(ser) < n:
                st["available"] = False
                st["missing_frames"] = sorted(set(range(1, n + 1)) - set(
                    i + 1 for i, v in enumerate(st.get("mass_px", [])) if v is not None)) or "unknown"
                st["why"] = ("the band has no reading on %d of %d frames, so no step is taken across the gap"
                             % (n - len(ser), n))
        arr, w = BM._frames(r["strip"], n)
        raw = [arr[:, i * w:(i + 1) * w, :] for i in range(n)]
        aligned, shifts, _ = BM.align_frames(raw, r["family"])
        res["head_box"] = head_box_on_aligned(aligned)
        fl = [v for v in (foot_length(f) for f in aligned) if v]
        foot = int(np.median(fl)) if fl else None
        slide = res["_align"].get("foot_slide_px")
        limit = round(0.25 * foot, 1) if foot else None
        v = BM.verdict(cls, res, r["strip"], n, r["family"])
        # the foot-slide gate is band_motion's, scoped to the classes whose own definition plants the
        # feet (idle and block); this file reports the slide as a number and does not gate it
        foot_check = None
        if slide is not None and limit is not None:
            foot_check = {"foot_length_px": foot, "foot_slide_px": slide, "limit_px": limit,
                          "gated": cls in ("idle", "block"),
                          "pass": (slide <= limit) if cls in ("idle", "block") else None}
        verdict = ("UNJUDGED" if v.get("unjudged") else
                   ("PASS WITH GAP" if v.get("unjudged_bands") and v["passes"] else
                    ("PASS" if v["passes"] else "FAIL")))
        out.append({"family": r["family"], "animation": r["animation"], "version": r["version"],
                    "row_class": cls, "strip": r["strip"], "loop": loop, "verdict": verdict,
                    "failed": ["%s %s" % (c["band"], c.get("value", c.get("value_px")))
                               for c in v["checks"] if not c["pass"] and c["kind"] != "unjudged"],
                    "unjudged_bands": sorted(set(v.get("unjudged_bands", []))),
                    "checks": [{"band": c["band"], "kind": c["kind"],
                                "value": c.get("value", c.get("value_px")),
                                "limit": c.get("max", c.get("max_px")), "pass": c["pass"]}
                               for c in v["checks"]],
                    "align_shift_px": res["_align"]["shifts_px"],
                    "foot_slide_px": slide, "foot_check": foot_check,
                    "head_box": {k: res["head_box"].get(k) for k in ("available", "reversals", "worst_step_px", "steps_px")},
                    "bands": {b: {"worst_step_px": res[b].get("worst_step_px"),
                                  "reversals": res[b].get("reversals"),
                                  "available": res[b].get("available"),
                                  "missing_frames": res[b].get("missing_frames"),
                                  "unavailable_frames": res[b].get("unavailable_frames"),
                                  "weapon_frames": res[b].get("weapon_frames"),
                                  "mass_frames": res[b].get("mass_frames"),
                                  "weapon_share": res[b].get("weapon_share")}
                              for b in ("head", "shoulder", "torso", "hips", "legs")},
                    "height_median_px": res["_align"]["height_median_px"]})
    json.dump({"family": a.family, "rows": out}, open(a.out, "w"), indent=1)
    for rec in out:
        print("%-12s %-14s %-4s %-14s failed %-40s foot %s" %
              (rec["family"], rec["animation"], rec["version"], rec["verdict"],
               str(rec["failed"])[:40], (rec["foot_check"] or {}).get("pass")))


if __name__ == "__main__":
    main()
