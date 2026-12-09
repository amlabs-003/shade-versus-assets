#!/usr/bin/env python3
"""Separate the figure from the weapon it holds, so a body measure can be taken on a gameplay frame.

Why this exists. Two numbers the block needs cannot be read off a frame with the tools that exist: the
pauldron spike length as a fraction of body height, and the head's width and height against the
reference. On a frame the weapon crosses the shoulder band, so a widest-row measure reads where the sword
is, and the shape-anchored head probe refuses when the weapon sits above the head. Both failures are one
missing capability: nothing here could say which pixels are the person.

What it does, and what it refuses to do. It removes the held weapon from the figure's silhouette and
nothing else: no relighting, no inpainting, no guess about a limb behind a blade. Where a weapon crosses
the body the pixels stay body, because a weapon in front of a torso hides it and there is no honest way
to invent what is behind it.

Every radius here is a fraction of the figure's own height, because the same character arrives at 1024,
1600 and 715 px wide and a radius in absolute pixels measures the canvas rather than the body. Three
earlier attempts failed on exactly that and each is recorded beside the constant it produced, so nobody
has to rediscover them:

  * "thin = near the background" made the silhouette's own rim one long stroke and the body read as a
    weapon. Being thin is not enough; a stroke must also carry substance, and the rim is an anti-alias
    ring one or two pixels deep.
  * a disk opening at a fixed radius ate the pauldron spikes at 1600 px and reported them as 14 px long
    at 1024, so the spike length moved with the canvas.
  * taking the topmost mass as the head found the blade tip when the weapon stood above the head.

Run:  python3 NERO/tools/figure_separation.py FRAME [FRAME ...] [--json]
"""
import json
import os
import sys

import numpy as np
from PIL import Image

try:
    from scipy import ndimage as ndi
except ImportError:  # pragma: no cover
    raise SystemExit("figure_separation needs scipy.ndimage")

DEBUG = False
ALPHA_MIN = 40
WHITE = 242
GROUND_TOL = 34      # a pixel this far from the frame's ground colour is figure
CHROMA = 26

# all radii are fractions of the figure's height
# The weapon test has been rewritten twice. The first version called a pixel thin by its distance to the
# background and then removed anything near a thick mass; it failed in both directions on real frames, and
# the reason is worth keeping: a body has a depth ramp, so the whole outer 60 px of a torso is "thin" by any
# distance threshold, and that ramp wraps the figure, which makes the body's own edge the longest stroke in
# the image. On the form sheet and on the shadow_blade frame alike it reported a stroke spanning the entire
# figure at 1.000 of height. A blade is thin across but long along, so a distance threshold low enough to
# keep the body edge out also cut the blade out. Run length separates them with no ramp: at every ink pixel
# take the shorter of its horizontal run and its vertical run. A torso edge is long in one of the two, a
# blade is short in one of the two, and the anti-alias ring belongs to a thick run and never qualifies.
# Measured, not chosen. On the 1497 px shadow_blade frame the blade's shorter run is 49 px (0.033 of
# height) and its length 541 px; a torso runs 304 to 543 px wide. So a stroke's shorter run is under 0.040
# of height and a limb's is over 0.06, which leaves the threshold in the middle of a real gap. Elongation
# does the rest of the work: the blade is 5.7 times longer than it is wide, an arm about 3.5.
THIN_FRAC = 0.040         # shorter run, in fraction of height, under which a pixel belongs to a stroke
# A held weapon spans at least a quarter of the figure. The number is not free: on the form sheet the
# longest hair strand is 300 px, 0.190 of height, and it is thin, straight and 14:1, so shape alone calls it
# a blade and removing it eats a hair spike. A held blade on the same frames is 0.474 and 0.363 of height.
# Anything between the block's spike ceiling and this floor is reported as unclassified rather than
# silently kept or silently removed.
STROKE_MIN_LEN = 0.25     # a stroke this long against the figure's height is a held weapon, not hair
STROKE_ELONG = 4.0        # a stroke is this many times longer than it is wide, along its own axis
GROUND_BAND = 0.06        # a stroke lying wholly in the bottom of this fraction is a ground line, not a held weapon
SPIKE_MAX_LEN_FRAC = 0.16  # a protrusion longer than this is a weapon or an arm, not a pauldron spike
SPIKE_MAX_LEN_FRACSPIKE_MAX_LEN_FRAC = 0.16  # a protrusion longer than this is a weapon or an arm, not a pauldron spike
HEAD_ERODE_FRAC = 0.009   # erosion that leaves the skull and takes the hair spikes with it
SHOULDER_BAND = (0.06, 0.34)


def ground_colour(rgb):
    """The most common colour on the frame's own border: the ground the figure stands on.

    Assuming white failed on every animation strip, where the ground is a painted gradient: the whole frame
    read as ink, the figure box was the frame box, and every measure below was the canvas. The ground is
    whatever colour the frame's edge is, and the border is where the artist never draws the character.
    """
    a = rgb.astype(int)
    edge = np.concatenate([a[0, :, :], a[-1, :, :], a[:, 0, :], a[:, -1, :]])
    q = (edge // 8).astype(np.int32)
    keys = q[:, 0] * 4096 + q[:, 1] * 64 + q[:, 2]
    vals, counts = np.unique(keys, return_counts=True)
    k = int(vals[np.argmax(counts)])
    return np.array([(k // 4096) * 8 + 4, ((k // 64) % 64) * 8 + 4, (k % 64) * 8 + 4])


def ink(rgb, alpha=None):
    """The figure's silhouette: alpha when the frame carries real transparency, else not-the-frame's-ground."""
    if alpha is not None and (alpha < ALPHA_MIN).mean() > 0.02:
        return alpha >= ALPHA_MIN
    a = rgb.astype(int)
    g = ground_colour(rgb)
    far = np.abs(a - g).max(axis=2)
    return far > GROUND_TOL


def _disk(rad):
    r = max(1, int(round(rad)))
    yy, xx = np.ogrid[-r:r + 1, -r:r + 1]
    return (yy * yy + xx * xx) <= r * r


def _largest(mask):
    lab, n = ndi.label(mask)
    if not n:
        return np.zeros_like(mask)
    sizes = ndi.sum(mask, lab, index=range(1, n + 1))
    return lab == (int(np.argmax(sizes)) + 1)


def figure_box(mask):
    ys, xs = np.where(mask)
    if not len(ys):
        return None
    return dict(top=int(ys.min()), bottom=int(ys.max()), left=int(xs.min()), right=int(xs.max()),
                height=int(ys.max() - ys.min() + 1), width=int(xs.max() - xs.min() + 1))


def _runs(mask):
    """Per-pixel run length along the last axis."""
    out = np.zeros(mask.shape, dtype=np.int32)
    for y in range(mask.shape[0]):
        row = mask[y]
        if not row.any():
            continue
        d = np.diff(np.concatenate(([0], row.astype(np.int8), [0])))
        starts = np.where(d == 1)[0]
        ends = np.where(d == -1)[0]
        for a, b in zip(starts, ends):
            out[y, a:b] = b - a
    return out


def _axis(mask):
    """Length, width and elongation of a component measured along its own principal axis.

    The bbox is the wrong frame for a stroke and it cost this tool two rounds: the form sheet holds its
    blade at about 45 degrees, so a straight 750 px stroke has a bbox of 419 by 623 and reads as a blob
    with a length-to-width ratio of 1.5, and every bbox-based elongation test threw the blade away while
    keeping the ground line. Along the principal axis the same stroke is 750 px long and 37 px wide.
    """
    ys, xs = np.where(mask)
    if len(ys) < 2:
        return 0.0, 0.0, 0.0
    X = np.stack([xs - xs.mean(), ys - ys.mean()])
    ev, evec = np.linalg.eigh(np.cov(X))
    axis = evec[:, -1]
    along = X[0] * axis[0] + X[1] * axis[1]
    length = float(along.max() - along.min() + 1)
    area = float(len(ys))
    width = area / length if length else 0.0
    return length, width, (length / width if width else 0.0)


def weapon_strokes(fig, H):
    """Thin, long, straight ink: the held weapon, with the body's own edge, rim and ground line left out."""
    thin = max(2.0, THIN_FRAC * H)
    narrow = np.minimum(_runs(fig), _runs(fig.T).T)
    cand = fig & (narrow < thin)
    lab, n = ndi.label(cand, structure=np.ones((3, 3), int))
    out = np.zeros_like(fig)
    found = []
    unclassified = []
    floor = fig.shape[0] - GROUND_BAND * H
    for k in range(1, n + 1):
        comp = lab == k
        ys, xs = np.where(comp)
        if not len(ys):
            continue
        length, width, elong = _axis(comp)
        if length < STROKE_MIN_LEN * H:
            if length >= SPIKE_MAX_LEN_FRAC * H and elong >= STROKE_ELONG:
                unclassified.append(dict(length_px=int(round(length)), length_frac=round(length / H, 3),
                                         width_px=int(round(width)), elongation=round(elong, 1),
                                         box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]))
            continue          # a finger, a hair strand, a skirt strip
        if elong < STROKE_ELONG:
            continue          # a blob, not a stroke
        if ys.min() >= floor:
            continue          # the ground line and the contact shadow, which are never held
        out |= comp
        found.append(dict(length_px=int(round(length)), length_frac=round(length / H, 3),
                          width_px=int(round(width)), elongation=round(elong, 1),
                          box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]))
    found.sort(key=lambda r: -r["length_px"])
    unclassified.sort(key=lambda r: -r["length_px"])
    return out, found, unclassified


def body_of(fig, weapon):
    return _largest(fig & ~weapon)


def _run_through(row, cx):
    """The contiguous run of a row that contains column cx, as (x0, x1), or None."""
    if not row[cx]:
        # the centre column can sit in a gap on a row that still has ink either side
        xs = np.where(row)[0]
        if not len(xs):
            return None
        cx = int(xs[np.argmin(np.abs(xs - cx))])
    x0 = cx
    while x0 > 0 and row[x0 - 1]:
        x0 -= 1
    x1 = cx
    while x1 + 1 < len(row) and row[x1 + 1]:
        x1 += 1
    return x0, x1


def head_of(body, H):
    """The skull, from the body's own top down to the neck, read off the body's own row widths.

    Four versions failed here and the failures are the reason this is a row profile rather than a probe.
    The topmost ink found a blade tip standing above the head. The topmost thick mass grown back found the
    whole body, because head, pauldrons and torso are one thick mass. A run through a centre column taken
    as the median of the top rows found an arm on a frame with a limb out to one side. And a run through
    the centre of the topmost eroded core found a sliver on the frames where the hair is swept over the
    face, and returned nothing at all on seven of the twenty-three frames tested. What the head always is,
    whatever the pose, is the first bulge in the body's row widths: the widths rise from the top of the
    hair to the widest row of the head, then fall to a minimum at the neck, then rise again into the
    shoulders. So the head is the first local maximum wide enough not to be a hair spike, its width is that
    row, its bottom is the following local minimum, and its top is the body's own top.
    """
    ys, _ = np.where(body)
    if not len(ys):
        return None
    top, bot = int(ys.min()), int(ys.max())
    limit = min(bot, top + int(0.30 * H))
    widths = []
    for y in range(top, limit + 1):
        xs = np.where(body[y])[0]
        widths.append((y, 0 if not len(xs) else int(xs.max() - xs.min() + 1)))
    smooth = []
    for k in range(len(widths)):
        lo, hi = max(0, k - 2), min(len(widths), k + 3)
        smooth.append((widths[k][0], int(np.median([w for _, w in widths[lo:hi]]))))
    peak = None
    for k in range(2, len(smooth) - 2):
        y, w = smooth[k]
        if w < 0.08 * H:
            continue                      # a hair strand, not the skull
        if w >= smooth[k - 1][1] and w >= smooth[k + 1][1]:
            peak = (y, w)
            break
    if peak is None:
        return None
    neck = None
    for k in range(peak[0] - top + 1, len(smooth)):
        y, w = smooth[k]
        if w < 0.55 * peak[1]:
            neck = y
            break
    if neck is None:
        neck = min(bot, peak[0] + int(0.18 * H))
    return dict(top=int(top), bottom=int(neck), width_px=int(peak[1]), widest_row=int(peak[0]),
                height_px=int(neck - top + 1))


def widest_in_band(mask, box, H, band=SHOULDER_BAND):
    y0 = int(box["top"] + band[0] * H)
    y1 = int(box["top"] + band[1] * H)
    best = (0, None)
    for y in range(max(0, y0), min(mask.shape[0], y1)):
        xs = np.where(mask[y])[0]
        if not len(xs):
            continue
        w = int(xs.max() - xs.min() + 1)
        if w > best[0]:
            best = (w, y)
    return dict(width_px=best[0], row=best[1], frac_of_height=round(best[0] / H, 4) if H else None)


def spikes(body, box, H, band=SHOULDER_BAND):
    """Protrusions in the shoulder band: a pauldron spike is thin and short, an arm or a weapon is not."""
    d = ndi.distance_transform_edt(body)
    rad = max(4, int(round(0.010 * H)))
    opened = ndi.binary_opening(body, _disk(rad))
    prot = body & ~opened
    window = np.zeros_like(body)
    window[int(box["top"] + band[0] * H):int(box["top"] + band[1] * H), :] = True
    prot &= window
    lab, n = ndi.label(prot, structure=np.ones((3, 3), int))
    if not n:
        return []
    ys, xs = np.where(body)
    cx = int(np.median(xs))
    out = []
    for i in range(1, n + 1):
        comp = lab == i
        cys, cxs = np.where(comp)
        if len(cys) < max(30, int(0.0004 * body.sum())):
            continue
        far = int(np.abs(cxs - cx).max())
        near = int(np.abs(cxs - cx).min())
        length = far - near
        if length <= 0 or length > SPIKE_MAX_LEN_FRAC * H:
            continue
        out.append(dict(length_px=int(length), length_frac=round(length / H, 4),
                        side="image-left" if cxs.mean() < cx else "image-right",
                        mean_half_px=round(float(d[comp].mean()), 1),
                        box=[int(cxs.min()), int(cys.min()), int(cxs.max()), int(cys.max())]))
    out.sort(key=lambda r: -r["length_px"])
    return out


def measure(path, keep_weapon=False):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im)
    alpha = a[:, :, 3] if a[:, :, 3].min() < 255 else None
    fig = ink(a[:, :, :3], alpha)
    fbox = figure_box(fig)
    H = fbox["height"]
    weapon, strokes, unclassified = weapon_strokes(fig, H)
    if keep_weapon:
        weapon = np.zeros_like(fig)
        strokes = []
    body = body_of(fig, weapon)
    bbox = figure_box(body)
    head = head_of(body, H) if bbox else None
    rec = dict(frame=os.path.relpath(path), size=list(im.size), figure=fbox, body=bbox,
               weapon_strokes=strokes, weapon_px=int(weapon.sum()),
               unclassified_strokes=unclassified,
               widest_band_with_weapon=widest_in_band(fig, bbox, bbox["height"]),
               widest_band_body_only=widest_in_band(body, bbox, bbox["height"]),
               head=None, spikes=[])
    if head:
        rec["head"] = dict(head,
                           width_frac=round(head["width_px"] / bbox["height"], 4),
                           height_frac=round(head["height_px"] / bbox["height"], 4))
    rec["spikes"] = spikes(body, bbox, bbox["height"])[:4]
    if DEBUG:
        ys, xs = np.where(body)
        cx = int(np.median(xs[np.where(ys < ys.min() + int(0.10 * bbox["height"]))[0]]))
        prof = []
        for y in range(bbox["top"], min(body.shape[0], bbox["top"] + int(0.24 * bbox["height"])), 4):
            run = _run_through(body[y], cx)
            prof.append("%d:%d" % (y - bbox["top"], 0 if run is None else run[1] - run[0] + 1))
        rec["profile_top"] = " ".join(prof)
        rec["profile_cx"] = cx
    return rec


def main(argv):
    global DEBUG
    DEBUG = "--profile" in argv
    args = [a for a in argv if not a.startswith("-")]
    if not args:
        print(__doc__)
        return 2
    out = [measure(p, keep_weapon="--keep-weapon" in argv) for p in args]
    if "--json" in argv:
        print(json.dumps(out, indent=1))
        return 0
    for r in out:
        print("%s  %dx%d" % (r["frame"], r["size"][0], r["size"][1]))
        if DEBUG:
            print("  centre column %s, width per row from body top: %s" % (r.get("profile_cx"), r.get("profile_top")))
        print("  figure %dx%d rows %d-%d | body %dx%d rows %d-%d"
              % (r["figure"]["width"], r["figure"]["height"], r["figure"]["top"], r["figure"]["bottom"],
                 r["body"]["width"], r["body"]["height"], r["body"]["top"], r["body"]["bottom"]))
        if r["weapon_strokes"]:
            for s in r["weapon_strokes"]:
                print("  weapon stroke %d px long (%.3f of height), %d px wide, %s:1, box %s"
                      % (s["length_px"], s["length_frac"], s["width_px"], s["elongation"], s["box"]))
        else:
            print("  weapon stroke: none")
        for s in r["unclassified_strokes"]:
            print("  unclassified long stroke %d px (%.3f of height), %d px wide, %s:1, box %s"
                  % (s["length_px"], s["length_frac"], s["width_px"], s["elongation"], s["box"]))
        print("  widest row in the shoulder band: %.3f of height with the weapon (row %s), %.3f body only (row %s)"
              % (r["widest_band_with_weapon"]["frac_of_height"], r["widest_band_with_weapon"]["row"],
                 r["widest_band_body_only"]["frac_of_height"], r["widest_band_body_only"]["row"]))
        if r["head"]:
            print("  head %dx%d px: %.4f wide, %.4f tall of body height"
                  % (r["head"]["width_px"], r["head"]["height_px"], r["head"]["width_frac"],
                     r["head"]["height_frac"]))
        for s in r["spikes"]:
            print("  spike %-11s %3d px = %.4f of height (mean half-width %.1f), box %s"
                  % (s["side"], s["length_px"], s["length_frac"], s["mean_half_px"], s["box"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
