#!/usr/bin/env python3
"""Does the weapon component survive a sub-pixel scale change?

`hand_locator.weapon_component` finds the weapon in a frame, and the body silhouette that every
band centroid, step, reversal and alignment shift is measured on is the figure minus that
weapon. So all of those numbers depend on the finder returning the same weapon for the same
artwork. It does not. The same frame rendered at 0.998 and at 0.9994 returns a weapon of
24,355 px ending at row 475 and a weapon of 30,880 px ending at row 751: on one it finds only
the blade, on the other the whole shaft. On the frame where the lower shaft stays in the body,
the hips band centroid sits 7.8 px left of where it sits on the frame where the shaft is
removed, on a hold whose pixels move 0.6 px.

What the gate reads. Not the size of the component and not a percentage of it: a correct
component still differs from itself by a few percent in symmetric difference after a sub-pixel
rescale, because every boundary pixel moves, so no percentage separates correct from flipped.
The gate reads extent, the component's row and column range, in artwork coordinates so the
rescale itself is divided out, and requires it to agree with the frame's own component within
two pixels across the whole sweep. A finder that returns the blade end on one scale and the
whole shaft on another differs in extent by hundreds of pixels. A finder that returns the right
object everywhere differs by one or two. Symmetric difference stays in the output as a
diagnostic and nothing is gated on it.

Why a sweep and not a pair. The flip is not monotone in scale: one frame swept from 0.9960 to
1.0040 in steps of 0.0005 returns the blade only at 0.9980 and at 1.0010 and the whole shaft at
every other scale. A finder that is stable at one pair of scales is not necessarily stable, so
the gate sweeps the range and every scale in it must agree.

usage:
  weapon_mask_scale_check.py --frame F.png [--frame G.png] --sweep          the gate
  weapon_mask_scale_check.py --frame F.png [--scales 0.998,0.9994]          a pair, same gate
  weapon_mask_scale_check.py --sheet S.png --frames 6 [--scales ...]
  weapon_mask_scale_check.py --scan-raws [--family F] [--limit N]           every raw in the repo

--sweep defaults to 0.9960 to 1.0040 in steps of 0.0005; --sweep-from, --sweep-to and
--sweep-step change the range. --extent-tolerance is the gate, in pixels, two by default.

Exit code is 0 when every frame passed and 1 when any frame failed, so it can gate the fix.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_locator as HL  # noqa: E402
import band_motion as BM  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
DEFAULT_SCALES = (0.998, 0.9994)
SWEEP_FROM, SWEEP_TO, SWEEP_STEP = 0.9960, 1.0040, 0.0005
EXTENT_TOLERANCE = 2.0


def find(frame, family):
    """The weapon component as a boolean mask."""
    return HL.weapon_component(frame, name=family)["W"]


def rendered_at(frame, scale):
    """The frame rendered at another scale about its own centre, same canvas."""
    im = Image.fromarray(frame).convert("RGBA")
    w, h = im.size
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    small = im.resize((nw, nh), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(small, ((w - nw) // 2, (h - nh) // 2), small)
    return np.array(out)


def artwork_extent(mask, scale):
    """The component's row and column range in artwork coordinates.

    A render at another scale about the canvas centre moves every feature towards the centre by
    the scale factor, so the extent has to be divided back out or the gate would be reading its
    own rescale rather than the finder.
    """
    ys, xs = np.nonzero(mask)
    if not len(ys):
        return None
    h, w = mask.shape
    cy, cx = h / 2.0, w / 2.0
    rows = [round(cy + (float(ys.min()) - cy) / scale, 1), round(cy + (float(ys.max()) - cy) / scale, 1)]
    cols = [round(cx + (float(xs.min()) - cx) / scale, 1), round(cx + (float(xs.max()) - cx) / scale, 1)]
    return {"rows": rows, "cols": cols}


def extent_delta(ref, case):
    """The largest single-bound difference between two artwork extents, in pixels."""
    if ref is None or case is None:
        return None
    d = [abs(a - b) for a, b in zip(ref["rows"] + ref["cols"], case["rows"] + case["cols"])]
    return round(max(d), 1)


def band_centroids(frame, family):
    """Hips and legs band centroids on the body silhouette, the way the measure reads them."""
    box, _ = BM.frame_body_box(frame, family=family)
    if box is None:
        return {}
    mb = BM.body_mask(frame, family=family)
    mask = mb[0] if isinstance(mb, tuple) else mb
    out = {}
    for name, lo, hi in BM.BAND_FRACTIONS:
        if name not in ("hips", "legs"):
            continue
        r0, r1 = BM.band_rows(box, (lo, hi))
        out[name] = round(BM.centroid_x(mask[r0:r1, :]), 1)
    return out


def _case(frame, ref, ref_px, ref_extent, scale, family, tol, centroids=False):
    f = frame if scale == 1.0 else rendered_at(frame, scale)
    W = find(f, family)
    px = int(W.sum())
    ext = artwork_extent(W, scale)
    delta = extent_delta(ref_extent, ext)
    row = {"scale": scale, "weapon_px": px,
           "sym_diff_px": int((W ^ ref).sum()),
           "sym_diff_share": round(int((W ^ ref).sum()) / max(1, ref_px), 4),
           "extent": ext, "extent_delta_px": delta,
           "same_extent": delta is not None and delta <= tol}
    if centroids:
        row["band_centroids"] = band_centroids(f, family)
    return row


def compare(frame, family, scales, tol, centroids=False):
    """The finder's answer at the frame's own scale against its answer at each scale."""
    ref = find(frame, family)
    ref_px = int(ref.sum())
    ref_extent = artwork_extent(ref, 1.0)
    row = {"reference_px": ref_px, "reference_extent": ref_extent,
           "reference_band_centroids": band_centroids(frame, family) if centroids else None,
           "cases": [_case(frame, ref, ref_px, ref_extent, s, family, tol, centroids) for s in scales]}
    row["worst_extent_delta_px"] = max((c["extent_delta_px"] or 0.0) for c in row["cases"])
    row["ok"] = all(c["same_extent"] for c in row["cases"])
    return row


def sheet_frames(path, frames=None):
    """(index, frame) for each cell of a sheet, cells as wide as the sheet is tall."""
    a = np.array(Image.open(path).convert("RGBA"))
    cell = a.shape[0]
    n = a.shape[1] // cell
    if frames:
        n = min(n, frames)
    return [(i + 1, a[:, i * cell:(i + 1) * cell, :]) for i in range(n)]


def show(label, row):
    print("%-44s ref %6d px rows %s cols %s  %s"
          % (label, row["reference_px"],
             row["reference_extent"]["rows"] if row["reference_extent"] else "-",
             row["reference_extent"]["cols"] if row["reference_extent"] else "-",
             "ok" if row["ok"] else "FAILED, extent moves %s px" % row["worst_extent_delta_px"]))
    for c in row["cases"]:
        line = ("    scale %.4f  weapon %6d px  rows %s cols %s  extent moves %5.1f px  "
                "sym diff %5.1f%% (diagnostic)  %s"
                % (c["scale"], c["weapon_px"],
                   c["extent"]["rows"] if c["extent"] else "-",
                   c["extent"]["cols"] if c["extent"] else "-",
                   c["extent_delta_px"] or 0.0, 100 * c["sym_diff_share"],
                   "same" if c["same_extent"] else "DIFFERENT"))
        if c.get("band_centroids"):
            line += "  hips %5.1f legs %5.1f" % (c["band_centroids"].get("hips", float("nan")),
                                                 c["band_centroids"].get("legs", float("nan")))
        print(line)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--frame", action="append", default=[], help="single frame png, repeatable")
    ap.add_argument("--sheet", help="sheet png, one frame per cell")
    ap.add_argument("--frames", type=int, default=None, help="frames to read from --sheet")
    ap.add_argument("--scan-raws", action="store_true", help="every raw under NERO/raws")
    ap.add_argument("--family", default="void_spear")
    ap.add_argument("--scales", default=",".join(str(s) for s in DEFAULT_SCALES))
    ap.add_argument("--sweep", action="store_true", help="the gate: sweep the whole range")
    ap.add_argument("--sweep-from", type=float, default=SWEEP_FROM)
    ap.add_argument("--sweep-to", type=float, default=SWEEP_TO)
    ap.add_argument("--sweep-step", type=float, default=SWEEP_STEP)
    ap.add_argument("--extent-tolerance", type=float, default=EXTENT_TOLERANCE)
    ap.add_argument("--centroids", action="store_true", help="also report hips and legs centroids")
    ap.add_argument("--limit", type=int, default=None, help="scan at most this many raws")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.sweep:
        n = int(round((args.sweep_to - args.sweep_from) / args.sweep_step)) + 1
        scales = [round(args.sweep_from + i * args.sweep_step, 5) for i in range(n)]
        centroids = True
    else:
        scales = [float(s) for s in args.scales.split(",") if s.strip()]
        centroids = args.centroids

    out = {"scales": scales, "extent_tolerance_px": args.extent_tolerance,
           "family": args.family, "gate": "extent agreement, symmetric difference diagnostic only",
           "items": []}

    for path in args.frame:
        frame = np.array(Image.open(path).convert("RGBA"))
        row = compare(frame, args.family, scales, args.extent_tolerance, centroids)
        out["items"].append(dict(label=os.path.basename(path), path=path, **row))

    if args.sheet:
        for i, fr in sheet_frames(args.sheet, args.frames):
            row = compare(fr, args.family, scales, args.extent_tolerance, centroids)
            out["items"].append(dict(label="%s frame %d" % (os.path.basename(args.sheet), i),
                                     path=args.sheet, frame=i, **row))

    if args.scan_raws:
        raws = sorted(glob.glob(os.path.join(REPO, "NERO", "raws", "**", "*.png"), recursive=True))
        if args.limit:
            raws = raws[:args.limit]
        for path in raws:
            try:
                row = compare(np.array(Image.open(path).convert("RGBA")), args.family,
                              scales, args.extent_tolerance, centroids)
            except Exception as e:
                row = {"reference_px": None, "reference_extent": None, "cases": [], "ok": None,
                       "worst_extent_delta_px": None, "error": "%s: %s" % (type(e).__name__, e)}
            out["items"].append(dict(label=os.path.relpath(path, REPO), path=path, **row))

    out["passed"] = sum(1 for it in out["items"] if it.get("ok") is True)
    out["failed"] = sum(1 for it in out["items"] if it.get("ok") is False)
    out["errored"] = sum(1 for it in out["items"] if it.get("ok") is None)

    if args.json:
        print(json.dumps(out, indent=1))
    else:
        for it in out["items"]:
            if it.get("error"):
                print("%-44s  ERROR %s" % (it["label"], it["error"]))
            else:
                show(it["label"], it)
        print("\n%d passed, %d failed, %d errored, scales %d of %s..%s, extent tolerance %.1f px"
              % (out["passed"], out["failed"], out["errored"], len(scales),
                 scales[0], scales[-1], args.extent_tolerance))

    return 0 if out["failed"] == 0 and out["errored"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
