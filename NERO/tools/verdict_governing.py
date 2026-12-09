"""The governing verdict artifact, generated from band_motion.judge() and nothing else.

usage: python3 NERO/tools/verdict_governing.py [family ...]

Writes NERO/manifests/motion_verdicts_2026-12-09_aligned.json. One entry point builds the report and
the verdict together, so the artifact cannot carry numbers from a series other than the one judged.
"""
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import band_motion as BM

OUT = os.path.join(ROOT, "NERO", "manifests", "motion_verdicts_governing_2026-12-09.json")
CACHE = "/tmp/governing_rows_v2.json"


def commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        return "unknown"


def header():
    return {
        "what": ("The governing motion verdicts. Regenerated from band_motion.judge() at the instrument "
                 "commit below: band centroid on the body mask with the weapon removed, on frames "
                 "aligned to the body silhouette by translation only, limits from docs/CLASS_LIMITS.md, "
                 "reversal deadband at 0.006 of figure height, foot slide judged only where the brief "
                 "plants the feet. Supersedes every earlier verdict artifact: same rows, current build."),
        "measure": BM.MEASURE,
        "instrument_commit": commit(),
        "alpha_min": BM.ALPHA_MIN,
        "canvas": BM.CANVAS,
        "limits_source": "NERO/docs/CLASS_LIMITS.md (band_motion.CLASS_RULES)",
        "reversal_deadband": "0.006 of figure height, the idle class noise floor",
        "foot_slide": ("a quarter of the row's own foot length, taken from frames with one contact group, "
                       "then the family median, then the library median marked borrowed; judged on idle and "
                       "block only, recorded and unjudged elsewhere"),
        "no_truncation_rule": "every band is judged on every frame of the row or unjudged",
    }


def main(families):
    rows = {}
    for src in (OUT, CACHE):
        if os.path.exists(src):
            try:
                got = json.load(open(src)).get("rows")
            except Exception:
                got = None
            if isinstance(got, dict):
                rows.update(got)
    data = header()
    data["rows"] = rows
    for p in sorted(glob.glob(os.path.join(ROOT, "NERO/anim/*/anim_*.png"))):
        n = os.path.basename(p)
        m = re.search(r"anim_([a-z_]+)_([A-Z_0-9]+)_(\d+)x1024_v(\d+)\.png", n)
        if not m or (families and m.group(1) not in families):
            continue
        family, anim, k = m.group(1), m.group(2), int(m.group(3))
        if BM.row_class(anim) is None:
            continue
        if n in rows and "--force" not in sys.argv:
            continue      # the instrument is frozen; a row already measured stays measured
        try:
            r = BM.judge(p, k, family=family)
        except Exception as e:
            print("ERR", n, type(e).__name__, e, flush=True)
            continue
        v = r["verdict"]
        rep = r["report"]
        data["rows"][n] = {
            "family": family, "animation": anim, "frames": k,
            "class": v["class"], "passes": v["passes"],
            "unjudged_checks": v.get("unjudged_checks") or [],
            "measure": v.get("measure"),
            "hips": {"worst_step_px": rep["hips"]["worst_step_px"], "reversals": rep["hips"]["reversals"],
                     "figure_height_px": rep["hips"]["figure_height_px"],
                     "unavailable_frames": rep["hips"]["unavailable_frames"],
                     "occluded_frames": rep["hips"]["occluded_frames"]},
            "legs": {"worst_step_px": rep["legs"]["worst_step_px"], "reversals": rep["legs"]["reversals"],
                     "unavailable_frames": rep["legs"]["unavailable_frames"]},
            "foot": {"slide_px": v["foot_slide_px"], "limit_px": v["foot_slide_limit_px"],
                     "length_px": v["foot_len_px"], "length_from": v["foot_len_from"]},
            "align_shift_px": rep["_align"]["shifts_px"],
            "checks": v["checks"],
        }
        json.dump(data, open(OUT, "w"), indent=1)
        json.dump({"rows": data["rows"]}, open(CACHE, "w"), indent=1)
        print(f"{family:12s} {anim:14s} {k:2d}f {'PASS' if v['passes'] else 'FAIL'} "
              f"hips {data['rows'][n]['hips']['worst_step_px']} legs {data['rows'][n]['legs']['worst_step_px']} "
              f"slide {v['foot_slide_px']}/{v['foot_slide_limit_px']}", flush=True)
    print("rows in artifact:", len(data["rows"]), "| instrument", data["instrument_commit"])


main(sys.argv[1:])
