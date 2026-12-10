"""Find the point a hand holds on a weapon master, in a way that does not assume the weapon is a sword.

WHY THIS EXISTS
`derive_weapon_row.measure()` defines the grip as "the hilt rod between the pommel and the guard: the rows above the
widest row". That is a sword. On an axe the widest row is the axe head, on a scythe the blade, on a spear probably the
blade's wings, so the grip it would find on those is not the grip, and 80 frames composed around a wrong pivot would not
show it until they moved.

WHAT THE HAND HOLDS, STATED ONCE
A weapon has a working part and a shaft. The hand goes on the shaft, on the side of the working part away from the tip.
So the grip is the run of shaft between the widest structure - which is the working part on every weapon in the set, an
axe head, a scythe blade, a spear's wings, a sword's guard - and the weapon's butt end. That statement names the same
thing for all four shapes, and it does not ask which row is widest after some filter: it asks where the working part is
and puts the hand on the shaft behind it.

The candidate boundary rule below is the part that has to be proved rather than asserted, and it is why this module
prints a crop with the point marked instead of a coordinate. The end the grip is on is decided by where the ink's area
sits: the working part carries most of the ink, so the far side of the widest row from the ink's centre of area is the
shaft side. That is a statement about mass, not about brightness, and on a spear it is the weakest of the four.

THE CANDIDATE IS REJECTED, and it is rejected by the known answer rather than by taste. Run on the five masters it
returns, as (x, y) on the master and the span of shaft it thinks it found:

    shadow_blade  (171.3, 893.0)  span 208.0 px     the declared grip is (511.6, 128.0)
    doom_axe      (254.6, 335.1)  span  76.1 px     inside the axe head
    twin_fangs    (531.0, 916.6)  span 134.1 px     at the very bottom, below both hilts
    void_spear    (202.7, 761.7)  span 474.5 px     a 474 px run whose widths taper 127 to 31, i.e. the blade
    soul_reaper   (444.4,  92.0)  span  12.0 px     at the top, inside the blade

On shadow_blade, the one master whose grip is already declared, it lands 765 px away from the grip and 208 px from the
pommel. A rule that cannot reproduce the one answer we know is not a rule, so the "half the widest row on the mass side"
formulation is dropped rather than tuned.

What that leaves: there may be no statement of "what the hand holds" that is both shape-independent and free of a
threshold in disguise. The candidate above is exactly the thing to avoid - a filter (half the widest) wearing a
principle's clothes. The honest alternative is a DECLARED grip per family: a pixel row on the master, inspected by eye
and recorded in the family's provenance, with a measurement used only to CHECK a declaration (is the declared row a
narrow shaft-like part, and is the weapon continuous through it?) and never to find it. A declaration is a fact about
the weapon that a human puts in the record; a finder is a guess that happens to be reproducible.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import head_box as HB


def _ink(a):
    return HB._mask(a)


def grip_of_master(path, half_of_widest=0.5):
    """Return dict(axis, tip_end, widest_row, widest_width, grip_y, grip_x, span, note) for a weapon master."""
    a = np.array(Image.open(path).convert("RGBA"))
    m = _ink(a)
    ys, xs = np.where(m)
    if not len(xs):
        return dict(note="no ink")
    # principal axis of the ink, and the width profile across it
    c = np.array([xs.mean(), ys.mean()])
    X = np.stack([xs, ys], 1).astype(float) - c
    w, v = np.linalg.eigh(np.cov(X.T))
    axis = v[:, int(np.argmax(w))]
    if axis[1] < 0:                     # point the axis down the image, so "along" grows toward the bottom
        axis = -axis
    perp = np.array([-axis[1], axis[0]])
    along = X @ axis
    across = X @ perp
    # width profile in 2 px bins along the axis
    lo, hi = float(along.min()), float(along.max())
    nb = max(8, int((hi - lo) / 2.0))
    edges = np.linspace(lo, hi + 1e-6, nb + 1)
    idx = np.clip(np.digitize(along, edges) - 1, 0, nb - 1)
    width = np.zeros(nb)
    for b in range(nb):
        sel = idx == b
        if sel.any():
            width[b] = across[sel].max() - across[sel].min()
    widest_b = int(np.argmax(width))
    widest_w = float(width[widest_b])
    centre_b = int(np.digitize([float(np.mean(along))], edges)[0] - 1)
    # the shaft side is the side of the widest bin away from the ink's centre of area
    shaft_toward_far_end = widest_b < centre_b
    order = range(widest_b + 1, nb) if shaft_toward_far_end else range(widest_b - 1, -1, -1)
    thin = [b for b in order if width[b] <= half_of_widest * widest_w and width[b] > 0]
    if not thin:
        return dict(note="no shaft thinner than half the widest row on the shaft side of the working part",
                    widest_width=round(widest_w, 1))
    # the grip run is the contiguous block of thin bins next to the working part
    run = [thin[0]]
    step = 1 if shaft_toward_far_end else -1
    b = thin[0]
    while True:
        nxt = b + step
        if nxt in thin:
            run.append(nxt)
            b = nxt
        else:
            break
    b0, b1 = min(run), max(run)
    mid_b = 0.5 * (b0 + b1)
    mid_i = int(round(mid_b))
    mid_along = 0.5 * (edges[mid_i] + edges[mid_i + 1])
    grip = c + axis * mid_along
    return dict(axis=[round(float(axis[0]), 4), round(float(axis[1]), 4)],
                widest_row=int(widest_b), widest_width=round(widest_w, 1),
                grip_x=round(float(grip[0]), 1), grip_y=round(float(grip[1]), 1),
                span_px=round(float(edges[b1 + 1] - edges[b0]), 1),
                span_widths=[round(float(width[b]), 1) for b in range(b0, b1 + 1)],
                note=None)


def marked_crop(path, out_path, box_pad=40):
    """Crop around the found grip, mark the point and the shaft run, and save it so the evidence is a picture."""
    a = np.array(Image.open(path).convert("RGBA"))
    g = grip_of_master(path)
    if g.get("note"):
        return g, None
    img = Image.new("RGB", (a.shape[1], a.shape[0]), (18, 18, 22))
    img.paste(Image.fromarray(a).convert("RGB"), (0, 0), Image.fromarray(a))
    d = ImageDraw.Draw(img)
    ax = np.array(g["axis"])
    perp = np.array([-ax[1], ax[0]])
    p = np.array([g["grip_x"], g["grip_y"]])
    half = g["span_px"] / 2.0
    for s in (-half, half):
        q = p + ax * s
        d.line([tuple(q - perp * 90), tuple(q + perp * 90)], fill=(0, 255, 255), width=2)
    d.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], outline=(255, 40, 40), width=3)
    d.line([p[0] - 14, p[1], p[0] + 14, p[1]], fill=(255, 40, 40), width=1)
    d.line([p[0], p[1] - 14, p[0], p[1] + 14], fill=(255, 40, 40), width=1)
    x0 = int(max(0, min(p[0], p[0]) - 140)); x1 = int(min(a.shape[1], p[0] + 140))
    y0 = int(max(0, p[1] - half - box_pad)); y1 = int(min(a.shape[0], p[1] + half + box_pad))
    crop = img.crop((x0, y0, x1, y1))
    sc = max(1, int(420 / max(crop.size)))
    crop = crop.resize((crop.size[0] * sc, crop.size[1] * sc), Image.LANCZOS)
    crop.save(out_path)
    return g, out_path


# ---------------------------------------------------------------------------------------------------------------
# CHECKING A DECLARATION, which is a different job from finding a grip and has to be able to fail
# ---------------------------------------------------------------------------------------------------------------
def check_declaration(master_path, point, alpha_min=24, quarter=0.25):
    """Check a declared grip point against four rules that can each fail. Returns (ok, failures, facts).

    The point is declared by a person looking at the drawing; this check does not look for a better point and cannot
    move one. It can only say whether the declared point satisfies the rules.

    WHAT IT CANNOT DO, stated so nobody reads a pass as more than it is: it cannot tell a shaft from a hanging chain.
    Both are narrow, both are attached to the weapon, and a chain of 4 px passes every rule here. The check catches a
    point on empty canvas, a point in a gap between two structures, a point on a part too wide for a hand, and a point
    on a floating ornament. Distinguishing a shaft from a chain needs the eye that placed the point.
    """
    from scipy import ndimage
    a = np.array(Image.open(master_path).convert("RGBA"))
    m = _ink(a)
    H, W = m.shape
    x, y = int(point[0]), int(point[1])
    fails, facts = [], {}
    if not (0 <= x < W and 0 <= y < H):
        return False, ["the point is outside the image"], facts
    if int(a[y, x, 3]) < alpha_min:
        fails.append("the point is not on ink: alpha %d at (%d,%d), below %d" % (int(a[y, x, 3]), x, y, alpha_min))
    row = m[y]
    if not row[x]:
        # a gap: find the nearest inked pixel either side to say what it is between
        facts["gap"] = True
        fails.append("the point sits in a gap between structures, not on one")
    else:
        x0 = x
        while x0 > 0 and row[x0 - 1]:
            x0 -= 1
        x1 = x
        while x1 < W - 1 and row[x1 + 1]:
            x1 += 1
        width = x1 - x0 + 1
        facts["run"] = [int(x0), int(x1)]
        facts["run_width"] = int(width)
        widest = max(int(m[r].sum()) if False else 0 for r in [0])
        # widest row of the weapon, by the span of ink across it
        widths = []
        for r in range(H):
            xs = np.where(m[r])[0]
            if len(xs):
                widths.append(int(xs.max() - xs.min() + 1))
        widest = max(widths) if widths else 0
        facts["widest_row"] = int(widest)
        if widest and width > quarter * widest:
            fails.append("the run at the declared row is %d px, more than a quarter of the weapon's widest row (%d px), "
                         "so a hand could not close on it" % (width, widest))
        lab, n = ndimage.label(m, structure=np.ones((3, 3), int))
        if n:
            sizes = ndimage.sum(m, lab, index=range(1, n + 1))
            main = int(np.argmax(sizes)) + 1
            facts["component"] = int(lab[y, x])
            facts["main_component"] = main
            if lab[y, x] != main:
                fails.append("the run belongs to component %d, not the weapon's largest component %d, so it is a "
                             "floating ornament" % (lab[y, x], main))
    return (not fails), fails, facts


MASTERS = {
    "doom_axe": "NERO/weapons/doom_axe/master_doom_axe.png",
    "twin_fangs": "NERO/weapons/twin_fangs/master_twin_fangs.png",
    "void_spear": "NERO/weapons/void_spear/master_void_spear.png",
    "soul_reaper": "NERO/weapons/soul_reaper/master_soul_reaper.png",
    "shadow_blade": "NERO/weapons/shadow_blade/master_shadow_blade.png",
}


def main():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    out_dir = "/tmp"
    for fam, rel in MASTERS.items():
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            print("%-13s MISSING %s" % (fam, rel))
            continue
        g, crop = marked_crop(p, os.path.join(out_dir, "grip_%s.png" % fam))
        if g.get("note"):
            print("%-13s %s" % (fam, g["note"]))
            continue
        print("%-13s widest %6.1f px at bin %3d  grip (%6.1f,%6.1f)  span %5.1f px  widths %s"
              % (fam, g["widest_width"], g["widest_row"], g["grip_x"], g["grip_y"], g["span_px"],
                 g["span_widths"][:8]))
        print("              crop %s" % crop)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
