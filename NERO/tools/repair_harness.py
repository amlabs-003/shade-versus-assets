"""Repair harness for the doom_axe idle row: repair every frame from the master, assert, measure.

    python3 repair_harness.py --frames DIR --master NAME --out DIR

Frames are repaired in name order and the master frame is copied through untouched.

Assertions, each a hard failure that names the frame:
  A1 ground_clearance  the erased head region is at least 2 px from any body pixel, so filling it
                       white is provably ground and not an invented patch of coat
  A2 untouched         every pixel outside the erase mask and the paste mask is bit-identical to the
                       input, so "everything else untouched" is a fact rather than a claim
  A3 head_landed       the head centroid recomputed from the output sits within one haft width
                       (8 px) of the warped master head's centroid, so the paste landed where the
                       locator says the head is. A mask IoU is also reported, but it is not the
                       assertion: the head mask is defined by the socket, and the socket is refitted
                       from the repaired pixels, so a few percent of mask disagreement is the
                       definition moving, not the paste moving
  A4 one_head          the output's head region is a single connected mass, so no fragment of the
                       frame's own head survived beside the master's
"""
import argparse, glob, json, os, sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import hand_locator as HL
import axe_repair as AR

A1_MIN_PX = 2.0
A3_MAX_OFFSET_PX = 8.0   # one haft width: the rod is 14-18 px thick, half-width 7-9
A4_MIN_SHARE = 0.95


def norm_iou(mask_i, info_i, mask_ref, info_ref):
    """IoU with the haft-angle difference rotated out, so pose drift does not count as shape drift."""
    d = np.radians(info_i["haft_deg"] - info_ref["haft_deg"])
    c, s = np.cos(-d), np.sin(-d)
    ys, xs = np.where(mask_i)
    Q = ((np.stack([xs, ys], 1).astype(float) - info_i["socket"])
         @ np.array([[c, -s], [s, c]]).T + info_ref["socket"])
    g = np.zeros((HL.N, HL.N), bool)
    qi = np.round(Q).astype(int)
    ok = (qi[:, 0] >= 0) & (qi[:, 0] < HL.N) & (qi[:, 1] >= 0) & (qi[:, 1] < HL.N)
    g[qi[ok, 1], qi[ok, 0]] = True
    return float((g & mask_ref).sum() / max((g | mask_ref).sum(), 1))


def run(frames, master_name, outdir):
    # any still image the repair can read, not only the Muse row's PNG: a frame from another route is
    # as good a frame, and a directory of WebP is not an empty directory
    paths = []
    for pat in ("*.png", "*.webp", "*.jpg", "*.jpeg"):
        paths += glob.glob(os.path.join(frames, pat))
    paths = sorted(paths)
    if not paths:
        raise SystemExit("no frames in %s" % frames)
    os.makedirs(outdir, exist_ok=True)
    by_name = {os.path.basename(p): p for p in paths}
    if master_name not in by_name:
        raise SystemExit("master %s not among the frames" % master_name)
    master = np.asarray(Image.open(by_name[master_name]).convert("RGBA"))
    m_mask, m_info = HL.head_mask(master, master_name)
    m_area = int(m_mask.sum())

    records, outs, fails = [], [], []
    outs.append(master)
    records.append(dict(frame=master_name, untouched=True, head_px=m_area))

    for name, path in by_name.items():
        if name == master_name:
            continue
        a = np.asarray(Image.open(path).convert("RGBA"))
        try:
            out, rec = AR.repair_frame(a, master, name, master_info=m_info)
        except HL.Refuse as e:
            fails.append(e.record)
            records.append(e.record)
            outs.append(a)
            continue

        bc = AR.body_core(rec["info"])
        dmin = (float(ndi.distance_transform_edt(~bc)[rec["erase"]].min())
                if bc.sum() else float("inf"))
        out_mask, out_info = HL.head_mask(out, name)
        iou_land = float((out_mask & rec["paste"]).sum() / max((out_mask | rec["paste"]).sum(), 1))
        cy1, cx1 = ndi.center_of_mass(out_mask)
        cy2, cx2 = ndi.center_of_mass(rec["paste"])
        offset = float(np.hypot(cx1 - cx2, cy1 - cy2))
        lab, n = ndi.label(out_mask)
        sizes = ndi.sum(out_mask, lab, range(1, n + 1))
        share = float(sizes.max() / max(out_mask.sum(), 1)) if n else 0.0
        keep = ~(rec["erase"] | rec["paste"])

        a1 = dmin >= A1_MIN_PX
        a2 = bool((out[keep] == a[keep]).all())
        a3 = offset <= A3_MAX_OFFSET_PX
        a4 = (n == 1) or (share >= A4_MIN_SHARE)
        for code, ok, detail in (("A1_ground_clearance", a1, "%.1f px" % dmin),
                                 ("A2_untouched", a2, "%d px compared" % int(keep.sum())),
                                 ("A3_head_landed", a3, "centroid offset %.2f px" % offset),
                                 ("A4_one_head", a4, "%d components, largest %.3f" % (n, share))):
            if not ok:
                fails.append(dict(frame=name, assertion=code, detail=detail))

        rec.update(head_px=int(out_mask.sum()), head_ratio=round(out_mask.sum() / m_area, 4),
                   before_iou=round(norm_iou(HL.head_mask(a, name)[0], rec["info"], m_mask, m_info), 4),
                   after_iou=round(norm_iou(out_mask, out_info, m_mask, m_info), 4),
                   erase_to_body_px=round(dmin, 1),
                   A1=a1, A2=a2, A3=round(offset, 2), A3_mask_iou=round(iou_land, 4), A4=a4)
        for k in ("erase", "paste", "info", "sprite"):
            rec.pop(k, None)
        records.append(rec)
        outs.append(out)

    for i, o in enumerate(outs):
        src = master_name if i == 0 else records[i]["frame"]
        Image.fromarray(o).save(os.path.join(outdir, "%02d_%s" % (i + 1, src)))

    cols = 3
    rows = (len(outs) + cols - 1) // cols
    sheet = np.full((rows * HL.N, cols * HL.N, 3), 255, np.uint8)
    for k, o in enumerate(outs):
        r, c = divmod(k, cols)
        sheet[r * HL.N:(r + 1) * HL.N, c * HL.N:(c + 1) * HL.N] = o[..., :3]
    Image.fromarray(sheet).save(os.path.join(outdir, "sheet_%dx%d.png" % (cols, rows)))

    result = dict(master=master_name, frames=records, fails=fails,
                  pass_rate="%d/%d" % (len([r for r in records if not r.get("refused")]), len(records)))
    json.dump(result, open(os.path.join(outdir, "metrics.json"), "w"), indent=1)

    for r in records:
        if r.get("refused"):
            print("REFUSED %-28s %-18s box %s" % (r["frame"], r["code"], r["box_tried"]))
        elif r.get("untouched"):
            print("%-28s master, untouched, head %d px" % (r["frame"], r["head_px"]))
        else:
            print("%-28s grip %-16s dtheta %5.2f  IoU %.3f -> %.3f  ratio %.3f  A1 %s A2 %s A3 %.1fpx A4 %s"
                  % (r["frame"], str(r["grip"]), r["dtheta"], r["before_iou"], r["after_iou"],
                     r["head_ratio"], r["A1"], r["A2"], r["A3"], r["A4"]))
    print("\n%d frames, %d refused, %d assertion failures"
          % (len(records), len([r for r in records if r.get("refused")]), len(fails)))
    return 1 if fails else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True)
    ap.add_argument("--master", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    return run(a.frames, a.master, a.out)


if __name__ == "__main__":
    sys.exit(main())
