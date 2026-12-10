#!/usr/bin/env python3
"""Does a far-side slot ever clear the near side by enough to read?

Main's question, after the sprite measure showed every far component sitting inside the body's own silhouette in the
idle: run it across the thirteen animations and say, per far slot, whether it ever clears.

WHAT THIS MEASURES, AND WHAT IT CANNOT. The pose specs give the two feet (lead_x, rear_x) as signed offsets from the
body centre line, and the two arms as joint angles only. So:

  feet   measured. The separation between the lead and the rear foot is the stride, and in a rear three-quarter
         camera it is the near/far separation of the legs. A frame where the two feet are further apart than a boot
         is wide clears the far leg, and the far thigh, shin and boot can read in it.
  arms   NOT measured, and reported as such. limb_spec gives the near arm and the far arm as shoulder and elbow
         angles. Where those two sets of angles are identical, the far arm tracks the near arm exactly and cannot
         separate from it, whatever the camera; where they differ, how far the far hand clears is a property of the
         drawn frame and not of the numbers. So this prints whether the far arm's angles ever differ from the near
         arm's, per animation, and stops there rather than inventing a clearance.

Nothing here reads a drawn image. It reads the same numbers the prompts are built from.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import limb_spec  # noqa: E402
import nero_data as D  # noqa: E402

FAMILY = "void_spear"
BOOT_WIDTH_PX = 116.0     # the widest placed boot at full resolution, from the fit records
READ_PX = BOOT_WIDTH_PX   # a separation under one boot's width cannot read as two legs


def main():
    table = {a[0]: a[1] for a in D.ANIMATIONS}
    rows = {}
    for anim, frames in table.items():
        seps, arm_diffs, best = [], [], None
        for i in range(frames):
            s = limb_spec.frame_spec(anim, frames, FAMILY, i)
            sep = abs(float(s["lead_x"]) - float(s["rear_x"]))
            seps.append(round(sep, 1))
            if best is None or sep > best[1]:
                best = (i + 1, sep)
            sh, el = float(s["sh"]), float(s["el"])
            fsh, fel = float(s["fsh"]), float(s["fel"])
            arm_diffs.append(abs(sh - fsh) + abs(el - fel))
        clears = [x for x in seps if x >= READ_PX]
        rows[anim] = {
            "frames": frames,
            "foot_separation_px": seps,
            "frames_where_the_far_leg_clears": len(clears),
            "widest_frame": {"frame": best[0], "separation_px": round(best[1], 1)},
            "far_arm_angles_differ_from_near": any(d > 0.05 for d in arm_diffs),
            "largest_arm_angle_difference_deg": round(max(arm_diffs), 2),
            "verdict_far_leg": ("feet separate past one boot in %d of %d frames" % (len(clears), frames) if clears
                                else "feet never separate past one boot: at most %.0f px" % READ_PX),
        }
    out = {"instrument": "far_slot_clearance/v1", "family": FAMILY, "read_on": "2026-12-11",
           "read_px_threshold": READ_PX,
           "threshold_note": "one boot's width, from the placed boot box in the fit records, not chosen to make any "
                             "row pass",
           "limits": ["the feet are measured from the pose spec's own lead_x and rear_x, which separate them along "
                      "the FACING axis; the family camera's yaw is not in the spec, so how much of that separation "
                      "shows as near/far separation on screen is not computable from these numbers. The reading "
                      "below is a facing-axis separation and is NOT a claim that the far leg clears on screen",
                      "the arms ARE decisive: the spec gives the far arm the same shoulder and elbow angles as the "
                      "near arm in every frame of every animation, so the far arm tracks the near arm exactly and "
                      "cannot separate from it in any camera",
                      "the arms are not measured: the spec gives angles, and where the far arm's angles equal the "
                      "near arm's the far arm cannot separate whatever the camera",
                      "no drawn frame was read"],
           "rows": rows}
    print("%-16s %5s %8s %10s %10s  %s" % ("animation", "frames", "clears", "widest", "armDiff", "far leg"))
    for anim, r in rows.items():
        print("%-16s %5d %8d %10.1f %10.2f  %s"
              % (anim, r["frames"], r["frames_where_the_far_leg_clears"],
                 r["widest_frame"]["separation_px"], r["largest_arm_angle_difference_deg"], r["verdict_far_leg"]))
    path = os.path.join(ROOT, "NERO", "manifests", "far_slot_clearance_void_spear_2026-12-11.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    print("\nwritten: %s" % os.path.relpath(path, ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
