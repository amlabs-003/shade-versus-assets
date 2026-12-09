#!/usr/bin/env python3
"""Swap the two rim-light hues in a war_claws MASTER raw, without touching anything else.

Rotates the red family to the violet family's hue and the violet family back to the
red family's hue, keeping saturation and value, so a frame whose edge light is
mirrored comes out with the light the canonical base form shows (red edge on the
left of the image, violet edge on the right).

Documented exclusions (reported, never silent):
  * the hair's violet underlayer is design, not light -- the canonical base form
    shows it violet on both sides of the head -- so violet components that lie
    entirely above the collar line (--hair-y) are left byte-identical.

Usage:
  python3 swap_rim_lights.py --raw IN.png --out OUT.png --json-out OUT.json [--hair-y 330]
"""
import argparse, json, hashlib
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

WEAPON_BOX = (365, 320, 631, 1121)   # x0,y0,x1,y1 -- draw 7 weapon station
HAIR_Y = 330                          # collar line: violet comps ending above this are hair


def rgb_to_hsv(a):
    mx = a.max(2); mn = a.min(2); df = mx - mn
    v = mx
    s = np.where(mx > 0, df / np.where(mx > 0, mx, 1), 0.0)
    h = np.zeros_like(mx)
    d = np.where(df > 0, df, 1)
    i0 = mx == a[..., 0]; i1 = mx == a[..., 1]; i2 = mx == a[..., 2]
    h[i0] = ((a[..., 1] - a[..., 2]) / d)[i0] % 6
    h[i1] = ((a[..., 2] - a[..., 0]) / d + 2)[i1]
    h[i2] = ((a[..., 0] - a[..., 1]) / d + 4)[i2]
    return (h * 60.0) % 360.0, s, v


def hsv_to_rgb(h, s, v):
    h = h % 360.0
    i = np.floor(h / 60.0)
    f = h / 60.0 - i
    p = v * (1 - s); q = v * (1 - f * s); t = v * (1 - (1 - f) * s)
    i = i.astype(int) % 6
    r = np.choose(i, [v, q, p, p, t, v])
    g = np.choose(i, [t, v, v, q, p, p])
    b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], -1)


def circ_median(hdeg, mask):
    x = hdeg[mask]
    x = np.where(x < 180, x + 360, x)
    return float(np.median(x) % 360)


def families(u8, vlo=250):
    """The measurement recipe used on every war_claws draw: PIL uint8 HSV/RGB.

    vlo is the violet band's lower hue edge. The recorded recipe uses 250; the
    rotation widens it to 235 because the violet light's own hue runs to ~245 at
    its core, and a 250 cut leaves that core unrotated inside the new red rim.
    """
    hsv = np.asarray(Image.fromarray(u8).convert('HSV')).astype(np.float32)
    hdeg = hsv[:, :, 0] * 360.0 / 255.0
    s = hsv[:, :, 1] / 255.0
    a = u8.astype(np.float32)
    red = (s > 0.35) & ((hdeg < 25) | (hdeg > 340))
    viol = (s > 0.35) & (hdeg > vlo) & (hdeg < 310)
    cyan = (a[..., 2] > 150) & (a[..., 1] > 130) & (a[..., 0] < 130) & \
           ((a[..., 2] - a[..., 0]) > 60) & ((a[..., 1] - a[..., 0]) > 30)
    gold = (a[..., 0] > 140) & (a[..., 1] > 100) & (a[..., 2] < 90) & ((a[..., 0] - a[..., 2]) > 60)
    return red, viol, cyan, gold, hdeg


def frame_facts(u8):
    a = u8.astype(np.float32)
    fig = a.min(2) < 240
    ys, xs = np.where(fig)
    axis = float(xs[ys >= int(a.shape[0] * 0.45)].mean())
    grey = (a.max(2) - a.min(2)) < 12
    lum = a.mean(2)
    bg = grey & (lum > 140) & (lum < 245)
    ring = np.ones(a.shape[:2], bool)
    ring[4:-4, 4:-4] = False
    return dict(subject_box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                margins=[int(xs.min()), int(a.shape[1] - 1 - xs.max()),
                         int(ys.min()), int(a.shape[0] - 1 - ys.max())],
                subject_px=int(fig.sum()), axis=round(axis, 1),
                border_ring_white_px=int((ring & ~bg).sum()),
                bg_grey_px=int(bg.sum()))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--raw', required=True); p.add_argument('--out', required=True)
    p.add_argument('--json-out'); p.add_argument('--hair-y', type=int, default=HAIR_Y)
    p.add_argument('--violet-lo', type=int, default=235)
    args = p.parse_args()

    im = Image.open(args.raw).convert('RGB')
    u8 = np.asarray(im)
    a = u8.astype(np.float64) / 255.0
    hdeg, s, v = rgb_to_hsv(a)
    red, viol, cyan, gold, hdeg_rec = families(u8, args.violet_lo)
    med_red = circ_median(hdeg_rec, red); med_viol = circ_median(hdeg_rec, viol)
    delta = (med_viol - med_red + 180.0) % 360.0 - 180.0     # red -> violet

    # hair exclusion: violet components lying entirely above the collar line
    lab, n = ndi.label(viol, np.ones((3, 3)))
    objs = ndi.find_objects(lab)
    hair_ids, hair = [], np.zeros_like(viol)
    for i, sl in enumerate(objs, start=1):
        if sl is None:
            continue
        if sl[0].stop - 1 < args.hair_y:
            hair_ids.append(dict(component=i, size=int((lab == i).sum()),
                                 box=[int(sl[1].start), int(sl[0].start),
                                      int(sl[1].stop - 1), int(sl[0].stop - 1)]))
            hair |= (lab == i)

    rot_red = red
    rot_viol = viol & ~hair
    out = a.copy()
    for m, dl in ((rot_red, delta), (rot_viol, -delta)):
        if not m.any():
            continue
        hh, ss, vv = hdeg[m], s[m], v[m]
        out[m] = hsv_to_rgb(hh + dl, ss, vv)

    o8 = np.clip(np.rint(out * 255.0), 0, 255).astype(np.uint8)
    changed = (o8 != np.asarray(im)).any(2)

    # post checks
    a2 = o8.astype(np.float64) / 255.0
    h2, s2, v2 = rgb_to_hsv(a2)
    red2, viol2, cyan2, gold2, _ = families(o8, args.violet_lo)
    f0, f1 = frame_facts(u8), frame_facts(o8)

    def cen(mask):
        ys, xs = np.where(mask)
        return (round(float(xs.mean()), 1), int(mask.sum())) if mask.any() else (None, 0)
    x0, y0, x1, y1 = WEAPON_BOX
    rep = dict(
        raw=args.raw, out=args.out,
        raw_sha256=hashlib.sha256(open(args.raw, 'rb').read()).hexdigest(),
        out_sha256=hashlib.sha256(o8.tobytes()).hexdigest(),
        note='masks use the recorded uint8 recipe; rotation math is float HSV',
        rotation=dict(median_hue_red=round(med_red, 1), median_hue_violet=round(med_viol, 1),
                      delta_red_to_violet=round(delta, 2)),
        family_px_before=dict(red=int(red.sum()), violet=int(viol.sum())),
        family_px_after=dict(red=int(red2.sum()), violet=int(viol2.sum())),
        rotated_px=dict(red=int(rot_red.sum()), violet=int(rot_viol.sum())),
        hair_excluded=dict(components=hair_ids, total_px=int(hair.sum())),
        centroid_x_before=dict(red=cen(red), violet=cen(viol)),
        centroid_x_after=dict(red=cen(red2), violet=cen(viol2)),
        axis_before=f0['axis'], axis_after=f1['axis'],
        cyan=dict(total_before=int(cyan.sum()), total_after=int(cyan2.sum()),
                  weapon_before=int(cyan[y0:y1, x0:x1].sum()),
                  weapon_after=int(cyan2[y0:y1, x0:x1].sum()),
                  in_masks=int((cyan & (rot_red | rot_viol)).sum())),
        gold=dict(total_before=int(gold.sum()), total_after=int(gold2.sum()),
                  in_masks=int((gold & (rot_red | rot_viol)).sum())),
        untouched=dict(changed_px=int(changed.sum()),
                       changed_outside_masks=int((changed & ~(rot_red | rot_viol)).sum()),
                       changed_inside_hair=int((changed & hair).sum())),
        geometry_before=f0, geometry_after=f1,
        sat_val_preserved=dict(max_dS=float(np.abs(s2[changed] - s[changed]).max()) if changed.any() else 0.0,
                               max_dV=float(np.abs(v2[changed] - v[changed]).max()) if changed.any() else 0.0),
    )
    Image.fromarray(o8).save(args.out)
    if args.json_out:
        json.dump(rep, open(args.json_out, 'w'), indent=2)
    print(json.dumps(rep, indent=2))


if __name__ == '__main__':
    main()
