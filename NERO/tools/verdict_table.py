#!/usr/bin/env python3
"""Both verdict tables for one family: bands on the frame box, bands on the body box.

The frame box includes the weapon, so on a row whose weapon is the tallest thing in the frame the
top bands are the weapon. This writes the same table twice, once each way, so the change is
visible rather than absorbed, and it writes the body-box table twice more: with the class
tolerances carried over unchanged, and with them scaled to the body height, because body height is
smaller than figure height by the weapon above the crown and every fraction of it shrinks.

usage: python3 NERO/tools/verdict_table.py --family soul_reaper --out /tmp/vt_soul_reaper.json
"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import band_motion as BM

ART = os.path.join(ROOT, "NERO", "manifests", "motion_verdicts_2026-12-09.json")
REF_HEIGHT = 900.0   # the figure height the absolute tolerances were written against


def row_frames(strip):
    return int(os.path.basename(strip).split("_")[-2].split("x")[0])


def verdict_word(v):
    if not v.get("known"):
        return "UNKNOWN"
    if not v.get("judged", True):
        return "UNJUDGED"
    return "PASS" if v["passes"] else "FAIL"


def failed(v):
    return ["%s %s" % (c["band"], c.get("value", c.get("value_px"))) for c in v["checks"]
            if not c["pass"] and c["kind"] not in ("unjudged",)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = [r for r in json.load(open(ART))["rows"] if r["family"] == a.family]
    out = []
    for r in rows:
        n = row_frames(r["strip"])
        cls = r["row_class"]
        rec = {"family": r["family"], "animation": r["animation"], "version": r["version"],
               "row_class": cls, "strip": r["strip"]}
        if BM.CLASS_RULES[cls].get("box"):
            v = BM.verdict(cls, {}, r["strip"], n, r["family"])
            rec["verdict"] = verdict_word(v)
            rec["judged_on"] = "body box"
            out.append(rec)
            continue
        fr = BM.report(r["strip"], n)
        br = BM.report_body(r["strip"], n, r["family"])
        rec["figure_height_px"] = fr["hips"].get("figure_height_px")
        rec["body_height_px"] = br["_body"]["height_median_px"]
        rec["weapon_handling"] = br["_body"]["how"]
        vf = BM.verdict(cls, fr, r["strip"], n, r["family"])
        vb = BM.verdict(cls, br, r["strip"], n, r["family"])
        scale = (br["_body"]["height_median_px"] or REF_HEIGHT) / REF_HEIGHT
        vs = BM.verdict(cls, br, r["strip"], n, r["family"], scale=scale)
        rec["frame_box"] = {"verdict": verdict_word(vf), "failed": failed(vf)}
        rec["body_box_carried"] = {"verdict": verdict_word(vb), "failed": failed(vb)}
        rec["body_box_scaled"] = {"verdict": verdict_word(vs), "failed": failed(vs),
                                  "scale": round(scale, 4)}
        rec["band_detail"] = {b: {"worst_step_px": br[b].get("worst_step_px"),
                                  "reversals": br[b].get("reversals"),
                                  "unavailable_frames": br[b].get("unavailable_frames")}
                              for b in ("head", "shoulder", "torso", "hips", "legs")}
        out.append(rec)
    json.dump({"family": a.family, "rows": out}, open(a.out, "w"), indent=1)
    for rec in out:
        if "frame_box" in rec:
            print("%-12s %-9s %-4s frame %-14s body(carried) %-14s body(scaled) %s"
                  % (rec["family"], rec["animation"], rec["version"],
                     rec["frame_box"]["verdict"], rec["body_box_carried"]["verdict"],
                     rec["body_box_scaled"]["verdict"]))
        else:
            print("%-12s %-9s %-4s body box %s" % (rec["family"], rec["animation"],
                                                   rec["version"], rec["verdict"]))


if __name__ == "__main__":
    main()
