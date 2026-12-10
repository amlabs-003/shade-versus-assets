#!/usr/bin/env python3
"""Turn a generated one-row frame strip into a NERO animation sprite sheet.

Takes the raw row the image model produced (figures on a flat magenta backdrop, or
already transparent), splits the row into the requested number of frames, drops
fragments left over from the neighbouring frame, normalises every frame onto the
1024x1024 rig canvas with one shared scale and one shared ground line, and writes the
final horizontal sheet plus a small preview strip.

Usage:
  python3 tools/build_anim_sheets.py --family soul_reaper --anim idle --frames 6 \
      --raw /downloads/raw_anim_soul_reaper_idle.png [--airborne] [--dry-run]

Reports a per-frame JSON summary (bbox, blobs, dropped fragments) so a bad row is
caught before it reaches a commit.
"""
import argparse, json, os, sys, collections
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
from key_and_validate import key_out, despill  # same keyer the stills use
import limb_spec

# One copy of the cell's numbers: the frame prompts state them and this paste enforces them, so a prompt
# and a paste that disagree about the ceiling is now impossible rather than a defect waiting to happen.
FRAME = limb_spec.CANVAS_PX
BASELINE = limb_spec.SOLE_Y
# The sole band used by --anchor sole: the deepest share of the content height whose alpha centroid is
# the horizontal anchor. Five percent of a 1500 px figure is 75 px, the boots and nothing else of mass.
SOLE_BAND_FRACTION = 0.05
# The same anchor measured on a narrower band, recorded beside it. The two agreeing means the lowest mass
# is a broad, foot-like thing; disagreeing means something narrow is down there, a weapon tip or a haft
# end, and the strip is where a person looks. It is a self-consistency check on the definition, not a
# limit on what a shape may be, so it is recorded and never scored.
SOLE_BAND_FRACTION_SECOND = 0.02

# Airborne is a property of the animation class, not of the row. It was a command-line flag, and on
# 2026-12-09 two rows of the same class went in differently: soul_reaper FALL was assembled airborne and
# shadow_blade FALL was assembled grounded, so one of them kept its vertical travel and the other had it
# flattened onto the ground line by construction. No vertical judgement about a row is trustworthy while
# the flag can differ between rows of a class.
AIRBORNE_ANIMS = {"JUMP", "FALL"}
GROUNDED_ANIMS = {"IDLE", "WALK", "RUN", "BLOCK", "HIT", "ATTACK_1", "ATTACK_2", "SPECIAL_ATTACK",
                  "VICTORY", "DEATH", "GET_UP"}

# A class can end on the ground without being grounded throughout: a fall descends through the air and
# then lands, and its sole must pin from the moment of contact onward and only from then. Without this
# the absorb rides high, because an airborne cell is placed by its own drawn height and nothing pins it:
# shadow_blade FALL v03 put its last cell 22 px above the ground line on a drawing that was correct.
# This is a class property with a per-cell consequence, not a per-row flag. The per-row flag is what
# pinned every cell of every fall and cost the row its whole descent.
# Which cells of a class must touch the ground. The row flag says whether cells are placed freely;
# this says which ones are not free. Three shapes exist so far and a fourth belongs here rather than
# in a new flag: a fall has one contact point onward, a jump has both ends, and a grounded class has
# every cell.
CONTACT_RULES = {"FALL": "contact_onward", "JUMP": "both_ends"}
CONTACT_TOL = 2   # px from the ground line at which a cell counts as touching it

# Rows the sole pin does not touch, named rather than discovered. JUMP is airborne by requirement; FALL's lowest ink is
# already above the baseline and it must not be pinned down. No row decides its own exclusion by being lowest.
PIN_EXCLUDED = {"JUMP", "FALL"}


def contact_rule(anim):
    """Which cells of this row's class must sit on the ground line, if any."""
    return CONTACT_RULES.get((anim or "").upper())


def airborne_for(anim, family=None, asked=False):
    """Whether this row's feet leave the ground, from the animation class alone.

    Refuses rather than defaulting: a row whose animation is not in the class table cannot be told
    whether it is airborne, and a default is how a row picks up the wrong flag without anyone noticing.
    An explicit --airborne that disagrees with the class is refused for the same reason.
    """
    a = (anim or "").upper()
    if a in AIRBORNE_ANIMS:
        derived = True
    elif a in GROUNDED_ANIMS:
        derived = False
    else:
        raise SystemExit(
            f"refusing to assemble {family or ''} {anim}: the animation is not in the class table, so "
            f"it cannot be told whether the row is airborne. Add it to AIRBORNE_ANIMS or GROUNDED_ANIMS "
            f"in build_anim_sheets.py; there is no default.")
    if asked and asked != derived:
        raise SystemExit(
            f"refusing to assemble {family or ''} {anim}: --airborne was asked for {asked} and the "
            f"animation class says {derived}. Airborne is derived, not chosen per row.")
    return derived

CHAR_H = limb_spec.FIGURE_PX   # the standing figure height; STANDING_FIGURE_PX was removed in 8fa1a3ad and this module stopped importing
ALPHA_MIN = 24
# The margin is headroom for the effects layer and it is also what keeps a frame off the
# cell edge. The old width fit was (FRAME - 2) over the widest frame, which lands the
# content at x=1..1023: inside a 2 px test while filling the cell completely, so every
# frame that hit the width cap was clipped on both edges by construction.
MARGIN = limb_spec.TOP_MARGIN_PX       # headroom above the content; the sides and the bottom use EDGE_PX
EDGE = limb_spec.EDGE_PX


def assert_content_fits(family, anim, frame_no, h, scale):
    """A drawn frame taller than the ceiling is refused here, with the amount it is over, rather than
    squeezed in. The prompt forbids it and this is where it is measured, so the lane hears the number the
    prompt stated rather than a story about the ground line."""
    ceiling = limb_spec.CONTENT_CEILING_PX
    if h > ceiling:
        raise SystemExit(
            f"refusing to write {family} {anim}: frame {frame_no} measures {h} px of content at scale "
            f"{scale:.3f} and the ceiling is {ceiling} px, {h - ceiling} px over. The prompt asks for the "
            f"content to stay at least {limb_spec.TOP_MARGIN_PX} px below the top edge of the "
            f"{limb_spec.CANVAS_PX} canvas; redraw the frame, do not paste it.")


def fits_cell(w, left):
    """A frame fits when its content stays inside the declared edge on both sides."""
    return left >= EDGE and left + w <= FRAME - EDGE


def assert_content_edges(family, anim, frame_no, top, bottom):
    """The content's top and bottom against the declared edges, reporting the measured value.

    This used to be top-only: CONTENT_CEILING_PX refuses content taller than GROUND_Y - TOP_MARGIN_PX, and there was no
    lower bound at all, so a weapon 2 px off the bottom of the cell passed the assembler and was caught by nothing. The
    bottom is the canvas edge plus EDGE_PX, which is the only wall there is - the ground line is an anchor for the soles
    and a blade crossing it draws in front of it.
    """
    if top < MARGIN:
        raise SystemExit(
            f"refusing to write {family} {anim}: frame {frame_no} starts at row {top} and the top margin is "
            f"{MARGIN} px, {MARGIN - top} px short. The prompt asks for {MARGIN} px of white above the content.")
    limit = FRAME - EDGE
    if bottom > limit:
        raise SystemExit(
            f"refusing to write {family} {anim}: frame {frame_no} ends at row {bottom} and the bottom canvas edge "
            f"plus the {EDGE} px margin is row {limit}, {bottom - limit} px past it.")


def _selftest():
    """The widest content the fit will ever see, asserted inside the margin.

    This is the check that would have caught the (FRAME - 2) fit on the day it was
    written: a frame one pixel narrower than the cell passes a test written against the
    frame, and fails a test written against the margin.
    """
    # The same function serves both axes, so each case is asserted for a width and again for a
    # height. The last one is content exactly as large as the cell: it must not fit.
    # The sides are the declared EDGE_PX, not the top margin: two named limits, and the fit is tested against each.
    cases = ((FRAME - 2 * EDGE, EDGE, True), (FRAME - 2, 1, False),
             (FRAME, 0, False), (984, EDGE, True), (FRAME - 2 * EDGE + 1, EDGE, False),
             (FRAME, EDGE, False), (FRAME - EDGE, EDGE, False),
             (FRAME - 2 * MARGIN, MARGIN, False),      # 20 px of side margin is inside the declared 40, so it fails
             (FRAME - 2 * MARGIN, EDGE, False))        # 1496 wide at the declared 40 edge runs 40 px over
    for w, left, want in cases:
        got = fits_cell(w, left)
        if got is not want:
            raise AssertionError(f"fits_cell({w}, {left}) = {got}, expected {want}")


_selftest()


def family_block(family):
    """The family's entry in the stance manifest, or an empty dict."""
    import json
    path = os.path.join(N, "manifests", "stance_manifest.json")
    with open(path) as f:
        return ((json.load(f).get("families") or {}).get(family)) or {}


def load_rgba(path):
    im = Image.open(path).convert("RGBA")
    a = np.array(im)
    alpha = a[:, :, 3]
    # Any non-opaque pixel means the image already carries its cut, and a second key is never run.
    # The old test asked for more than 2 percent transparent pixels AND a bright alpha somewhere, so
    # a frame whose figure is soft-glow (alpha never above 200) or whose cut is thin fell through and
    # was keyed again. A second key reads the flattened RGB of an already-cut frame, sees the dark
    # corner, and removes dark opaque content: the sword lane's head width went 133 raw to None after
    # exactly that, and the same pass silently re-keyed every frame it drew tonight.
    if (alpha < 255).any():
        return a, "source alpha, not re-keyed"
    rgba, bg, how = key_out(np.array(im.convert("RGB")))
    return despill(rgba), how


def components(mask, min_px):
    """Connected components (4-way) on a boolean mask; returns list of dicts."""
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    out = []
    for y in range(h):
        row = np.where(mask[y] & ~seen[y])[0]
        for x in row:
            if seen[y, x]:
                continue
            q = collections.deque([(y, x)])
            seen[y, x] = True
            pix = []
            while q:
                cy, cx = q.popleft()
                pix.append((cy, cx))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((ny, nx))
            if len(pix) >= min_px:
                ys = [p[0] for p in pix]
                xs = [p[1] for p in pix]
                out.append({"n": len(pix), "bbox": [min(xs), min(ys), max(xs), max(ys)],
                            "edge": min(xs) == 0 or min(ys) == 0 or max(xs) == w - 1 or max(ys) == h - 1})
    out.sort(key=lambda d: d["n"], reverse=True)
    return out


def column_gaps(alpha):
    cols = alpha.max(axis=0) > ALPHA_MIN
    gaps, run = [], None
    for i, filled in enumerate(cols):
        if not filled and run is None:
            run = i
        elif filled and run is not None:
            gaps.append((run, i - 1))
            run = None
    if run is not None:
        gaps.append((run, len(cols) - 1))
    return gaps, cols


def split_row(alpha, frames):
    gaps, cols = column_gaps(alpha)
    total = alpha.shape[1]
    interior = [g for g in gaps if g[0] > 0 and g[1] < total - 1 and g[1] - g[0] + 1 >= 3]
    interior.sort(key=lambda g: g[1] - g[0], reverse=True)
    if len(interior) >= frames - 1:
        cuts = sorted((g[0] + g[1]) // 2 for g in interior[: frames - 1])
        bounds = [0] + cuts + [total]
        return [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)], "gaps"
    # fall back to an even split of the occupied span
    filled = np.where(cols)[0]
    if len(filled) == 0:
        raise SystemExit("nothing found in the row")
    x0, x1 = int(filled[0]), int(filled[-1]) + 1
    step = (x1 - x0) / float(frames)
    bounds = [x0] + [int(round(x0 + step * i)) for i in range(1, frames)] + [x1]
    return [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)], "even split"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--anim", required=True)
    ap.add_argument("--frames", type=int, required=True)
    ap.add_argument("--frames-dir", help="directory of single-pose PNGs, sorted, composed into one sheet")
    ap.add_argument("--raw", action="append", default=[],
                    help="PATH:FRAMES, repeatable; several rows are concatenated in order")
    ap.add_argument("--layer", required=True, choices=("figure", "weapon"),
                    help="which layer of the composite this sheet is. Required with no default: a default would be "
                         "wrong silently on half the rows, which is the same fault as reading the sole off the ink")
    ap.add_argument("--airborne", action="store_true")
    ap.add_argument("--tier", default="t1")
    ap.add_argument("--anchor", choices=("content", "sole"), default="content",
                    help="horizontal placement of each cell. content, the default and what every row "
                         "in the repo was pasted under, centres the content box, so a weapon that reaches "
                         "further on one frame than another drags the character sideways with it. sole "
                         "centres the sole band instead: the alpha centroid of the deepest 5 percent of "
                         "the content height, where the boots carry nearly all the mass and a weapon tip "
                         "that touches the floor is thin enough not to move it. Use sole for a row whose "
                         "weapon changes its reach frame to frame")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.layer == "weapon":
        # A mixed layer cannot reach this pin in the first place: a blade below the soles on a figure layer is dropped as a
        # fragment before placement (measured: a 40 px blade below the soles gives dropped_fragments 1), so the 153 px
        # lift could only ever happen on the weapon path. That is why the refusal is the fix rather than a guard.
        #
        # The figure branch's first real input is the draw lane's body layers, which are not in this tree yet. The frame
        # lane's rebuild does NOT exercise it - those are weapon layers, and they refuse here.
        #
        # FINAL, not a placeholder. The pipeline settles it: the frame lane's sheets are weapon-only and transparent, its
        # builder never opens a body file, and no figure has ever been in them - the only flattened images it makes are a
        # look-check over a body and a contact sheet, neither shipped. The game composites the weapon layer onto the
        # figure at runtime, so this tool assembles one layer at a time and its pin is only ever about the figure. A pin
        # here is the 153 px lift: the composite's lowest ink on 12 of 13 rows is the blade.
        sys.stderr.write(
            "refusing to assemble a weapon layer, and this refusal is final rather than temporary: a weapon layer is "
            "composited onto the figure at runtime and placed by the pose transform, which this tool does not own. "
            "Pin the figure layer here; the weapon layer is never pinned to the ground.\n")
        raise SystemExit(2)
    airborne = airborne_for(a.anim, a.family, asked=a.airborne or None)
    _cell = limb_spec.row_cell(a.family, a.anim, a.frames)
    ground = _cell["ground"]
    ground_source = "row_cell"
    # The frame lane writes the declared facts into its provenance: layer, declared_ground, lowest_ink_vs_ground_px,
    # edge_gap_px and a cell block. Read them rather than recomputing them, so this pin and that builder cannot disagree
    # about the ground by a rounding. A sidecar that disagrees with the flag or with row_cell is refused, not resolved.
    for spec in (a.raw or []):
        side = os.path.join(os.path.dirname(spec.rpartition(":")[0]), "provenance.json")
        if not os.path.exists(side):
            continue
        try:
            prov = json.load(open(side))
        except Exception:
            continue
        if isinstance(prov, dict) and prov.get("layer") and prov["layer"] != a.layer:
            raise SystemExit(
                f"refusing to assemble {a.family} {a.anim}: --layer says {a.layer} and {side} declares "
                f"{prov['layer']}. The declared field wins over an argument that disagrees with it.")
        if isinstance(prov, dict) and prov.get("declared_ground") is not None:
            if int(prov["declared_ground"]) != int(ground):
                raise SystemExit(
                    f"refusing to assemble {a.family} {a.anim}: {side} declares a ground of {prov['declared_ground']} "
                    f"and row_cell gives {ground}. Two declared numbers that disagree are a defect to report, not a "
                    f"rounding to pick.")
            ground_source = "provenance"

    rows = []
    for spec in (a.raw or []):
        p, _, cnt = spec.rpartition(":")
        rows.append((p, int(cnt)))
    if a.frames_dir:
        import glob
        files = sorted(glob.glob(os.path.join(a.frames_dir, "*.png")))
        if len(files) != a.frames:
            raise SystemExit(f"{len(files)} frames in {a.frames_dir}, expected {a.frames}")
        segs, hows = [], []
        for f in files:
            rgba, h = load_rgba(f)
            hows.append(h)
            segs.append((rgba, 0, rgba.shape[1], 0))
        method = "frames dir"
        how = "/".join(sorted(set(hows)))
    else:
        if sum(c for _, c in rows) != a.frames:
            raise SystemExit(f"raw frame counts {[c for _, c in rows]} do not sum to {a.frames}")
        segs, methods, hows = [], [], []
        for p, cnt in rows:
            rgba, h = load_rgba(p)
            hows.append(h)
            sp, m = split_row(rgba[:, :, 3], cnt)
            methods.append(m)
            for (x0, x1) in sp:
                segs.append((rgba, x0, x1, len(methods) - 1))
        method = "+".join(methods)
        how = "/".join(sorted(set(hows)))
    cells = []
    for (rgba, x0, x1, ridx) in segs:
        seg = rgba[:, x0:x1].copy()
        mask = seg[:, :, 3] > ALPHA_MIN
        if not mask.any():
            raise SystemExit(f"empty frame between columns {x0}-{x1}")
        comps = components(mask, 60)
        dropped = 0
        if comps:
            biggest = comps[0]["n"]
            for c in comps[1:]:
                if c["n"] < 0.18 * biggest and c["edge"]:
                    bx0, by0, bx1, by1 = c["bbox"]
                    seg[by0:by1 + 1, bx0:bx1 + 1] = 0
                    dropped += 1
        m = seg[:, :, 3] > ALPHA_MIN
        ys, xs = np.where(m)
        cells.append({"seg": seg, "y0": int(ys.min()), "y1": int(ys.max()),
                      "x0": int(xs.min()), "x1": int(xs.max()), "dropped": dropped, "row": ridx})

    # one scale per generated row, so a second row drawn smaller lands at the same size
    row_max = {}
    for c in cells:
        h = c["y1"] - c["y0"] + 1
        row_max[c["row"]] = max(row_max.get(c["row"], 0), h)
    max_bottom = max(c["y1"] for c in cells)

    sheet = Image.new("RGBA", (FRAME * a.frames, FRAME), (0, 0, 0, 0))
    report = []
    import statistics
    row_med = {r: statistics.median([c["y1"] - c["y0"] + 1 for c in cells if c["row"] == r])
               for r in row_max}
    # The row scale is the smaller of the height scale and the width that keeps the widest frame inside
    # one cell. The height rule alone is not enough: a spear is drawn about 1.35 times the figure's height,
    # so a row 900 px tall is 1097 to 1217 px wide, and at the height scale four of eight frames are wider
    # than the 1024 cell. The old paste clamped the left edge to 0 and let the overflow sit in the next
    # frame's cell, which looks fine at one-eighth scale and is a frame bleeding into its neighbour.
    # One scale per family: a property of the master and the cell, not of a frame. A raw whose own
    # figure height differs from the master's is a crouch or an extension and is supposed to come out
    # shorter or taller, so nothing here reads a per-frame height. The number lives in the family block
    # next to the stance entry, with the master height and the target it came from, so it is auditable
    # rather than embedded. No fallback: a missing number refuses, because a fallback here is the
    # per-frame rule this replaced.
    fam = family_block(a.family)
    if not fam.get("family_scale"):
        raise SystemExit(
            f"refusing to write {a.family} {a.anim}: the family block has no family_scale "
            f"(master_figure_height {fam.get('master_figure_height')!r}, "
            f"target_figure_height {fam.get('target_figure_height')!r}). "
            "One scale per family; there is no per-frame fallback.")
    family_scale = float(fam["family_scale"])
    rule = contact_rule(a.anim)
    contact, contact_frame = False, None
    last_i = len(cells) - 1

    # One horizontal offset for the whole row when the feet are the anchor. Centring each cell's sole
    # band on the frame centre can push a frame whose weapon reaches far to one side past the margin, and
    # clamping that frame alone would undo the alignment the anchor exists for. So the feet go to the
    # frame centre and the row is then slid by the smallest amount that keeps every cell inside the
    # margins. A row that still does not fit refuses here rather than being squeezed.
    sole_shift = 0
    sole_anchor_px = []
    if a.anchor == "sole":
        _place = []
        for c in cells:
            _sa = c["seg"][c["y0"]:c["y1"] + 1, c["x0"]:c["x1"] + 1][:, :, 3] > ALPHA_MIN
            _ylo = max(0, _sa.shape[0] - max(1, int(round(_sa.shape[0] * SOLE_BAND_FRACTION))))
            _yy, _xx = np.nonzero(_sa[_ylo:, :])
            _ax = float(_xx.mean()) if len(_xx) else _sa.shape[1] / 2.0
            sole_anchor_px.append(round(_ax, 1))
            _place.append((int(round(FRAME / 2 - _ax * family_scale)),
                           max(1, int(round(_sa.shape[1] * family_scale)))))
        _lo = min(l for l, _ in _place)
        _hi = max(l + w for l, w in _place)
        if _hi - _lo > FRAME - 2 * MARGIN:
            raise SystemExit(
                f"refusing to write {a.family} {a.anim}: anchored on the feet the row spans {_hi - _lo} px "
                f"and one cell holds {FRAME - 2 * MARGIN} px inside the margins")
        if _lo < MARGIN:
            sole_shift = MARGIN - _lo
        elif _hi > FRAME - MARGIN:
            sole_shift = (FRAME - MARGIN) - _hi
    for i, c in enumerate(cells):
        # One number, unchanged for every frame in the family. The per-frame band of 0.88 to 1.12 of a
        # row scale used to live here; it made one RUN frame 25 percent taller than its neighbour, and it
        # is the rule that every row in the repo was pasted under.
        scale = family_scale
        seg_w = c["seg"].shape[1]
        if c["x0"] <= 0 or c["x1"] >= seg_w - 1:
            # The figure already touches the edge of its own cell, so it was clipped before this
            # builder saw it: shadow_blade WALK's frames 6 and 8 were pasted with body boxes at
            # x=0 and x=19 and the row was judged three times on that clip as if it were a gait.
            raise SystemExit(
                f"refusing to write {a.family} {a.anim}: frame {i + 1}'s content touches the edge of "
                f"its cell (x0={c['x0']}, x1={c['x1']} of {seg_w}), so the figure is clipped in the "
                f"source. A pasted frame that touches the edge is a clip, not a row that failed")
        sub = Image.fromarray(c["seg"][c["y0"]:c["y1"] + 1, c["x0"]:c["x1"] + 1])
        w = max(1, int(round(sub.width * scale)))
        h = max(1, int(round(sub.height * scale)))
        sub = sub.resize((w, h), Image.LANCZOS)
        # The sole row inside the crop, measured and reported but NOT used to place the crop: on a figure layer the crop's
        # bottom is the soles, and the pin puts that on the declared ground. The measurement is the cross-check that the
        # layer really carries nothing below the soles - a figure layer that did would report soles_above_ground_px and
        # ink_below_ground_px rather than lifting the figure silently.
        _sa0 = np.array(sub)[:, :, 3] > ALPHA_MIN
        _wid0 = _sa0.sum(axis=1)
        _wide0 = _wid0 >= 0.25 * max(1, _wid0.max())
        _sole_in_crop = int(np.where(_wide0)[0].max()) if _wide0.any() else h - 1
        bottom = ground - (int(round((max_bottom - c["y1"]) * scale)) if airborne else 0)
        if (a.anim or "").upper() in PIN_EXCLUDED:
            # excluded by name: placed as drawn, and the offset the pin would have applied is reported as 0
            pass
        elif airborne and rule == "contact_onward":
            # before contact the cell keeps the height it was drawn at, relative to the row's lowest
            # cell; from the first cell that reaches the ground line onward the sole is pinned to it
            if not contact and bottom >= BASELINE - CONTACT_TOL:
                contact, contact_frame = True, i + 1
            if contact:
                bottom = ground
        elif airborne and rule == "both_ends":
            # a jump starts and ends on the ground and is free in between: pin the two ends and leave
            # every cell between them exactly as drawn, which keeps the lift
            if i == 0 or i == last_i:
                bottom = ground
        if a.anchor == "sole":
            # Where the feet are, in the crop the paste uses. The band is the deepest 5 percent of the
            # content height, measured on the alpha the paste carries, so it survives the resize.
            _sa = np.array(sub)[:, :, 3] > ALPHA_MIN
            _ylo = max(0, _sa.shape[0] - max(1, int(round(_sa.shape[0] * SOLE_BAND_FRACTION))))
            _yy, _xx = np.nonzero(_sa[_ylo:, :])
            _ax = float(_xx.mean()) if len(_xx) else sub.width / 2.0
            # the same anchor on the narrower band, recorded beside the one the paste uses
            _ylo2 = max(0, _sa.shape[0] - max(1, int(round(_sa.shape[0] * SOLE_BAND_FRACTION_SECOND))))
            _yy2, _xx2 = np.nonzero(_sa[_ylo2:, :])
            _ax2 = float(_xx2.mean()) if len(_xx2) else _ax
            # sub is already resized, so the anchor is in cell pixels and is not scaled again.
            left = int(round(FRAME / 2 - _ax)) + sole_shift
        else:
            left = FRAME // 2 - w // 2
        assert_content_fits(a.family, a.anim, i + 1, h, scale)
        if bottom - h + 1 < MARGIN:
            # A frame this tall cannot sit above the baseline inside the margin. The old code clamped
            # top to MARGIN and let the content hang below the ground line, which reads as a
            # placement departure nobody chose. Frames of 960 to 985 px content did exactly that on
            # the void_spear rows. Refuse rather than adjust silently.
            raise SystemExit(
                f"refusing to write {a.family} {a.anim}: frame {i + 1} is {h} px tall at scale "
                f"{scale:.3f}, and above the {BASELINE} px baseline inside a {MARGIN} px margin there "
                f"is room for {bottom - MARGIN + 1} px, so its content would hang "
                f"{MARGIN - (bottom - h + 1)} px below the ground line")
        top = max(MARGIN, min(FRAME - MARGIN - h, bottom - h + 1))
        if not fits_cell(w, left):
            # never clamp: a clamped edge is a frame sitting in its neighbour's cell
            raise SystemExit(
                f"refusing to write {a.family} {a.anim}: frame {i + 1} is {w} px wide at left {left} "
                f"at scale {scale:.3f} and does not fit one {FRAME} px cell inside a {MARGIN} px margin")
        if not fits_cell(h, top):
            # the vertical side gets the same test as the width. soul_reaper JUMP clips the top of
            # cells 3 and 4 in the delivered sheet, and a re-cut through a fit that can still touch
            # the top edge would reproduce the clip we already know about.
            raise SystemExit(
                f"refusing to write {a.family} {a.anim}: frame {i + 1} is {h} px tall at top {top} "
                f"at scale {scale:.3f} and does not fit one {FRAME} px cell inside a {MARGIN} px margin")
        assert_content_edges(a.family, a.anim, i + 1, top, top + h - 1)
        _sa2 = np.array(sub)[:, :, 3] > ALPHA_MIN
        _wid = _sa2.sum(axis=1)
        _wide = _wid >= 0.25 * max(1, _wid.max())
        _sole_row = top + int(np.where(_wide)[0].max()) if _wide.any() else top + h - 1
        sheet.paste(sub, (FRAME * i + left, top), sub)
        blobs = components(np.array(sub)[:, :, 3] > ALPHA_MIN, 40)
        report.append({"frame": i + 1, "row": c["row"], "scale": round(scale, 3),
                       "family_scale": family_scale,
                       "out_px": [left, top, left + w, top + h],
                       "blob_count": len(blobs), "blobs": [b["n"] for b in blobs[:4]],
                       "dropped_fragments": c["dropped"], "anchor": a.anchor,
                       "sole_anchor_px": (round(_ax, 1) if a.anchor == "sole" else None),
                       "sole_anchor_2pct_px": (round(_ax2, 1) if a.anchor == "sole" else None),
                       "sole_anchor_delta_px": (round(_ax2 - _ax, 1) if a.anchor == "sole" else None),
                       # Two numbers, kept apart on purpose. The declared ground is the fact the layer is pinned to;
                       # sole_pin_px is what the pin moved the crop by. The measured sole row of the drawing is the
                       # third and it is reported, never corrected: a delta over tolerance is a defect in the drawing
                       # and belongs to whoever drew it, not to the assembler.
                       "layer": a.layer,
                       "declared_ground_px": ground,
                       "sole_pin_px": int(bottom - ground),
                       "pin_excluded": (a.anim or "").upper() in PIN_EXCLUDED,
                       "declared_ground_source": ground_source,
                       # The measured sole row, kept apart from the declared ground. The sole is the deepest row whose ink
                       # is wide enough to be a foot rather than a blade tip, so a frame with a blade below the soles
                       # reports how far the soles ended up above the ground instead of hiding it behind the pin.
                       "sole_row_measured_px": int(_sole_row),
                       "soles_above_ground_px": int(ground - _sole_row),
                       "ink_below_ground_px": int(max(0, (top + h - 1) - ground))})

    anim_dir = os.path.join(N, "anim", a.family)
    out = os.path.join(anim_dir, f"anim_{a.family}_{a.anim}_{a.frames}x1024_v01.png")
    os.makedirs(anim_dir, exist_ok=True)
    prev = os.path.join(ROOT, "NERO", "previews", f"anim_{a.family}_{a.anim}.png")
    if not a.dry_run:
        sheet.save(out)
        strip = sheet.resize((FRAME * a.frames // 4, FRAME // 4), Image.LANCZOS)
        bgc = Image.new("RGBA", strip.size, (32, 30, 40, 255))
        bgc.alpha_composite(strip)
        bgc.convert("RGB").save(prev)
    print(json.dumps({"family": a.family, "anim": a.anim, "frames": a.frames,
                      "background": how, "split": method, "raws": [p for p, _ in rows],
                      "scales": sorted({r["scale"] for r in report}),
                      "family_scale": family_scale,
                      "airborne": airborne, "contact_rule": rule, "anchor": a.anchor,
                      "sole_shift_px": sole_shift, "sole_anchor_px": sole_anchor_px,
                      "contact_frame": contact_frame, "out": out, "preview": prev,
                      "written": not a.dry_run, "cells": report}, indent=1))


if __name__ == "__main__":
    main()
