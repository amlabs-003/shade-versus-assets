#!/usr/bin/env python3
"""One manifest that says where every armour component stands, enumerated from the tree rather than asserted.

A row exists because its prompt file exists. That is the anchor: the prompt set on disk is the list, so the manifest
cannot report a row the tree does not have, and a row that appears or disappears shows up as a count that fails.

Each row carries:
  prompt      the prompt file, and its sidecar's stamp
  raw         whether a raw draw exists, and which
  component   whether a fitted piece exists, with its fit record's rotation, scale and box
  sprite      the 171 px screen's verdict for that piece, where it has been run
  state       one of: no_raw, raw_only, fitted, screened

The count reconciles in the manifest itself, because a count that does not reconcile is how a wrong entry survived four
rebuilds: slots x tiers x families, less the prompts a single worn object absorbs at a tier.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import nero_data as D  # noqa: E402

OUT = os.path.join(N, "manifests", "component_state.json")


def prompt_rows():
    rows = []
    for p in sorted(glob.glob(os.path.join(N, "prompts", "armor_components", "*", "*.txt"))):
        fam = os.path.basename(os.path.dirname(p))
        stem = os.path.basename(p)[:-4]
        slot, _, tier = stem.rpartition("_t")
        rows.append({"family": fam, "slot": slot, "tier": int(tier), "prompt": os.path.relpath(p, ROOT)})
    return rows


def raw_for(fam, slot, tier):
    hits = sorted(glob.glob(os.path.join(N, "raws", "armor", fam, "t%d" % tier, "%s_t%d_draw*.png" % (slot, tier))))
    return [os.path.relpath(h, ROOT) for h in hits]


def component_for(fam, slot, tier):
    p = os.path.join(N, "armor", fam, "t%d" % tier, "components", "%s_v01.png" % slot)
    if not os.path.exists(p):
        return None, None
    fit = os.path.splitext(p)[0] + ".fit.json"
    rec = None
    if os.path.exists(fit):
        with open(fit) as fh:
            j = json.load(fh)
        rec = {"rotation_deg": (j.get("placed") or {}).get("rotation_deg"),
               "scale": (j.get("placed") or {}).get("scale"),
               "placed_box_px": j.get("placed_box_px"),
               "pieces_in_draw": (j.get("pieces_in_draw") or {}).get("comparable_pieces"),
               "touches_edge": j.get("touches_edge")}
    return os.path.relpath(p, ROOT), rec


def sprite_verdicts():
    """The 171 px screen's rows, keyed by the piece's file name, from whichever sprite_read records exist."""
    out = {}
    for f in glob.glob(os.path.join(N, "manifests", "sprite_read_*.json")):
        with open(f) as fh:
            j = json.load(fh)
        for r in j.get("rows") or []:
            # Both numbers, every row: the value delta and the silhouette clearance. Neither is the gate - main's
            # ruling is that a floor set from the rows it judges would encode the wrong thing, since the piece with the
            # highest delta here is on the redraw list and one that reads sits at half of it. They are the evidence
            # for the judgement, which stays "does it read at 171 px on the assembled figure".
            out[r["piece"]] = {"value_delta_at_sprite": r.get("value_delta_at_sprite"),
                               "beyond_body_at_sprite_px": r.get("beyond_body_at_sprite_px"),
                               "brightest_row_rel_y": r.get("brightest_row_rel_y"),
                               "flag": r.get("flag"),
                               "from": os.path.basename(f)}
    return out


def main():
    rows = prompt_rows()
    sprites = sprite_verdicts()
    for r in rows:
        raws = raw_for(r["family"], r["slot"], r["tier"])
        comp, fit = component_for(r["family"], r["slot"], r["tier"])
        r["raws"] = raws
        r["component"] = comp
        r["fit"] = fit
        r["sprite"] = sprites.get(os.path.basename(comp)) if comp else None
        r["state"] = ("screened" if (comp and r["sprite"]) else "fitted" if comp else "raw_only" if raws else "no_raw")

    slots, tiers, fams = len(D.SLOTS), 3, len(D.ARMOR)
    absorbed = sum(len(v) for v in D.CUIRASS_ABSORBS["cuirass"].values()) * fams
    product = slots * tiers * fams
    counts = {"slots": slots, "tiers_per_family": tiers, "families": fams,
              "slot_tier_family_product": product,
              "absorbed_prompts": absorbed,
              "absorbed_detail": {s: "tier %d, %d families" % (t, fams)
                                  for s, ts in D.CUIRASS_ABSORBS.items() for t, v in ts.items() for _ in v},
              "expected_rows": product - absorbed,
              "rows_written": len(rows),
              "reconciles": product - absorbed == len(rows)}
    # A piece on disk with no row is the same fault from the other side: the manifest would say the tree holds 365
    # components and be silent about a 366th. Every fitted piece must have a prompt, or it is retired rather than
    # orphaned.
    have = {(r["family"], r["slot"], r["tier"]) for r in rows}
    orphans = []
    for p in sorted(glob.glob(os.path.join(N, "armor", "*", "t*", "components", "*_v01.png"))):
        parts = os.path.relpath(p, os.path.join(N, "armor")).split(os.sep)
        fam, tier, name = parts[0], int(parts[1][1:]), parts[3][:-8]
        if (fam, name, tier) not in have:
            orphans.append(os.path.relpath(p, ROOT))
    counts["orphan_components"] = orphans
    counts["reconciles"] = counts["reconciles"] and not orphans
    if orphans:
        print("FAIL: %d fitted piece(s) with no prompt row, so no slot at that tier: %s"
              % (len(orphans), ", ".join(orphans)))
    if not counts["reconciles"]:
        print("FAIL: %d slots x %d tiers x %d families = %d, less %d absorbed = %d, but the tree holds %d prompt files"
              % (slots, tiers, fams, product, absorbed, product - absorbed, len(rows)))
        return 2

    by_state = {}
    for r in rows:
        by_state[r["state"]] = by_state.get(r["state"], 0) + 1
    doc = {"schema": "nero.component_state/v1", "generated": D.DATE,
           "rule": "a row exists because its prompt file exists; the count reconciles below and the builder fails "
                   "rather than writing a manifest that does not",
           "counts": counts, "by_state": by_state, "rows": rows}
    with open(OUT, "w") as fh:
        json.dump(doc, fh, indent=1)
        fh.write("\n")
    print("rows %d = %d slots x %d tiers x %d families = %d, less %d absorbed by the cuirass at tier 1"
          % (len(rows), slots, tiers, fams, product, absorbed))
    print("by state: %s" % json.dumps(by_state))
    print("written: %s" % os.path.relpath(OUT, ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
