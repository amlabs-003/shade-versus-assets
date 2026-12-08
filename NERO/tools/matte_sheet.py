#!/usr/bin/env python3
"""Matte a row of opaque frames onto transparency, the way the rest of the folder is stored.

Generated frames come back opaque on white. Every delivered row in NERO/anim is transparent, so a
new row that is opaque is a defect someone finds later. The matte has two rules, both of them there
to protect the drawing rather than to make the background disappear:

  a near-white region becomes transparent when it is connected to the border, or when it is enclosed
  and big enough to be a hole in the weapon rather than a highlight. Border connectivity alone was
  not enough: the crescent's own hollow is enclosed by the blade, the haft and the pauldron, so it
  stayed opaque white and showed as a white pocket the moment the row was composited over a dark
  ground. A highlight inside the glow is small; the hollow is thousands of pixels.
  the figure edge takes its alpha from luminance, because the boundary between the ground and the
  figure is not white: it is grey (around 159, 139, 143 on the blade edge), so a binary cut keeps a
  pale rim that is invisible on white and obvious on anything dark. The edge pixel is read as the
  figure's own colour blended with white and the alpha solved for, so the edge fades instead of
  ending in a rim, and the pixel keeps the figure's colour rather than the blend.

usage:
  matte_sheet.py --in frames/*.png --out anim_<family>_<anim>_<n>x1024_v01.png
  matte_sheet.py --in sheet.png --out matted.png --single
"""
import argparse, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

FRAME = 1024
# the ground is defined the same way the gate and the audit define it, so all three agree on where
# the figure ends: bright and unsaturated. Connectivity to the border is what protects a white
# highlight inside the glow, not the threshold alone
GROUND_MAX = 242
GROUND_SAT = 26
ENCLOSED_MIN = 120   # px; the guard against punching a white highlight inside the glow
BRIGHT_RING = 200    # mean luminance of the ring around a pocket; brighter than this is glow, not a hole


def pockets(near, lab, border_labels, sizes=None, lum=None, min_px=40):
    """Enclosed near-white regions, and the ones that are holes in the weapon rather than highlights.

    Border connectivity alone leaves the crescent's hollow opaque, which reads as a white pocket over
    a dark ground. A pocket is punched when it is big enough to be a hole (ENCLOSED_MIN) or when the
    figure around it is dark: a highlight sits inside a bright glow, a hole is enclosed by the blade,
    the haft or the plate. The ring test is what lets a small pocket through without loosening the
    size guard on the glow.

    Vectorised: the ring of every region at once, by greyscale dilation of the label image. The
    per-region version dilated the whole canvas once per region, which took minutes on a six frame
    sheet.
    """
    punched = np.zeros_like(near)
    kept = []
    if not near.any():
        return punched, kept
    enclosed = near if not border_labels else near & ~np.isin(lab, list(border_labels))
    if not enclosed.any():
        return punched, kept
    elab, en = ndimage.label(enclosed, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
    sizes = ndimage.sum(enclosed, elab, index=range(1, en + 1))
    if lum is None:
        lum = np.ones_like(elab, dtype=float)
    dil = ndimage.grey_dilation(elab, size=(5, 5))
    idx = list(range(1, en + 1))
    dsum = ndimage.sum(lum, dil, index=idx)
    dcnt = ndimage.sum(np.ones_like(lum), dil, index=idx)
    rsum = ndimage.sum(lum, elab, index=idx)
    rcnt = ndimage.sum(np.ones_like(lum), elab, index=idx)
    for k, i in enumerate(idx):
        n = int(sizes[k])
        if n < min_px:
            continue
        ring_n = max(1.0, dcnt[k] - rcnt[k])
        ring_lum = float((dsum[k] - rsum[k]) / ring_n)
        if n >= ENCLOSED_MIN or ring_lum < BRIGHT_RING:
            punched |= elab == i
        else:
            kept.append(dict(px=n, ring_lum=round(ring_lum, 1)))
    return punched, kept


def _boundary_alpha(rgb, fig):
    """Alpha from luminance at the figure edge, so the grey boundary fades instead of ending in a rim.

    A boundary pixel is the figure's own colour blended with the white ground: P = a*C + (1-a)*255.
    C is taken from the nearest pixel that is solidly inside the figure, and a is solved per channel.
    A pixel brighter than its interior neighbour is specular, not a blend, so it keeps full alpha.
    """
    solid = fig & ~ndimage.binary_dilation(~fig, np.ones((5, 5), bool))
    if not solid.any():
        return np.where(fig, 255, 0).astype(np.uint8)
    idx = ndimage.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    C = rgb[idx[0], idx[1]].astype(float)
    P = rgb.astype(float)
    denom = np.clip(255.0 - C, 1.0, None)
    # no "brighter than its neighbour keeps full alpha" test: a pixel blended towards white is
    # always brighter than the solid colour behind it, so that test keeps every blend opaque, which
    # is the pale rim again. The blend solve is the whole rule.
    a = np.clip(((255.0 - P) / denom).mean(axis=2), 0.0, 1.0)
    alpha = np.where(solid, 1.0, a)
    return np.round(alpha * 255.0).astype(np.uint8), C


def rematte(rgba, report=None):
    """Re-solve alpha on a row that is already matted, and change nothing else.

    The delivered rows were matted with a binary white threshold, so their boundary pixels keep the
    grey blend of the figure with the ground and read as a pale rim over anything dark. The blend is
    still in the stored RGB, so the alpha that pixel should have can be solved from it without the
    source frames and without touching a single colour value: RGB is passed through untouched.

    The enclosed white pockets are punched at the same time, since they are alpha too: they are still
    opaque white in the delivered files.
    """
    rgb = rgba[..., :3].astype(float)
    al = rgba[..., 3].astype(float)
    fig = al > 0
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    near = (mx >= GROUND_MAX) & ((mx - mn) <= GROUND_SAT)
    st = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    lab, n = ndimage.label(near, structure=st)
    border = set(lab[0, :].tolist()) | set(lab[-1, :].tolist()) | \
             set(lab[:, 0].tolist()) | set(lab[:, -1].tolist())
    border.discard(0)
    lum = (rgb * [0.299, 0.587, 0.114]).sum(axis=2)
    punched, kept = pockets(near, lab, border, lum=lum)
    solid = fig & ~ndimage.binary_dilation(~fig, np.ones((5, 5), bool))
    if solid.any():
        idx = ndimage.distance_transform_edt(~solid, return_distances=False, return_indices=True)
        C = rgb[idx[0], idx[1]]
        solve = np.clip(((255.0 - rgb) / np.clip(255.0 - C, 1.0, None)).mean(axis=2), 0.0, 1.0)
        new = np.where(solid, 1.0, solve)
    else:
        new = np.ones_like(al)
    new = np.where(fig, np.minimum(new, al / 255.0), 0.0)
    new = np.where(punched & fig, 0.0, new)
    alpha = np.round(new * 255.0).astype(np.uint8)
    out = np.dstack([rgba[..., :3], alpha])
    if report is not None:
        report.update(pocket_px=int((punched & fig).sum()), pockets_kept=kept,
                      alpha_lowered=int(((alpha < rgba[..., 3]) & (alpha > 0)).sum()))
    return out


def edge_colour(rgba, report=None, tol=0.25, levels=6.0):
    """Give a semi-transparent edge pixel the figure's own colour instead of the white blend.

    After the alpha pass the edge is the right opacity but its stored colour is still the blend of the
    figure with the ground, so over a dark background it composites as a faint light tint rather than
    as the figure. Where a pixel's colour lies on the line between its nearest interior colour and
    white, the blend is exact and the pixel takes the interior colour; where it does not, the pixel is
    a coloured glow and is left alone.

    Only pixels with alpha strictly between 1 and 254 are touched. Alpha 0 and alpha 255 keep their
    exact bytes, and that is asserted rather than assumed, because the count of changed pixels is the
    whole risk of this pass.
    """
    rgb = rgba[..., :3]
    al = rgba[..., 3]
    fig = al > 0
    solid = fig & ~ndimage.binary_dilation(~fig, np.ones((5, 5), bool))
    out = rgb.copy()
    changed = 0
    band = 0
    if solid.any():
        idx = ndimage.distance_transform_edt(~solid, return_distances=False, return_indices=True)
        C = rgb[idx[0], idx[1]].astype(float)
        P = rgb.astype(float)
        t = (255.0 - P) / np.clip(255.0 - C, 1.0, None)
        on_line = (t.max(axis=2) - t.min(axis=2)) <= tol
        band = int(((al > 0) & (al < 255)).sum())
        # the stored alpha has to be the alpha this blend solves to, or the pixel is not a pure blend
        # of the figure with white and taking the interior colour would change what it looks like on a
        # white ground. That is the one way this pass can do damage, so it is the gate on the change.
        # per channel, not on the mean: the composite over white is C*a + 255*(1-a), so the pixel
        # keeps its appearance on white only where every channel solves to the stored alpha. The
        # allowance is 6 levels of 255, which is the most the white ground may move.
        agrees = (np.abs(t * 255.0 - al[..., None]) <= 6.0).all(axis=2)
        take = (al > 0) & (al < 255) & on_line & agrees
        out[take] = C[take].astype(np.uint8)
        changed = int((out != rgb).any(axis=2).sum())
    alpha = al.copy()
    keep = (alpha == 0) | (alpha == 255)
    assert not (out[keep] != rgb[keep]).any(), "a pixel at alpha 0 or 255 changed colour"
    if report is not None:
        report.update(rgb_changed=changed, semi_band=band)
    return np.dstack([out, alpha])


def matte(rgb, report=None):
    """RGBA from an opaque frame: ground becomes transparent, edge alpha taken from luminance."""
    h, w = rgb.shape[:2]
    mx = rgb.max(axis=2).astype(int)
    mn = rgb.min(axis=2).astype(int)
    near = (mx >= GROUND_MAX) & ((mx - mn) <= GROUND_SAT)
    # flood the near-white ground from the border, so interior white is left alone
    lab, n = ndimage.label(near, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
    border_labels = set(lab[0, :].tolist()) | set(lab[-1, :].tolist()) | \
                    set(lab[:, 0].tolist()) | set(lab[:, -1].tolist())
    border_labels.discard(0)
    ground = np.isin(lab, list(border_labels)) if border_labels else np.zeros_like(near)
    sizes = ndimage.sum(near, lab, index=range(1, n + 1)) if n else []
    lum = (rgb.astype(float) * [0.299, 0.587, 0.114]).sum(axis=2)
    punched, kept = pockets(near, lab, border_labels, sizes, lum=lum)
    ground = ground | punched
    fig = ~ground
    alpha, C = _boundary_alpha(rgb.astype(float), fig)
    # the edge keeps the figure's own colour, not the white blend, so it cannot composite pale
    edge = fig & (alpha > 0) & (alpha < 255)
    rgb_out = np.where(edge[..., None], C, rgb.astype(float))
    alpha = np.where(ground, 0, alpha)
    if report is not None:
        report.update(pocket_px=int(punched.sum()), pockets_kept=kept,
                      feathered_px=int(edge.sum()),
                      rim_px=int((edge & (((rgb * [0.299, 0.587, 0.114]).sum(axis=2)) > 170)).sum()))
    out = np.dstack([np.clip(rgb_out, 0, 255).astype(np.uint8), alpha])
    return out


def load_ground(path):
    """One frame as RGB on a white ground, whatever route produced it.

    Generated frames arrive opaque on white, but not every route does: a frame that comes back with a
    transparent background would otherwise be read as its RGB under the alpha, which for a transparent
    ground is usually black, and the whole ground would matte as figure. So a frame that carries real
    transparency is composited onto white first and matted from there like any other.
    """
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im)
    if a[:, :, 3].min() < 255:
        rgb = a[:, :, :3].astype(float)
        al = a[:, :, 3:4].astype(float) / 255.0
        a = np.concatenate([np.round(rgb * al + 255.0 * (1.0 - al)), np.full_like(rgb[:, :, :1], 255.0)],
                           axis=2).astype(np.uint8)
    return a[:, :, :3]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inputs", nargs="+", required=True)
    ap.add_argument("--out", required=False)
    ap.add_argument("--single", action="store_true", help="the input is already one sheet")
    ap.add_argument("--colour-only", action="store_true",
                    help="only the edge colour pass, on a row whose alpha is already right")
    ap.add_argument("--edge-colour", action="store_true",
                    help="with --from-rgba: also give semi-transparent edge pixels the figure's colour")
    ap.add_argument("--from-rgba", action="store_true",
                    help="the input is already matted: re-solve alpha in place, in place meaning the "
                         "same file, and change no colour")
    args = ap.parse_args()
    if args.from_rgba or args.colour_only:
        if args.out:
            raise SystemExit("--from-rgba rewrites each input in place; drop --out")
        for src in args.inputs:
            im = Image.open(src).convert("RGBA")
            rep = {}
            arr = np.array(im)
            if not args.colour_only:
                arr = rematte(arr, rep)
            if args.edge_colour or args.colour_only:
                arr = edge_colour(arr, rep)
            out = Image.fromarray(arr, "RGBA")
            out.save(src)
            a = np.array(out)[:, :, 3]
            print(f"{src}: alpha lowered on {rep.get('alpha_lowered', 0)} px, pockets punched "
                  f"{rep.get('pocket_px', 0)} px (kept {len(rep.get('pockets_kept', []))}), "
                  f"transparent {float((a == 0).mean()):.1%}, feathered "
                  f"{float(((a > 0) & (a < 255)).mean()):.2%}"
                  + (f", RGB changed on {rep.get('rgb_changed', 0)} of {rep.get('semi_band', 0)} "
                     f"semi-transparent px" if args.edge_colour else ""))
        return 0
    if args.single:
        rgb = load_ground(args.inputs[0])
        rep = {}
        out = Image.fromarray(matte(rgb, rep), "RGBA")
    else:
        frames = [load_ground(p) for p in args.inputs]
        reps = []
        for i, f in enumerate(frames):
            if f.shape[0] != FRAME or f.shape[1] != FRAME:
                raise SystemExit(f"{args.inputs[i]} is {f.shape[1]}x{f.shape[0]}, expected "
                                 f"{FRAME}x{FRAME}")
        sheet = Image.new("RGBA", (FRAME * len(frames), FRAME), (255, 255, 255, 0))
        for i, f in enumerate(frames):
            rep = {}
            reps.append(rep)
            sheet.paste(Image.fromarray(matte(f, rep), "RGBA"), (i * FRAME, 0))
        out = sheet
    out.save(args.out)
    a = np.array(out)[:, :, 3]
    print(f"{args.out} {out.size[0]}x{out.size[1]}, alpha {int(a.min())}..{int(a.max())}, "
          f"transparent {float((a == 0).mean()):.1%}, feathered {float(((a > 0) & (a < 255)).mean()):.2%}")
    for rep in (reps if not args.single else [rep]):
        print(f"  pockets punched {rep.get('pocket_px', 0)} px, kept {len(rep.get('pockets_kept', []))} "
              f"(bright ring), edge feathered {rep.get('feathered_px', 0)} px, "
              f"of those light {rep.get('rim_px', 0)} px")


if __name__ == "__main__":
    sys.exit(main())
