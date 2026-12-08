#!/usr/bin/env python3
"""Route each frame of a row: pass, repair the weapon, or re-roll the frame.

The loop is generate, gate, and on a weapon-only failure repair the weapon instead of re-rolling the
frame. This tool is that routing decision, so the loop never has to read a measure itself.

Each frame gets three inputs:
  structure and pose   from audit_row.py, which owns the rig contract
  weapon               from weapon_gate.py, which owns the head measures and the family's shape class
  identity, object count and dimensions
                       from the lane's own visual pass when it writes one, because no measurement
                       here can see a face or count objects. Pass it with --lane-json.

Verdicts:
  pass    nothing failed
  repair  weapon is the only failing class, so the pose is worth keeping and the weapon is replaced
          from the master at the frame's own grip, then the frame is re-gated
  reroll  any other class failed, alone or beside weapon

A repair job is written as JSON, one per frame, for the compositor owned by the other lane. This tool
never composites and holds no compositor: it names the job and hands it over. The job carries the
frame, the row's master, both head boxes, the measures that failed and the thresholds to re-gate
against, and it carries no grip: the grip belongs to the hand locator, and a guessed anchor would
move the weapon.

usage:
  row_route.py --family doom_axe --anim IDLE
  row_route.py --family doom_axe --anim IDLE --jobs-dir /downloads/jobs --json
  row_route.py --all --json
"""
import argparse, glob, json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import weapon_gate

FRAME = 1024
CLASSES = ("structure", "pose", "weapon", "identity", "object_count", "dimensions")


def audit(family, anim, sheet=None):
    """The rig contract's verdict, run as its own program so there is one implementation of it."""
    cmd = [sys.executable, os.path.join(HERE, "audit_row.py"), "--family", family, "--anim", anim,
           "--json"]
    if sheet:
        cmd += ["--sheet", sheet]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return json.loads(proc.stdout)
    except ValueError:
        return dict(error=f"audit_row produced no JSON: {proc.stdout[-400:]}{proc.stderr[-400:]}",
                    fails=[], fails_by_frame={}, frames=0)


def lane_classes(lane_json, frame):
    """Identity, object count and dimension verdicts from the lane's visual pass, if it wrote any."""
    if not lane_json:
        return []
    data = json.load(open(lane_json)) if isinstance(lane_json, str) else lane_json
    frames = data.get("frames") or {}
    entry = frames.get(str(frame)) or frames.get(frame) or []
    if isinstance(entry, dict):
        entry = entry.get("classes") or []
    return [c for c in entry if c in CLASSES]


def route(family, anim, sheet=None, lane_json=None, jobs_dir=None):
    a = audit(family, anim, sheet)
    if a.get("error"):
        return dict(error=a["error"], family=family, anim=anim, frames=[])
    g = weapon_gate.run(family, anim, a.get("sheet") or sheet)
    n = a.get("frames") or g.get("frames") or 0
    out = dict(family=family, anim=anim, sheet=a.get("sheet"), frames=n,
               shape_class=g.get("class"), thresholds=g.get("thresholds"),
               gate_error=g.get("error"), per_frame=[], jobs=[],
               counts={c: 0 for c in CLASSES}, verdicts={"pass": 0, "repair": 0, "reroll": 0})

    shared = a.get("fails_by_frame", {}).get("all", [])
    for i in range(1, n + 1):
        classes = {}
        for entry in shared:
            classes.setdefault(entry["class"], []).append(entry["text"])
        for entry in a.get("fails_by_frame", {}).get(str(i), []):
            classes.setdefault(entry["class"], []).append(entry["text"])
        for entry in g.get("fails_by_frame", {}).get(str(i), []):
            classes.setdefault("weapon", []).append(entry["text"])
        for c in lane_classes(lane_json, i):
            classes.setdefault(c, []).append("lane visual pass")

        if not classes:
            verdict = "pass"
        elif set(classes) == {"weapon"}:
            verdict = "repair"
        else:
            verdict = "reroll"
        out["verdicts"][verdict] += 1
        for c in classes:
            out["counts"][c] += 1
        row = dict(frame=i, verdict=verdict, classes=sorted(classes),
                   why={c: v for c, v in classes.items()},
                   measures=g.get("fails_by_frame", {}).get(str(i), []))
        out["per_frame"].append(row)

        if verdict == "repair" and jobs_dir:
            out["jobs"].append(write_job(family, anim, a.get("sheet"), g, i, row, jobs_dir))

    out["measurement"] = g.get("measurement", "pose_contaminated")
    out["measurement_note"] = g.get("measurement_note")
    out["samples_per_frame"] = n
    out["repair_share"] = (out["verdicts"]["repair"] / float(n)) if n else 0.0
    return out


def write_job(family, anim, sheet, gate, frame, row, jobs_dir):
    """One repair job for the compositor: this frame, the row's master, both head boxes, the numbers."""
    os.makedirs(jobs_dir, exist_ok=True)
    im = Image.open(sheet).convert("RGBA")
    w, h = im.size
    frame_png = os.path.join(jobs_dir, f"{family}_{anim}_f{frame:02d}.png")
    im.crop(((frame - 1) * FRAME, 0, frame * FRAME, h)).save(frame_png)
    master_png = os.path.join(jobs_dir, f"{family}_{anim}_f01_master.png")
    if not os.path.exists(master_png):
        im.crop((0, 0, FRAME, h)).save(master_png)
    boxes = {r["frame"]: r["box"] for r in gate.get("per_frame", [])}
    job = dict(
        job="weapon_repair",
        family=family, anim=anim, frame=frame,
        sheet=sheet, frame_png=frame_png, master_png=master_png,
        shape_class=gate.get("class"),
        master_head_box=boxes.get(1) or (gate.get("master") or {}).get("box"),
        frame_head_box=boxes.get(frame),
        failed=row["measures"],
        expect=gate.get("thresholds"),
        # the grip point belongs to the hand locator, which the compositor's owner runs; this job
        # deliberately carries no guessed grip, because a guessed anchor would move the weapon
        grip=None,
        regate=(f"python3 NERO/tools/weapon_gate.py --family {family} --anim {anim} "
                f"--sheet <repaired row>"),
    )
    path = os.path.join(jobs_dir, f"{family}_{anim}_f{frame:02d}_repair.json")
    json.dump(job, open(path, "w"), indent=2)
    return path


def all_rows():
    rows = []
    for path in sorted(glob.glob(os.path.join(N, "anim", "*", "anim_*_*x1024_v01.png"))):
        base = os.path.basename(path)[:-len("_v01.png")]
        parts = base.split("_")
        family = parts[1] if len(parts) > 1 else ""
        # family names carry underscores, so take the family from the folder and the animation from
        # the tail
        family = os.path.basename(os.path.dirname(path))
        anim = base[len(f"anim_{family}_"):].rsplit("_", 1)[0]
        rows.append((family, anim, path))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family")
    ap.add_argument("--anim")
    ap.add_argument("--sheet")
    ap.add_argument("--all", action="store_true", help="every delivered row on disk")
    ap.add_argument("--lane-json")
    ap.add_argument("--jobs-dir")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.all:
        results = [route(f, a, s, args.lane_json, args.jobs_dir) for f, a, s in all_rows()]
    else:
        if not (args.family and args.anim):
            ap.error("give --family and --anim, or --all")
        results = [route(args.family, args.anim, args.sheet, args.lane_json, args.jobs_dir)]

    if args.json:
        print(json.dumps(results if len(results) > 1 else results[0], indent=2))
    else:
        tot = {"pass": 0, "repair": 0, "reroll": 0}
        cls_tot = {c: 0 for c in CLASSES}
        frames_tot = 0
        for r in results:
            if r.get("error"):
                print(f"{r['family']} {r['anim']}: {r['error']}")
                continue
            print(f"{r['family']} {r['anim']}: {r['frames']} frames, class {r['shape_class']}, "
                  f"{r['verdicts']['pass']} pass, {r['verdicts']['repair']} repair, "
                  f"{r['verdicts']['reroll']} reroll")
            for row in r["per_frame"]:
                why = "; ".join(row["why"].get("weapon", [])[:2]) if "weapon" in row["why"] else \
                      "; ".join(t for v in row["why"].values() for t in v)[:80]
                print(f"  f{row['frame']:<2} {row['verdict']:<6} {','.join(row['classes']) or '-':<28} {why}")
            for k, v in r["verdicts"].items():
                tot[k] += v
            for c, v in r["counts"].items():
                cls_tot[c] += v
            frames_tot += r["frames"]
        if len(results) > 1:
            print(f"\n{frames_tot} frames across {len(results)} rows: {tot['pass']} pass, "
                  f"{tot['repair']} repair, {tot['reroll']} reroll")
            print("POSE CONTAMINATED, NOT A PASS RATE: the weapon window is a disc around the "
                  "weapon's own tip, so pose change and weapon drift are not separable until it is "
                  "anchored on the grip from the hand locator.")
            print("frames failing each class: "
                  + ", ".join(f"{c} {cls_tot[c]}" for c in CLASSES if cls_tot[c]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
