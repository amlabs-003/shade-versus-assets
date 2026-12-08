#!/usr/bin/env python3
"""Run the weapon gate over every delivered sheet and print one line per row.

The gap audit quotes a fail count per row, so the count has to be reproducible by
anyone reading it. This is that pass: it walks NERO/anim/<family>/*.png, takes the
animation name from the filename rather than by splitting on underscores (GET_UP and
SPECIAL_ATTACK are two words), runs weapon_gate.py for that row, and reports the fail
count with the failing measures grouped by name.

Usage:
  python3 NERO/tools/gap_sweep.py [--json PATH]

The JSON is the same data keyed "family/ANIM", which is what the audit table is
generated from. A fail count is not a pass rate: the blade-class measures are pose
contaminated on a long blade, which NERO/docs/generation_routes.md records.
"""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
NAME = re.compile(r"anim_(.+?)_([A-Z_0-9]+)_(\d+)x1024_v01\.png$")
MEASURE = re.compile(r"FAIL f\d+: ([a-z ]+?) [-\d+.]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="/tmp/gate_sweep.json")
    a = ap.parse_args()
    out = {}
    for fam in sorted(os.listdir(os.path.join(N, "anim"))):
        d = os.path.join(N, "anim", fam)
        if fam.startswith("_") or not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            m = NAME.match(f)
            if not m:
                continue
            anim, frames = m.group(2), int(m.group(3))
            r = subprocess.run([sys.executable, os.path.join(HERE, "weapon_gate.py"),
                                "--family", fam, "--anim", anim],
                               capture_output=True, text=True)
            fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
            classes = {}
            for l in fails:
                mm = MEASURE.match(l)
                k = mm.group(1).strip() if mm else l[:60]
                classes[k] = classes.get(k, 0) + 1
            out["%s/%s" % (fam, anim)] = {
                "frames": frames, "fails": len(fails),
                "classes": dict(sorted(classes.items(), key=lambda kv: (-kv[1], kv[0]))),
                "rc": r.returncode}
            print("%-30s %2d frames fails=%-3d %s" % (fam + "/" + anim, frames, len(fails), classes))
    json.dump(out, open(a.json, "w"), indent=1)
    print("wrote %s" % a.json)


if __name__ == "__main__":
    main()
