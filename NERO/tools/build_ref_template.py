#!/usr/bin/env python3
"""Build the composite reference sheet for one row, from that row's master frame.

One fixed portrait template, 900 x 1200, pure white: the row's master frame in the upper half and a
clean zoom of the same master's weapon head in the lower half. One attachment, one white, no
ambiguity, and the identity half is the master rather than the approved reference sheet, because the
approved sheet carries a sword and beside an axe head it invites the sword back.

The weapon-head crop is found per row from the frame itself, never from a fixed box. If the box reaches the
shoulder, the pauldron or the torso, the build refuses: a reference that shows shoulder spikes beside
the head invites spikes on the head.

usage: build_ref_template.py --master <master.png> --out <sheet.jpg> [--json]
"""
import argparse, json, os, sys
from PIL import Image
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import head_box
import master_check

W, H = 900, 1200
MARGIN = 40
CHAR_H = 700
HEAD_W = 400
GAP = 40
PAD = 6
QUALITY = 88


def _figure_only(img):
    """Keep the largest connected component of the drawing and whiten the rest.

    A speck or a sliver of the pauldron beside the weapon-head crop reads as part of the weapon in the
    reference, and a reference that shows a spike invites a spike. The frame's own purity is checked
    before this, so this only tidies the crop.
    """
    rgb = np.array(img)
    mask = master_check._mask(rgb)
    if not mask.any():
        return img
    lab, n = master_check._label(mask)
    if n <= 1:
        return img
    sizes = master_check.ndimage.sum(mask, lab, index=range(1, n + 1))
    keep = int(np.argmax(sizes)) + 1
    out = rgb.copy()
    out[(lab != 0) & (lab != keep)] = 255
    return Image.fromarray(out)


def build(master_path, out_path, allow_body=False):
    im = Image.open(master_path).convert("RGBA")
    if im.size != (1024, 1024):
        return dict(ok=False, reasons=[f"master is {im.size[0]}x{im.size[1]}, expected 1024x1024"])
    flat = Image.new("RGB", im.size, (255, 255, 255))
    flat.paste(im, mask=im.split()[3])
    # the master must be clean before anything is built from it: a speck on the master is copied
    # into the sheet and comes back in every frame of the row
    purity = master_check.check_frame(np.array(flat))
    purity.pop("fig_mask", None)
    purity.pop("lab", None)
    if not purity["ok"]:
        return dict(ok=False, reasons=["master frame is not clean: " + r for r in purity["reasons"]],
                    purity=purity)
    # the specks the purity check named are whitened here, in the sheet itself, so the row's frames
    # cannot inherit them from their own reference
    if purity.get("stray"):
        lab, _ = master_check._label(master_check._mask(np.array(flat)))
        cleaned, killed = master_check.clean(np.array(flat), lab)
        if killed:
            flat = Image.fromarray(cleaned)
            purity.setdefault("cleaned_px", killed)
    a = np.array(im)
    found = head_box.find(a)
    if found["box"] is None:
        return dict(ok=False, reasons=found["reasons"] or ["no head found"], found=found)
    if found["touches_body"] and not allow_body:
        return dict(ok=False, reasons=found["reasons"], found=found)

    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    iw = int(flat.width * CHAR_H / flat.height)
    ident = flat.resize((iw, CHAR_H), Image.LANCZOS)
    if iw > W - 2 * MARGIN:
        iw = W - 2 * MARGIN
        ident = flat.resize((iw, int(flat.height * iw / flat.width)), Image.LANCZOS)
    canvas.paste(ident, ((W - ident.width) // 2, MARGIN))

    x0, y0, x1, y1 = found["box"]
    x0, y0 = max(0, x0 - PAD), max(0, y0 - PAD)
    x1, y1 = min(flat.width, x1 + PAD), min(flat.height, y1 + PAD)
    crop = _figure_only(flat.crop((x0, y0, x1, y1)))
    crop = crop.resize((crop.width * 3, crop.height * 3), Image.LANCZOS)
    hh = int(crop.height * HEAD_W / crop.width)
    crop = crop.resize((HEAD_W, hh), Image.LANCZOS)
    y = MARGIN + CHAR_H + GAP
    if y + crop.height > H - MARGIN:
        hh = H - MARGIN - y
        crop = crop.resize((int(crop.width * hh / crop.height), hh), Image.LANCZOS)
    canvas.paste(crop, ((W - crop.width) // 2, y))
    canvas.save(out_path, quality=QUALITY)
    return dict(ok=True, out=out_path, size=canvas.size, head_box=[int(v) for v in found["box"]],
                method=found["method"], reasons=found["reasons"], purity_notes=purity["notes"],
                bytes=os.path.getsize(out_path))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--master", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--allow-body", action="store_true",
                    help="build even if the weapon-head box reaches the body; for inspection only")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = build(args.master, args.out, allow_body=args.allow_body)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        if res["ok"]:
            print(f"template {res['out']} {res['size'][0]}x{res['size'][1]} "
                  f"{res['bytes']} bytes, weapon-head box {res['head_box']} via {res['method']}")
        else:
            print("REFUSED to build the template:")
            for r in res["reasons"]:
                print(f"  {r}")
            if res.get("found", {}).get("box"):
                print(f"  box it tried: {res['found']['box']}")
    return 0 if res["ok"] else 2


if __name__ == "__main__":
    sys.exit(main())
