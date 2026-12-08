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

import head_box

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
    out = []
    for t in range(int(t0), int(t1), step):
        q = p + t * u
        x, y = int(round(q[0])), int(round(q[1]))
        v = float(D[y, x]) if (0 <= y < N and 0 <= x < N) else -1.0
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
    cand = (fig & (D >= 3) & (D <= 11)
            & (np.arange(N)[None, :] > box[2] - 6)
            & (np.arange(N)[:, None] < 560))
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
    """Rod, socket, grip and spans for one frame, or Refuse."""
    fig = figure_mask(a)
    D = ndi.distance_transform_edt(fig)
    raw = head_box.find(a, prefer=prefer, anim=anim)
    box, hc = raw["box"], np.array(raw["head_centre"], float)
    if box is None:
        raise Refuse(name, [0, 0, 0, 0], "no_head_box", "head_box.find refused: %s" % (raw.get("reasons"),))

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
    a = np.asarray(Image.open(args.frame).convert("RGBA"))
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


def blade_mask(a, name=None, min_px=150, min_len=60.0):
    """The blade: the weapon mass on the far side of the guard, anchored at the guard.

    A blade has a real principal axis, unlike a crescent, so this path aligns on that axis. The guard
    is where the weapon stops being a shaft: the outermost point where the cross-section rises above
    1.6 times the shaft's own width. A sword's crossguard and a spear's blade base both trigger it, so
    the same rule covers both without a per-family special case. When nothing triggers it the whole
    weapon is the blade, and when there is no weapon to find it refuses by name with the box it tried,
    exactly as the head path does.
    """
    fig = figure_mask(a)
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
        if sizes[i - 1] < 300:
            continue
        m = lab == i
        ys, xs = np.where(m)
        pts_ = np.stack([xs, ys], axis=1).astype(float)
        c_ = pts_.mean(axis=0)
        w_, v_ = np.linalg.eigh(np.cov((pts_ - c_).T))
        u_ = v_[:, int(np.argmax(w_))]
        L_ = float(np.percentile((pts_ - c_) @ u_, 99) - np.percentile((pts_ - c_) @ u_, 1))
        if L_ < 200:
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
    W = best[1]
    ys, xs = np.where(W)
    box = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    pts = np.stack([xs, ys], axis=1).astype(float)
    # principal axis, oriented from the body outward so t grows towards the tip
    c = pts.mean(axis=0)
    cov = np.cov((pts - c).T)
    w_, v_ = np.linalg.eigh(cov)
    u = v_[:, int(np.argmax(w_))]
    if (c - ctr) @ u < 0:
        u = -u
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
                guard_found=guard_k is not None, weapon=best[2])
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
