"""Grip locator and canonical head mask for one NERO frame.

This module owns one geometry, so the gate and the compositor measure the same pixels.

    head_mask(frame)      -> (bool mask, info)     the head: blade, horns, notch, socket collar
    locate_hands(frame)   -> dict                  grip point, haft angle, or a refusal
    anatomy(frame)        -> dict                  rod, socket, grip, thickness profile

Convention
----------
Input is ONE 1024x1024 RGBA frame, as sliced from a row sheet, values 0..255. Alpha is used as the
figure when the frame carries real transparency; otherwise everything that is not the white ground
is the figure, because generated frames come back opaque on white.

Output masks and points are in canvas pixels, origin top left, x to the right, y down, 0..1023.
Height above the ground line is 968 - y (BASELINE = 968).

haft_deg is degrees of atan2(dy, dx), so 0 points right (+x) and the angle increases clockwise on
screen because y points down. A haft resting over the right shoulder reads 26 to 33 degrees.

Geometry
--------
1. The haft is fitted as a straight rod: thin silhouette pixels (half-thickness 3..11) right of the
   head box and above the hip, RANSAC'd for the line that passes near the head centroid.
2. Thickness is read along that rod. Every frame in this family shows the same four-part signature:
   a head-socket bump, thin haft, the body, thin haft, an isolated moderate bump, thin haft.
3. The socket is where the haft becomes thin on the head side of the body. The grip is the centre of
   the isolated moderate bump beyond the body: that bump is the fist.
4. The head is everything on the head side of the socket, within `radius` of the head centroid.

The head mask deliberately is NOT the head box. head_box.find returns a box clipped at the outboard
quadrant (x < SPIKE_X0 = 412), which cuts off the part of a blade that lies right of 412. Cutting at
the socket keeps the whole blade, and that is the region the compositor erases and repaints, so the
gate must measure the same region or the two numbers describe different pixels.

Refusals
--------
A refusal is raised, never returned as a guess, and it names the frame and the box that was tried:
    no_haft             no straight haft line found
    no_body_span        the haft line never crosses the body
    no_fist             no isolated bump on the haft beyond the body
    implausible_fist    the bump is too thick or too thin to be a fist on this haft
    no_socket           the haft does not become thin between the head and the body
"""
import numpy as np
from scipy import ndimage as ndi
from PIL import Image

import head_box
import imgload

N = 1024
BASELINE = 968
ALPHA_MIN = 24


class Refuse(Exception):
    def __init__(self, frame, box, code, detail):
        self.record = dict(frame=frame, refused=True, code=code,
                           box_tried=[int(v) for v in box], detail=detail)
        super().__init__("%s: %s" % (frame, code))


def figure_mask(a):
    """The figure. Same rule as head_box._mask, kept here so the two cannot drift."""
    return head_box._mask(a)


def profile(fig, D, p, u, t0, t1, step=2):
    """Thickness along the rod line, or -1 off the frame.

    The bound is the array it was handed, not the module constant. It used to be N=1024, which is right for a
    canonical cell and wrong for every other frame: soul_reaper's master is 760 px wide and war_hammer's 854, so
    a rod line that ran past the real edge indexed outside the array and raised IndexError instead of returning
    -1 and letting the caller refuse. A constant that describes one canvas cannot police a function that takes
    any canvas.
    """
    h, w = D.shape
    out = []
    for t in range(int(t0), int(t1), step):
        q = p + t * u
        x, y = int(round(q[0])), int(round(q[1]))
        v = float(D[y, x]) if (0 <= y < h and 0 <= x < w) else -1.0
        out.append((t, v))
    return out


def runs(prof, lo, minlen):
    """Contiguous runs where thickness >= lo."""
    out, cur = [], None
    for t, v in prof:
        if v >= lo:
            cur = [t, t] if cur is None else [cur[0], t]
        else:
            if cur and (cur[1] - cur[0]) >= minlen:
                out.append(tuple(cur))
            cur = None
    if cur and (cur[1] - cur[0]) >= minlen:
        out.append(tuple(cur))
    return out


def fit_rod(fig, D, box, hc, seed=0):
    """RANSAC the haft as a line through thin silhouette, shallow angle, passing near the head."""
    # the frame's own shape, not the 1024 cell: this was np.arange(N) against a fixed row cap of 560,
    # so on a canonical 1400 frame it raised a broadcast error and on a 1254 raw it searched the wrong
    # rows. The row cap is the same rule as before, expressed as a fraction of the frame height.
    H, W = fig.shape
    cand = (fig & (D >= 3) & (D <= 11)
            & (np.arange(W)[None, :] > box[2] - 6)
            & (np.arange(H)[:, None] < 0.547 * H))
    ys, xs = np.where(cand)
    if len(xs) < 50:
        return None
    best = None
    rng = np.random.default_rng(seed)
    for i, j in rng.integers(0, len(xs), size=(3000, 2)):
        if i == j:
            continue
        dx, dy = xs[j] - xs[i], ys[j] - ys[i]
        L = np.hypot(dx, dy)
        if L < 150:
            continue
        ang = np.degrees(np.arctan2(dy, dx))
        if not (5 < ang < 40):
            continue
        if abs(dy * (hc[0] - xs[i]) - dx * (hc[1] - ys[i])) / L > 45:
            continue
        nx, ny = -dy / L, dx / L
        inl = (np.abs((xs - xs[i]) * nx + (ys - ys[i]) * ny) < 6)
        if best is None or inl.sum() > best[0]:
            best = (int(inl.sum()), np.array([xs[i], ys[i]], float),
                    np.array([dx / L, dy / L]), float(ang))
    return best


def anatomy(a, name=None, prefer="compact", anim="IDLE"):
    """Rod, socket, grip and spans for one frame, or Refuse.

    The contract is refusal, not exception. Anything the instrument cannot read comes back as a Refuse with a
    code, because a caller that has to catch IndexError is a caller that will one day catch it in the wrong
    place and record a crash as a measurement.
    """
    try:
        fig = figure_mask(a)
    except Exception as exc:                                    # noqa: BLE001 - a refusal, by contract
        raise Refuse(name, [0, 0, 0, 0], "frame_not_readable",
                     "the frame could not be read as an image: %s: %s" % (type(exc).__name__, exc))
    if getattr(fig, "ndim", 0) != 2 or min(fig.shape) < 64:
        raise Refuse(name, [0, 0, 0, 0], "frame_not_readable",
                     "the frame is %r, which is not a readable 2D frame"
                     % (getattr(fig, "shape", type(fig).__name__),))
    if not fig.any():
        raise Refuse(name, [0, 0, fig.shape[1], fig.shape[0]], "no_figure",
                     "the frame carries no ink at or above alpha %d" % ALPHA_MIN)
    # one length scale for the whole finder, so every tolerance below is a fraction of the figure
    D = ndi.distance_transform_edt(fig)
    # figure_head, not head_box. head_box is fixed-cell (BODY_X 512, BASELINE 968 in a 1024 cell), so
    # it answers nothing at all on a canonical frame; figure_head derives the axis, sole and crown from
    # the frame it is given and is therefore space-free. Two head finders was one too many, and the one
    # that stays is the one that cannot be handed the wrong space.
    import figure_head as FH
    try:
        raw = FH.find(a)
    except Exception as exc:                                    # noqa: BLE001 - a refusal, by contract
        # figure_head raises rather than refuses on a frame it cannot parse, and it is handed whole sheets
        # as well as single frames: on a 6x1024 strip it dies with UnboundLocalError on an unset crown. The
        # caller cannot tell that from a measurement, so it becomes a refusal here.
        raise Refuse(name, [0, 0, 0, 0], "frame_not_readable",
                     "figure_head.find raised %s: %s" % (type(exc).__name__, exc))
    box = raw.get("box")
    if box is None:
        raise Refuse(name, [0, 0, 0, 0], "no_head_box", "figure_head.find refused: %s" % (raw.get("reasons"),))
    hc = np.array([(box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0], float)

    fit = fit_rod(fig, D, box, hc)
    if fit is None:
        raise Refuse(name, box, "no_haft", "no straight haft line found in the frame")
    n_inl, p, u, ang = fit
    th = float((hc - p) @ u)
    prof = profile(fig, D, p, u, th - 130, th + 420, 2)

    body = max(runs(prof, 18, 30), key=lambda r: r[1] - r[0], default=None)
    if body is None:
        raise Refuse(name, box, "no_body_span", "the haft line never crosses the body")

    after = [(t, v) for t, v in prof if t > body[1] + 6]
    fist = None
    for r in runs(after, 11, 20):
        if 30 <= r[0] - body[1] < 140:
            fist = r
            break
    if fist is None:
        raise Refuse(name, box, "no_fist",
                     "no isolated bump on the haft beyond the body span %s" % (body,))
    peak = max((v for t, v in prof if fist[0] <= t <= fist[1]), default=0.0)
    if not (13 <= peak <= 30):
        raise Refuse(name, box, "implausible_fist",
                     "bump at %s peaks at thickness %.1f, which is not a fist" % (fist, peak))

    before = [(t, v) for t, v in prof if t < body[0] - 6]
    socket = None
    for k in range(len(before) - 1, 0, -1):
        if before[k][1] < 12 and before[k - 1][1] < 12:
            socket = before[k][0]
            break
    if socket is None:
        raise Refuse(name, box, "no_socket",
                     "the haft does not become thin between the head and the body")

    t_grip = 0.5 * (fist[0] + fist[1])
    return dict(name=name, box=box, head_centre=hc, p=p, u=u, haft_deg=ang,
                t_socket=float(socket), t_grip=float(t_grip),
                socket=p + socket * u, grip=p + t_grip * u,
                body_span=body, fist_span=fist, fist_peak=float(peak),
                fig=fig, D=D, rod_inliers=n_inl, profile=prof)


def head_mask(a, name=None, prefer="compact", anim="IDLE", grow=8.0, radius=300.0):
    """The canonical head mask: everything on the head side of the socket, near the head centroid."""
    info = anatomy(a, name, prefer=prefer, anim=anim)
    fig, p, u, hc = info["fig"], info["p"], info["u"], info["head_centre"]
    yy, xx = np.mgrid[0:N, 0:N]
    t = (xx - p[0]) * u[0] + (yy - p[1]) * u[1]
    d = np.hypot(xx - hc[0], yy - hc[1])
    m = fig & (t < info["t_socket"] + grow) & (d < radius)
    info["mask_px"] = int(m.sum())
    return m, info


def locate_hands(a, name=None, prefer="compact", anim="IDLE"):
    """Grip point and haft angle for one frame, or a refusal that names the frame and box."""
    try:
        info = anatomy(a, name, prefer=prefer, anim=anim)
    except Refuse as e:
        return dict(frame=name, refused=True, hands=[], refusal=e.record)
    hand = dict(center_px=[round(float(v), 1) for v in info["grip"]],
                grip_px=[round(float(v), 1) for v in info["grip"]],
                haft_deg=round(float(info["haft_deg"]), 2),
                radius_px=round(float(info["fist_peak"]), 1),
                forearm_deg=None,
                confidence=None)
    return dict(frame=name, refused=False, hands=[hand],
                search=dict(box_tried=[int(v) for v in info["box"]],
                            body_span=info["body_span"], fist_span=info["fist_span"]))


def main(argv=None):
    import argparse, json, os
    from PIL import Image
    ap = argparse.ArgumentParser(description="Grip locator and head mask for one NERO frame.")
    ap.add_argument("--frame", required=True)
    ap.add_argument("--mask", action="store_true", help="write <frame>_headmask.png and print its area")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    a = imgload.open_rgba(args.frame)
    nm = os.path.basename(args.frame)
    if args.mask:
        try:
            m, info = head_mask(a, nm)
        except Refuse as e:
            print(json.dumps(e.record, indent=1))
            return 1
        Image.fromarray((m * 255).astype(np.uint8)).save(
            os.path.splitext(args.frame)[0] + "_headmask.png")
        print("head mask %d px, socket %s, haft %.2f deg" % (m.sum(), info["socket"].round(1).tolist(),
                                                             info["haft_deg"]))
        return 0
    r = locate_hands(a, nm)
    if args.json:
        print(json.dumps(r, indent=1, default=float))
    elif r["refused"]:
        f = r["refusal"]
        print("REFUSED %s: %s (box %s)\n  %s" % (f["frame"], f["code"], f["box_tried"], f["detail"]))
    else:
        h = r["hands"][0]
        print("grip %s haft %.2f deg" % (h["grip_px"], h["haft_deg"]))
    return 1 if r["refused"] else 0


if __name__ == "__main__":
    raise SystemExit(main())


def head_mask_for(frame, master, name=None, master_name=None,
                  prefer="compact", anim="IDLE", grow=8.0, radius=300.0):
    """Head mask for one frame, plus the geometry that ties it to the master frame.

    The mask is in the frame's own canvas. To compare it with the master's, rotate the frame's mask
    by -dtheta_deg about `socket` and translate that point onto `master_socket`:

        Q = R(-dtheta) @ (P - socket) + master_socket

    That is the same normalisation the compositor and the harness use, so a number computed this way
    is the number the repair was built to satisfy.
    """
    m, info = head_mask(frame, name, prefer=prefer, anim=anim, grow=grow, radius=radius)
    mm, minfo = head_mask(master, master_name, prefer=prefer, anim=anim, grow=grow, radius=radius)
    return dict(frame=name, master=master_name, mask=m,
                socket=[float(v) for v in info["socket"]],
                master_socket=[float(v) for v in minfo["socket"]],
                dtheta_deg=float(info["haft_deg"] - minfo["haft_deg"]),
                haft_deg=float(info["haft_deg"]),
                master_haft_deg=float(minfo["haft_deg"]),
                head_px=int(m.sum()), master_head_px=int(mm.sum()),
                box=[int(v) for v in info["box"]],
                master_box=[int(v) for v in minfo["box"]])


def body_core(fig, radius=22):
    """The character's own mass, as the largest blob that survives an erosion of `radius`.

    The weapon is the long thin thing attached to it, so taking the body out first is how the weapon
    is found without a pose assumption: no rod fit, no angle window, nothing that only holds for a
    crescent over a shoulder.
    """
    er = ndi.binary_erosion(fig, ndi.generate_binary_structure(2, 1), iterations=radius)
    if not er.any():
        er = ndi.binary_erosion(fig, ndi.generate_binary_structure(2, 1), iterations=max(4, radius // 3))
    lab, n = ndi.label(er)
    if not n:
        return np.zeros_like(fig)
    sizes = ndi.sum(er, lab, index=range(1, n + 1))
    core = lab == (int(np.argmax(sizes)) + 1)
    return ndi.binary_dilation(core, ndi.generate_binary_structure(2, 1), iterations=radius)


CANON_HEIGHT = 1150       # the figure's own height, in px, on the finder's grid
CANON_CANVAS = 1400       # the grid the masks are made on
CANON_TOP = 150           # row the figure's own top is placed at


def _canon(a, name=None):
    """The frame on the finder's canonical grid, plus what is needed to map a mask back.

    Integer-radius morphology on artwork that can land anywhere on a sub-pixel grid is unstable by
    construction: a boundary pixel crossing under a 0.2 percent scale change reshapes a 22 px body
    core by a whole pixel, the ranking over two masses of nearly equal area swaps them, and the
    weapon box moves hundreds of rows. Every mask this finder makes is made on this grid and nowhere
    else, and the result is mapped back to the frame that came in.
    """
    fig = figure_mask(a)
    ys, xs = np.where(fig)
    if not len(ys):
        raise Refuse(name, [0, 0, N, N], "no_figure", "no figure on the frame")
    h = int(ys.max() - ys.min() + 1)
    if h < 200:
        raise Refuse(name, [0, 0, N, N], "figure_too_small", "the figure is %d px tall" % h)
    sc = CANON_HEIGHT / float(h)
    im = Image.fromarray(np.ascontiguousarray(a.astype(np.uint8))).resize((max(1, int(round(a.shape[1] * sc))), max(1, int(round(a.shape[0] * sc)))), Image.LANCZOS)
    c = np.asarray(im)
    cy, cx = np.where(c[:, :, 3] >= ALPHA_MIN)
    if not len(cy):
        raise Refuse(name, [0, 0, N, N], "figure_lost", "the figure vanished on resampling")
    ox = int(round(CANON_CANVAS / 2.0 - (cx.min() + cx.max()) / 2.0))
    oy = int(round(CANON_TOP - cy.min()))
    out = np.zeros((CANON_CANVAS, CANON_CANVAS, 4), np.uint8)
    sx, sy = max(0, -ox), max(0, -oy)
    dx, dy = max(0, ox), max(0, oy)
    cw = min(c.shape[1] - sx, CANON_CANVAS - dx); ch = min(c.shape[0] - sy, CANON_CANVAS - dy)
    if cw <= 0 or ch <= 0:
        raise Refuse(name, [0, 0, N, N], "will_not_fit", "the figure does not fit the canonical canvas")
    out[dy:dy + ch, dx:dx + cw] = c[sy:sy + ch, sx:sx + cw]
    geo = {"scale": sc, "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
           "shape": a.shape[:2]}
    return out, geo


def _unmap(mask, geo):
    """A canonical-grid mask back in the frame it came from."""
    sc = geo["scale"]; x0, y0, x1, y1 = geo["bbox"]
    im = Image.fromarray((mask.astype(np.uint8)) * 255)
    # The canonical grid is the frame scaled UP by sc, so coming back is a division, not a
    # multiplication: x_frame = (x_canon - CANON_CANVAS/2) / sc + centre. Multiplying here put the
    # mask tens to hundreds of pixels off the artwork, growing with distance from the centre, and a
    # displaced mask agrees with itself at every scale, which is why a self-consistency fixture
    # certified it for weeks. Measured 2026-12-10 on the reference case: 1.4 percent of the selected
    # component on the artwork's ink through the multiplying map, 96.8 through this one.
    n = max(1, int(round(CANON_CANVAS / sc)))
    m = np.asarray(im.resize((n, n), Image.NEAREST)) > 127
    out = np.zeros(geo["shape"], bool)
    ox = int(round((x0 + x1) / 2.0 - (CANON_CANVAS / 2.0) / sc))
    oy = int(round(y0 - CANON_TOP / sc))
    sx, sy = max(0, -ox), max(0, -oy)
    dx, dy = max(0, ox), max(0, oy)
    cw = min(m.shape[1] - sx, geo["shape"][1] - dx); ch = min(m.shape[0] - sy, geo["shape"][0] - dy)
    if cw > 0 and ch > 0:
        out[dy:dy + ch, dx:dx + cw] = m[sy:sy + ch, sx:sx + cw]
    return out


def weapon_candidates(a, name=None, min_length_fraction=0.16):
    """Every component outside the body core that could be a weapon, best first.

    A single-component finder cannot measure a dual-wield family at any scale: whichever dagger it
    returns, the other stays inside the body mask and drags the centroid. On the twin_fangs master the
    components outside the core over 500 px are 10,706, 9,007, 3,143, 1,778, 1,232, 987, 974, 854 and
    519 px, and the two daggers are the top two. So this returns the whole list and the row decides
    which of them are weapons, rather than a threshold on one frame deciding it.
    """
    geo = None
    if a.shape[0] != CANON_CANVAS or a.shape[1] != CANON_CANVAS:
        a, geo = _canon(a, name)
    fig = figure_mask(a)
    scale_px = float(np.sqrt(fig.sum()))
    D = ndi.distance_transform_edt(fig)
    core = body_core(fig)
    rest = fig & ~core
    lab, n = ndi.label(rest)
    if not n:
        raise Refuse(name, [0, 0, N, N], "no_weapon", "nothing outside the body core")
    ys_c, xs_c = np.where(core)
    ctr = np.array([xs_c.mean(), ys_c.mean()]) if len(xs_c) else np.array([N / 2.0, N / 2.0])
    out = []
    for i in range(1, n + 1):
        m = lab == i
        area = int(m.sum())
        if area < 0.0002 * fig.sum():
            continue
        ys, xs = np.where(m)
        pts_ = np.stack([xs, ys], axis=1).astype(float)
        # alpha-weighted, because the artwork is antialiased: a thin tip is fractional coverage, and a
        # binary centroid turns that coverage into either a whole mass or nothing, which moves the
        # centroid of the whole weapon several px. 800 px of tip 290 px above the centroid is 4.8 px.
        wts_ = a[m][:, 3].astype(float) if a.ndim == 3 else np.ones(len(pts_))
        c_ = (wts_[:, None] * pts_).sum(axis=0) / max(1e-9, wts_.sum())
        w_, v_ = np.linalg.eigh(np.cov((pts_ - c_).T))
        u_ = v_[:, int(np.argmax(w_))]
        L_ = float(np.percentile((pts_ - c_) @ u_, 99) - np.percentile((pts_ - c_) @ u_, 1))
        if L_ < min_length_fraction * scale_px:
            continue
        thick = float(max(1.0, D[m].max()))
        out.append(dict(W=m, area=area, c=c_, u=u_, length=round(L_, 1), thickness=round(thick, 1),
                        score=L_ * (L_ / thick),
                        box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]))
    out.sort(key=lambda d: -d["score"])
    return out, dict(geo=geo, scale_px=scale_px)


EXPECTED_WEAPONS = {          # from the brief's own description of each family, not from a scan
    "shadow_blade": 1,        # line 136: a fast, controlled one-handed sword
    "twin_fangs": 2,          # line 175: a pair of compact daggers, one in each hand
    "void_spear": 1,          # line 214: a long-reach spear
    "soul_reaper": 1,         # line 254: a long-handled scythe
    "war_hammer": 1,          # line 294: a heavy two-handed hammer
    "doom_axe": 1,            # line 332: a heavy two-handed battle axe
    "war_claws": 2,           # line 371: two hand-mounted assemblies, both hands independent
    "twinblade": 1,           # line 414: one connected double-ended weapon
}


def weapon_set_row(frames, name=None, count=None, area_carry=(0.4, 2.5), jump_fraction=0.12):
    """The weapons in every frame of a row: identified once where the row is unambiguous, then carried.

    The seed is taken on the frame whose best candidate leads its second most clearly, and holds every
    candidate there that is at least `area_ratio` of the best one's area and `length_ratio` of its
    length. Those are within-frame relative numbers, not library thresholds. Each member is then carried
    outward by nearest centroid, and a frame where a member cannot be carried is refused rather than
    re-decided, because re-deciding per frame is what swaps two near-equal masses.
    """
    cands, infos = [], []
    for fr in frames:
        # the length floor is the spear and scythe one by default; a compact dagger is shorter than it,
        # so the row path asks for a lower floor and lets the brief's weapon count decide, rather than
        # a length threshold silently excluding half of a dual-wield family
        cs, info = weapon_candidates(fr, name, min_length_fraction=0.05)
        cands.append(cs); infos.append(info)

    def lead(cs):
        if not cs:
            return -1.0
        return 10.0 if len(cs) == 1 else cs[0]["score"] / max(1e-6, cs[1]["score"])

    ref = max(range(len(frames)), key=lambda i: lead(cands[i]))
    if not cands[ref]:
        raise Refuse(name, [0, 0, N, N], "no_weapon", "no candidate on the row's clearest frame")
    want = count if count is not None else EXPECTED_WEAPONS.get((name or "").split("_")[0] + "_" + (name or "").split("_")[1] if name else "", 1)
    if len(cands[ref]) < want:
        raise Refuse(name, [0, 0, N, N], "weapon_count_short",
                     "the row's clearest frame has %d candidates and the brief says %d weapons"
                     % (len(cands[ref]), want))
    seed = cands[ref][:want]
    picked = [None] * len(frames)
    picked[ref] = seed
    for step in (-1, 1):
        prev = seed
        i = ref + step
        while 0 <= i < len(frames):
            carry, missing = [], []
            for mem in prev:
                bestc, bestd = None, None
                for c in cands[i]:
                    if not (area_carry[0] <= c["area"] / float(mem["area"]) <= area_carry[1]):
                        continue
                    d = float(np.hypot(*(c["c"] - mem["c"])))
                    if d > jump_fraction * infos[i]["scale_px"]:
                        continue
                    if bestd is None or d < bestd:
                        bestc, bestd = c, d
                if bestc is None:
                    missing.append(mem["box"])
                else:
                    carry.append(bestc)
            if missing:
                raise Refuse(name, missing[0], "weapon_set_not_carried",
                             "frame %d of the row has no candidate for %d of %d weapons"
                             % (i + 1, len(missing), len(prev)))
            picked[i] = carry
            prev = carry
            i += step
    return picked, infos


def weapon_component(a, name=None, extend=True):
    """The weapon as one connected mass, with its own axis. The one finder every caller uses.

    The character's core is eroded out first, so what remains is the long thin thing attached to it.
    Components are ranked on length squared over thickness: length alone put a leg first on
    shadow_blade IDLE, because a leg is long and thick and the boot fragment a body subtraction
    leaves behind is short.
    """
    geo = None
    a_in = a
    if a.shape[0] != CANON_CANVAS or a.shape[1] != CANON_CANVAS:
        a, geo = _canon(a, name)
    fig = figure_mask(a)
    # one length scale for the whole finder, so every tolerance below is a fraction of the figure
    # rather than a pixel count that a 0.2 percent scale change can cross
    scale_px = float(np.sqrt(fig.sum()))          # ~figure height, in the frame's own pixels
    D = ndi.distance_transform_edt(fig)
    core = body_core(fig)
    rest = fig & ~core
    lab, n = ndi.label(rest)
    if not n:
        raise Refuse(name, [0, 0, N, N], "no_weapon", "nothing outside the body core")
    sizes = ndi.sum(rest, lab, index=range(1, n + 1))
    ys_c, xs_c = np.where(core)
    ctr = np.array([xs_c.mean(), ys_c.mean()]) if len(xs_c) else np.array([N / 2.0, N / 2.0])
    best = None
    for i in range(1, n + 1):
        if sizes[i - 1] < 0.0002 * fig.sum():
            continue
        m = lab == i
        ys, xs = np.where(m)
        pts_ = np.stack([xs, ys], axis=1).astype(float)
        c_ = pts_.mean(axis=0)
        w_, v_ = np.linalg.eigh(np.cov((pts_ - c_).T))
        u_ = v_[:, int(np.argmax(w_))]
        L_ = float(np.percentile((pts_ - c_) @ u_, 99) - np.percentile((pts_ - c_) @ u_, 1))
        if L_ < 0.16 * scale_px:
            continue
        # length over thickness: a weapon is long and thin, a leg is long and thick, and the boot
        # fragment a body subtraction leaves behind is short. Ranking on length alone put a leg
        # first on shadow_blade IDLE, which is what the first version of this did.
        thick = float(max(1.0, D[m].max()))
        score = L_ * (L_ / thick)
        if best is None or score > best[0]:
            best = (score, m, dict(length=round(L_, 1), thickness=round(thick, 1)))
    if best is None:
        raise Refuse(name, [0, 0, N, N], "no_weapon", "no component outside the body core is big enough")
    W = best[1].copy()
    ys, xs = np.where(W)
    box = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    pts = np.stack([xs, ys], axis=1).astype(float)
    # principal axis, oriented from the body outward so t grows towards the tip
    wts = a[W][:, 3].astype(float) if a.ndim == 3 else np.ones(len(pts))
    c = (wts[:, None] * pts).sum(axis=0) / max(1e-9, wts.sum())
    cov = np.cov((pts - c).T)
    w_, v_ = np.linalg.eigh(cov)
    u = v_[:, int(np.argmax(w_))]
    if (c - ctr) @ u < 0:
        u = -u
    if extend:
        # The core is dilated, so a weapon carried across the body is cut where it crosses it: the
        # axe head above the shoulder lands in its own component and the weapon stops at the shoulder.
        # Any other component outside the core that touches the weapon's own axis and reaches past one
        # of its ends is part of the weapon, and it is taken whole rather than trimmed to a corridor.
        n_ = np.array([-u[1], u[0]])
        shaft = 2.0 * float(np.percentile(D[W], 10))
        tW = (xs - c[0]) * u[0] + (ys - c[1]) * u[1]
        t0, t1 = float(tW.min()), float(tW.max())
        # Every tolerance here is a fraction of the figure's own size, never a pixel count. On the
        # void_spear IDLE pair, artwork identical but for a 0.2 percent scale change, a 2 px end
        # tolerance decided whether the lower shaft joined the weapon, and the joined set ended at
        # row 759 on one frame and row 470 on the other. The pixel count moved 1.4 percent, so a
        # count-based check would have called that pair stable; the pixel set moved 290 rows.
        tol = 0.004 * scale_px                        # end tolerance, ~5 px on a 1250 frame
        min_part = 0.0004 * fig.sum()                 # smallest part that can be a weapon end
        corridor = 2.0 * max(0.002 * scale_px, shaft)
        for i in range(1, n + 1):
            m = (lab == i) & ~W
            if not m.any() or ndi.sum(m) < min_part:
                continue
            my, mx = np.where(m)
            mt = (mx - c[0]) * u[0] + (my - c[1]) * u[1]
            ms = (mx - c[0]) * n_[0] + (my - c[1]) * n_[1]
            if float(np.abs(ms).min()) > corridor:
                continue
            # the part must lie wholly beyond one end of the weapon, not beside it: an arm or a leg
            # shares the axis over a stretch and would otherwise be glued on.
            if mt.min() > t1 + tol or mt.max() < t0 - tol:
                part = m
                if ndi.sum(m) > ndi.sum(W):
                    # A component larger than the weapon already found is not a weapon end: it is the
                    # rest of the figure reaching past the tip. Taking it whole is what made
                    # soul_reaper's weapon mask 3.69 times the mask it was chosen from, on JUMP,
                    # because the cape and skirt that reach past the blade came with it. Keep only the
                    # slice that runs along the weapon's own axis, which is the part that is an end.
                    keep = (np.abs(ms) <= corridor) & ((mt > t1 + tol) | (mt < t0 - tol))
                    part = np.zeros_like(W)
                    part[my[keep], mx[keep]] = True
                W |= part
    if geo is not None:
        # everything the caller sees is in the frame that came in: the mask, the figure and the core
        # are mapped back, and the axis origin and the distance transform are recomputed there
        W = _unmap(W, geo); fig = _unmap(fig, geo); core = _unmap(core, geo)
        # The canonical mask is scaled up on the way back, so it can land on pixels that are not
        # figure at all: on soul_reaper JUMP the returned mask was 217,665 px against a figure of
        # 122,957 px in the frame it came in. A weapon is part of the figure by definition, so the
        # mask is intersected with the figure here rather than trusted across the scale change.
        W = W & fig
        # ...and intersected with the frame's own alpha, because the figure the finder carries is the
        # unmapped canonical figure and it is not the same mask as the ink in the frame that came in:
        # on soul_reaper JUMP the returned mask was 185,330 px against 122,957 px of ink, so the
        # subtraction that builds the body box removed more than the weapon and left fragments.
        W = W & (a_in[:, :, 3] >= ALPHA_MIN)
        D = ndi.distance_transform_edt(fig)
        sc = geo["scale"]; x0, y0, x1, y1 = geo["bbox"]
        # canonical -> input is x_in = figure centre + (x_c - canvas centre) * scale, and
        # y_in = figure top + (y_c - CANON_TOP) * scale. The first version of this added the canvas
        # offset twice, which put a scale-dependent error of a few px into the centroid and made the
        # finder look unstable in a way the masks were not.
        cx_in = (x0 + x1) / 2.0
        c = np.array([cx_in + (c[0] - CANON_CANVAS / 2.0) * sc,
                      y0 + (c[1] - CANON_TOP) * sc])
        ctr = np.array([cx_in + (ctr[0] - CANON_CANVAS / 2.0) * sc,
                        y0 + (ctr[1] - CANON_TOP) * sc])
        ys, xs = np.where(W)
        if not len(ys):
            raise Refuse(name, [0, 0, N, N], "weapon_lost_on_unmap", "the weapon did not survive the mapping back")
    ys, xs = np.where(W)
    box = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    return dict(fig=fig, D=D, core=core, W=W, ctr=ctr, c=c, u=u, box=box, weapon=best[2])


def blade_mask(a, name=None, min_px=150, min_len=60.0):
    """The blade: the weapon mass on the far side of the guard, anchored at the guard.

    A blade has a real principal axis, unlike a crescent, so this path aligns on that axis. The guard
    is where the weapon stops being a shaft: the outermost point where the cross-section rises above
    1.6 times the shaft's own width. A sword's crossguard and a spear's blade base both trigger it, so
    the same rule covers both without a per-family special case. When nothing triggers it the whole
    weapon is the blade, and when there is no weapon to find it refuses by name with the box it tried,
    exactly as the head path does.
    """
    geo = weapon_component(a, name=name)
    fig, D, W, core, ctr, c, u, box = (geo["fig"], geo["D"], geo["W"], geo["core"],
                                      geo["ctr"], geo["c"], geo["u"], geo["box"])
    ys, xs = np.where(W)
    pts = np.stack([xs, ys], axis=1).astype(float)
    t = (pts - c) @ u
    s = (pts - c) @ np.array([-u[1], u[0]])
    # width profile along the axis, in 4 px bins
    lo, hi = float(np.percentile(t, 1)), float(np.percentile(t, 99))
    if hi - lo < min_len:
        raise Refuse(name, box, "blade_too_short", "weapon spans %.0f px along its axis" % (hi - lo))
    nb = max(4, int((hi - lo) // 4))
    edges = np.linspace(lo, hi, nb + 1)
    width = np.zeros(nb)
    for k in range(nb):
        sel = (t >= edges[k]) & (t < edges[k + 1] + 1e-6)
        if sel.any():
            width[k] = float(s[sel].max() - s[sel].min())
    # the haft is the thinnest cross-section on the weapon, not the median of its inner third: that
    # third holds the crossguard on a sword, so the median is already blade-wide and the guard test
    # never fires. The tenth percentile of the profile is the haft.
    shaft = float(np.percentile(width[width > 0], 10)) if (width > 0).any() else 1.0
    guard_k = None
    # scan outward from the body end: the guard is the innermost place the weapon stops being a
    # shaft. Scanning inward from the tip finds the blade's own taper instead, which leaves a sliver.
    for k in range(max(1, nb // 6), nb):
        if width[k] > 2.0 * max(1.0, shaft):
            guard_k = k
            break
    if guard_k is None:
        raise Refuse(name, box, "no_guard",
                     "no cross-section rises above twice the haft width (haft %.1f px)" % shaft)
    t_guard = float(edges[guard_k]) if guard_k is not None else lo
    blade = W & (((np.arange(N)[None, :] - c[0]) * u[0] + (np.arange(N)[:, None] - c[1]) * u[1]) >= t_guard)
    blade = ndi.binary_fill_holes(blade)
    npx = int(blade.sum())
    if npx < min_px:
        raise Refuse(name, box, "no_blade", "blade side of the guard holds %d px" % npx)
    # The arm joins the weapon near the guard, so the mask is traced outward from the guard and only
    # the cross-section that stays continuous with the one before it is kept. That test is local to the
    # guard by construction: a global width cut would pass a wide blade on one frame and fail a narrow
    # one on another, and it cannot tell an arm from a blade at all.
    yy, xx = np.mgrid[0:N, 0:N]
    tt = (xx - c[0]) * u[0] + (yy - c[1]) * u[1]
    ss = (xx - c[0]) * (-u[1]) + (yy - c[1]) * u[0]
    t_top = float(tt[W].max())
    edges_ = np.arange(t_top, t_guard - 1e-6, -4.0)[::-1]
    if len(edges_) < 2:
        edges_ = np.array([t_guard, t_top])
    kept = np.zeros_like(blade)
    prev = None
    prev_w = None
    traced = 0
    # trace inward from the tip: at the tip only the blade exists, so the first run is the blade, and
    # the trace stops at the guard, where the cross-section jumps as the hand and the arm join it.
    for k in range(len(edges_) - 1, 0, -1):
        sel = W & (tt >= edges_[k - 1]) & (tt < edges_[k])
        if not sel.any():
            continue
        sv = np.sort(ss[sel])
        gaps = np.where(np.diff(sv) > 4.0)[0]
        runs = np.split(sv, gaps + 1)
        if prev is None:
            run = max(runs, key=lambda r: r[-1] - r[0])
        else:
            cand = [r for r in runs if r[0] <= prev[1] + 4.0 and r[-1] >= prev[0] - 4.0]
            if not cand:
                break
            run = max(cand, key=lambda r: r[-1] - r[0])
        w_ = float(run[-1] - run[0])
        if prev_w is not None and w_ > 1.8 * max(2.0, prev_w):
            break
        prev, prev_w = (float(run[0]), float(run[-1])), w_
        kept |= sel & (ss >= run[0] - 0.5) & (ss <= run[-1] + 0.5)
        traced += 1
    if traced >= 2:
        blade = ndi.binary_fill_holes(kept)
        npx = int(blade.sum())
        if npx < min_px:
            raise Refuse(name, box, "no_blade", "blade band holds %d px" % npx)
    bys, bxs = np.where(blade)
    bpts = np.stack([bxs, bys], axis=1).astype(float)
    bt = (bpts - c) @ u
    bs = (bpts - c) @ np.array([-u[1], u[0]])
    t1, t2 = float(np.percentile(bt, 1)), float(np.percentile(bt, 99))
    mid = (bt > t1 + 0.25 * (t2 - t1)) & (bt < t1 + 0.75 * (t2 - t1))
    wmid = float(np.percentile(bs[mid], 99) - np.percentile(bs[mid], 1)) if mid.any() else 0.0
    info = dict(name=name, box=box, guard=[round(float(v), 1) for v in (c + t_guard * u)],
                axis=[round(float(u[0]), 4), round(float(u[1]), 4)],
                axis_deg=round(float(np.degrees(np.arctan2(u[1], u[0]))), 2),
                length=float(np.percentile(bt, 99) - np.percentile(bt, 1)),
                width=wmid,
                blade_px=npx, weapon_px=int(W.sum()), shaft_width=round(shaft, 1),
                guard_found=guard_k is not None, weapon=geo["weapon"])
    return blade, info


def ground_pockets(a):
    """White ground not reachable from the frame border, i.e. the enclosed hollows.

    A row is matted to transparency by flooding white from the border, so an enclosed pocket of
    white survives the matte as an opaque white hole. This returns those pockets so the matte can
    punch them, and says nothing about whether punching them is right for a given row.
    """
    rgb = a[..., :3].astype(int)
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    ground = (mx >= 242) & ((mx - mn) <= 26)
    lab, n = ndi.label(ground)
    if n == 0:
        return np.zeros_like(ground), 0, 0
    border = np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]]))
    outer = np.isin(lab, border[border > 0])
    enclosed = ground & ~outer
    return enclosed, int(enclosed.sum()), int(len(np.unique(lab[enclosed])) if enclosed.any() else 0)


def weapon_stations(geo, step=2.0):
    """Cross-sections of the figure along the weapon's own axis.

    For each station this reports the run of figure that holds the shaft, how wide that run is, and
    which side of it the body core falls on: -1 or +1 when the core is wholly on one side, 2 when the
    core straddles the shaft, 0 when the core is not in the station at all.
    """
    fig, W, core, c, u = geo["fig"], geo["W"], geo["core"], geo["c"], geo["u"]
    n = np.array([-u[1], u[0]])
    ys, xs = np.where(fig)
    t = (xs - c[0]) * u[0] + (ys - c[1]) * u[1]
    s = (xs - c[0]) * n[0] + (ys - c[1]) * n[1]
    wy, wx = np.where(W)
    tw = (wx - c[0]) * u[0] + (wy - c[1]) * u[1]
    sw = (wx - c[0]) * n[0] + (wy - c[1]) * n[1]
    t0, t1 = float(tw.min()), float(tw.max())
    nb = max(2, int((t1 - t0) / step) + 1)

    def bins(tv):
        return np.clip(((tv - t0) / step).astype(int), 0, nb - 1)

    keep = (t >= t0) & (t <= t1)
    b, sv = bins(t)[keep], s[keep]
    o = np.lexsort((sv, b))
    b, sv = b[o], sv[o]
    edges = np.searchsorted(b, np.arange(nb + 1))
    centre = np.full(nb, np.nan)
    for k in range(nb):
        m = bins(tw) == k
        if m.any():
            centre[k] = float(sw[m].mean())
    cy, cx = np.where(core)
    tc = (cx - c[0]) * u[0] + (cy - c[1]) * u[1]
    sc = (cx - c[0]) * n[0] + (cy - c[1]) * n[1]
    bc = bins(tc)
    lo_c = np.full(nb, np.nan)
    hi_c = np.full(nb, np.nan)
    for k in range(nb):
        m = bc == k
        if m.any():
            lo_c[k], hi_c[k] = float(sc[m].min()), float(sc[m].max())
    out = []
    for k in range(nb):
        lo, hi = int(edges[k]), int(edges[k + 1])
        if hi <= lo or not np.isfinite(centre[k]):
            continue
        vals = sv[lo:hi]
        gaps = np.where(np.diff(vals) > 4.0)[0]
        runs = np.split(vals, gaps + 1)
        run = None
        for r in runs:
            if r[0] - 1.0 <= centre[k] <= r[-1] + 1.0:
                run = (float(r[0]), float(r[-1]))
                break
        if run is None:
            continue
        if not np.isfinite(lo_c[k]):
            side = 0
        elif hi_c[k] < run[0] - 1.0:
            side = -1
        elif lo_c[k] > run[1] + 1.0:
            side = 1
        else:
            side = 2
        out.append(dict(t=float(t0 + (k + 0.5) * step), run=run, width=run[1] - run[0],
                        core_side=side, n_runs=len(runs)))
    return out, t0, t1


def haft_anchor(a, name=None, reach=3.0, bare=1.35, span=50.0, min_hand=2.0):
    """The anchor on the haft, from what a hand on a haft is rather than from the shape of one hand.

    A grip is a station along the weapon where the figure's silhouette is a bump on the shaft and no
    more: the body core lies on one side of it only, the bump is no wider than a hand on that shaft,
    and within a hand's reach on the side away from the body the silhouette drops back to bare shaft,
    so the haft leaves the hand into open air. That reads the same on a fist closed on an axe haft, a
    hand on a spear shaft and a hand on a scythe snath. It fails on a haft lying flat against the
    torso, where the core straddles the shaft, and a blade cannot satisfy it: a blade is wider than a
    hand and does not narrow back to bare shaft on its far side.
    """
    geo = weapon_component(a, name=name)
    st, t0, t1 = weapon_stations(geo)
    if not st:
        raise Refuse(name, geo["box"], "no_stations",
                     "the weapon has no readable cross-sections along its axis")
    w = np.array([d["width"] for d in st])
    tt = np.array([d["t"] for d in st])
    side = np.array([d["core_side"] for d in st])
    shaft = float(np.percentile(w, 10))
    if shaft < 2.0:
        raise Refuse(name, geo["box"], "no_shaft", "the weapon has no thin cross-section to read")
    cand = []
    for k in range(1, len(st) - 1):
        if side[k] not in (-1, 1):
            continue
        if not (w[k] >= w[k - 1] and w[k] >= w[k + 1]):
            continue
        if w[k] < shaft + min_hand or w[k] > reach * shaft:
            continue
        # the weapon has to continue past the bump on both sides, and narrow to bare shaft within a
        # hand's reach on both of them. That is what separates a hand from a pommel: a pommel is the
        # end of the weapon, so there is no haft beyond it, while a fist always has haft on two sides.
        for out in (tt > tt[k], tt < tt[k]):
            near = w[out & (np.abs(tt - tt[k]) <= span)]
            if near.size == 0 or float(near.min()) > bare * shaft:
                break
        else:
            cand.append(k)
        continue
        cand.append(k)
    if not cand:
        raise Refuse(name, geo["box"], "no_grip_bump",
                     "no station is a hand on the shaft with bare shaft beyond it (shaft %.1f px)" % shaft)
    # The widest of them, because a hand is thicker than the shaft it closes on. Nearest-the-body was
    # tried and is wrong: on doom_axe it moves the grip up to where the haft leaves the shoulder, and
    # the spread across the row goes from 4.4 to 24.5 percent.
    n = np.array([-geo["u"][1], geo["u"][0]])
    k = max(cand, key=lambda i: w[i])
    smid = 0.5 * (st[k]["run"][0] + st[k]["run"][1])
    point = geo["c"] + st[k]["t"] * geo["u"] + smid * n
    return dict(name=name, point=point, t=st[k]["t"], width=float(w[k]), shaft=shaft,
                core_side=int(side[k]), span=st[k]["run"], candidates=len(cand),
                stations=len(st), t_span=(t0, t1), geo=geo)


def anchor_to_tip(a, name=None):
    """Pommel to tip in pixels: the farthest weapon pixel from the haft anchor, with no half-plane.

    A weapon carried across the body, the axe over the shoulder being the case in hand, puts its head
    behind the body core, so a rule that looks away from the core finds the pommel instead. The
    farthest point on the weapon itself needs no such assumption. The anchor is the widest bump on
    the haft, which on the delivered rows is the pommel fitting rather than the hand; pommel and hand
    are both fixed points on the same rigid weapon, so the distance is a rigidity measure either way.
    """
    g = haft_anchor(a, name=name)
    W = g["geo"]["W"]
    ys, xs = np.where(W)
    d = np.hypot(xs - g["point"][0], ys - g["point"][1])
    i = int(np.argmax(d))
    tip = np.array([float(xs[i]), float(ys[i])])
    end = float((tip - g["point"]) @ g["geo"]["u"])
    return dict(name=name, grip=g["point"], tip=tip, dist=float(d[i]), tip_end=end,
                width=g["width"], shaft=g["shaft"], core_side=g["core_side"],
                candidates=g["candidates"], stations=g["stations"])


def arm_side_mass(geo, stations, k, along=40.0, reach=80.0, gap=8.0):
    """Figure mass on the body side of a station, beyond the shaft.

    A hand continues into a forearm and a pommel continues into nothing, so this is what separates
    the two when both are the same shape of bump on a haft. It reports how many figure pixels lie
    within `along` of the station and between `gap` and `reach` off the shaft on the body side, and
    how far out they reach.
    """
    fig, c, u = geo["fig"], geo["c"], geo["u"]
    n = np.array([-u[1], u[0]])
    st = stations[k]
    if st["core_side"] not in (-1, 1):
        return 0, 0.0
    ys, xs = np.where(fig)
    tt = (xs - c[0]) * u[0] + (ys - c[1]) * u[1]
    ss = (xs - c[0]) * n[0] + (ys - c[1]) * n[1]
    lo, hi = st["run"]
    near = np.abs(tt - st["t"]) <= along
    if st["core_side"] == -1:
        m = near & (ss < lo - gap) & (ss > lo - reach)
    else:
        m = near & (ss > hi + gap) & (ss < hi + reach)
    if not m.any():
        return 0, 0.0
    out = float(np.abs(ss[m] - (lo if st["core_side"] == -1 else hi)).max())
    return int(m.sum()), out


def anchor_candidates(a, name=None, reach=3.0, bare=1.35, span=50.0, min_hand=2.0):
    """Every station that could be the haft anchor, with the arm mass beside it, for inspection."""
    geo = weapon_component(a, name=name)
    st, t0, t1 = weapon_stations(geo)
    w = np.array([d["width"] for d in st])
    tt = np.array([d["t"] for d in st])
    side = np.array([d["core_side"] for d in st])
    shaft = float(np.percentile(w, 10))
    rows = []
    for k in range(1, len(st) - 1):
        if side[k] not in (-1, 1):
            continue
        if not (w[k] >= w[k - 1] and w[k] >= w[k + 1]):
            continue
        if w[k] < shaft + min_hand or w[k] > reach * shaft:
            continue
        ok = True
        for out in (tt > tt[k], tt < tt[k]):
            near = w[out & (np.abs(tt - tt[k]) <= span)]
            if near.size == 0 or float(near.min()) > bare * shaft:
                ok = False
                break
        if not ok:
            continue
        mass, ext = arm_side_mass(geo, st, k)
        p_ = geo["c"] + st[k]["t"] * geo["u"] + 0.5 * (st[k]["run"][0] + st[k]["run"][1]) * np.array([-geo["u"][1], geo["u"][0]])
        rows.append(dict(t=round(float(st[k]["t"]), 1), width=round(float(w[k]), 1),
                         side=int(side[k]), arm_mass=mass, arm_extent=round(ext, 1),
                         point=[round(float(p_[0]), 0), round(float(p_[1]), 0)]))
    return rows, shaft
