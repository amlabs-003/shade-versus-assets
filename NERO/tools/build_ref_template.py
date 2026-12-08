#!/usr/bin/env python3
"""Build the composite reference sheet for one row, from that row's master frame.

One fixed portrait template, 900 x 1200, pure white: the row's master frame in the upper half and a
clean zoom of the same master's weapon head in the lower half. One attachment, one white, no
ambiguity, and the identity half is the master rather than the approved reference sheet, because the
approved sheet carries a sword and beside an axe head it invites the sword back.

The head crop is found per row from the frame itself, never from a fixed box. If the box reaches the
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

W, H = 900, 1200
MARGIN = 40
CHAR_H = 700
HEAD_W = 400
GAP = 40
PAD = 6
QUALITY = 88


def build(master_path, out_path, allow_body=False):
    im = Image.open(master_path).convert("RGBA")
    if im.size != (1024, 1024):
        return dict(ok=False, reasons=[f"master is {im.size[0]}x{im.size[1]}, expected 1024x1024"])
    flat = Image.new("RGB", im.size, (255, 255, 255))
    flat.paste(im, mask=im.split()[3])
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
    crop = flat.crop((x0, y0, x1, y1))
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
                method=found["method"], reasons=found["reasons"],
                bytes=os.path.getsize(out_path))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--master", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--allow-body", action="store_true",
                    help="build even if the head box reaches the body; for inspection only")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = build(args.master, args.out, allow_body=args.allow_body)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        if res["ok"]:
            print(f"template {res['out']} {res['size'][0]}x{res['size'][1]} "
                  f"{res['bytes']} bytes, head box {res['head_box']} via {res['method']}")
        else:
            print("REFUSED to build the template:")
            for r in res["reasons"]:
                print(f"  {r}")
            if res.get("found", {}).get("box"):
                print(f"  box it tried: {res['found']['box']}")
    return 0 if res["ok"] else 2


if __name__ == "__main__":
    sys.exit(main())
