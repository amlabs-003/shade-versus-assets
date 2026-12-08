#!/usr/bin/env python3
"""Report, row by row, what the compaction drops from the full prompt it was made from.

The doom_axe IDLE row came back with one hand on the haft while the brief asks for two. The full
prompt for those frames had said "both hands on the haft" all along; the compact sentence the lane
draws from said "hand in front of the shoulder at chest height". The compaction dropped the second
hand and the compact prompt went on to contradict its own Grip clause, which still said both hands.

This prints one line per row: which numbered or prose channels the compact text loses, whether its
prose argues with its own Limb line, whether the row has already been drawn, and every number the
full prompt states that never reaches the compact text, with the line it came from.

The same per-frame check is wired into build_prompts_compact, so a lossy prompt cannot be written in
the first place; this tool is the report over the whole library, and the place to look when a row
comes back wrong.

Usage
-----
    python3 tools/sweep_compact.py [--json OUT] [--verbose]
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_prompts_compact as B  # noqa: E402
import compact_audit  # noqa: E402
import limb_spec  # noqa: E402
import nero_data as D  # noqa: E402

ANIM_DIR = os.path.join(HERE, "..", "anim")
FRAME_DIR = os.path.join(HERE, "..", "prompts", "frames")


def drawn_rows():
    """Rows that already have a strip on disk, so drawn rows can be separated from rebuilt ones."""
    out = set()
    if not os.path.isdir(ANIM_DIR):
        return out
    for fam in sorted(os.listdir(ANIM_DIR)):
        d = os.path.join(ANIM_DIR, fam)
        if not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            m = re.match(r"anim_%s_([A-Z_0-9]+)_\d+x1024_v\d+\.png$" % re.escape(fam), f)
            if m:
                out.add((fam, m.group(1)))
    return out


def edge_phrase(fam, anim):
    if fam == "war_claws":
        return None
    return ("away from the body" if limb_spec.edge_faces(anim) == limb_spec.EDGE_AWAY
            else "direction the figure faces")


def sweep_row(fam, anim, frames):
    wx_row = [B.read_full_values(fam, anim, k)["wx"] for k in range(frames)]
    findings = []
    for i in range(frames):
        v = B.read_full_values(fam, anim, i)
        compact = B.compact_prompt(fam, anim, frames, i, v, wx_row)
        full = open(B._full_path(fam, anim, i)).read()
        findings.append(compact_audit.check_frame(
            fam=fam, anim=anim, i=i, frames=frames, v=v, compact=compact, full=full,
            angle_label=B.ANGLE_LABEL, head_label=B.HEAD_LABEL,
            edge_phrase=edge_phrase(fam, anim)))
    s = compact_audit.summarise(findings)
    s.update({"family": fam, "animation": anim, "frames": frames,
              "max_chars": max(len(B.compact_prompt(fam, anim, frames, i,
                                                    B.read_full_values(fam, anim, i), wx_row))
                               for i in range(frames)),
              "dropped_number_lines": sorted({d["line"] for f in findings
                                              for d in f["dropped_numbers"]})})
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", help="write the per-row result here")
    ap.add_argument("--verbose", action="store_true", help="print every dropped number with its line")
    a = ap.parse_args()

    drawn = drawn_rows()
    rows = []
    for fam in B.FAMILIES:
        for anim, frames, *_ in D.ANIMATIONS:
            r = sweep_row(fam, anim, frames)
            r["drawn"] = (fam, anim) in drawn
            rows.append(r)

    bad = [r for r in rows if not r["clean"]]
    print(f"rows swept: {len(rows)}   frames: {sum(r['frames'] for r in rows)}   "
          f"limit {B.LIMIT} chars")
    print(f"rows clean: {len(rows) - len(bad)}   rows with a finding: {len(bad)}")
    print()
    print(f"{'row':<25} {'fr':>3} {'drawn':<5} {'chars':>5}  finding")
    for r in rows:
        bits = []
        if r["lost_channels"]:
            bits.append("lost: " + ", ".join(r["lost_channels"]))
        if r["contradictions"]:
            bits.append(f"contradicts its Limb line on {len(r['contradictions'])} frame(s)")
        if r["dropped_numbers"]:
            bits.append("numbers not carried: " + " ".join(r["dropped_numbers"][:10]))
        print(f"{r['family'] + '/' + r['animation']:<25} {r['frames']:>3} "
              f"{'yes' if r['drawn'] else '-':<5} {r['max_chars']:>5}  "
              f"{'; '.join(bits) if bits else 'clean'}")

    if a.verbose:
        print("\ndropped numbers, with the line each came from:")
        seen = set()
        for r in rows:
            for line in r["dropped_number_lines"]:
                if line in seen:
                    continue
                seen.add(line)
                print(f"  {r['family']}: {line}")

    print()
    drawn_bad = [f"{r['family']}/{r['animation']}" for r in bad if r["drawn"]]
    print(f"drawn rows with a finding: {', '.join(drawn_bad) if drawn_bad else 'none'}")
    print(f"drawn rows in the library: {len(drawn)}  "
          f"({', '.join(sorted(f'{f}/{a}' for f, a in drawn))})")
    no_compact = sorted(set(os.listdir(FRAME_DIR)) - set(B.FAMILIES))
    print(f"families with no compact prompt at all, their lanes draw from the full prompt: "
          f"{', '.join(no_compact)}")

    if a.json:
        json.dump({"rows": rows, "drawn": sorted(f"{f}/{a}" for f, a in drawn)},
                  open(a.json, "w"), indent=1)
        print(f"written: {a.json}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
