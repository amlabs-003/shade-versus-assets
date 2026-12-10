#!/usr/bin/env python3
"""Where the accepted set actually sits, per measure, split by whether the head locator fired.

weapon_gate fails all 44 delivered sheets. Two causes fit that: the locator that feeds the measures misses the head, or
the thresholds were set against a master the drawings do not reproduce. This tells them apart with numbers rather than
argument: every measure's distribution across the accepted sheets, split into the frames where head_box fired and the
frames where it did not.

A value on a frame where the locator did not fire is a number about nothing, and the gate's output cannot currently tell
that apart from a real one. If the low values live in the not-fired group, the fault is the locator; if they are spread
across both, the measure is not measuring what it claims.

    python3 NERO/tools/weapon_gate_distribution.py [--json PATH]
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import head_box as HB
import weapon_gate as WG

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEASURES = (
    ("iou", "head overlap"),
    ("area_ratio", "head area"),
    ("haft_vs_forearm_delta", "haft angle"),
    ("haft_thickness_ratio", "haft thickness"),
    ("length_delta", "blade length"),
    ("width_delta", "blade width"),
)


def sheets():
    return sorted(glob.glob(os.path.join(N, "anim", "*", "anim_*x1024_v01.png")))


def name_of(path):
    m = re.match(r"anim_([a-z_]+?)_([A-Z_0-9]+)_(\d+)x(\d+)_v\d+", os.path.basename(path))
    return (m.group(1), m.group(2)) if m else (None, None)


def judge(path):
    fam, anim = name_of(path)
    if not fam:
        return None
    # in-process: the same run() the CLI calls, without paying a process start per sheet
    try:
        d = WG.run(fam, anim, path)
    except Exception:
        return None
    # Did the locator fire on each frame of this sheet? ASKED THE WAY THE GATE ASKS. This used to call HB.find(a) with
    # no prefer and no anim, which selects head_box's rest-pose quadrant rule for every frame of every family: a rule
    # that only means anything for a compact head in an idle pose. That call fired on 164 of the 310 delivered cells and
    # the number was read as a defect in head_box, when the gate's own call - the family's class and the row's animation -
    # fires on 310 of 310. A distribution that measures the instrument through a different call than the one under test
    # reports the call, not the instrument.
    cls, _why = WG.gate_class(fam)
    prefer = "blade" if (cls or {}).get("name") == "long_blade" else "compact"
    im = Image.open(path).convert("RGBA")
    f = im.size[1]
    fired = []
    for i in range(im.size[0] // f):
        a = np.array(im.crop((i * f, 0, (i + 1) * f, f)))
        fired.append(HB.find(a, prefer=prefer, anim=anim).get("box") is not None)
    return dict(family=fam, anim=anim, sheet=os.path.basename(path), fired=fired,
                per_frame=d.get("per_frame", []), fails=d.get("fails", []),
                thresholds=d.get("thresholds", {}))


def pct(vals, p):
    if not vals:
        return None
    v = sorted(vals)
    k = max(0, min(len(v) - 1, int(round((p / 100.0) * (len(v) - 1)))))
    return v[k]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", help="write the raw per-frame records here")
    ap.add_argument("--only", help="process a slice of the sheet list, as START:END, so a long run can be split")
    args = ap.parse_args()

    paths = sheets()
    if args.only:
        a, _, b = args.only.partition(":")
        paths = paths[int(a or 0):int(b) if b else None]
        print("slice %s of %d sheets" % (args.only, len(sheets())))
    # Serial: the measures are numpy and scipy labelling, which hold the interpreter lock, so threads made it slower
    # rather than faster when this was measured.
    res = []
    for i, p in enumerate(paths, 1):
        r = judge(p)
        if r:
            res.append(r)
        if i % 10 == 0:
            print("  %d of %d" % (i, len(paths)), flush=True)
    print("sheets judged: %d" % len(res))
    print("sheets with zero fails: %d" % sum(1 for r in res if not r["fails"]))

    rows = []
    for r in res:
        for fr in r["per_frame"]:
            idx = fr["frame"] - 1
            did = r["fired"][idx] if 0 <= idx < len(r["fired"]) else None
            rows.append(dict(sheet=r["sheet"], family=r["family"], anim=r["anim"], frame=fr["frame"],
                             fired=did, **{k: fr.get(k) for k, _ in MEASURES}))
    print("frames measured: %d, locator fired on %d, did not fire on %d"
          % (len(rows), sum(1 for x in rows if x["fired"]), sum(1 for x in rows if x["fired"] is False)))

    print("\n%-22s %5s | %-28s | %-28s" % ("measure", "n", "fired: min / p10 / median / p90 / max", "not fired: same"))
    for key, label in MEASURES:
        a = [x[key] for x in rows if x["fired"] and isinstance(x[key], (int, float))]
        b = [x[key] for x in rows if x["fired"] is False and isinstance(x[key], (int, float))]

        def band(v):
            if not v:
                return "-"
            return "%.3f %.3f %.3f %.3f %.3f" % (min(v), pct(v, 10), pct(v, 50), pct(v, 90), max(v))

        print("%-22s %5d | %-28s | %-28s" % (label, len(a) + len(b), band(a), band(b)))

    if args.json:
        json.dump(dict(rows=rows, thresholds=res[0]["thresholds"] if res else {}), open(args.json, "w"), indent=1)
        print("\nraw records: %s" % args.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
