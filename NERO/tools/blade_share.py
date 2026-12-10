#!/usr/bin/env python3
"""Measure a weapon's blade extent on its own master, as a share of the weapon's length.

Why this exists: the tier prompt used to say the void_spear blade was "about a quarter of the spear's
height". It measures 0.31. A proportion stated in a prompt is a sentence the model can ignore and a person
can mistype; the fit record is where a measured number lives, and this is the instrument that produces it,
so a re-fit writes the number again instead of dropping it.

The rule, stated before it is run, because a measure the reference cannot state is not a measure:

  * the weapon's long axis is the longer side of its ink bounding box;
  * walking from the tip end, each station's brightness is the mean luminance of its ink pixels;
  * the blade ends at the first station whose brightness falls below BLADE_BRIGHT times the mean brightness
    of the first tenth of the weapon, sustained for at least SUSTAIN of the weapon's length. A collar, a
    socket, a guard and a haft are all darker than the blade they carry, which is what this reads.

It is a brightness boundary and it says so. It cannot see a blade that is darker than its collar, and on a
family where that is true it returns a share near zero and the caller should treat the number as absent
rather than as a measurement.
"""
import json, os, sys
import numpy as np
from PIL import Image

ALPHA = 24
BLADE_BRIGHT = 0.80
SUSTAIN = 0.02


def measure(path):
    a = np.array(Image.open(path).convert("RGBA"))
    ink = a[:, :, 3] >= ALPHA
    ys, xs = np.where(ink)
    if not len(ys):
        return None
    h = ys.max() - ys.min() + 1
    w = xs.max() - xs.min() + 1
    vertical = h >= w
    lo, hi = (ys.min(), ys.max()) if vertical else (xs.min(), xs.max())
    length = hi - lo + 1
    lum = a[:, :, :3].astype(float) @ np.array([0.2126, 0.7152, 0.0722])
    prof = []
    for s in range(lo, hi + 1):
        m = ink[s, :] if vertical else ink[:, s]
        if m.any():
            prof.append(float(lum[s, :][m].mean()) if vertical else float(lum[:, s][m].mean()))
        else:
            prof.append(0.0)
    prof = np.array(prof)
    head = prof[:max(1, int(round(0.10 * length)))]
    ref = float(head[head > 0].mean()) if (head > 0).any() else 0.0
    if ref <= 0:
        return None
    need = max(2, int(round(SUSTAIN * length)))
    end = None
    for i in range(need, length):
        if (prof[i:i + need] < BLADE_BRIGHT * ref).all():
            end = i
            break
    if end is None:
        end = length
    return dict(axis="vertical" if vertical else "horizontal", weapon_length_px=int(length),
                blade_length_px=int(end), blade_share_of_height=round(end / float(length), 4),
                brightness_ref=round(ref, 1),
                brightness_at_boundary=round(float(prof[min(end, length - 1)]), 1),
                rule="first sustained drop below %.2f of the tip tenth's mean brightness" % BLADE_BRIGHT,
                caveat="a brightness boundary, and it only holds where the blade is a distinct bright segment of "
                       "the weapon. On a greatsword or a scythe the blade is most of the object and this reads a "
                       "guard or a collar instead; on a claw gauntlet there is no blade segment at all. Read the "
                       "number only for a family whose blade is a segment, and read a share near zero as an absent "
                       "measurement rather than a short blade")


def main(argv):
    fams = argv[1:] or None
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    names = fams or sorted(os.listdir(os.path.join(root, "NERO", "weapons")))
    for fam in names:
        p = os.path.join(root, "NERO", "weapons", fam, "master_%s.png" % fam)
        fp = p.replace(".png", ".fit.json")
        if not os.path.exists(p):
            continue
        m = measure(p)
        if not m:
            print("%-14s no measurement" % fam)
            continue
        print("%-14s blade %4d of %4d px  share %.4f  (%s)" % (fam, m["blade_length_px"], m["weapon_length_px"],
                                                               m["blade_share_of_height"], m["axis"]))
        if os.path.exists(fp):
            d = json.load(open(fp))
            d["blade_share"] = m
            d["blade_share_source"] = ("NERO/tools/blade_share.py, run on the master itself; prep_weapon_master.py "
                                       "calls the same function so a re-fit writes it again rather than dropping it")
            json.dump(d, open(fp, "w"), indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
