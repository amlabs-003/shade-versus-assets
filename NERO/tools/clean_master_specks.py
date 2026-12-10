#!/usr/bin/env python3
"""Remove specks from a prepared master, and touch nothing else.

A speck on a master is copied into every frame of the row, so a master with 24 of
them seeds 24 into every sheet downstream. But "clean the specks" is only safe if
it is exactly that: the ink removed is ink that is not the weapon. So this tool
removes only whole connected components of the ink mask that

  - are not the largest component (the weapon itself), and
  - are under the second-object floor,

and it does not touch a single pixel of the largest component. That matters: a
general clean path can raise an alpha floor or nibble faint haze, which changes
the drawing. Here a pixel of the weapon changes only if the weapon's own
component does, and that component is never edited.

Enclosed regions inside the weapon are part of the weapon's component, so an
enclosed hole, faint haze and anti-aliased fringe are all left alone.

Usage:
  python3 NERO/tools/clean_master_specks.py <master.png> [--out <path>] [--floor 200] [--json]
"""
import argparse
import json
import sys

import numpy as np
from PIL import Image
from collections import deque

ALPHA_FLOOR = 24



def _main_body():
    _ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    _ap.add_argument("master")
    _ap.add_argument("--out", default=None, help="default: overwrite the master in place")
    _ap.add_argument("--floor", type=int, default=200, help="the second-object floor, in pixels")
    _ap.add_argument("--json", action="store_true")
    _ap.add_argument("--weapon-alone", action="store_true",
                     help="NAMED EXCEPTION, weapon-alone masters only: remove every component other than the "
                          "weapon's main one, whatever its size. Main's ruling of 2026-12-09: on a weapon-alone "
                          "master the weapon is one connected object, so a component that is not it is debris. "
                          "It prints every removal with its box and size, and it is safe only because a person "
                          "then looks at the raw and confirms each removed piece is not part of the design. It is "
                          "not a general rule: a design with an intentional floating element would lose it "
                          "silently, so do not use it without that look.")
    _args = _ap.parse_args()

    a = np.array(Image.open(_args.master).convert("RGBA"))
    ink = a[:, :, 3] > ALPHA_FLOOR
    H, W = ink.shape

    lab = np.zeros((H, W), int)
    sizes = {}
    nxt = 1
    for y in range(H):
        for x in range(W):
            if ink[y, x] and not lab[y, x]:
                q = deque([(y, x)])
                lab[y, x] = nxt
                n = 0
                while q:
                    cy, cx = q.popleft()
                    n += 1
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < H and 0 <= nx < W and ink[ny, nx] and not lab[ny, nx]:
                                lab[ny, nx] = nxt
                                q.append((ny, nx))
                sizes[nxt] = n
                nxt += 1

    if not sizes:
        sys.exit("clean_master_specks: no ink on %s" % _args.master)
    main = max(sizes, key=lambda k: sizes[k])
    if _args.weapon_alone:
        removed = [k for k in sizes if k != main]
        kept_small = []
    else:
        removed = [k for k, n in sizes.items() if k != main and n < _args.floor]
        kept_small = [k for k, n in sizes.items() if k != main and n >= _args.floor]

    boxes = []
    for k in removed:
        ys, xs = np.where(lab == k)
        boxes.append(dict(px=int(sizes[k]), box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]))
        a[ys, xs] = (255, 255, 255, 0)
    boxes.sort(key=lambda d: -d["px"])

    out = _args.out or _args.master
    Image.fromarray(a, "RGBA").save(out)
    report = dict(master=_args.master, out=out, components=len(sizes),
                  main_component_px=int(sizes[main]), floor_px=_args.floor,
                  removed_count=len(removed), removed_px=int(sum(sizes[k] for k in removed)),
                  removed=boxes, kept_above_floor=kept_small, weapon_alone=bool(_args.weapon_alone),
                  main_component_touched=False)
    print("clean: %d component(s), weapon %d px; removed %d speck(s), %d px, largest %d px; "
          "the weapon's own component was not edited"
          % (len(sizes), sizes[main], len(removed), report["removed_px"],
             boxes[0]["px"] if boxes else 0))
    for b in boxes[:6]:
        print("   %d px at box %s" % (b["px"], b["box"]))
    print("wrote", out)
    if _args.json:
        print(json.dumps(report))

if __name__ == "__main__":
    _main_body()
