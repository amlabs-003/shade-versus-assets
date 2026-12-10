#!/usr/bin/env python3
"""Which rows the canvas was bending, before the cell changes and after.

The clamp in limb_spec is a canvas guard, not a design rule: it exists so a weapon does not leave the frame. So a row
that was scaled to fit was not the row the spec asked for - it was the spec's row compressed into a cell that was too
small, and the poses drawn from it were approved at that compression. Widening the cell does not break those rows, it
reveals them.

Three lists, under the old cell and the new one, so the change is measured rather than assumed:

  A  clamps today, free after the widening   the poses we have been looking at wrong. Old and new wx/wy for every frame.
  B  clamps under both                       still a fit problem after the change, and a row to fix rather than emit.
  C  clamps under neither                    nothing to say, counted so the population is complete.

The old numbers are what the prompts carry now. The new numbers are what the same rows ask for once the cell is
1536 with the ground at 1360 and the centre line at 758 - computed by widening the limits in this process and rebuilding
the row, not by arithmetic on the scale factor, so the answer comes from the same code the prompts come from.

Run:  python3 NERO/tools/clamp_audit.py [--json]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import limb_spec as L
import nero_data as D

# The two cells, as declared inputs. The showcase cell is not here: showcases are not frames and are not rebuilt.
OLD = {"canvas": 1024, "ground": 968, "centre": 512, "edge": 40}
NEW = {"canvas": 1536, "ground": 1360, "centre": 758, "edge": 40}


def limits(cell):
    x = cell["centre"] - cell["edge"]
    y = cell["ground"] - cell["edge"]
    return x, y


def set_limits(cell):
    x, y = limits(cell)
    L.X_LIMIT = x
    L.Y_LIMIT = y
    L.WX_MIN, L.WX_MAX = -x, x
    L.WY_MAX = y
    L._FIT_CACHE.clear()
    L.clear_fit_report()


def row_positions(family, anim, frames):
    return [(L.frame_spec(anim, frames, family, i)["wx"], L.frame_spec(anim, frames, family, i)["wy"])
            for i in range(frames)]


def main(argv):
    rows = []
    for fam in D.WEAPONS:
        for anim, frames, _, _ in D.ANIMATIONS:
            set_limits(OLD)
            old_pos = row_positions(fam["id"], anim, frames)
            old_events = L.fit_report()
            set_limits(NEW)
            new_pos = row_positions(fam["id"], anim, frames)
            new_events = L.fit_report()
            scaled_old = [e for e in old_events if e["kind"] == "row scaled to fit"]
            scaled_new = [e for e in new_events if e["kind"] == "row scaled to fit"]
            moved = [(i, old_pos[i], new_pos[i]) for i in range(frames) if old_pos[i] != new_pos[i]]
            rows.append({
                "family": fam["id"], "animation": anim, "frames": frames,
                "old_scale": (scaled_old[0]["scale_x"], scaled_old[0]["scale_y"]) if scaled_old else (1.0, 1.0),
                "new_scale": (scaled_new[0]["scale_x"], scaled_new[0]["scale_y"]) if scaled_new else (1.0, 1.0),
                "requested": (scaled_old[0]["requested_x_max"], scaled_old[0]["requested_y_max"]) if scaled_old else None,
                "old_clamped_frames": len([e for e in old_events if e["kind"] != "row scaled to fit"]),
                "new_clamped_frames": len([e for e in new_events if e["kind"] != "row scaled to fit"]),
                "frames_moved": [{"frame": i + 1, "old": list(o), "new": list(n)} for i, o, n in moved],
            })

    def clamps_today(r):
        return r["old_scale"] != (1.0, 1.0) or r["old_clamped_frames"] > 0

    def clamps_after(r):
        return r["new_scale"] != (1.0, 1.0) or r["new_clamped_frames"] > 0

    A = [r for r in rows if clamps_today(r) and not clamps_after(r)]
    B = [r for r in rows if clamps_today(r) and clamps_after(r)]
    C = [r for r in rows if not clamps_today(r)]

    if "--json" in argv:
        print(json.dumps({"A_free_after_widening": A, "B_clamp_both": B, "C_clamp_neither": C}, indent=1))
        return 0

    print("cell old %dx%d ground %d centre %d   ->   new %dx%d ground %d centre %d\n"
          % (OLD["canvas"], OLD["canvas"], OLD["ground"], OLD["centre"],
             NEW["canvas"], NEW["canvas"], NEW["ground"], NEW["centre"]))
    print("A. clamps today, free after the widening: %d rows" % len(A))
    for r in A:
        print("   %-12s %-14s scale %.3f -> 1.000  %d frames change"
              % (r["family"], r["animation"], r["old_scale"][0], len(r["frames_moved"])))
        for f in r["frames_moved"][:2]:
            print("        frame %d: (%d, %d) -> (%d, %d)" % (f["frame"], f["old"][0], f["old"][1],
                                                              f["new"][0], f["new"][1]))
    print("\nB. clamps under both cells: %d rows" % len(B))
    for r in B:
        print("   %-12s %-14s scale %.3f -> %.3f  requested x %.0f y %.0f"
              % (r["family"], r["animation"], r["old_scale"][0], r["new_scale"][0],
                 (r["requested"] or (0, 0))[0], (r["requested"] or (0, 0))[1]))
    print("\nC. clamps under neither: %d rows" % len(C))
    print("   " + ", ".join("%s %s" % (r["family"], r["animation"]) for r in C[:12]) + (" ..." if len(C) > 12 else ""))
    moved_rows = len(A) + len([r for r in B if r["frames_moved"]])
    moved_frames = sum(len(r["frames_moved"]) for r in rows)
    print("\n%d rows read, %d with at least one frame's weapon position changing, %d frames in total"
          % (len(rows), moved_rows, moved_frames))
    print("A frame position that changes is a frame the frame lane has to redraw or re-fit, not a text restamp.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
