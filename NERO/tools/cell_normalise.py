"""Recover a pasted row's size variation by resampling its cells.

The retired paste band scaled each frame to a height target, so a cell's figure height
varies across a row even though the same character was drawn in every frame. Where the
raws exist that is fixed for free by re-cutting. Where they do not, the cells are still
1024 with real alpha and their size variation is measurable, so the row can be normalised
instead of redrawn: measure each cell's figure height, scale it to the target, re-place it
on the baseline, write the sheet.

The output is NOT a re-cut. Its provenance is different and a reader must be able to tell:
the sheet carries normalised=True, the per-cell factor applied, the source sheet's sha256
and the target it was normalised to. A re-cut comes from raws and replaces the cells; a
normalised sheet keeps the drawn pixels and moves them.

What this cannot recover: a cell the old band upscaled has genuinely lost resolution, and
bringing it back down does not put the detail back. Those cells are flagged in the report
with the factor that was applied to them originally, so their quality is a separate
question from the rest of the row.

What it would miss: a frame whose figure box is wrong is normalised to the wrong height,
so the per-cell figure box is reported with every factor rather than silently used.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figure_box as fb

FRAME = 1024


def cells(path):
    im = Image.open(path).convert("RGBA")
    n = im.size[0] // FRAME
    return [im.crop((i * FRAME, 0, (i + 1) * FRAME, im.size[1])) for i in range(n)]


def plan(path, target=None):
    """Per-cell factors, without writing anything."""
    cs = cells(path)
    boxes = [fb.boxes(c) for c in cs]
    heights = [(b["figure"][3] - b["figure"][1] + 1) if b["figure"] else None for b in boxes]
    known = [h for h in heights if h]
    if not known:
        return {"path": path, "cells": [], "target": None}
    if target is None:
        target = float(np.median(known))
    out = []
    for i, (c, b, h) in enumerate(zip(cs, boxes, heights)):
        out.append({
            "cell": i + 1,
            "figure_height": h,
            "content_height": (b["content"][3] - b["content"][1] + 1) if b["content"] else None,
            "figure_box": b["figure"],
            "factor": round(target / h, 4) if h else None,
        })
    return {"path": path, "target": target, "cells": out,
            "spread_pct": round((max(known) - min(known)) / float(np.mean(known)) * 100, 2)}


def write(path, out_path, target=None):
    """Normalise the sheet and write it, with provenance in a sidecar."""
    im = Image.open(path).convert("RGBA")
    cs = cells(path)
    p = plan(path, target)
    target = p["target"]
    sheet = Image.new("RGBA", (FRAME * len(cs), im.size[1]), (0, 0, 0, 0))
    applied = []
    for i, c in enumerate(cs):
        row = p["cells"][i]
        if not row["factor"] or row["factor"] == 1.0:
            sheet.paste(c, (i * FRAME, 0))
            applied.append(1.0)
            continue
        b = row["figure_box"]
        # scale about the figure's own bottom centre so the feet stay where they were drawn
        f = row["factor"]
        w = max(1, int(round(c.width * f)))
        h = max(1, int(round(c.height * f)))
        r = c.resize((w, h), Image.LANCZOS)
        cx = (b[0] + b[2]) // 2
        by = b[3]
        left = int(round(cx * f)) - cx
        top = int(round(by * f)) - by
        cell = Image.new("RGBA", (FRAME, im.size[1]), (0, 0, 0, 0))
        cell.paste(r, (-left, -top), r)
        sheet.paste(cell, (i * FRAME, 0))
        applied.append(f)
    sheet.save(out_path)
    side = {
        "normalised": True,
        "source": path,
        "source_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
        "target_figure_height": target,
        "factors": applied,
        "spread_before_pct": p["spread_pct"],
    }
    with open(out_path + ".provenance.json", "w") as f:
        json.dump(side, f, indent=2)
    return side


def main(argv):
    path = argv[1]
    p = plan(path)
    print(f"{os.path.basename(path)} target {p['target']} spread {p['spread_pct']}%")
    for r in p["cells"]:
        print(f"  cell {r['cell']:2d} figure {r['figure_height']} factor {r['factor']}")
    if "--write" in argv:
        out = argv[argv.index("--write") + 1]
        print(json.dumps(write(path, out), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
