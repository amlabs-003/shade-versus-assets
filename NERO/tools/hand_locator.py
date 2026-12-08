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
