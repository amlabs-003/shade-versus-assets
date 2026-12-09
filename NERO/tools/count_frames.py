"""Frame-level counts under the governing measure. Cache per row so the run can be split.

Usage: python3 count_frames.py doom_axe shadow_blade
"""
import glob
import json
import os
import re
import sys

sys.path.insert(0, "NERO/tools")
import band_motion as bm

CACHE = "NERO/manifests/frame_counts_2026-12-09.json"
BRIEF = {"IDLE": 6, "WALK": 8, "RUN": 8, "BLOCK": 4, "HIT": 3, "ATTACK_1": 6, "ATTACK_2": 8,
         "SPECIAL_ATTACK": 10, "JUMP": 6, "FALL": 4, "GET_UP": 5, "DEATH": 6, "VICTORY": 6}
FAMILIES = 8


def main(families):
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    for p in sorted(glob.glob("NERO/anim/*/anim_*.png")):
        n = os.path.basename(p)
        m = re.search(r"anim_([a-z_]+)_([A-Z_0-9]+)_(\d+)x1024_v(\d+)\.png", n)
        if not m or m.group(1) not in families or n in cache:
            continue
        family, anim, k = m.group(1), m.group(2), int(m.group(3))
        if bm.row_class(anim) is None:
            continue
        try:
            r = bm.judge(p, k, family=family)
        except Exception as e:
            print("ERR", n, type(e).__name__, e, flush=True)
            continue
        v = r["verdict"]
        cache[n] = dict(family=family, anim=anim, frames=k, passes=v["passes"],
                        unjudged=v.get("unjudged_checks") or [],
                        hips=r["report"]["hips"]["worst_step_px"],
                        legs=r["report"]["legs"]["worst_step_px"],
                        hips_rev=r["report"]["hips"]["reversals"],
                        legs_rev=r["report"]["legs"]["reversals"])
        json.dump(cache, open(CACHE, "w"), indent=1)
        print(f"{family:12s} {anim:14s} {k:2d}f  hips {cache[n]['hips']} rev {cache[n]['hips_rev']} "
              f"legs {cache[n]['legs']} rev {cache[n]['legs_rev']}  "
              f"{'PASS' if v['passes'] else 'FAIL'} {cache[n]['unjudged']}", flush=True)
    print("cached rows:", len(cache))


main(sys.argv[1:])
