#!/usr/bin/env python3
"""Fix one frame of a built NERO animation sheet.

Two operations, both in place on the sheet:
  --drop-small --frame N   delete connected components in frame N that are small
                           relative to the frame's main blob (stray fragments left
                           over from a neighbouring figure or a stray wisp)
  --replace PATH --frame N normalise a replacement single-frame image onto the same
                           rig (height 900, baseline y=968, centred on x=512) and
                           splice it into frame N

Frames are 1024 wide, numbered from 1.
"""
import argparse, collections, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from key_and_validate import key_out, despill
from build_anim_sheets import load_rgba, components, FRAME, BASELINE, CHAR_H, ALPHA_MIN


def cell(sheet, n):
    return sheet.crop(((n - 1) * FRAME, 0, n * FRAME, FRAME))


def put(sheet, n, img):
    sheet.paste(img, ((n - 1) * FRAME, 0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", required=True)
    ap.add_argument("--frame", type=int, required=True)
    ap.add_argument("--drop-small", action="store_true")
    ap.add_argument("--replace")
    ap.add_argument("--ratio", type=float, default=0.18)
    a = ap.parse_args()

    sheet = Image.open(a.sheet).convert("RGBA")
    n = a.frame
    if not (1 <= n <= sheet.width // FRAME):
        raise SystemExit(f"frame {n} outside sheet of {sheet.width // FRAME}")

    if a.drop_small:
        c = np.array(cell(sheet, n))
        mask = c[:, :, 3] > ALPHA_MIN
        comps = components(mask, 60)
        if not comps:
            raise SystemExit("frame is empty")
        biggest = comps[0]["n"]
        killed = 0
        for comp in comps[1:]:
            if comp["n"] < a.ratio * biggest:
                x0, y0, x1, y1 = comp["bbox"]
                c[y0:y1 + 1, x0:x1 + 1] = 0
                killed += 1
        put(sheet, n, Image.fromarray(c))
        print(f"frame {n}: dropped {killed} small component(s) of {len(comps)}")

    if a.replace:
        rgba, how = load_rgba(a.replace)
        mask = rgba[:, :, 3] > ALPHA_MIN
        ys, xs = np.where(mask)
        if len(ys) == 0:
            raise SystemExit("replacement has no content")
        sub = Image.fromarray(rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
        scale = CHAR_H / float(sub.height)
        w = max(1, int(round(sub.width * scale)))
        h = max(1, int(round(sub.height * scale)))
        if h > FRAME:
            r = FRAME / float(h)
            w, h = max(1, int(round(w * r))), FRAME
        sub = sub.resize((w, h), Image.LANCZOS)
        blank = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
        left = max(0, min(FRAME - w, FRAME // 2 - w // 2))
        top = max(0, min(FRAME - h, BASELINE - h + 1))
        blank.paste(sub, (left, top), sub)
        put(sheet, n, blank)
        print(f"frame {n}: replaced from {a.replace} ({how}, scale {scale:.3f})")

    sheet.save(a.sheet)
    print("saved", a.sheet, sheet.size)


if __name__ == "__main__":
    main()
