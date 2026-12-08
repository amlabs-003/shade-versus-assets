#!/usr/bin/env python3
"""Probe only: how many fists sit on the haft of one 1024 frame.

Not a gate. The measure is a count, and it agrees with the eye or it does not: a two-handed
carry shows two moderate bumps on the rod beyond the body, a one-handed carry shows one and the
other hand hangs off the weapon where the rod cannot see it.

usage:
  python3 NERO/tools/grip_probe.py FRAME [FRAME ...]
"""
import os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_locator as H

# a fist on the rod: an isolated bump, moderate thickness, not the body and not a pauldron
FIST_MIN, FIST_MAX = 11, 32
FIST_LEN_MIN, FIST_LEN_MAX = 8, 60
FIST_PEAK_MIN, FIST_PEAK_MAX = 13, 32
GAP_MIN = 8
SPAN = 460


def probe(path, anim="WALK"):
    a = np.array(Image.open(path).convert("RGBA"))
    try:
        info = H.anatomy(a, name=os.path.basename(path), anim=anim)
    except H.Refuse as e:
        return dict(frame=os.path.basename(path), refused=True, refusal=e.record)
    p, u = info["p"], np.asarray(info["u"], float)
    prof = info["profile"]
    body = info["body_span"]
    after = [(t, v) for t, v in prof if t > body[1] + GAP_MIN]
    fists = []
    for r in H.runs(after, FIST_MIN, FIST_LEN_MIN):
        peak = max((v for t, v in prof if r[0] <= t <= r[1]), default=0.0)
        if not (FIST_PEAK_MIN <= peak <= FIST_PEAK_MAX):
            continue
        if (r[1] - r[0]) > FIST_LEN_MAX:
            continue
        t_mid = 0.5 * (r[0] + r[1])
        c = p + t_mid * u
        fists.append(dict(t=round(float(t_mid), 1), peak=round(float(peak), 1),
                          length=int(r[1] - r[0]),
                          centre=[round(float(c[0]), 1), round(float(c[1]), 1)],
                          off_rod_px=round(float(abs((c - p) @ np.array([-u[1], u[0]]))), 2)))
    return dict(frame=os.path.basename(path), refused=False, hands_on_haft=len(fists),
                fists=fists, body_span=[int(v) for v in body],
                haft_deg=round(float(info["haft_deg"]), 2))


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    for p in argv[1:]:
        r = probe(p)
        if r["refused"]:
            print(f"{r['frame']:34s} refused {r['refusal']['code']}: {r['refusal']['detail']}")
        else:
            fs = " | ".join(f"t={f['t']} peak={f['peak']} off={f['off_rod_px']}px" for f in r["fists"])
            print(f"{r['frame']:34s} hands_on_haft={r['hands_on_haft']} haft_deg={r['haft_deg']:6.2f}  {fs}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
