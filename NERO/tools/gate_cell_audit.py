#!/usr/bin/env python3
"""What each drawing-side gate measures, what it is a proxy for, and which cell it carries.

The cell moved to 1536 with a per-row cell for twelve rows, and the prompts moved with it. These gates did not, so every
"zero clips" in the tree is currently a claim made by a ruler measuring the wrong cell. This tool exists to make that
state explicit rather than implied, and to answer three questions per gate:

  what is it a proxy for     a gate measures something cheap on behalf of something expensive it cares about. clip_gate is
                             a proxy for the weapon leaving the frame; figure_box is a proxy for the figure being the size
                             the cell declared. A gate whose proxy has drifted from its purpose is how the armour width gate
                             ended up ordering two cases backwards, so the proxy is written down beside the gate.
  which cell does it carry   scanned live for the old cell's numbers (1024, 968, 512, 948, 940, 228, 740). A literal here
                             is a gate that will measure the new cell with an old ruler.
  has it a pinned case       a gate with no known answer is a threshold nobody has proved fires. Only one of these eight
                             has one.

Run:  python3 NERO/tools/gate_cell_audit.py [--json]
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# The old cell's numbers, as literals a gate could be carrying.
OLD_CELL_NUMBERS = ("1024", "968", "512", "948", "940", "228", "740")

GATES = [
    {"file": "build_anim_sheets.py", "proxy": "the drawn content staying inside the cell's ceiling and the soles landing on "
                                               "the baseline, which is the paste refusal the prompts state as a line",
     "pinned": "no"},
    {"file": "clip_gate.py", "proxy": "the weapon leaving the frame, which is the only failure a fit cannot rescue",
     "pinned": "no"},
    {"file": "figure_box.py", "proxy": "the figure being the size the cell declared, rather than a drawing that fills its "
                                        "frame at whatever scale the model chose",
     "pinned": "no"},
    {"file": "pad_delivery.py", "proxy": "the delivered file keeping a stated clear margin, so a fit cannot eat the edge",
     "pinned": "no"},
    {"file": "weapon_mask_scale_check.py", "proxy": "the weapon mask being found at the right scale, so a mask that "
                                                     "shrinks with the subject is caught",
     "pinned": "yes - the re-pinned reference case, 17 scales, and the sweep it supersedes"},
    {"file": "band_motion.py", "proxy": "the row moving through its bands, so a row that passes the still check and does "
                                         "not animate is caught",
     "pinned": "no"},
    {"file": "head_box.py", "proxy": "the head being found where the anatomy says it is, which every proportion read "
                                      "depends on",
     "pinned": "no"},
    {"file": "weapon_gate.py", "proxy": "the weapon being the size and place the spec asked for, rather than the size the "
                                         "drawing happened to give",
     "pinned": "no"},
]


def literals(path):
    out = []
    for n, line in enumerate(open(path), start=1):
        if line.lstrip().startswith("#") or line.lstrip().startswith('"""'):
            continue
        for num in OLD_CELL_NUMBERS:
            if re.search(r"(?<![0-9])%s(?![0-9])" % num, line):
                out.append((n, num, line.strip()[:90]))
                break
    return out


def main(argv):
    rows = []
    for g in GATES:
        path = os.path.join(HERE, g["file"])
        hits = literals(path) if os.path.exists(path) else []
        rows.append({**g, "carries_old_cell_numbers": hits, "reads_cell": "limb_spec" in open(path).read()})

    if "--json" in argv:
        print(json.dumps(rows, indent=1))
        return 0

    print("%-28s %-10s %-8s %s" % ("gate", "reads cell", "pinned", "old-cell literals"))
    for r in rows:
        print("%-28s %-10s %-8s %s" % (r["file"], "yes" if r["reads_cell"] else "NO",
                                       r["pinned"].split(" -")[0], len(r["carries_old_cell_numbers"])))
        for n, num, line in r["carries_old_cell_numbers"][:4]:
            print("      line %-4d %-5s %s" % (n, num, line))
    print("\nwhat each one is a proxy for:")
    for r in rows:
        print("  %-28s %s" % (r["file"], r["proxy"]))
    unpinned = [r["file"] for r in rows if r["pinned"].startswith("no")]
    print("\n%d of %d have no pinned case, so nothing has ever proved they fire: %s"
          % (len(unpinned), len(rows), ", ".join(unpinned)))
    print("\nUntil these read the cell, every zero-clip and every margin figure in the tree was measured by a ruler for "
          "the old cell.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
