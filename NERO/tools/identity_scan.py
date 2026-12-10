#!/usr/bin/env python3
"""Identity invariants measured on a delivered frame, with the instrument's limits printed beside the number.

The first invariant is the weapon's: the armour may carry gold and the weapon may not. That is a statement the character
and weapon locks both make, and it is measurable in one line because the weapon is already isolated by its own mask -
gold pixels inside the weapon mask, divided by the weapon's own area.

The instrument is a hue band, so it is proved in both directions before it is trusted on a drawing:
  - a known clean case: a delivered weapon reads zero gold
  - a known dirty case: the same weapon with a gold patch pasted inside its own mask reads a non-zero count
A band that passes the first and fails the second is not a measure, it is a constant.

    python3 NERO/tools/identity_scan.py --family soul_reaper --anim IDLE
    python3 NERO/tools/identity_scan.py --self-test
"""
import argparse
import glob
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
N = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import head_box
import weapon_gate as WG

# The gold band. Stated here rather than inline so the limits have one home: it reads a warm fracture line and a gold
# trim the same way, and it will read a warm rim light as gold at the silhouette. That is why it is only ever applied
# inside a mask that is already known to be the object being asked about.
GOLD = dict(r_min=140, g_min=95, b_max=95, rg_min=30, gb_min=25)

# The violet band, for the same fracture web read the wrong way round. The web is stated as running gold at the crack
# edge and warmer orange where it crosses; violet is what a cool rim light or an emission line reads as. It is here so
# that "the lines are absent" and "the lines are the wrong colour" can be told apart, which are different defects.
VIOLET = dict(b_min=120, r_min=80, b_g_min=45, r_g_min=20)


def gold_mask(a):
    rgb = a[:, :, :3].astype(int)
    R, G, B = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return ((R > GOLD["r_min"]) & (G > GOLD["g_min"]) & (B < GOLD["b_max"])
            & (R > G + GOLD["rg_min"]) & (G > B + GOLD["gb_min"]))


def violet_mask(a):
    rgb = a[:, :, :3].astype(int)
    R, G, B = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return ((B > VIOLET["b_min"]) & (R > VIOLET["r_min"])
            & (B > G + VIOLET["b_g_min"]) & (R > G + VIOLET["r_g_min"]))


def figure_colour(a):
    """Gold and violet inside the figure, per 1000 of the figure's own area.

    The denominator is the whole visible figure, weapon included, because that is what the published soul_reaper table
    used and the numbers have to stay comparable with it. The limit is in the doc: a warm rim light at the silhouette
    and a hot edge on a weapon both read as gold in this band.
    """
    m = head_box._mask(a)
    n = int(m.sum())
    if n == 0:
        return None
    g = int((gold_mask(a) & m).sum())
    v = int((violet_mask(a) & m).sum())
    return dict(figure_px=n, gold_px=g, violet_px=v,
                gold_per_1000=1000.0 * g / n, violet_per_1000=1000.0 * v / n)


def weapon_mask(a, prefer):
    """The weapon's own mask: the gate's head box, grown to hold the whole lobe rather than the head alone."""
    found = head_box.find(a, prefer=prefer, anim=None, weapon_alone=True)
    if not found.get("box"):
        return None
    m = head_box._mask(a)
    x0, y0, x1, y1 = found["box"]
    out = np.zeros_like(m)
    out[y0:y1 + 1, x0:x1 + 1] = m[y0:y1 + 1, x0:x1 + 1]
    return out


def weapon_gold(a, prefer):
    m = weapon_mask(a, prefer)
    if m is None or m.sum() == 0:
        return None
    g = gold_mask(a) & m
    return dict(weapon_px=int(m.sum()), gold_px=int(g.sum()),
                gold_per_1000=1000.0 * float(g.sum()) / float(m.sum()))


def sheet_frames(path):
    """Frames from a sheet, refusing anything that is not a whole number of square cells.

    A strip export (strip_<row>.png, 1365x341) matches the same glob as the sheet it was cut from and is not a sheet.
    weapon_gate.slices raises SystemExit on it, which is the right refusal but the wrong shape for a scanner that walks
    a directory: one strip in the tree should not end the run. So the shape is checked here and reported as an error.
    """
    with Image.open(path) as im:
        w, h = im.size
    if h == 0 or w % h:
        raise NotASheet("%s is %dx%d, which is not a whole number of %d px frames" % (os.path.basename(path), w, h, h))
    frames, _ = WG.slices(path)
    return frames


class NotASheet(Exception):
    """A file that matched the sheet glob but is not a frame sheet."""


def scan(family, anim, path=None):
    cls, why = WG.gate_class(family)
    if cls is None:
        return dict(family=family, anim=anim, error=why)
    prefer = "blade" if cls["name"] == "long_blade" else "compact"
    path = path or WG.find_sheet(family, anim)
    if not path:
        return dict(family=family, anim=anim, error="no sheet")
    try:
        frames = sheet_frames(path)
    except NotASheet as e:
        return dict(family=family, anim=anim, error=str(e))
    out = []
    for i, a in enumerate(frames):
        r = weapon_gold(a, prefer)
        out.append(dict(frame=i + 1, **(r or dict(error="no weapon mask"))))
    vals = [f["gold_per_1000"] for f in out if f.get("gold_per_1000") is not None]
    fig = [figure_colour(a) for a in frames]
    fig = [f for f in fig if f]
    return dict(family=family, anim=anim, sheet=os.path.basename(path), frames=out,
                median=None if not vals else round(float(np.median(vals)), 3),
                max=None if not vals else round(float(np.max(vals)), 3),
                figure=fig,
                figure_gold_median=None if not fig else round(float(np.median([f["gold_per_1000"] for f in fig])), 3),
                figure_violet_median=None if not fig else round(float(np.median([f["violet_per_1000"] for f in fig])), 3))


def self_test():
    """Both directions on one delivered frame: clean reads zero, a gold patch inside the mask reads gold."""
    cases = []
    path = WG.find_sheet("soul_reaper", "IDLE")
    if not path:
        print("identity_scan self-test: no soul_reaper IDLE sheet")
        return 1
    a = sheet_frames(path)[0]
    cls, _ = WG.gate_class("soul_reaper")
    prefer = "blade" if cls["name"] == "long_blade" else "compact"
    clean = weapon_gold(a, prefer)
    cases.append(("weapon gold, delivered frame", "zero", clean is not None and clean["gold_px"] == 0,
                  clean and clean["gold_px"]))
    m = weapon_mask(a, prefer)
    ys, xs = np.where(m)
    d = a.copy()
    cy, cx = int(np.median(ys)), int(np.median(xs))
    d[cy - 12:cy + 12, cx - 12:cx + 12, :3] = (210, 160, 40)
    d[cy - 12:cy + 12, cx - 12:cx + 12, 3] = 255
    dirty = weapon_gold(d, prefer)
    cases.append(("the same weapon with a gold patch inside its mask", "non-zero",
                  dirty is not None and dirty["gold_px"] > 300, dirty and dirty["gold_px"]))
    # The figure measure, proved in both directions on the frame the published table calls the failure:
    # gold near zero there, violet at the family's normal level, and a painted gold patch inside the same mask fires.
    pv = WG.find_sheet("soul_reaper", "VICTORY")
    if pv:
        v2 = sheet_frames(pv)[1]
        fc = figure_colour(v2)
        cases.append(("figure gold on soul_reaper VICTORY f2", "near zero",
                      fc is not None and fc["gold_per_1000"] < 0.5, fc and round(fc["gold_per_1000"], 3)))
        cases.append(("figure violet on the same frame", "non-zero",
                      fc is not None and fc["violet_per_1000"] > 5.0, fc and round(fc["violet_per_1000"], 3)))
        fm = head_box._mask(v2)
        ys, xs = np.where(fm)
        d = v2.copy()
        cy, cx = int(np.median(ys)), int(np.median(xs))
        d[cy - 12:cy + 12, cx - 12:cx + 12, :3] = (210, 160, 40)
        d[cy - 12:cy + 12, cx - 12:cx + 12, 3] = 255
        fd = figure_colour(d)
        cases.append(("the same frame with a gold patch inside the figure mask", "non-zero",
                      fd is not None and fd["gold_px"] > 300, fd and fd["gold_px"]))

    bad = 0
    for what, expect, ok, got in cases:
        print("%-52s %-10s %s  (got %s)" % (what, expect, "PASS" if ok else "FAIL", got))
        bad += 0 if ok else 1
    print("\n%d of %d cases behave" % (len(cases) - bad, len(cases)))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family")
    ap.add_argument("--anim")
    ap.add_argument("--sheet")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not (args.family and args.anim):
        ap.error("--family and --anim, or --self-test")
    r = scan(args.family, args.anim, args.sheet)
    if args.json:
        import json
        print(json.dumps(r, indent=1))
        return 0
    if r.get("error"):
        print("identity_scan:", r["error"])
        return 1
    print("weapon gold, %s %s (%s): median %.3f per 1000 weapon px, max %.3f"
          % (r["family"], r["anim"], r["sheet"], r["median"], r["max"]))
    print("the weapon may not carry gold; the armour may. Instrument: a hue band inside the weapon's own mask,")
    print("validated in both directions by --self-test, and blind to a warm rim light at the silhouette.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
