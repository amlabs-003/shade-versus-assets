#!/usr/bin/env python3
"""The verdict table with each band's weapon share, on the frame box.

Bands on the body box were tried first and rejected: the body box changes height with the pose, so
the bands slide over the figure and the mass guard fires on legitimate compression, which turned
nine passing rows into passes with a gap for no reason about the row. The frame box keeps the
denominator steady, which is what the mass guard is calibrated against, and the weapon share is the
separate question the mass guard cannot answer.

usage: python3 NERO/tools/verdict_share.py --family soul_reaper --out /tmp/vs_soul_reaper.json
"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import band_motion as BM

ART = os.path.join(ROOT, "NERO", "manifests", "motion_verdicts_2026-12-09.json")


def label(v):
    if not v.get("known"):
        return "UNKNOWN"
    if v.get("unjudged"):
        return "UNJUDGED"
    if v.get("unjudged_bands"):
        return "PASS WITH GAP" if v["passes"] else "FAIL"
    return "PASS" if v["passes"] else "FAIL"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = [r for r in json.load(open(ART))["rows"] if r["family"] == a.family]
    out = []
    for r in rows:
        if BM.CLASS_RULES[r["row_class"]].get("box"):
            continue
        n = int(os.path.basename(r["strip"]).split("_")[-2].split("x")[0])
        res = BM.report_share(r["strip"], n, r["family"])
        v = BM.verdict(r["row_class"], res, r["strip"], n, r["family"])
        rec = {"family": r["family"], "animation": r["animation"], "version": r["version"],
               "row_class": r["row_class"], "strip": r["strip"],
               "verdict": label(v),
               "failed": ["%s %s" % (c["band"], c.get("value", c.get("value_px")))
                          for c in v["checks"] if not c["pass"] and c["kind"] != "unjudged"],
               "unjudged_bands": v.get("unjudged_bands", []),
               "checks": [{"band": c["band"], "kind": c["kind"],
                           "value": c.get("value", c.get("value_px")),
                           "limit": c.get("max", c.get("max_px")), "pass": c["pass"]}
                          for c in v["checks"]],
               "bands": {b: {"worst_step_px": res[b].get("worst_step_px"),
                             "reversals": res[b].get("reversals"),
                             "weapon_share": res[b].get("weapon_share"),
                             "weapon_frames": res[b].get("weapon_frames"),
                             "mass_unavailable": sorted(set(res[b].get("unavailable_frames", [])) - set(res[b].get("weapon_frames", [])))}
                         for b in ("head", "shoulder", "torso", "hips", "legs")}}
        out.append(rec)
    json.dump({"family": a.family, "rows": out}, open(a.out, "w"), indent=1)
    for rec in out:
        print("%-12s %-14s %-4s %-14s failed %s unjudged %s"
              % (rec["family"], rec["animation"], rec["version"], rec["verdict"],
                 rec["failed"], rec["unjudged_bands"]))


if __name__ == "__main__":
    main()
