#!/usr/bin/env python3
"""Measure every shipped animation cell in the NERO library, one row at a time.

Writes one JSON object per cell, appended to --out, so a run that hits the wall clock
resumes where it stopped. Nothing here judges a pose: every field is a number and the
instrument that produced it.

Instruments, named so the report can name them:
  figure_head.find     body height (crown to sole), sole row, head box, weapon-exclusion state
  hand_locator.weapon_component   the weapon mass, its own length and bbox, in cell pixels
  hand_locator.anatomy            the socket (the module's own "socket collar") and the head mask
  clip_gate.cells_clipping        content box against the 2 px edge rule, on the shipped sheet

Canvas: every number below is in the 1024 px cell of the shipped sheet as it sits on disk,
origin top left, ground line declared at row 968 by animation_set_spec / limb_spec.SOLE_Y.
"""
import argparse
import glob
import json
import os
import re
import sys
import time
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # the repo root
sys.path.insert(0, os.path.join(ROOT, "NERO", "tools"))

import numpy as np
from PIL import Image

FRAME = 1024
BASELINE = 968
FAMILIES = ["shadow_blade", "twin_fangs", "void_spear", "soul_reaper", "doom_axe",
            "war_hammer", "war_claws", "twinblade"]


def sheets(family):
    root = os.path.join(ROOT, "NERO", "anim", family)
    out = []
    for p in sorted(glob.glob(os.path.join(root, "*.png"))):
        base = os.path.basename(p)
        if "comparison" in base or base.startswith("strip_"):
            continue
        m = re.match(r"anim_(?P<fam>[a-z_]+)_(?P<row>[A-Z0-9_]+)_(?P<n>\d+)x1024_v\d+\.png$", base)
        if not m:
            continue
        out.append((m.group("row"), int(m.group("n")), p))
    return out


def measure_cell(job):
    family, row, idx, path = job
    import hand_locator as hl
    import figure_head as fh
    from PIL import Image as I

    im = I.open(path).convert("RGBA")
    a = np.array(im.crop((idx * FRAME, 0, (idx + 1) * FRAME, FRAME)))
    rec = dict(family=family, row=row, cell=idx + 1, sheet=os.path.basename(path))

    ink = (a[:, :, 3] >= 24)
    rec["ink_px"] = int(ink.sum())
    if not rec["ink_px"]:
        rec["empty"] = True
        return rec
    rows = np.where(ink.any(axis=1))[0]
    rec["content_bottom"] = int(rows.max())      # lowest ink anywhere: feet, or the weapon below them
    rec["content_top"] = int(rows.min())

    try:
        f = fh.find(a)
        rec["fig_h"] = f.get("fig_h")
        rec["sole"] = f.get("sole")
        rec["crown"] = f.get("crown")
        rec["head_w"] = f.get("head_w")
        rec["head_w_over_h"] = f.get("head_w_over_h")
        rec["head_frac"] = f.get("frac")
        rec["weapon_box_found"] = f.get("weapon_box") is not None
        rec["excluded_px"] = f.get("excluded_px")
        rec["fig_h_over_h"] = (round(rec["fig_h"] / rec["sole"], 4)
                               if rec.get("fig_h") and rec.get("sole") else None)
    except Exception as e:                                    # noqa: BLE001
        rec["figure_head_error"] = "%s: %s" % (type(e).__name__, e)

    try:
        w = hl.weapon_component(a)
        rec["weapon_len"] = round(float(w["weapon"]["length"]), 1)
        rec["weapon_thick"] = round(float(w["weapon"]["thickness"]), 1)
        rec["weapon_box"] = [int(v) for v in w["box"]]
        rec["weapon_ratio"] = (round(rec["weapon_len"] / rec["fig_h"], 4)
                               if rec.get("fig_h") else None)
    except hl.Refuse as e:
        rec["weapon_refused"] = e.record.get("code")
    except Exception as e:                                    # noqa: BLE001
        rec["weapon_error"] = "%s: %s" % (type(e).__name__, e)

    # the collar-top measure: hand_locator's socket, which its own head mask calls the socket
    # collar, to the far tip of the head mask. One anatomy call, then the module's own mask rule
    # (head side of the socket, within 300 px of the head centre, grown 8 px).
    try:
        an = hl.anatomy(a)
        p, u = np.asarray(an["p"], float), np.asarray(an["u"], float)
        hc = np.asarray(an["head_centre"], float)
        t_socket = float(an["t_socket"])
        rec["socket"] = [round(float(v), 1) for v in an["socket"]]
        rec["haft_deg"] = round(float(an["haft_deg"]), 2)
        yy, xx = np.mgrid[0:FRAME, 0:FRAME]
        t = (xx - p[0]) * u[0] + (yy - p[1]) * u[1]
        d = np.hypot(xx - hc[0], yy - hc[1])
        mask = an["fig"] & (t < t_socket + 8.0) & (d < 300.0)
        rec["head_px"] = int(mask.sum())
        if rec["head_px"]:
            ys, xs = np.where(mask)
            s = np.array(rec["socket"], float)
            rec["collar_top"] = round(float(np.sqrt((xs - s[0]) ** 2 + (ys - s[1]) ** 2).max()), 1)
            rec["head_along_rod"] = round(float((t[mask]).max() - t_socket), 1)
    except hl.Refuse as e:
        rec["collar_refusal"] = e.record.get("code")
    except Exception as e:                                    # noqa: BLE001
        rec["collar_error"] = "%s: %s" % (type(e).__name__, e)

    # a second weapon-head instrument, head_box.find: its own box for the weapon's head, or None
    try:
        import head_box
        hb = head_box.find(a)
        box = hb.get("box") if isinstance(hb, dict) else hb
        rec["head_box"] = [int(v) for v in box] if box else None
        rec["head_box_side"] = (int(max(box[2] - box[0], box[3] - box[1])) if box else None)
        if isinstance(hb, dict) and hb.get("refused"):
            rec["head_box_refusal"] = hb.get("code") or hb.get("reasons")
    except Exception as e:                                    # noqa: BLE001
        rec["head_box_error"] = "%s: %s" % (type(e).__name__, e)

    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="NERO/manifests/library_state_2026-12-10.jsonl")
    ap.add_argument("--families", default=",".join(FAMILIES))
    ap.add_argument("--max-seconds", type=float, default=95.0)
    ap.add_argument("--procs", type=int, default=4)
    args = ap.parse_args()

    done = set()
    if os.path.exists(args.out):
        for line in open(args.out):
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            done.add((r["family"], r["row"], r["cell"]))

    jobs = []
    clips = {}
    for fam in args.families.split(","):
        for row, n, path in sheets(fam):
            for i in range(n):
                if (fam, row, i + 1) in done:
                    continue
                jobs.append((fam, row, i, path))
    print("todo %d cells, %d already measured" % (len(jobs), len(done)), flush=True)

    t0 = time.time()
    n = 0
    with open(args.out, "a") as fh_out, Pool(args.procs) as pool:
        for rec in pool.imap_unordered(measure_cell, jobs, chunksize=1):
            fh_out.write(json.dumps(rec) + "\n")
            fh_out.flush()
            n += 1
            if time.time() - t0 > args.max_seconds:
                print("stopped at the wall clock after %d cells" % n, flush=True)
                pool.terminate()
                break
    print("wrote %d cells in %.1fs" % (n, time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
