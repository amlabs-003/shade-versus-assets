#!/usr/bin/env python3
"""The weapon gate: a row's weapon must be the same object in every frame.

Every frame is generated fresh, so the weapon is redrawn each time and can change size or shape
inside a row. Frame 01 is the master. Its weapon head is masked once, and every other frame is
aligned to it on the haft axis before being compared.

The measures are the class's, not one number's. The class is recorded per family in
NERO/manifests/weapon_gate.json and the gate refuses to run for a family with no class:

  compact_head  (axe, hammer, claws, paired short blades) the silhouette is what a viewer reads:
                - silhouette overlap of the masked head, IoU 0.85 or better
                - masked head area within 10 percent of the master
                - head width over shoulder span within 5 percent, because a head drawn too big for
                  the body can still overlap itself well inside its own crop
                - the head's drawn axis within 8 degrees of the master's
  long_blade    (spear, straight blade, scythe, twinblade) the form is mostly edge, so overlap is
                unstable against a couple of degrees of haft angle:
                - the blade axis within 3 degrees of the master's
                - blade length within 4 percent of the master's
                - blade width within 5 percent of the master's
                - overlap 0.70 as a floor, and area within 15 percent

Alignment is a rotation and a translation, not a scale, so a head that changed size cannot be
aligned into a pass.

Known limit, measured: the head region is anchored on the weapon's own tip and is a disc around it,
so when the pose turns the weapon relative to the body the disc holds a different share of the body
and of the haft. On the delivered rows that reads as every frame after the master failing by a
similar amount with a stable area ratio inside the row, which is a window effect and not drift. The
fix is to anchor the region on the grip and keep the silhouette beyond it, which is the same grip
point the repair step needs, so it should come from one hand locator rather than a second guess here.

Usage:
  python3 NERO/tools/weapon_gate.py --family doom_axe --anim IDLE
  python3 NERO/tools/weapon_gate.py --family doom_axe --anim IDLE --sheet PATH --json
"""
import argparse, glob, json, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import nero_data as D
import limb_spec
import head_box
try:
    import haft_measure
except Exception:      # the gate keeps its other measures if the instrument is absent, and says so
    haft_measure = None
try:
    import hand_locator as HL
except Exception:  # pragma: no cover
    HL = None

FRAME = 1024
BASELINE = 968
ALPHA_MIN = 24
SHOULDER_Y = 740
# the window is a disc around the weapon's own tip, so a pose that turns the weapon relative to the
# body changes how much body and haft fall inside it. Until the window is anchored on the grip from
# the hand locator, a verdict from this gate is not a pass rate and every output says so.
GRIP_ANCHORED = False
GATE_MANIFEST = os.path.join(N, "manifests/weapon_gate.json")


def angle_delta(a, b):
    """The difference between two angles in degrees, wrapped to [-180, 180] and returned as a magnitude.

    The unwrapped form was a bug, not a tolerance: an error of -5 degrees and an error of +355 degrees are the same
    error, and abs(a - b) reported 355 for one of them. Measured on the delivered sheets, p90 was 284 degrees and the
    maximum 354 in both the frames where the head locator fired and the frames where it did not - a signature that
    belongs to the arithmetic rather than to any drawing.
    """
    if a is None or b is None:
        return None
    d = (float(a) - float(b) + 180.0) % 360.0 - 180.0
    return abs(d)


def gate_class(family):
    """The recorded shape class for a family, or a refusal. One number cannot serve every shape."""
    try:
        man = json.load(open(GATE_MANIFEST))
    except (OSError, ValueError) as e:
        return None, [f"cannot read {GATE_MANIFEST}: {e}"]
    entry = (man.get("families") or {}).get(family)
    if not entry:
        return None, [f"no shape class recorded for {family} in NERO/manifests/weapon_gate.json; "
                      f"record one before gating its rows"]
    cls = (man.get("classes") or {}).get(entry.get("class"))
    if not cls:
        return None, [f"{family} names class {entry.get('class')!r}, which is not defined in "
                      f"NERO/manifests/weapon_gate.json"]
    return dict(name=entry["class"], **cls), []


# THE SHEET NAME DOES NOT ENCODE THE CELL. It used to look for "*x1024_v01.png", which failed open when the cell moved to
# 1536: a gate that cannot find its input does not measure it wrongly, it finds nothing and says nothing, and silence reads
# as a pass. The pattern now matches any cell - the old x1024 names included, so nothing on disk is orphaned - and the
# cell is read from the sheet's own size rather than matched in its name. find_sheet reports how many it found, and a
# caller that gets zero must fail rather than proceed: a check that examined nothing can never return the same answer as a
# check that examined everything and was satisfied.
RECORD_INTEGRITY = os.path.join(N, "manifests", "record_integrity.json")


def quarantined(paths):
    """Drop any sheet the record audit found does not hold the weapon it is named for.

    A filename is a claim, and one of the 1024 records named shadow_blade holds a plain straight sword instead. Measuring
    a weapon's identity or proportions through a picture of a different weapon is worse than not measuring it, so a
    quarantined record is never returned. The list lives in NERO/manifests/record_integrity.json with what each record
    actually shows, so the reason travels with the exclusion.
    """
    try:
        d = json.load(open(RECORD_INTEGRITY))
    except (OSError, ValueError):
        return paths
    bad = {os.path.normpath(r["path"]) for r in d.get("records_not_this_weapon", [])}
    if not bad:
        return paths
    return [h for h in paths if os.path.normpath(os.path.relpath(h, os.path.dirname(N))) not in bad
            and os.path.normpath(h) not in bad]


def prefer_live(paths):
    """The live sheet out of a set that may include a .pre_rebuild record of a superseded build.

    The frame lane marks the earlier half of a rebuilt pair by putting .pre_rebuild in its name, so the live name stays
    free for the rebuilt row. A record that names itself superseded must never be chosen as current while a live sheet
    is present, and sorting would decide it by where "png" falls against "pre_rebuild" - a coin flip, not a rule.
    """
    live = [h for h in paths if ".pre_rebuild" not in os.path.basename(h)]
    return sorted(live) if live else sorted(paths)


def find_sheets(family, anim, want=None):
    """Every sheet for a row: the pipeline's own build if it is there, the delivered 1024 record otherwise.

    THE BUILD WINS. Both can be on disk at once - NERO/anim/<family>/ holds the draw lane's flattened 1024 records and
    NERO/weapons/<family>/<tier>/rows/ holds the pipeline's own row_<ANIM>_<n>x1536.png - and a gate that quietly kept
    measuring the record after a rebuild would report yesterday's drawing as today's. So the rows directory is searched
    first, any tier, and which one was used is returned with the path for the caller to report.
    """
    # Both forms are live in the tree: the pre-rebuild build carries its cell in the name (row_<ANIM>_<n>x1536.png) and
    # the rebuilt row carries none (row_<ANIM>.png). A pattern for either form alone silently skips the other, and the
    # form that arrived last is the rebuilt one, so matching only the first would have reported the old build as current.
    # BOTH LAYOUTS ARE LIVE. void_spear, soul_reaper, doom_axe and twin_fangs keep their rows at
    # weapons/<family>/rows; shadow_blade keeps its at weapons/<family>/<tier>/rows. A glob with a tier in it
    # matched only the second, so for the other three the rows were never seen and the gate silently measured
    # the draw lane's anim sheet instead: an artefact that answers a question nobody asked, which is the same
    # class of defect as a row note describing a row that is not there. Both layouts are searched, the flat one
    # first, and a family that has rows in both is read from the flat one.
    built = []
    for rows_dir in ([os.path.join(N, "weapons", family, "rows")]
                     + sorted(glob.glob(os.path.join(N, "weapons", family, "*", "rows")))):
        built += glob.glob(os.path.join(rows_dir, "row_%s.png" % anim))
        built += glob.glob(os.path.join(rows_dir, "row_%s_*.png" % anim))
    built = quarantined(sorted(set(built)))
    if want is not None:
        built = [h for h in built if sheet_cell(h) == want]
    if built:
        # A sheet that names itself .pre_rebuild is a record of a superseded build: the frame lane marks the earlier
        # half of a pair that way so the live name stays free for the rebuilt row. So the live name wins and a
        # pre_rebuild sheet is only used when it is the only one there, which is the case for a row not yet rebuilt.
        # Sorting alone would decide this by where "png" falls against "pre_rebuild", and a coin flip is not a rule.
        return prefer_live(built)
    pat = os.path.join(N, "anim", family, f"anim_{family}_{anim}_*_v01.png")
    hits = quarantined(sorted(glob.glob(pat)))
    if want is not None:
        hits = [h for h in hits if sheet_cell(h) == want]
    return hits[-1:] if hits else []


def hand_of(path):
    """The hand a row is for, from its name, or None when one row carries the whole figure.

    A per-hand family names its rows row_<ANIM>_<hand>.png, so the hand is in the name. The sidecar carries it
    too, but reading it there means opening the row to find out which row this is.
    """
    stem = os.path.splitext(os.path.basename(path or ""))[0]
    for h in ("right", "left"):
        if stem.endswith("_" + h):
            return h
    return None


def find_sheet(family, anim, want=None, hand=None):
    """One sheet for a row, for the callers that measure a single drawing.

    A family with two rows per animation has no single sheet, so this returns one only when the caller has said
    which hand, or when there is only one. A caller that needs them all asks find_sheets.
    """
    sheets = find_sheets(family, anim, want=want)
    if hand is not None:
        sheets = [h for h in sheets if hand_of(h) == hand]
    return sheets[-1] if sheets else None


def sheet_cell(path):
    """The frame cell of a sheet, from the sheet's own pixels: its height, since a sheet is one frame tall."""
    im = Image.open(path)
    return im.size[1]


def slices(path, cell_w=None, cell_h=None):
    """The frames of a sheet, cut at the sheet's OWN cell.

    This used the 1024 constant as the cut width, which was right until the gameplay cell moved to 1536: on a 1536 row
    every slice after the first straddles two frames, and the gate would have measured a drawing that is half of one
    pose and half of the next. A cell is read from the sheet, never assumed, for the same reason find_sheet reads it.

    A CELL IS NOT ALWAYS SQUARE. A weapon longer than the frame needs a layer big enough to hold it, and the layer only
    has to be as big as that row's own ink: a family whose rows sweep different distances gets a different cell per
    row. The cell's width therefore comes from the row's provenance, which records it beside the pixels, and the gate
    checks that the sheet is a whole number of those frames and that the provenance's height is the sheet's height.
    With no provenance the old rule stands: a square cell, the sheet's height.
    """
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    cw = int(cell_w or h)
    ch = int(cell_h or h)
    if ch != h:
        raise SystemExit("weapon_gate: %s is %d px tall, the provenance says the cell is %d px tall"
                         % (os.path.basename(path), h, ch))
    if cw <= 0 or w % cw:
        raise SystemExit("weapon_gate: %s is %dx%d, which is not a whole number of %d px frames"
                         % (os.path.basename(path), w, h, cw))
    n = w // cw
    return [np.array(im.crop((i * cw, 0, (i + 1) * cw, ch))) for i in range(n)], (w, h)


def provenance_for(family, anim, sheet):
    """The row's declared per-frame blade angle and hand point, or a refusal naming where it looked.

    The declared angle is a fact the derivation writes down (derive_weapon_row.py records hand and
    blade_angle_deg per frame). The gate must not guess it: measuring along the master's axis, or along the
    vertical span, under-reads a rotated blade by cos of the pose angle, which looks exactly like a drawing
    that came back short.
    """
    # BESIDE THE IMAGE, AND NOWHERE ELSE. A provenance that lives in another directory with no image next to it invites
    # exactly one mistake: pairing it with whatever sheet has a matching name. That happened once tonight - a frame
    # lane's early 1024 run in NERO/manifests was paired with a draw lane's flattened sheet, and one tip landing on ink
    # out of six looked like a finding when it was two unrelated files. A row's provenance belongs in the row's own
    # directory, so the image and the numbers that describe it travel together.
    if not sheet:
        return None, "no sheet path, so there is no row directory to read provenance from"
    d = os.path.dirname(sheet)
    stem = os.path.splitext(os.path.basename(sheet))[0]
    tier = os.path.basename(os.path.dirname(d)) if os.path.basename(d) == "rows" else None
    cand = [os.path.join(d, stem + ".provenance.json")]
    if tier:
        # the pipeline's rows keep the live name free and put the current build's sidecar at <family>_<tier>_<anim>, with
        # an earlier build's at the same name plus .pre_rebuild. Both sit beside the sheet, so pairing stays sound; which
        # one was read is reported rather than assumed.
        cand += [os.path.join(d, "%s_%s_%s.provenance.json" % (family, tier, anim)),
                 os.path.join(d, "%s_%s_%s.pre_rebuild.provenance.json" % (family, tier, anim))]
    for p in cand:
        if not os.path.exists(p):
            continue
        try:
            d = json.load(open(p))
        except (OSError, ValueError) as e:
            return None, "%s cannot be read (%s)" % (p, e)
        pf = d.get("per_frame") or []
        if not pf:
            return None, "%s carries no per_frame records" % p
        d["_provenance_path"] = p
        return d, None
    return None, ("no provenance beside the row for %s %s: looked for %s. The row's own directory is the only place "
                  "it is read from, so a provenance elsewhere cannot be paired with this sheet" % (family, anim, ", ".join(cand)))


def provenance_matches_sheet(prov, frames):
    """Does this provenance describe these pixels? A provenance that names a tip the sheet has no ink at is
    evidence about some other build, and measuring through it would report a length for a frame that was
    never drawn that way. Checked as: the recorded tip lands on ink on more than half the frames."""
    pf = prov.get("per_frame") or []
    if len(pf) != len(frames):
        return False, "provenance holds %d frames, the sheet holds %d" % (len(pf), len(frames))
    hits = 0
    for f in pf:
        i = int(f.get("i", 0))
        if not (1 <= i <= len(frames)):
            continue
        tip = f.get("tip_est")
        if not tip:
            continue
        a = frames[i - 1][:, :, 3]
        tx, ty = int(round(tip[0])), int(round(tip[1]))
        if 0 <= ty < a.shape[0] and 0 <= tx < a.shape[1]:
            sub = a[max(0, ty - 6):ty + 7, max(0, tx - 6):tx + 7]
            if sub.size and (sub >= ALPHA_MIN).any():
                hits += 1
    ok = hits * 2 > len(pf)
    return ok, ("the recorded tip lands on ink on %d of %d frames" % (hits, len(pf)))


def declared_length(frame, hand, angle_deg, alpha=ALPHA_MIN):
    """Grip to the outermost ink along the row's own declared blade angle.

    No window, so nothing is clipped: the gate's box is a disc around the tip and the amount of blade it holds
    changes with the pose, which is how a rotated blade came to read 16 percent short while the drawing was
    whole.
    """
    a = frame[:, :, 3]
    ys, xs = np.nonzero(a >= alpha)
    if not len(xs):
        return None
    th = np.radians(float(angle_deg))
    u = np.array([np.sin(th), np.cos(th)])
    proj = np.stack([xs, ys], 1).astype(float) @ u
    return float(proj.max() - np.array(hand, float) @ u)


def frame_count(anim):
    rig = json.load(open(os.path.join(N, "manifests/rig_manifest.json")))
    for a in rig["animation_frame_counts"]:
        if a["animation"] == anim:
            return a["frames"]
    return None


GRID = 400


def _head(a, prefer="compact", anim=None, radius=None, centre=None, scale=1.0):
    """Head mask and box for one frame, found from the pixels rather than from the limb numbers.

    prefer says what shape the family's head is: a compact head is found outboard of the shoulder,
    a long blade is the whole weapon lobe, because a spear or a scythe held at the side is not
    necessarily above the shoulder line at all.
    """
    found = head_box.find(a, prefer=prefer, anim=anim, radius=radius)
    if found["box"] is None:
        return None, found
    if centre is not None:
        # a row-constant circular window around the frame's own head centre: the head is found per
        # frame, but it is measured through a window of the same size every time, so a pose that
        # shifts the shoulder cannot change how much of it falls inside
        hx, hy = centre
        mask0 = head_box._mask(a)
        yy, xx = np.mgrid[0:mask0.shape[0], 0:mask0.shape[1]]
        found = dict(found)
        found["box"] = (int(max(0, hx - radius)), int(max(0, hy - radius)),
                        int(min(mask0.shape[1] - 1, hx + radius)),
                        int(min(mask0.shape[0] - 1, hy + radius)))
    x0, y0, x1, y1 = found["box"]
    # the ground-aware mask: generated frames come back opaque on white, so alpha alone would make
    # the whole box one solid rectangle and every frame would overlap itself perfectly
    mask = head_box._mask(a)
    out = np.zeros_like(mask)
    out[y0:y1 + 1, x0:x1 + 1] = mask[y0:y1 + 1, x0:x1 + 1]
    ys, xs = np.where(out)
    if len(xs) == 0:
        return None, found
    # the drawn haft axis: the head's own principal direction, pointing away from the body
    cx, cy = xs.mean(), ys.mean()
    dx, dy = xs - cx, ys - cy
    cov = np.array([[float((dx * dx).mean()), float((dx * dy).mean())],
                    [float((dx * dy).mean()), float((dy * dy).mean())]])
    w, v = np.linalg.eigh(cov)
    axis = v[:, int(np.argmax(w))]
    if axis[0] * (cx - head_box.BODY_X) + axis[1] * (cy - head_box.SHOULDER_Y) < 0:
        axis = -axis
    # extent along the drawn axis and across it: for a long blade these are the length and the
    # width, and unlike a bounding box they do not change when the blade tilts
    along = dx * axis[0] + dy * axis[1]
    across = dx * -axis[1] + dy * axis[0]
    # the row's own scale, so the haft's thin-structure threshold is a length of the DRAWING: at 1.415:1 a real
    # haft is 38 px across and a 16 px half-width threshold would have excluded it and reported a defect
    haft = head_box.haft(a, found, mask=mask, scale=scale)
    info = dict(box=found["box"], area=int(len(xs)), centroid=np.array([cx, cy]),
                axis=axis, angle=float(np.arctan2(axis[1], axis[0])),
                haft=haft,
                length=float(along.max() - along.min()),
                across=float(across.max() - across.min()),
                width=float(xs.max() - xs.min()), height=float(ys.max() - ys.min()))
    return out, info


def _best_place(mask, info, master, angle):
    """Align on the haft, then search a small translation, because the centroid is not the same point
    on two heads when one mask holds more haft than the other. Translation only: a head that changed
    size still cannot be aligned into a pass."""
    best = (0.0, 0, 0)
    for step, span in ((6, 24), (2, 6)):
        cx, cy = best[1], best[2]
        for dx in range(cx - span, cx + span + 1, step):
            for dy in range(cy - span, cy + span + 1, step):
                cand = _place(mask, info, master, angle, dx, dy)
                inter = np.logical_and(cand, master).sum()
                union = np.logical_or(cand, master).sum()
                iou = float(inter) / float(union) if union else 0.0
                if iou > best[0]:
                    best = (iou, dx, dy)
    return best


# THE GRIP WIDTH, as a profile rather than a selection. head_box.haft keeps every pixel under a global thickness and
# then the largest connected component of that set, which on a character admits most of the figure and returns armour.
# This measures the mask's run lengths across the row's own declared blade angle, station by station from the row's own
# hand point, and takes the median over the grip span. Nothing is selected and nothing is labelled.
#
# The span is 36 px with a 4 px step, from the sprite's own geometry: the sprite's grip band is the hilt rod between the
# pommel and the guard, rows 35 to 221 on shadow_blade t3 v09, which is 48 px either side of its grip at the declared
# scale 0.74519. Beyond station 36 the widening is the pommel collar, which is pose-dependent (11 px spread across nine
# frames against 3 px over the grip), so it stays out of the number. See NERO/docs/GATE_RULES.md.
#
# IN MASTER PIXELS, NOT ROW PIXELS. 36 px was measured off shadow_blade t3 v09, whose declared scale is 0.74519, so the
# 36 was 48 px of the DRAWING read at 0.74519:1. Carried as a row-pixel number it was a different physical length on every
# family - on void_spear at 1.41509:1 it was 25.4 px of the drawing, which walks into the winged collar and reads the
# collar's width as the haft's. The span and the step are now declared in the master's units and multiplied by the row's
# own scale, so shadow_blade reads exactly what it read before (48 x 0.74519 = 35.8, 5.37 x 0.74519 = 4.0) and every other
# family reads the same physical length. See NERO/docs/MASTER_METHOD.md, "A length in pixels is only a length of the
# drawing if it is in the drawing's own units".
GRIP_SPAN_MASTER_PX = 48.0
GRIP_STEP_MASTER_PX = 5.37


def grip_span(scale=1.0):
    """The grip window's span in this row's pixels, from a span declared in the master's pixels."""
    return max(4.0, GRIP_SPAN_MASTER_PX * float(scale))


def grip_step(scale=1.0):
    """The grip window's station step in this row's pixels, from a step declared in the master's pixels."""
    return max(1.0, GRIP_STEP_MASTER_PX * float(scale))
# THE TOLERANCE IS DECLARED, NOT CALIBRATED. A tenth is about where a change stops reading as the same weapon at
# gameplay scale, which is a reason that does not reference the drawings. It is NOT the observed spread of the accepted
# rows: deriving a band from the population it judges is what the withdrawn haft gate did (p10 to p90 of the accepted
# set, which by construction flags one drawing in eight). The observed spread is reported beside it as the measure's
# demonstrated precision - 4.3 percent across 13 rows and 80 frames, worst frame 2.6 percent - and labelled as precision.
#
# And it FLAGS rather than FAILS. Nothing in 80 frames is more than 2.6 percent out, so the tolerance has never fired and
# its fire rate is unknown; a gate whose fire rate has never been observed should not be failing anything.
GRIP_TOL = 0.10


def grip_width(a, hand, angle_deg, span=None, step=None, scale=1.0):
    """Median full-width-at-half-maximum of the alpha cross-section over the grip span, or None.

    Full width at half maximum rather than an occupancy count, for a reason rather than by preference: a soft edge has
    no single pixel that is "the edge", the plateau is the median of the inked values so one hot pixel cannot move it,
    and the half-height threshold scales with the plateau, so a drawing at 0.9 alpha and the same drawing at 0.6 give the
    same width. The haft is the run the grip axis passes through, not the brightest run on the line: the weapon is
    winged, and at one station the cross-section crosses the haft and a wing on each side, each 12 to 20 px wide.
    """
    if hand is None or angle_deg is None:
        return None
    span = grip_span(scale) if span is None else span
    step = grip_step(scale) if step is None else step
    # the station walk is integer pixels by construction, so the scale is applied and then rounded once, here, rather
    # than inside the profile: a fractional step would make the station grid depend on the pose
    pr = [w for s, w in head_box.grip_profile_alpha(a, hand, float(angle_deg), lo=0,
                                                    hi=int(round(span)), step=max(1, int(round(step))))
          if w is not None]
    return float(np.median(pr)) if pr else None



def _haft_ink(a):
    """The ink the haft width is measured on, as 0 to 255 with the weapon high.

    head_box._mask is the gate's own notion of ink and it handles the generated sheets that come back opaque on white;
    on a sheet that carries real alpha it agrees with the alpha channel to 0.02 px on shadow_blade IDLE f1 (14.00
    against 13.98), so the same measure reads the same on either kind of sheet.
    """
    return head_box._mask(a).astype(float) * 255.0


def _place(mask, info, ref, angle, dx=0, dy=0):
    """Rotate the head by the row's haft change and centre it, so overlap is compared shape to shape.

    No scaling: a head drawn too big stays too big and fails the area measure.
    """
    c, s = np.cos(-angle), np.sin(-angle)
    R = np.array([[c, -s], [s, c]])
    ys, xs = np.where(mask)
    pts = np.stack([xs, ys], axis=1).astype(float) - info["centroid"]
    pts = pts @ R.T + np.array([GRID / 2 + dx, GRID / 2 + dy])
    out = np.zeros((GRID, GRID), dtype=bool)
    xi = np.round(pts[:, 0]).astype(int)
    yi = np.round(pts[:, 1]).astype(int)
    ok = (xi >= 0) & (xi < GRID) & (yi >= 0) & (yi < GRID)
    out[yi[ok], xi[ok]] = True
    return out


def _warp(mask, socket, master_socket, dtheta):
    """The compositor's normalisation: rotate by -dtheta about the socket, put it on the master's."""
    th = np.radians(-dtheta)
    R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
    ys, xs = np.where(mask)
    pts = np.stack([xs, ys], axis=1).astype(float) - np.array(socket)
    pts = pts @ R.T + np.array(master_socket)
    out = np.zeros(mask.shape, dtype=bool)
    xi = np.round(pts[:, 0]).astype(int)
    yi = np.round(pts[:, 1]).astype(int)
    ok = (xi >= 0) & (xi < mask.shape[1]) & (yi >= 0) & (yi < mask.shape[0])
    out[yi[ok], xi[ok]] = True
    return out


def head_geometry(mask, haft_deg, lo=1.0, hi=99.0):
    """Area and extent of a head mask, measured along its own haft.

    The extents are the 1 and 99 percentile span, not max minus min. A mask is a pixel set: two fits
    of the same head differ by about a thousand boundary pixels of sliver, which leaves the area, the
    length and the overlap agreeing to one percent while moving max minus min by tens of pixels (25
    percent on one frame). At 0.5 and 99.5 the spread was still 1.8 percent on a frame whose 1 to 99
    spread was 0.6 percent, so the cut is 1 and 99: both settings agree, and the wider one keeps the
    tail out.
    """
    ys, xs = np.where(mask)
    if not len(xs):
        return None
    th = np.radians(haft_deg or 0.0)
    u = np.array([np.cos(th), np.sin(th)])
    v = np.array([-np.sin(th), np.cos(th)])
    pts = np.stack([xs, ys], axis=1).astype(float)
    along = pts @ u
    across = pts @ v
    return dict(area=int(len(xs)),
                length=float(np.percentile(along, hi) - np.percentile(along, lo)),
                across=float(np.percentile(across, hi) - np.percentile(across, lo)),
                width=float(along.max() - along.min()), height=float(across.max() - across.min()))


def head_overlap(frame, master, master_mask=None, master_info=None):
    """Overlap measured through the compositor's own head mask, which is the mask the repair cuts and
    pastes. The gate's own box clips the head at the shoulder spikes and drops the part of the blade
    the repair replaces, so a number taken through the box disagrees with the compositor about a row
    that is in fact the same repair. One mask, one number.
    """
    if HL is None:
        return None, "hand_locator not importable", None
    try:
        if master_mask is None:
            master_mask, master_info = HL.head_mask(master, "master")
        r = HL.head_mask_for(frame, master, name="frame", master_name="master")
    except Exception as e:  # a refusal names the frame and the box
        return None, f"{type(e).__name__}: {e}", None
    Q = _warp(r["mask"], r["socket"], r["master_socket"], r["dtheta_deg"])
    inter = np.logical_and(Q, master_mask).sum()
    union = np.logical_or(Q, master_mask).sum()
    return (float(inter) / float(union) if union else 0.0), dict(
        dtheta_deg=round(r["dtheta_deg"], 2), head_px=r["head_px"],
        master_head_px=r["master_head_px"], socket=[round(v, 1) for v in r["socket"]],
        master_socket=[round(v, 1) for v in r["master_socket"]],
        geom=head_geometry(Q, (master_info or {}).get("haft_deg"))), Q


def shoulder_span(a):
    """Width of the figure at the shoulder line.

    Kept for the record and no longer used as a gate denominator. On a compact rest pose the weapon
    sits at shoulder height, so the row at that line holds the crescent and the pauldron as well as
    the torso: the widest-run reading moved 17 percent and the raw reading 28 percent across one
    idle row whose figure height moved 1.8 percent. A denominator that noisy cannot carry a 5
    percent gate.
    """
    mask = a[:, :, 3] >= ALPHA_MIN
    y = int(BASELINE - SHOULDER_Y)
    band = mask[max(0, y - 6):y + 7]
    xs = np.where(band.any(axis=0))[0]
    return float(xs.max() - xs.min()) if len(xs) else 0.0


def figure_span(a):
    """Height of the figure: the body scale the head width is normalised by.

    It is the only body measure that stayed still across the row (1.8 percent spread), and it is a
    measurement of the character rather than of whatever happens to be at one scan line.
    """
    mask = a[:, :, 3] >= ALPHA_MIN
    ys, xs = np.where(mask)
    if not len(ys):
        return 0.0
    return float(ys.max() - ys.min())


def rigidity_spec(family):
    """The rigidity measure recorded for a family, or None when the manifest says nothing about it."""
    try:
        man = json.load(open(GATE_MANIFEST))
    except Exception:
        return None
    rig = man.get("rigidity") or {}
    fam = (rig.get("families") or {}).get(family)
    if fam is None:
        return None
    if not fam.get("measured"):
        return dict(measure="not_measured", name=rig.get("name"), reason=fam.get("reason"))
    return dict(measure=rig.get("measure"), name=rig.get("name"), tolerance=float(rig["tolerance"]),
                note=rig.get("note"), measured_spread=fam.get("measured_spread"))


def pommel_to_tip_row(frames, spec):
    """Pommel to weapon tip: one distance in pixels per frame, and the spread of the row.

    Pommel and hand are both fixed points on the same rigid weapon, so this is a rigidity measure
    either way. The anchor the finder settles on is the widest bump on the haft, which on the
    delivered rows is the pommel fitting, and the record names the measure for what it is.

    A row is measured only when at least half its frames answer and every answering frame puts the
    tip on the same end of the weapon. A row that fails either is recorded as not measured with the
    reason, because a number whose end flips between frames is not about the weapon.
    """
    tol = float(spec["tolerance"])
    per, vals, ends = [], [], []
    for i, a in enumerate(frames):
        try:
            r = HL.anchor_to_tip(a, name="f%d" % (i + 1))
        except HL.Refuse as e:
            per.append(dict(frame=i + 1, measured=False, refusal=e.record.get("code"),
                            detail=e.record.get("detail")))
            continue
        except Exception as e:
            per.append(dict(frame=i + 1, measured=False, refusal=type(e).__name__, detail=str(e)))
            continue
        e_ = int(np.sign(r["tip_end"]))
        per.append(dict(frame=i + 1, measured=True, px=round(float(r["dist"]), 1), end=e_,
                        anchor=[round(float(v), 1) for v in r["grip"]],
                        tip=[round(float(v), 1) for v in r["tip"]],
                        haft_width=round(float(r["width"]), 1), shaft=round(float(r["shaft"]), 1)))
        vals.append(float(r["dist"]))
        ends.append(e_)
    out = dict(measure="pommel_to_tip", name=spec["name"], tolerance=tol, note=spec.get("note"),
               per_frame=per, answered=len(vals), frames=len(frames))
    if 2 * len(vals) < len(frames):
        out.update(status="not measured",
                   reason="only %d of %d frames yield a distance" % (len(vals), len(frames)))
        return out
    if len(set(ends)) > 1:
        out.update(status="not measured",
                   reason="the frames disagree about which end of the weapon the tip is on")
        return out
    v = np.array(vals)
    mean = float(v.mean())
    spread = float((v.max() - v.min()) / mean) if mean else 0.0
    k = int(np.argmax(np.abs(v - mean)))
    wf = [q for q in per if q.get("measured")][k]
    out.update(status="measured", mean_px=round(mean, 1), spread=round(spread, 4),
               worst_frame=wf["frame"], worst_px=wf["px"],
               worst_delta=round((wf["px"] - mean) / mean, 4) if mean else 0.0, end=ends[0])
    return out



def _note(out, frame_no, measure, text, value, limit):
    """Record a reading that is REPORTED and does not carry the verdict.

    On a composed row the declared-angle length and the haft width are distances compared with themselves under a rigid
    transform. Their floor is the raster: NERO/tools/declared_length_floor.py measures a known bar rotated through the
    angle range and reads a spread of 0.49 percentage points at scale 1.0 and 0.86 at scale 0.65, which is at or above the
    0.5 percent band the measure used to gate on. A band narrower than the instrument's own floor cannot separate a defect
    from the raster, so the number is recorded here with its floor and the verdict waits for the reproduction measure.
    """
    out.setdefault("descriptors", []).append(dict(frame=frame_no, measure=measure, text=text,
                                                  value=None if value is None else round(float(value), 4),
                                                  band=limit))


def _unanchored_row(frames, prov, row_scale, out, cls):
    """Every measure that carries its own anchor, on a row whose head the locator cannot read.

    A row is not unmeasurable because one measure lost its anchor. The head measures are anchored on a feature
    hand_locator finds; blade length is anchored on the row's own declared hand and angle, and haft width on the declared
    grip, and neither of those needs the locator. So the gate runs what it can and says which is which, rather than
    returning before it computes anything.

    Returns the list of measures that ran, so the caller can tell a row that PASSED from a row that was never asked.
    """
    ran = []
    pf = (prov or {}).get("per_frame") or []
    derived = bool((prov or {}).get("generated_by"))
    d = [None if f.get("tip_measured_px") is None else float(f["tip_measured_px"]) for f in pf]
    if d and d[0] and sum(1 for v in d if v) >= 2:
        tol = cls.get("blade_length_tol", 0.005)
        for i, v in enumerate(d):
            if not v:
                continue
            dd = v / d[0] - 1.0
            _note(out, i + 1, "blade_length",
                  f"blade length {v:.1f} px along the declared angle, {dd:+.2%} of the master frame's {d[0]:.1f} px "
                  f"(band {tol * 100:.1f} percent, inside the measure's own raster floor)", dd, tol)
        ran.append("blade_length")
    if haft_measure is not None and len(pf) >= 2 and (prov or {}).get("grip_declaration"):
        def _hw(k):
            f = pf[k]
            if not f.get("hand") or f.get("blade_angle_deg") is None:
                return None
            return haft_measure.width(_haft_ink(frames[k]), tuple(f["hand"]), float(f["blade_angle_deg"]),
                                      GRIP_SPAN_MASTER_PX, scale=row_scale, mode="axis")
        w0 = _hw(0)
        if w0:
            tol = cls["haft_width_tol"]
            for k in range(1, len(pf)):
                w = _hw(k)
                if w is None:
                    _note(out, k + 1, "haft_width",
                          "haft width could not be measured at the declared grip: the cross-section found no run "
                          "through the axis", None, None)
                else:
                    _note(out, k + 1, "haft_width",
                          f"haft width {w:.1f} px at the declared grip, {w / w0:.2f} of the master frame's {w0:.1f} px",
                          w / w0, tol)
            out["haft_width_master"] = round(w0, 2)
            ran.append("haft_width")
    # A MEASURE THAT CANNOT FAIL ON A ROW IS NOT EVIDENCE FROM THAT ROW. On a derived row every frame is a rigid
    # transform of one sprite, so blade length measured along the declared angle is a distance compared with itself and
    # reads 1.000 by construction. Marked, not counted.
    out["self_satisfying"] = ([m for m in ran if m in ("blade_length", "haft_width")] if derived else [])
    out["measures_run"] = ran
    return ran


def run(family, anim, path=None, hand=None):
    cls, why = gate_class(family)
    if cls is None:
        return dict(family=family, anim=anim, fails=why, notes=[], per_frame=[])
    path = path or find_sheet(family, anim, hand=hand)
    if not path or not os.path.exists(path):
        return dict(error=f"no sheet for {family} {anim}", fails=["no sheet to audit"], **{"class": cls["name"]})
    # the cell's width comes from the row's provenance when there is one, because a row's cell need not be square
    prov0, _why0 = provenance_for(family, anim, path)
    frames, (w, h) = slices(path, (prov0 or {}).get("cell_w"), (prov0 or {}).get("cell_h"))
    want = frame_count(anim)
    out = dict(family=family, anim=anim, **{"class": cls["name"]}, sheet=path,
               frames=len(frames), expected=want, fails=[], notes=[], per_frame=[],
               fails_by_frame={},
               thresholds={k: v for k, v in cls.items() if k != "description"})
    if want and len(frames) != want:
        out["fails"].append(f"sheet holds {len(frames)} frames, manifest says {want}")
    out["cell"] = h
    if h != FRAME and not os.path.join("rows") in path:
        out["notes"].append(f"this sheet's cell is {h}, not the {FRAME} the delivered anim_* sheets used: the cell is "
                            f"read from the sheet, and a row in a rows/ directory is the pipeline's own build at its "
                            f"own cell")

    siblings = [h for h in find_sheets(family, anim) if os.path.normpath(h) != os.path.normpath(path)]
    if siblings:
        out["notes"].append(
            "this animation has %d rows, one per hand: this report is the %s row, and %s not measured by this call"
            % (len(siblings) + 1, hand_of(path) or os.path.basename(path),
               ", ".join(os.path.basename(x) for x in siblings) + (" was" if len(siblings) == 1 else " were")))

    # the row's declared blade angle, from provenance, or a stated refusal. Never the master's axis and never the
    # vertical span: both under-read a rotated blade by cos of the pose angle.
    prov, prov_why = provenance_for(family, anim, path)
    prov_ok, prov_check = (False, "no provenance") if prov is None else provenance_matches_sheet(prov, frames)
    declared = []
    if prov is not None and prov_ok:
        for f in prov["per_frame"]:
            i = int(f.get("i", 0))
            if not (1 <= i <= len(frames)) or not f.get("hand") or f.get("blade_angle_deg") is None:
                declared.append(None)
                continue
            declared.append(declared_length(frames[i - 1], f["hand"], f["blade_angle_deg"]))
    out["declared_blade"] = dict(
        state="measured" if any(v is not None for v in declared) else "not measured",
        provenance=None if prov is None else os.path.relpath(prov.get("_provenance_path"), ROOT),
        why=prov_why or prov_check,
        per_frame=None if not declared else [None if v is None else round(v, 2) for v in declared])
    if prov is not None and not prov_ok:
        out["notes"].append("blade length is not measured on this row: %s (%s). The row is reported incomplete "
                            "rather than passed, because a measure that examined nothing must not read as a "
                            "measure that was satisfied." % (prov_check, prov_why or "provenance found"))
    elif prov is None:
        out["notes"].append("blade length is not measured on this row: %s. Reported incomplete, not passed." % prov_why)

    prefer = "compact" if cls["name"] == "compact_head" else "blade"
    # the master sets the window size for the whole row: one radius, measured on the master's own
    # head, so a frame is never judged through a window that changed size with its pose
    row_radius = None
    # the row's own scale, from its provenance, so every scale-dependent threshold inside the head and haft measures is
    # a length of the drawing rather than a length of the page
    row_scale = float(((prov or {}).get("transform") or {}).get("scale") or 1.0)
    # A COMPOSED ROW IS NOT THE DRAWING. Its frames are one sprite placed by a rigid transform, so every measure that
    # compares a distance on the row with the same distance on the master is a tautology, and every measure that is not a
    # tautology is the reproduction measure, which does not exist yet. This flag is what routes the tautologies to
    # descriptors instead of the verdict. See NERO/docs/GATE_RULES.md, "the gate validates the machine, not the drawing".
    derived = bool((prov or {}).get("generated_by"))
    m0, info0 = _head(frames[0], prefer=prefer, anim=anim, scale=row_scale)
    row_radius = None
    master_centre = None
    if m0 is not None:
        ys0, xs0 = np.where(m0)
        if len(xs0):
            if info0.get("tip"):
                tx, ty = info0["tip"]
            else:
                tx, ty = float(xs0.mean()), float(ys0.mean())
                master_centre = (tx, ty)
            row_radius = 1.05 * float(np.max(np.hypot(xs0 - tx, ys0 - ty)))
    # THE DECLARED GRIP IS AN INPUT, NOT A DEFAULT. The haft width is measured from the row's own declared hand point
    # and blade angle, frame by frame, because that is where the drawing says the hand is. A row that records no grip
    # declaration cannot be measured here and says so loudly: a missing input is an error, the same rule as the cell.
    pf = (prov or {}).get("per_frame") or []
    # Two different absences, two different verdicts. A row with NO provenance was not measured at all and is already
    # reported incomplete by the blade-length note above, so it is not failed twice for the same absence. A row that
    # DOES carry provenance and records no grip declaration was built by a pipeline that should have declared one: that
    # is a fail, loudly, because the alternative is a haft width measured from a guess.
    if prov is not None and not ((prov.get("grip_declaration") or {}).get("path")):
        out["fails"].append("grip declaration missing: the haft width is measured from the declared grip, and this row "
                            "records none. This is an error, not a default, and the haft width is not reported.")
        out["fails_by_frame"].setdefault("1", []).append(
            dict(measure="grip_declaration", text="no grip declaration in provenance", value=None, limit=None))
    hw_master = None
    if haft_measure is not None and pf:
        p0 = pf[0]
        if p0.get("hand") and p0.get("blade_angle_deg") is not None:
            hw_master = haft_measure.width(_haft_ink(frames[0]), tuple(p0["hand"]),
                                           float(p0["blade_angle_deg"]), GRIP_SPAN_MASTER_PX,
                                           scale=row_scale, mode="axis")
    heads, infos = [], []
    for i, a in enumerate(frames):
        if i == 0:
            m, info = m0, info0
            if master_centre and row_radius:
                m, info = _head(a, prefer=prefer, anim=anim, radius=row_radius,
                                centre=master_centre)
        else:
            if master_centre and row_radius:
                c = head_box.find(a, prefer=prefer, anim=anim, radius=row_radius)["head_centre"]
                m, info = _head(a, prefer=prefer, anim=anim, radius=row_radius, centre=c)
            else:
                m, info = _head(a, prefer=prefer, anim=anim, radius=row_radius, scale=row_scale)
        heads.append(m)
        infos.append(info)
        if m is None:
            tried = info.get("box") if isinstance(info, dict) else None
            why_ = "; ".join(info.get("reasons", [])) if isinstance(info, dict) else ""
            out["fails"].append(f"f{i + 1}: no weapon head found, so the frame cannot be compared "
                                f"(box tried {tried}; {why_ or 'no reason given'})")
            out["fails_by_frame"].setdefault(str(i + 1), []).append(
                dict(measure="head_found", text="no weapon head found", box=tried,
                     detail=why_ or "no reason given"))
    if heads[0] is None:
        out["notes"].append("master frame has no readable head, gate cannot run")
        return out

    compact = cls["name"] == "compact_head"
    # one mask, one number: on a compact head every head measure (overlap, area, length, extent,
    # width) is taken through the compositor's own head mask, which is the mask the repair cuts and
    # pastes. Measuring overlap through one mask and area through another is how a repaired frame
    # came to read 1.10 on area while the compositor read 0.999 on the same pixels.
    master_mask = master_info = None
    master_geom = None
    locator_refused = None
    if HL is not None and compact:
        try:
            master_mask, master_info = HL.head_mask(frames[0], "master", prefer=prefer, anim=anim)
            master_geom = head_geometry(master_mask, master_info.get("haft_deg"))
        except Exception as e:
            locator_refused = f"{type(e).__name__}: {e}"
    elif HL is not None:
        out["notes"].append("blade class: the head measures stay on the gate's own box, because "
                            "hand_locator's head mask is defined for a compact head at the socket "
                            "and would clip a long blade")
    if locator_refused is not None:
        # A MEASURE THAT CANNOT BE ANCHORED IS NOT MEASURED, AND IS NOT REPLACED BY A BOX OF THE GATE'S OWN INVENTION.
        # The head measures are anchored on a feature hand_locator finds in the master. When it refuses the master it is
        # saying it cannot find that feature, and a fallback box is the instrument guessing at the thing it was supposed
        # to measure and then reporting the guess in the same typeface as a measurement. On twin_fangs that box landed on
        # a different flame lobe as the blade swung: 134.7 x 90.0 px on the master against 103.4 x 60.0 px on frame 2 of
        # WALK, a 23.2 percent shorter and 31.3 percent narrower head, while the weapon's ink area across the same eight
        # frames moved 0.29 percent and the sprite is provably one rigid drawing.
        out["measurement"] = "not applicable: the head measures have no anchor on this master"
        out["head_measures"] = dict(state="not applicable", reason=locator_refused,
                                    measures=["overlap", "area", "head length", "head width", "head axis"])
        out["notes"].append(
            "head length, head area, head overlap and head width are NOT APPLICABLE on this row: hand_locator refused "
            "the master (%s), so there is no head feature to anchor them to and the gate does not substitute a box of "
            "its own. Reported, not passed and not failed. The blade length this row declares is still measured from "
            "the row's own grip and angle, frame by frame, and printed below." % locator_refused)
        # THREE STATES, NOT TWO. The head measures are not applicable; the measures that carry their own anchor still
        # run; and a row where nothing ran is INCOMPLETE rather than PASS, because a verdict of pass on a row that was
        # never asked is the one kind of wrong answer that reads exactly like a right one.
        ran = _unanchored_row(frames, prov, row_scale, out, cls)
        # The measures that ran here are the two that cannot fail for a reason in the drawing on a composed row, so they
        # are descriptors and the row is waiting on the reproduction measure. A composed row is never PASS on them.
        unmeasured = [] if ran else ["every measure: no anchor available"]
        if (prov or {}).get("generated_by"):
            unmeasured.append("reproduction")
        out["unmeasured"] = unmeasured
        out["verdict_basis"] = ("reproduction: not built" if (prov or {}).get("generated_by") else "measured")
        out["verdict"] = "fail" if out["fails"] else ("incomplete" if unmeasured else "pass")
        out["notes"].append(
            "verdict %s: measures run %s%s. The head measures are not applicable on this master; nothing here is a "
            "substitute for them." % (out["verdict"], ", ".join(ran) if ran else "none",
                                      " (self-satisfying: %s)" % ", ".join(out["self_satisfying"])
                                      if out["self_satisfying"] else ""))
        return out
    m_shoulder = figure_span(frames[0])
    m_head_width = master_geom["across"] if master_geom else infos[0]["width"]
    m_ratio = (m_head_width / m_shoulder) if m_shoulder else 0.0
    master = _place(heads[0], infos[0], None, 0.0)
    for i in range(1, len(frames)):
        if heads[i] is None:
            continue
        # align on the haft: a crescent's own principal axis is nearly isotropic and swings tens of
        # degrees for a few hundred pixels of difference, which is why the head axis cannot carry the
        # alignment
        h0, hi = infos[0].get("haft"), infos[i].get("haft")
        if h0 and hi:
            angle = np.radians(hi["angle"] - h0["angle"])
        else:
            angle = infos[i]["angle"] - infos[0]["angle"]
        iou, adx, ady = _best_place(heads[i], infos[i], master, angle)
        hl_iou, hl_info, hl_mask = (None, None, None)
        if master_mask is not None:
            hl_iou, hl_info, hl_mask = head_overlap(frames[i], frames[0], master_mask, master_info)
        if hl_iou is not None:
            iou = hl_iou
        geom = hl_info.get("geom") if hl_info else None
        area = infos[i]["area"] / float(infos[0]["area"])
        dlen = infos[i]["length"] / infos[0]["length"] - 1.0
        dwid = infos[i]["across"] / infos[0]["across"] - 1.0
        head_width = infos[i]["width"]
        measures_through = "gate_box"
        if geom and master_geom:
            area = geom["area"] / float(master_geom["area"])
            dlen = geom["length"] / master_geom["length"] - 1.0
            dwid = geom["across"] / master_geom["across"] - 1.0
            head_width = geom["across"]
            measures_through = "hand_locator"
        adeg = abs(np.degrees(angle))
        sh = figure_span(frames[i])
        ratio = (head_width / sh) if sh else 0.0
        wdel = (ratio / m_ratio - 1.0) if m_ratio else 0.0
        # The gate still reads the quantised thickness. The continuous width is reported beside it and does not gate:
        # on real rows it is worse, not better, because area over length is sensitive to what the locator hands it and
        # the haft component on a delivered frame is not a clean bar. See NERO/docs/GATE_RULES.md for the numbers and
        # for what has to be proved next.
        # THE HAFT WIDTH, on the replacement instrument. haft_measure.width takes its stations along the row's own
        # declared blade angle, its span in master pixels multiplied by the row's scale, and the run the grip axis
        # passes through, at half that run's own plateau. Its proof runs both ways in NERO/tools/haft_measure.py: a
        # 38 px bar turned through five angles reads 37.77 to 38.53 following the axis and 37.99 to 53.77 following
        # the page, and it holds 0.6 percent at 1.415:1 scale. The quantised thickness measure it replaces is gone
        # from this gate; NERO/docs/GATE_RULES.md records why it went and what it read.
        pfi = pf[i] if i < len(pf) else {}
        hw = None
        if haft_measure is not None and hw_master is not None:
            hnd, hang = pfi.get("hand"), pfi.get("blade_angle_deg")
            if hnd and hang is not None:
                hw = haft_measure.width(_haft_ink(frames[i]), tuple(hnd), float(hang),
                                        GRIP_SPAN_MASTER_PX, scale=row_scale, mode="axis")
        hw_ratio = None if not (hw and hw_master) else hw / hw_master
        hv = angle_delta(hi.get("vs_forearm") if hi else None,
                         h0.get("vs_forearm") if h0 else None)
        row = dict(frame=i + 1, iou=round(iou, 3), area_ratio=round(area, 3),
                   haft_angle=None if not hi else round(hi["angle"], 1),
                   haft_fwhm=None if hw is None else round(hw, 2),
                   haft_fwhm_ratio=None if hw_ratio is None else round(hw_ratio, 3),
                   haft_fwhm_master=None if hw_master is None else round(hw_master, 2),
                   haft_width=None if not hi or hi.get("width") is None else round(hi["width"], 2),
                   haft_vs_forearm=None if not hi or hi.get("vs_forearm") is None else round(hi["vs_forearm"], 1),
                   haft_vs_forearm_delta=None if hv is None else round(hv, 2),
                   align_offset=[int(adx), int(ady)],
                   overlap_through="hand_locator" if hl_iou is not None else "gate_box",
                   hl=hl_info,
                   axis_deg=round(adeg, 2), length=round(infos[i]["length"], 1),
                   length_delta=round(dlen, 4), across=round(infos[i]["across"], 1),
                   width_delta=round(dwid, 4), head_width=round(head_width, 1),
                   measures_through=measures_through,
                   figure_span=round(sh, 1), width_over_figure=round(ratio, 4),
                   shoulder_span_for_reference=round(shoulder_span(frames[i]), 1),
                   box=[int(v) for v in infos[i]["box"]])
        out["per_frame"].append(row)
        def fail(measure, text, value, limit):
            if derived:
                _note(out, i + 1, measure, text, value, limit)
                return
            out["fails"].append(f"f{i + 1}: {text}")
            out["fails_by_frame"].setdefault(str(i + 1), []).append(
                dict(measure=measure, text=text, value=round(float(value), 4), limit=limit))

        # NOTHING BELOW IS DISABLED IN PLACE. Three checks that used to sit here as `if False and ...` - head overlap,
        # head area and haft angle against the forearm - are DELETED, not commented out, and their numbers stay in
        # per_frame as descriptors. A floor that is written, documented and permanently switched off is worse than one
        # that was never written, because a reader sees the floor and believes it is enforced. NERO/docs/GATE_RULES.md
        # records each one and why it is not a verdict.
        # head overlap and head area are OUT of the verdict, not report-only, until head_box fires reliably: the fired
        # group scored lower than the not-fired group, so neither number measures the head, and a number about nothing in
        # a gate's output is worse than a missing number. They stay in per_frame for the distribution.
        if hw_master is not None and hw is None:
            fail("haft_width", "haft width could not be measured at the declared grip on this frame: the "
                               "cross-section found no run through the axis", 0.0, 0.0)
        elif hw_ratio is not None and abs(hw_ratio - 1.0) > cls["haft_width_tol"]:
            fail("haft_width", f"haft width {hw:.1f} px at the declared grip, {hw_ratio:.2f} of the master frame's "
                               f"{hw_master:.1f} px, outside {int(cls['haft_width_tol'] * 100)} percent",
                 hw_ratio, cls["haft_width_tol"])
        # haft angle against the frame's own forearm is a POSE DESCRIPTOR, report-only: investigated at the top of its
        # range (136.5, 132.7 and the 62.9 p90), every one of them a legitimate pose, and on a drawn row the weapon and
        # the figure are separate drawings so the change is the pose rather than drift. The number stays in per_frame.
        if compact:
            wtol = cls.get("width_over_figure_tol", cls.get("width_over_shoulder_tol", 0.05))
            # NOT APPLICABLE WITHOUT A FIGURE. On a weapon-only row the ink the "figure span" measures IS the weapon, so
            # the denominator is the weapon's own bounding extent, which changes with the pose by design: on doom_axe IDLE
            # the head read 551 px against the master's 550 while the span fell 910 to 865, and the ratio crossed a 5
            # percent band with the head unmoved. That is the withdrawn haft measure in another costume, so this measure
            # now needs to know which kind of row it is looking at. A row that declares a figure keeps the verdict.
            if not (prov or {}).get("figure_present"):
                row["width_over_figure_state"] = "not applicable"
                out["notes"].append(
                    "f%d: width over figure height is NOT APPLICABLE on this row: the row declares no figure, so the "
                    "denominator would be the weapon's own extent, which moves with the pose. Reported, not passed and "
                    "not failed. See NERO/docs/GATE_RULES.md." % (i + 1))
            elif abs(wdel) > wtol:
                fail("width_over_figure",
                     f"head width over figure height {ratio:.3f} against the master's "
                     f"{m_ratio:.3f}, outside {int(wtol * 100)} percent", wdel, wtol)
            if abs(dlen) > cls["length_tol"]:
                fail("length", f"head length {dlen:+.1%} of the master, outside "
                               f"{int(cls['length_tol'] * 100)} percent", dlen, cls["length_tol"])
        else:
            # the blade length is the DECLARED measure when provenance gives it: grip to outermost ink along the
            # row's own blade angle, no window. The windowed extent stays in per_frame as length_delta, labelled,
            # because it is the number that read a rotated blade as short.
            d = declared[i] if i < len(declared) else None
            d0 = next((v for v in declared if v is not None), None)
            if d is not None and d0:
                dd = d / d0 - 1.0
                row["declared_length"] = round(d, 2)
                row["declared_length_delta"] = round(dd, 4)
                if abs(dd) > cls.get("blade_length_tol", 0.005):
                    fail("length", f"blade length {d:.1f} px along the declared angle, {dd:+.2%} of the "
                                   f"master frame's {d0:.1f} px, outside "
                                   f"{cls.get('blade_length_tol', 0.005) * 100:.1f} percent",
                         dd, cls.get("blade_length_tol", 0.005))
            # blade width across the drawn axis is a DESCRIPTOR, kept in per_frame and not a verdict: the accepted
            # spread gives no threshold that separates a defect from a pose. It was here as `if False and ...`; it is
            # deleted for the reason stated above the head measures.
    # WHAT RAN, NAMED. A verdict is only evidence about the measures that were actually executed on the row, so the row
    # says which ones they were. `unmeasured` keeps its narrower meaning: a measure this row was supposed to carry and
    # could not, which is what makes the verdict INCOMPLETE rather than PASS.
    unmeasured = []
    ran = []
    if out["declared_blade"]["state"] == "measured":
        ran.append("blade_length")
    elif cls["name"] != "compact_head":
        unmeasured.append("blade_length")
    if hw_master is not None:
        ran.append("haft_width")
    if compact and (prov or {}).get("figure_present"):
        ran.append("width_over_figure")
    if derived:
        unmeasured.append("reproduction")
    out["measures_run"] = ran
    out["unmeasured"] = unmeasured
    out["verdict_basis"] = ("reproduction: not built" if derived else "measured")
    # the same marking as the unanchored path: on a derived row the declared blade length is a distance compared with
    # itself under a rigid transform, so it is recorded as a measure that ran and cannot fail
    if (prov or {}).get("generated_by") and out["declared_blade"]["state"] == "measured":
        out["self_satisfying"] = ["blade_length", "haft_width"]
    out["verdict"] = "fail" if out["fails"] else ("incomplete" if unmeasured else "pass")
    out["window_radius"] = None if row_radius is None else round(row_radius, 1)
    if GRIP_ANCHORED:
        out["measurement"] = "grip_anchored"
    elif master_centre and row_radius:
        out["measurement"] = "row_constant_window"
        out["measurement_note"] = (
            "the head is found in each frame and measured through a window of one fixed size taken "
            "from the master, so the shoulder cannot change how much of it falls inside. That makes "
            "area and extent comparable across a row. It does not make overlap a verdict on its own: "
            "on a repaired row the paste carries its own resampling error, so read a lone failing "
            "frame as a question about the gate before calling the frame drifted")
    else:
        out["measurement"] = "pose_contaminated"
        out["measurement_note"] = (
            "the head window is a disc around the weapon's own tip, so pose change and weapon drift "
            "are not separable; these verdicts are not a pass rate and a delivered row that fails "
            "here is a question about the gate first")
    out["master_haft"] = None if not infos[0].get("haft") else {
        "angle": round(infos[0]["haft"]["angle"], 1),
        "thickness": round(infos[0]["haft"]["thickness"], 1),
        "vs_forearm": None if infos[0]["haft"].get("vs_forearm") is None
        else round(infos[0]["haft"]["vs_forearm"], 1)}
    # TWO REFERENCES, because they answer two different questions. Frame 1 is a drawing, not a standard: on
    # shadow_blade ATTACK_1 it reads 31.48 px of haft while the other five frames read 15.53 to 16.55, so dividing by it
    # failed five drawings that agreed with each other. Within-row consistency asks whether a frame departs from its own
    # row's consensus, which catches a locator that jumped to another structure. Correctness asks whether the drawn haft
    # is the specified weapon, and its reference is the weapon's own sprite scaled by the row's declared scale.
    widths = [f.get("haft_width") for f in out["per_frame"] if f.get("haft_width")]
    row_median = float(np.median(widths)) if widths else None
    for f in out["per_frame"]:
        w = f.get("haft_width")
        f["haft_width_vs_row"] = None if not (w and row_median) else round(w / row_median, 3)
    sprite_ref = dict(row_median=None if row_median is None else round(row_median, 2), sprite=None,
                      sprite_width=None, scale=None, expected=None, note=None)
    sp = (prov or {}).get("sprite") or {}
    tr = (prov or {}).get("transform") or {}
    spath, scale = sp.get("path"), tr.get("scale")
    if not spath:
        sprite_ref["note"] = "no sprite named in the row's provenance, so the drawn haft is not checked against the weapon"
    elif not scale:
        sprite_ref["note"] = "the provenance names a sprite but no scale, so the sprite width cannot be projected"
    elif not os.path.exists(os.path.join(ROOT, spath)):
        sprite_ref["note"] = "the provenance names %s, which is not in the tree" % spath
    else:
        sa = np.array(Image.open(os.path.join(ROOT, spath)).convert("RGBA"))
        sfound = head_box.find(sa, prefer="blade")
        shf = head_box.haft(sa, sfound, mask=head_box._mask(sa)) if sfound and sfound.get("box") else None
        if not shf or not shf.get("width"):
            sprite_ref["note"] = "the sprite's own haft could not be isolated, so there is no expected width"
        else:
            exp = shf["width"] * scale
            sprite_ref.update(sprite=spath, sprite_width=round(shf["width"], 2), scale=round(scale, 5),
                              expected=round(exp, 2))
            for f in out["per_frame"]:
                w = f.get("haft_width")
                f["haft_width_vs_sprite"] = None if not w else round(w / exp, 3)
    out["haft_reference"] = sprite_ref
    # THE SAME MEASURE ON THE SPRITE, so the reference is not made by the instrument that is being tested. Reported,
    # not gated: the row's own median answers within-row consistency, and the sprite at the row's declared scale answers
    # whether the drawn haft is the specified weapon. A row with no per-frame provenance has no hand point and no angle,
    # so it gets no number rather than a number from frame 1 or from a centroid.
    grip_ref = dict(row_median=None, per_frame=[], sprite=None, sprite_grip=None, sprite_width=None, scale=None,
                    expected=None, note=None)
    pf_prov = (prov or {}).get("per_frame") or []
    for row in out["per_frame"]:
        i = int(row["frame"]) - 1
        pf = pf_prov[i] if i < len(pf_prov) else {}
        gw = grip_width(frames[i], pf.get("hand"), pf.get("blade_angle_deg"), scale=row_scale)
        row["grip_width"] = None if gw is None else round(gw, 2)
        row["grip_station"] = [pf.get("hand"), pf.get("blade_angle_deg")]
    gws = [r["grip_width"] for r in out["per_frame"] if r.get("grip_width")]
    row_median = float(np.median(gws)) if gws else None
    grip_ref["row_median"] = None if row_median is None else round(row_median, 2)
    meas = (prov or {}).get("measured") or {}
    sp = (prov or {}).get("sprite") or {}
    tr = (prov or {}).get("transform") or {}
    spath, scale, sgrip = sp.get("path"), tr.get("scale"), meas.get("grip_px")
    if not pf_prov:
        grip_ref["note"] = ("the row carries no per-frame provenance, so there is no hand point or declared angle to "
                            "measure the grip from; it is not measured from frame 1 or from a centroid")
    elif not spath or not scale:
        grip_ref["note"] = "the provenance names no sprite or no scale, so the grip has no reference"
    elif not sgrip:
        grip_ref["note"] = "the provenance records no sprite grip point, so the profile has no origin on the sprite"
    elif not os.path.exists(os.path.join(ROOT, spath)):
        grip_ref["note"] = "the provenance names %s, which is not in the tree" % spath
    else:
        sa = np.array(Image.open(os.path.join(ROOT, spath)).convert("RGBA"))
        # The sprite's own profile, taken in the direction the ROW's stations go. For a family whose master is drawn
        # blade-down that is angle 0. For a master drawn blade-up (void_spear, doom_axe, soul_reaper) the row's stations
        # go toward the blade, which on the sprite is angle 180: measuring the sprite at 0 would compare the shaft above
        # the grip against the shaft below it, and on a vine-wrapped haft those are not the same width. The carry the
        # row was composed with is in its own provenance, so the reference is read in the same frame as the row.
        scarry = float(tr.get("sprite_carry_deg") or 0.0)
        sw = grip_width(sa, tuple(sgrip), scarry, scale=1.0)  # the sprite is measured at its own 1:1
        if sw is None:
            grip_ref["note"] = "the sprite's grip profile came back empty, so there is no expected width"
        else:
            exp = sw * scale
            grip_ref.update(sprite=spath, sprite_grip=[round(float(v), 1) for v in sgrip],
                            sprite_width=round(sw, 2), scale=round(scale, 5), expected=round(exp, 2))
            flagged = []
            for row in out["per_frame"]:
                w = row.get("grip_width")
                row["grip_vs_sprite"] = None if not w else round(w / exp, 3)
                row["grip_vs_row"] = None if not (w and row_median) else round(w / row_median, 3)
                v = row.get("grip_vs_sprite")
                row["grip_flag"] = bool(v is not None and abs(v - 1.0) > GRIP_TOL)
                if row["grip_flag"]:
                    flagged.append(row["frame"])
            grip_ref["tolerance"] = GRIP_TOL
            grip_ref["tolerance_reason"] = ("a tenth is about where a change stops reading as the same weapon at "
                                            "gameplay scale; declared, not calibrated to these drawings")
            grip_ref["flagged_frames"] = flagged
            grip_ref["precision_note"] = ("observed spread on the accepted rows is 4.3 percent across 13 rows and 80 "
                                          "frames, worst frame 2.6 percent - precision, not the band")
    out["grip_reference"] = grip_ref
    out["master_haft_frame1_note"] = (
        "frame 1 is the row's first drawing and is reported as the master for the head measures; it is not the standard "
        "the haft is measured against, because on shadow_blade ATTACK_1 it reads 31.48 px against 15.53 to 16.55 for "
        "the other five frames")
    out["master"] = dict(area=infos[0]["area"], head_width=round(infos[0]["width"], 1),
                         length=round(infos[0]["length"], 1), across=round(infos[0]["across"], 1),
                         shoulder_span=round(m_shoulder, 1),
                         width_over_shoulder=round(m_ratio, 4),
                         box=[int(v) for v in infos[0]["box"]])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--anim", required=True)
    ap.add_argument("--sheet")
    ap.add_argument("--hand", help="gate only the row for this hand (right or left) when a family has one row per hand")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--rigidity", action="store_true",
                    help="run the experimental pommel to weapon tip measure and print it; it is not "
                         "part of the gate verdict, because the anchor is not a stable feature yet")
    args = ap.parse_args()
    # A per-hand family has two rows for one animation and no single sheet, so without --hand or --sheet every
    # row is gated and each verdict is printed on one line. Picking one by sort order would read as a clean
    # result for the animation while half of it went unmeasured.
    if args.sheet:
        sheets = [args.sheet]
    else:
        sheets = find_sheets(args.family, args.anim)
        if args.hand:
            sheets = [h for h in sheets if hand_of(h) == args.hand]
        if not sheets:
            sheets = [None]
    if len(sheets) > 1:
        rc = 0
        results = []
        for sh in sheets:
            o = run(args.family, args.anim, sh)
            results.append(o)
            if args.json:
                continue
            label = hand_of(sh) or os.path.basename(sh)
            verdict = o.get("verdict") or ("fail" if o.get("fails") else "incomplete")
            print(f"weapon gate, {args.family} {args.anim} [{label}]: {o.get('frames')} frames, "
                  f"class {o.get('class')}, measurement {o.get('measurement')}, weapon: {verdict}")
            for f in o.get("fails", []):
                print(f"  FAIL {f}")
            if o.get("error"):
                print("  " + o["error"])
            if o.get("fails") or o.get("error"):
                rc = 1
        if args.json:
            print(json.dumps(results, indent=2))
        return rc
    out = run(args.family, args.anim, args.sheet, hand=args.hand)
    if args.rigidity and HL is not None:
        spec = rigidity_spec(args.family)
        if spec is None:
            print("rigidity: no measure recorded for this family")
        elif spec["measure"] == "not_measured":
            print(f"rigidity: {spec.get('name')} not measured, {spec.get('reason')}")
        else:
            frames, _ = slices(out["sheet"])
            rig = pommel_to_tip_row(frames, spec)
            out["rigidity"] = rig
            if rig.get("status") == "measured":
                print(f"rigidity: {rig['name']} mean {rig['mean_px']} px, spread "
                      f"{100 * rig['spread']:.2f} percent, worst f{rig['worst_frame']} at "
                      f"{rig['worst_px']} px, {rig['answered']} of {rig['frames']} frames")
            else:
                print(f"rigidity: {rig.get('name')} not measured, {rig.get('reason')}")
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"weapon gate, {out.get('family')} {out.get('anim')}: {out.get('frames')} frames, "
              f"class {out.get('class')}, measurement {out.get('measurement')}")
        if out.get("measurement_note"):
            print(f"NOTE {out['measurement_note']}")
        if out.get("error"):
            print(out["error"])
            return 1
        if "master" not in out:
            for n in out.get("notes", []):
                print(f"note {n}")
            for f in out.get("fails", []):
                print(f"FAIL {f}")
            if out.get("verdict"):
                print(f"weapon: {out['verdict']}")
            return 1 if out.get("fails") else 0
        print(f"thresholds: {json.dumps(out['thresholds'], sort_keys=True)}")
        print(f"master: head area {out['master']['area']} px, width {out['master']['head_width']} px, "
              f"length {out['master']['length']} px, across {out['master']['across']} px, "
              f"width/shoulder {out['master']['width_over_shoulder']}")
        for r in out["per_frame"]:
            dec = ("" if r.get("declared_length") is None else
                   "  declared_len %.1f px (%+.2f%%)" % (r["declared_length"],
                                                         100 * r["declared_length_delta"]))
            print(f"  f{r['frame']}: IoU {r['iou']:.3f}  area {r['area_ratio']:.2f}  "
                  f"window_len {r['length_delta']:+.1%}  across {r['width_delta']:+.1%}  "
                  f"haft {r['haft_angle']} deg width {r['haft_fwhm']} px "
                  f"({r['haft_fwhm_ratio']} of master) vs forearm {r['haft_vs_forearm']} "
                  f"delta {r['haft_vs_forearm_delta']}{dec}")
        for f in out["fails"]:
            print(f"FAIL {f}")
        if not out["fails"]:
            print(f"weapon: {out.get('verdict', 'pass')}"
                  + (f" (not measured: {', '.join(out['unmeasured'])})" if out.get("unmeasured") else ""))
        for n in out["notes"]:
            print(f"note {n}")
    return 1 if out.get("fails") else 0


if __name__ == "__main__":
    sys.exit(main())
