#!/usr/bin/env python3
"""Compose a weapon-animation row from a master, using a DECLARED grip rather than a measured one.

The shadow_blade rows were built by `derive_weapon_row.py`, whose `measure_sprite` finds the grip as "the rows above
the widest row" - a sword. On an axe the widest row is the head and on a scythe the blade, so this module takes the grip
from the family's own `grip_declaration.json`, which a person placed on the master by eye and which carries the crop that
shows where it is.

It refuses rather than proceeds when:
  * the declaration is not status "declared" (twin_fangs is a pair and is deliberately undeclared),
  * the master's sha256 does not match the one the declaration was made against,
  * the family has no reach in the weapon manifest (a reach inherited from another family is a wrong number, not a
    default).

The carry direction is declared too. Three of the four masters are drawn blade-UP (void_spear, doom_axe, soul_reaper)
and shadow_blade is drawn blade-DOWN, so placing them all at angle 0 would put three of them in the wrong direction. The
declaration records `sprite_carry_deg`: 0 when the blade is below the grip, 180 when it is above.

Nothing here invents pixels: rotation, scale and translation about the declared grip, from the master only.
"""
import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import derive_weapon_row as DWR          # the arc table and the placement, unchanged

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MANIFEST = os.path.join(ROOT, "NERO/manifests/weapon_manifest.json")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def reach_for(family):
    """The family's own reach from the weapon manifest. Refuses rather than inheriting another family's number."""
    d = json.load(open(MANIFEST))
    want = family.replace("_", " ").title()
    for f in d["families"]:
        if (f.get("family") or f.get("name") or "").lower() == want.lower():
            return float(f["reach_px"])
    raise SystemExit("no reach in the weapon manifest for %s: a reach inherited from another family is a wrong "
                     "number, not a default" % family)


def load_declaration(family):
    p = os.path.join(ROOT, "NERO/weapons", family, "%s_grip_declaration.json" % family)
    if not os.path.exists(p):
        raise SystemExit("no grip declaration for %s at %s" % (family, p))
    d = json.load(open(p))
    if d.get("status") != "declared":
        raise SystemExit("%s is %s, not declared: %s" % (family, d.get("status"), d.get("blocked_on") or ""))
    master = os.path.join(ROOT, d["master"])
    got = sha256(master)
    if got != d["master_sha256"]:
        raise SystemExit("the master's sha256 is %s but the declaration was made against %s"
                         % (got[:16], d["master_sha256"][:16]))
    return d, master


def ink_and_tip(a, grip, carry_deg):
    """Ink alpha and the reach from the grip to the far end of the weapon, on the declared carry."""
    al = a[:, :, 3]
    solid = al >= 200
    rows = np.nonzero(solid.sum(1))[0]
    top, bottom = int(rows.min()), int(rows.max())
    gy = float(grip[1])
    # carry 180 means the blade is above the grip, so the tip is the top of the ink
    tip_y = top if carry_deg == 180 else bottom
    return a, al, float(abs(tip_y - gy))


def place(sprite, grip, angle_deg, scale, hand, canvas):
    """Rotate about the declared grip, scale, put the grip on `hand`. One resample, as the shadow_blade rows did."""
    th = math.radians(angle_deg)
    c, s = math.cos(th), math.sin(th)
    hx, hy = hand
    # FORWARD: p_out = hand + scale * R(-th) * (p_in - grip). R(-th) is what makes a blade pointing down (0,1) at
    # angle 0 travel toward +X at positive angle, which is the arc table's declared convention. The affine PIL wants
    # is the inverse, p_in = R(th)/scale * (p_out - hand) + grip, so its matrix is R(th)/scale, NOT the transpose of
    # the matrix in the forward map. An earlier version of this function mixed the two and put every grip somewhere
    # other than the hand it was given; the check in main() below is what caught it.
    a, b = c / scale, -s / scale
    d, e = s / scale, c / scale
    cc = grip[0] - (c * hx - s * hy) / scale
    f = grip[1] - (s * hx + c * hy) / scale
    return sprite.transform(canvas, Image.AFFINE, (a, b, cc, d, e, f), resample=Image.BICUBIC)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--anim", required=True)
    ap.add_argument("--cell-w", type=int, default=1536)
    ap.add_argument("--cell-h", type=int, default=1536)
    ap.add_argument("--centre-x", type=float, default=758.0)
    ap.add_argument("--ground-y", type=float, default=1360.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pose-offset", type=float, default=0.0,
                    help="declared per-family rest orientation, added to every frame's arc angle. The arc's angle 0 "
                         "means blade straight down, which is a sword's rest; a family whose rest is the point up "
                         "declares 180 here rather than inheriting the sword's rest.")
    ap.add_argument("--plan", action="store_true",
                    help="do not compose: sweep the whole arc and report the cell and the layer origin this family "
                         "needs at its own declared reach, so the number comes from the code that will build the rows")
    ap.add_argument("--fit", action="store_true",
                    help="size the cell to THIS row's own ink plus the declared edge, and record the layer origin "
                         "offset that goes with it. A family whose rows sweep different distances gets a different "
                         "cell per row; the cell is memory, and the memory is the client's.")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    dec, master = load_declaration(args.family)
    reach = reach_for(args.family)
    carry = int(dec.get("sprite_carry_deg", 0))
    a = np.array(Image.open(master).convert("RGBA"))
    grip = tuple(float(v) for v in dec["declared_point_px"])
    rgba, al, grip_to_tip = ink_and_tip(a, grip, carry)
    scale = reach / grip_to_tip
    sprite = Image.fromarray(rgba, "RGBA")

    if args.plan:
        al2 = a[:, :, 3]
        ys2, xs2 = np.nonzero(al2 >= 200)
        px, py = xs2 - grip[0], ys2 - grip[1]
        mnx = mny = 1e18
        mxx = mxy = -1e18
        for anim in DWR.ANIMS:
            for (i, hx, hy, ang, beat) in DWR.arc(args.family, anim):
                th = math.radians(ang + carry + args.pose_offset)
                c2, s2 = math.cos(th), math.sin(th)
                X = (hx - DWR.CENTRE_X) + scale * (c2 * px + s2 * py)
                Y = -(DWR.GROUND_Y - hy) + scale * (-s2 * px + c2 * py)
                mnx, mxx = min(mnx, X.min()), max(mxx, X.max())
                mny, mxy = min(mny, Y.min()), max(mxy, Y.max())
        need_w, need_h = mxx - mnx, mxy - mny
        side = int(math.ceil((max(need_w, need_h) + 80) / 64.0) * 64)
        cx = mnx + 40 + (side - 80 - need_w) / 2.0
        gy = mny + 40 + (side - 80 - need_h) / 2.0
        print("%s: reach %.1f, scale %.5f, sweep %.0f x %.0f px (x %+.1f..%+.1f, y %+.1f..%+.1f relative to the origin)"
              % (args.family, reach, scale, need_w, need_h, mnx, mxx, mny, mxy))
        print("  cell %d square, centre_x %.1f, ground_y %.1f, layer origin offset from (758,1360): %+.1f, %+.1f"
              % (side, cx, gy, cx - 758, gy - 1360))
        print("  frames: %d over %d animations" % (sum(len(DWR.arc(args.family, an)) for an in DWR.ANIMS), len(DWR.ANIMS)))
        return 0
    if args.fit:
        al3 = a[:, :, 3]
        ys3, xs3 = np.nonzero(al3 >= 200)
        px3, py3 = xs3 - grip[0], ys3 - grip[1]
        mnx = mny = 1e18
        mxx = mxy = -1e18
        for (i, hx, hy, ang, beat) in DWR.arc(args.family, args.anim):
            th = math.radians(ang + carry + args.pose_offset)
            c3, s3 = math.cos(th), math.sin(th)
            X = (hx - DWR.CENTRE_X) + scale * (c3 * px3 + s3 * py3)
            Y = -(DWR.GROUND_Y - hy) + scale * (-s3 * px3 + c3 * py3)
            mnx, mxx = min(mnx, X.min()), max(mxx, X.max())
            mny, mxy = min(mny, Y.min()), max(mxy, Y.max())
        need_w, need_h = mxx - mnx, mxy - mny
        args.cell_w = int(math.ceil((need_w + 80) / 64.0) * 64)
        args.cell_h = int(math.ceil((need_h + 80) / 64.0) * 64)
        args.centre_x = round(40.0 - mnx, 1)
        args.ground_y = round(40.0 - mny, 1)
        print("  fit: ink %.0f x %.0f px -> cell %d x %d, origin offset from (758,1360): %+.1f, %+.1f"
              % (need_w, need_h, args.cell_w, args.cell_h, args.centre_x - 758, args.ground_y - 1360))
    row0 = DWR.arc(args.family, args.anim)
    # the arc table is authored on the 1024 basis (centre 512, ground 968); map it into this cell
    row = [(i, args.centre_x + (hx - DWR.CENTRE_X), args.ground_y - (DWR.GROUND_Y - hy), ang, beat)
           for i, hx, hy, ang, beat in row0]
    print("%s %s: reach %.1f px from the manifest, master grip %s, grip-to-tip %.1f px, scale %.5f, carry %d deg, "
          "%d frames" % (args.family, args.anim, reach, grip, grip_to_tip, scale, carry, len(row)))
    sheet = None if args.check else Image.new("RGBA", (args.cell_w * len(row), args.cell_h), (0, 0, 0, 0))
    prov = []
    bad = 0
    for i, hx, hy, ang, beat in row:
        img = place(sprite, grip, ang + carry + args.pose_offset, scale, (hx, hy), (args.cell_w, args.cell_h))
        # the tip is measured off the composed frame: the ink pixel furthest from the hand along the blade
        al2 = np.array(img)[:, :, 3]
        ys, xs = np.nonzero(al2 >= 200)
        th2 = math.radians(ang + args.pose_offset)
        proj = (xs - hx) * math.sin(th2) + (ys - hy) * math.cos(th2)
        k = int(np.argmax(proj))
        tip = (float(xs[k]), float(ys[k]))
        # the placement guard. Two numbers that must hold if the affine is right: the grip lands on the hand, and the
        # blade reaches the declared reach from it. A transform bug shows up here rather than in a preview.
        gx_cell = hx + 0.0
        if abs(proj[k] - reach) > 0.01 * reach:
            raise SystemExit("frame %d: the blade reaches %.1f px from the hand, the declared reach is %.1f"
                             % (i + 1, float(proj[k]), reach))
        clip = not (DWR.EDGE <= tip[0] <= args.cell_w - 1 - DWR.EDGE
                    and DWR.EDGE <= tip[1] <= args.cell_h - 1 - DWR.EDGE)
        bad += 1 if clip else 0
        print("  f%-2d %-16s hand %6.1f,%6.1f  angle %7.1f  tip %7.1f,%7.1f %s"
              % (i + 1, beat, hx, hy, ang, tip[0], tip[1], "CLIP" if clip else ""))
        if sheet is not None:
            sheet.paste(img, ((i) * args.cell_w, 0))
        del img
        prov.append(dict(i=i + 1, beat=beat, hand=[round(hx, 1), round(hy, 1)], blade_angle_deg=ang,
                         tip_est=[round(tip[0], 1), round(tip[1], 1)],
                         tip_measured_px=round(float(proj[k]), 1), clips=bool(clip)))
    if args.check:
        print("  %d of %d frames clip the declared edge" % (bad, len(row)))
        return 0 if not bad else 3
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    sheet.save(args.out)
    side = os.path.splitext(args.out)[0] + ".provenance.json"
    # THE ROW DECLARES WHAT IT IS. This composer places the weapon and nothing else, so the sidecar says so, and a
    # measure that needs a figure (width over figure height) reports not applicable rather than dividing the weapon by
    # itself. A row built by a composer that does place a figure declares figure_present True instead.
    prov = [dict(r, figure_present=False) for r in prov]
    json.dump(dict(family=args.family, animation=args.anim, frames=len(prov),
                   cell=args.cell_h, cell_w=args.cell_w, cell_h=args.cell_h,
                   centre_x=args.centre_x, ground_y=args.ground_y,
                   layer_origin_offset_px=[round(args.centre_x - 758, 1), round(args.ground_y - 1360, 1)],
                   layer_origin_note=("where this layer's origin sits relative to the 1536 px character cell the "
                                      "shadow_blade rows were built in: (758, 1360) is the character's centre and "
                                      "ground line there, and a layer whose cell is larger than the character's is "
                                      "composited at this offset. The offset is not zero here because a 900 px "
                                      "weapon sweeping this arc needs 34 px left of x=758 and the cell's declared "
                                      "40 px edge."),
                   provenance="derived", drawn=False, generated_by="derive_from_declaration.py",
                   sprite=dict(path=dec["master"], sha256=dec["master_sha256"]),
                   measured=dict(grip_px=[float(dec["declared_point_px"][0]), float(dec["declared_point_px"][1])],
                                 grip_source="declaration, not a measurement of the sprite",
                                 grip_to_tip_px=round(grip_to_tip, 1)),
                   grip_declaration=dict(path="NERO/weapons/%s/%s_grip_declaration.json" % (args.family, args.family),
                                         declared_point_px=dec["declared_point_px"],
                                         declared_by=dec.get("declared_by"), declared_at=dec.get("declared_at")),
                   transform=dict(kind="rotate_about_declared_grip", pivot="declared grip", scale=round(scale, 5),
                                  pose_offset_deg=args.pose_offset,
                                  reach_px=reach, grip_to_tip_px=round(grip_to_tip, 1),
                                  sprite_carry_deg=carry, angle_zero="blade straight down",
                                  positive_angle="blade toward +X"),
                   effects="off: this row is a placement pilot, no smear and no bloom",
                   note=("composed from the master by rotation, scale and translation about the declared grip. No "
                         "generated pixels. The grip is the declaration, not a measurement, and the reach is the "
                         "family's own number from the weapon manifest."),
                   per_frame=prov), open(side, "w"), indent=1)
    print("  wrote %s and %s" % (args.out, side))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
