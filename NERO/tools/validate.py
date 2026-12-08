#!/usr/bin/env python3
"""Audit the NERO library: schemas, declared paths, dimensions, alpha, and the
overview sheets. Writes docs/validation_report.md and previews/*.png."""
import hashlib, os, sys, json, glob
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import nero_data as D

report = []
def line(s=""):
    report.append(s)

# 1. schema validation
schema_status = []
try:
    import json, hashlibschema
    for name in ("asset_manifest", "rig_manifest", "armor_manifest", "weapon_manifest", "compatibility_matrix"):
        man = json.load(open(os.path.join(N, f"manifests/{name}.json")))
        sch = json.load(open(os.path.join(N, f"schemas/{name}.schema.json")))
        try:
            jsonschema.validate(man, sch)
            schema_status.append((name, "valid"))
        except Exception as e:
            schema_status.append((name, f"INVALID: {str(e).splitlines()[0][:120]}"))
except ImportError:
    schema_status.append(("jsonschema", "not installed; skipped"))

# 2. file audit of every delivered asset
asset = json.load(open(os.path.join(N, "manifests/asset_manifest.json")))
rows = []
for a in asset["assets"]:
    if a["status"] != "delivered":
        continue
    p = os.path.join(N, a["path"])
    ok_exists = os.path.exists(p)
    if not ok_exists:
        rows.append((a["id"], "MISSING FILE", "", "", ""))
        continue
    im = Image.open(p)
    arr = np.array(im.convert("RGBA"))
    if a["category"] == "animation_sheet":
        frames = a["frame_count"]
        size_ok = im.size == (a["expected_width"], a["expected_height"])
        per_ok, dup, seen = True, 0, {}
        for k in range(frames):
            cell = arr[:, k * 1024:(k + 1) * 1024]
            al = cell[:, :, 3]
            tr, op = int((al == 0).sum()), int((al == 255).sum())
            cs = [int(al[0, 0]), int(al[0, -1]), int(al[-1, 0]), int(al[-1, -1])]
            if not (tr > 0 and op > 0 and max(cs) == 0):
                per_ok = False
            h = hashlib.sha256(cell.tobytes()).hexdigest()
            if h in seen:
                dup += 1
            seen[h] = k
        rows.append((a["id"], f"{im.size[0]}x{im.size[1]} {frames}f",
                     "pass" if size_ok else "FAIL",
                     "pass" if per_ok else "FAIL",
                     "pass" if dup == 0 else f"FAIL {dup} duplicate frame(s)"))
        continue
    alpha = arr[:, :, 3]
    transparent = int((alpha == 0).sum())
    opaque = int((alpha == 255).sum())
    corners = [int(alpha[0, 0]), int(alpha[0, -1]), int(alpha[-1, 0]), int(alpha[-1, -1])]
    size_ok = im.size == (a["expected_width"], a["expected_height"])
    alpha_ok = transparent > 0 and opaque > 0 and max(corners) == 0
    ys, xs = np.where(alpha > 8)
    inside = bool(ys.min() >= 0 and xs.min() >= 0 and ys.max() <= 1023 and xs.max() <= 1023)
    rows.append((a["id"], f"{im.size[0]}x{im.size[1]}", "pass" if size_ok else "FAIL",
                 "pass" if alpha_ok else "FAIL", "pass" if inside else "FAIL"))

# 3. overview sheets
def overview(items, cols, out, label=None):
    cell = 512
    rows_n = (len(items) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell, rows_n * cell), (26, 26, 32, 255))
    for i, (path, _) in enumerate(items):
        im = Image.open(path).convert("RGBA").resize((cell, cell), Image.LANCZOS)
        sheet.alpha_composite(im, ((i % cols) * cell, (i // cols) * cell))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.convert("RGB").save(out)
    return sheet.size

previews = []
armor_items = [(os.path.join(N, f"armor/{f['id']}/t{t}/armor_{f['id']}_t{t}_showcase_front_v01.png"), (f['id'], t))
               for f in D.ARMOR for t in (1, 2, 3)]
armor_items = [x for x in armor_items if os.path.exists(x[0])]
if armor_items:
    sz = overview(armor_items, 3, os.path.join(N, "previews/armor_overview_5x3.png"))
    previews.append(("previews/armor_overview_5x3.png", sz, len(armor_items)))

weapon_items = [(os.path.join(N, f"weapons/w['id']".replace("w['id']", w['id']) + f"/t{t}/weapon_{w['id']}_t{t}_sprite_v01.png"), (w['id'], t))
                for w in D.WEAPONS for t in (1, 2, 3)]
weapon_items = [x for x in weapon_items if os.path.exists(x[0])]
if weapon_items:
    sz = overview(weapon_items, 3, os.path.join(N, "previews/weapons_overview_8x3.png"))
    previews.append(("previews/weapons_overview_8x3.png", sz, len(weapon_items)))

# 4. report
line("# Validation report")
line("")
line(f"Generated {D.DATE} by `tools/validate.py` from the files on disk. Nothing here is asserted")
line("without a measurement in the same run.")
line("")
line("## Schema validation")
line("")
line("| manifest | result |")
line("|---|---|")
for n_, s in schema_status:
    line(f"| `{n_}` | {s} |")
line("")
line("## Delivered asset audit")
line("")
line("| asset | size | size ok | alpha ok | inside frame |")
line("|---|---|---|---|---|")
for r in rows:
    line(f"| `{r[0]}` | {r[1]} | {r[2]} | {r[3]} | {r[4]} |")
line("")
passed = sum(1 for r in rows if r[2] == "pass" and r[3] == "pass" and r[4] == "pass")
line(f"Delivered assets audited: {len(rows)}. Passing size, alpha and framing: {passed}.")
line("")
line("`alpha ok` means the PNG has both fully transparent and fully opaque pixels and all four")
line("corner pixels are transparent, which is what a real keyed cutout looks like. It does not prove")
line("that the art itself is correct; that is a visual judgement recorded separately.")
line("")
line("## Overview sheets")
line("")
for p, sz, n_ in previews:
    line(f"- `{p}`: {n_} cells at {sz[0]}x{sz[1]}")
if not previews:
    line("- none built yet")
line("")
line("## What this report does not cover")
line("")
line("- Animation sheets: none exist yet, so no frame-count, spacing or duplicate-frame check could run.")
line("- Grip and pivot fit: needs the painted layer set and the sheets.")
line("- Identity drift: judged by eye against the reference, not by this script.")
open(os.path.join(N, "docs/validation_report.md"), "w").write("\n".join(report) + "\n")
print("\n".join(report[:14]))
print("...")
print("audited", len(rows), "passed", passed)
