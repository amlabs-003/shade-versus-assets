#!/usr/bin/env python3
"""The weapon gate: a row's weapon must be the same object in every frame.

Every frame is generated fresh, so the weapon is redrawn each time and can change size or shape
inside a row. Frame 01 is the master. Its weapon head is masked once, and every other frame is
aligned to it on the haft axis before being compared.

Three measures, all against the master:
  - silhouette overlap of the masked head, IoU 0.85 or better
  - masked head area within 10 percent of the master
  - head width over shoulder span within 5 percent of the master, because a head drawn too big for
    the body can still overlap itself well inside its own crop

Alignment is a rotation and a translation, not a scale, so a head that changed size cannot be
aligned into a pass.

Usage:
  python3 NERO/tools/weapon_gate.py --family doom_axe --anim IDLE
  python3 NERO/tools/weapon_gate.py --family doom_axe --anim IDLE --sheet PATH --json
"""
import argparse, glob, json, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import nero_data as D
import limb_spec
import head_box

FRAME = 1024
BASELINE = 968
ALPHA_MIN = 24
IOU_MIN = 0.85
AREA_TOL = 0.10
WIDTH_TOL = 0.05
SHOULDER_Y = 740


def find_sheet(family, anim):
    pat = os.path.join(N, "anim", family, f"anim_{family}_{anim}_*x1024_v01.png")
    hits = sorted(glob.glob(pat))
    return hits[-1] if hits else None


def slices(path):
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    n = max(1, w // FRAME)
    return [np.array(im.crop((i * FRAME, 0, (i + 1) * FRAME, h))) for i in range(n)], (w, h)


def frame_count(anim):
    rig = json.load(open(os.path.join(N, "manifests/rig_manifest.json")))
    for a in rig["animation_frame_counts"]:
        if a["animation"] == anim:
            return a["frames"]
    return None


GRID = 400


def _head(a):
    """Head mask and box for one frame, found from the pixels rather than from the limb numbers."""
    found = head_box.find(a)
    if found["box"] is None:
        return None, found
    x0, y0, x1, y1 = found["box"]
    mask = (a[:, :, 3] >= ALPHA_MIN)
    out = np.zeros_like(mask)
    out[y0:y1 + 1, x0:x1 + 1] = mask[y0:y1 + 1, x0:x1 + 1]
    ys, xs = np.where(out)
    if len(xs) == 0:
        return None, found
    # the drawn haft axis: the head's own principal direction, pointing away from the body
    cx, cy = xs.mean(), ys.mean()
    dx, dy = xs - cx, ys - cy
    cov = np.array([[float((dx * dx).mean()), float((dx * dy).mean())],
                    [float((dx * dy).mean()), float((dy * dy).mean())]])
    w, v = np.linalg.eigh(cov)
    axis = v[:, int(np.argmax(w))]
    if axis[0] * (cx - head_box.BODY_X) + axis[1] * (cy - head_box.SHOULDER_Y) < 0:
        axis = -axis
    info = dict(box=found["box"], area=int(len(xs)), centroid=np.array([cx, cy]),
                axis=axis, angle=float(np.arctan2(axis[1], axis[0])),
                width=float(xs.max() - xs.min()), height=float(ys.max() - ys.min()))
    return out, info


def _place(mask, info, ref, angle):
    """Rotate the head by the row's haft change and centre it, so overlap is compared shape to shape.

    No scaling: a head drawn too big stays too big and fails the area measure.
    """
    c, s = np.cos(-angle), np.sin(-angle)
    R = np.array([[c, -s], [s, c]])
    ys, xs = np.where(mask)
    pts = np.stack([xs, ys], axis=1).astype(float) - info["centroid"]
    pts = pts @ R.T + np.array([GRID / 2, GRID / 2])
    out = np.zeros((GRID, GRID), dtype=bool)
    xi = np.round(pts[:, 0]).astype(int)
    yi = np.round(pts[:, 1]).astype(int)
    ok = (xi >= 0) & (xi < GRID) & (yi >= 0) & (yi < GRID)
    out[yi[ok], xi[ok]] = True
    return out


def shoulder_span(a):
    """Width of the figure at the shoulder line, used to normalise the head width to the body."""
    mask = a[:, :, 3] >= ALPHA_MIN
    y = int(BASELINE - SHOULDER_Y)
    band = mask[max(0, y - 6):y + 7]
    xs = np.where(band.any(axis=0))[0]
    return float(xs.max() - xs.min()) if len(xs) else 0.0


def run(family, anim, path=None):
    path = path or find_sheet(family, anim)
    if not path or not os.path.exists(path):
        return dict(error=f"no sheet for {family} {anim}", fails=["no sheet to audit"])
    frames, (w, h) = slices(path)
    want = frame_count(anim)
    out = dict(family=family, anim=anim, sheet=path, frames=len(frames), expected=want,
               fails=[], notes=[], per_frame=[])
    if want and len(frames) != want:
        out["fails"].append(f"sheet holds {len(frames)} frames, manifest says {want}")
    if h != FRAME:
        out["fails"].append(f"sheet height {h}, every frame must be {FRAME}x{FRAME}")

    specs = [limb_spec.frame_spec(anim, len(frames), family, i) for i in range(len(frames))]
    heads, infos = [], []
    for i, a in enumerate(frames):
        m, info = _head(a)
        heads.append(m)
        infos.append(info)
        if m is None:
            tried = info.get("box") if isinstance(info, dict) else None
            why = "; ".join(info.get("reasons", [])) if isinstance(info, dict) else ""
            out["fails"].append(f"f{i + 1}: no weapon head found, so the frame cannot be compared "
                                f"(box tried {tried}; {why or 'no reason given'})")
    if heads[0] is None:
        out["notes"].append("master frame has no readable head, gate cannot run")
        return out

    m_shoulder = shoulder_span(frames[0])
    m_ratio = (infos[0]["width"] / m_shoulder) if m_shoulder else 0.0
    master = _place(heads[0], infos[0], None, 0.0)
    for i in range(1, len(frames)):
        if heads[i] is None:
            continue
        angle = infos[i]["angle"] - infos[0]["angle"]
        cand = _place(heads[i], infos[i], master, angle)
        inter = np.logical_and(cand, master).sum()
        union = np.logical_or(cand, master).sum()
        iou = float(inter) / float(union) if union else 0.0
        area = infos[i]["area"] / float(infos[0]["area"])
        sh = shoulder_span(frames[i])
        ratio = (infos[i]["width"] / sh) if sh else 0.0
        wdel = (ratio / m_ratio - 1.0) if m_ratio else 0.0
        row = dict(frame=i + 1, iou=round(iou, 3), area_ratio=round(area, 3),
                   head_width=round(infos[i]["width"], 1), shoulder_span=round(sh, 1),
                   width_over_shoulder=round(ratio, 4), width_delta=round(wdel, 4),
                   box=[int(v) for v in infos[i]["box"]])
        out["per_frame"].append(row)
        if iou < IOU_MIN:
            out["fails"].append(f"f{i + 1}: head overlap {iou:.3f} against the master, under {IOU_MIN}")
        if abs(area - 1.0) > AREA_TOL:
            out["fails"].append(f"f{i + 1}: head area {area:.2f} of the master, outside "
                                f"{int(AREA_TOL * 100)} percent")
        if abs(wdel) > WIDTH_TOL:
            out["fails"].append(f"f{i + 1}: head width over shoulder span {ratio:.3f} against the "
                                f"master's {m_ratio:.3f}, outside {int(WIDTH_TOL * 100)} percent")
    out["master"] = dict(area=infos[0]["area"], head_width=round(infos[0]["width"], 1),
                         shoulder_span=round(m_shoulder, 1), width_over_shoulder=round(m_ratio, 4),
                         box=[int(v) for v in infos[0]["box"]])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--anim", required=True)
    ap.add_argument("--sheet")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    out = run(args.family, args.anim, args.sheet)
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"weapon gate, {out.get('family')} {out.get('anim')}: {out.get('frames')} frames")
        if out.get("error"):
            print(out["error"])
            return 1
        if "master" not in out:
            for n in out.get("notes", []):
                print(f"note {n}")
            for f in out.get("fails", []):
                print(f"FAIL {f}")
            return 1
        print(f"master: head area {out['master']['area']} px, width {out['master']['head_width']} px, "
              f"width/shoulder {out['master']['width_over_shoulder']}")
        for r in out["per_frame"]:
            print(f"  f{r['frame']}: IoU {r['iou']:.3f}  area {r['area_ratio']:.2f}  "
                  f"width/shoulder {r['width_over_shoulder']:.3f} ({r['width_delta']:+.1%})")
        for f in out["fails"]:
            print(f"FAIL {f}")
        if not out["fails"]:
            print("weapon: pass")
        for n in out["notes"]:
            print(f"note {n}")
    return 1 if out.get("fails") else 0


if __name__ == "__main__":
    sys.exit(main())
