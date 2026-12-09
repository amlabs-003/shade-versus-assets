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


DEFECT_REASONS = ("body_box_above_head", "no_head_box", "figure_too_small", "will_not_fit",
                  "no_figure", "figure_lost", "weapon_lost_on_unmap")
METHOD_REASONS = ("no_fist", "no_haft", "no_body_span", "weapon_set_not_carried", "weapon_count_short",
                  "no_weapon", "no_silhouette")


def reason_code(exc):
    """(code, why) for a refused row.

    defect        the instrument or the pipeline cannot measure it yet, and the row is waiting on a fix
    method_limit  the method genuinely cannot measure it, and the row is waiting on nothing
    no_frames     the frames do not exist

    The distinction is who is waiting. A defect row is not a result and is never counted as one; a
    method limit is a result about the method, and the table shows both counts by reason so a reader can
    see how many unmeasurable rows would come back if the instrument were finished.
    """
    why = str(exc)
    reason = ""
    for r in ("body_box_above_head", "no_head_box", "no_fist", "no_haft", "no_body_span",
              "weapon_set_not_carried", "weapon_count_short", "no_weapon", "figure_too_small",
              "will_not_fit", "no_figure", "figure_lost", "weapon_lost_on_unmap"):
        if r in why:
            reason = r
            break
    if reason in DEFECT_REASONS:
        return "defect", why
    if reason in METHOD_REASONS:
        return "method_limit", why
    return "defect", why or type(exc).__name__


def summarise(rows):
    by_result, by_reason = {}, {}
    for v in rows.values():
        res = v.get("result") or ("pass" if v.get("passes") else "fail")
        by_result[res] = by_result.get(res, 0) + 1
        if res == "unmeasurable":
            c = v.get("reason_code") or "unknown"
            by_reason[c] = by_reason.get(c, 0) + 1
    passing_unjudged = sum(1 for v in rows.values()
                           if (v.get("result") or ("pass" if v.get("passes") else "fail")) == "pass"
                           and (v.get("unjudged") or v.get("unjudged_checks")))
    return {"by_result": by_result, "by_reason": by_reason,
            "passing_rows_with_an_unjudged_check": passing_unjudged,
            "display_rule": ("no number appears without the limit it was compared against, the class it "
                             "was judged under and whether it was judged at all: an attack row's limits "
                             "are loose because an attack is supposed to move, and a recorded but unjudged "
                             "number is not a verdict"),
            "rule": ("a defect row is not a result and is never counted as one; method_limit means the "
                     "method cannot measure it and the row is waiting on nothing; no_frames means the "
                     "frames do not exist")}


def class_limits(cls):
    rule = BM.CLASS_RULES.get(cls) or {}
    out = {}
    for band, spec in (rule.get("gated") or {}).items():
        out[band] = {"fraction": spec.get("max_step_fraction"), "source": spec.get("source")}
    return out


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
    # rows measured before the display fields existed keep their numbers and gain the fields here, so a
    # resumed regeneration does not leave half the artifact without the class limits a reader needs
    for v in rows.values():
        if v.get("class") and not v.get("class_limits"):
            v["class_limits"] = class_limits(v["class"])
        if "unjudged" not in v:
            v["unjudged"] = v.get("unjudged_checks") or []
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
            code, why = reason_code(e)
            data["rows"][n] = {"family": family, "animation": anim, "frames": k,
                               "result": "unmeasurable", "reason_code": code, "reason": why,
                               "class": BM.row_class(anim), "passes": None,
                               "unjudged_checks": ["row"]}
            json.dump(data, open(OUT, "w"), indent=1)
            json.dump({"rows": data["rows"]}, open(CACHE, "w"), indent=1)
            print(f"{family:12s} {anim:14s} {k:2d}f UNMEASURABLE {code}: {why[:90]}", flush=True)
            continue
        v = r["verdict"]
        rep = r["report"]
        data["rows"][n] = {
            "result": "pass" if v["passes"] else "fail",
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
            # every number in a row carries the class it was judged under and that class's own limits,
            # because an attack is supposed to move and its limits are loose on purpose: 184 px of hip
            # travel on a 1150 px figure is 16 percent of stature, which passes an attack and would fail
            # an idle. A reader who is skimming must not be able to compare the two by accident.
            "class_limits": class_limits(v["class"]),
            # a check that exists is judged; anything recorded but not judged is named here so a large
            # number on a passing row is visibly not a verdict on that number
            "unjudged": v.get("unjudged_checks") or [],
        }
        json.dump(data, open(OUT, "w"), indent=1)
        json.dump({"rows": data["rows"]}, open(CACHE, "w"), indent=1)
        print(f"{family:12s} {anim:14s} {k:2d}f {'PASS' if v['passes'] else 'FAIL'} "
              f"hips {data['rows'][n]['hips']['worst_step_px']} legs {data['rows'][n]['legs']['worst_step_px']} "
              f"slide {v['foot_slide_px']}/{v['foot_slide_limit_px']}", flush=True)
    data["summary"] = summarise(data["rows"])
    json.dump(data, open(OUT, "w"), indent=1)
    print("rows in artifact:", len(data["rows"]), "| instrument", data["instrument_commit"])
    print("by result:", data["summary"]["by_result"])
    print("by reason:", data["summary"]["by_reason"])


if __name__ == "__main__":
    main(sys.argv[1:])
