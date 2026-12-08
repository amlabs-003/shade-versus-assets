#!/usr/bin/env python3
"""Build every animation sheet for one weapon family from its raw generated rows.

Raw rows are the image model's output strips in /downloads; the mapping of
family -> animation -> [row:frames] lives in anim_raws.json next to this script so a
rebuild is reproducible instead of remembered.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = os.path.join(HERE, "anim_raws.json")
FRAMES = {"idle": 6, "walk": 8, "run": 8, "block": 4, "hit": 3, "attack_1": 6,
          "attack_2": 8, "special_attack": 10, "jump": 6, "fall": 4, "get_up": 5,
          "death": 6, "victory": 6}
AIRBORNE = {"jump", "fall"}


def main():
    family = sys.argv[1]
    spec = json.load(open(SPEC))[family]
    ok, bad = [], []
    for anim, raws in spec.items():
        n = FRAMES[anim]
        cmd = [sys.executable, os.path.join(HERE, "build_anim_sheets.py"),
               "--family", family, "--anim", anim, "--frames", str(n)]
        for r in raws:
            cmd += ["--raw", r]
        if anim in AIRBORNE:
            cmd.append("--airborne")
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode:
            bad.append((anim, p.stderr.strip().splitlines()[-1] if p.stderr else "failed"))
            continue
        d = json.loads(p.stdout)
        heights = [c["out_px"][3] - c["out_px"][1] for c in d["cells"]]
        blobs = [c["blob_count"] for c in d["cells"]]
        ok.append({"anim": anim, "frames": len(d["cells"]), "split": d["split"],
                   "scales": d["scales"], "heights": heights, "blobs": blobs})
        print(f"{anim:15s} {len(d['cells']):2d}f  scale={d['scales']}  heights={heights}  blobs={blobs}")
    print(json.dumps({"family": family, "built": len(ok), "failed": bad}, indent=1))


if __name__ == "__main__":
    main()
