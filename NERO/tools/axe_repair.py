"""Repair one frame: put the master's axe head on this frame's own haft.

Why the head and not the whole weapon: the head is the only part of the weapon that sits over white
ground, so it is the only part that can be replaced without inventing pixels. The haft crosses the
coat and passes through the fist, so replacing it would mean reconstructing coat and hand the frame
never drew. Everything outside the head is left bit-identical, and the harness asserts that.

Alignment: the master's head is rotated by the difference between this frame's haft angle and the
master's, and pinned so the master's socket lands on this frame's socket. The gate measures head
drift by un-rotating with the row's haft change, so this repair is the inverse of that measure.
"""
import numpy as np

import hand_locator as HL

WHITE = 255


def body_core(info):
    """Silhouette thick enough to be body, on the haft side of the socket."""
    fig, D, p, u = info["fig"], info["D"], info["p"], info["u"]
    yy, xx = np.mgrid[0:HL.N, 0:HL.N]
    t = (xx - p[0]) * u[0] + (yy - p[1]) * u[1]
    return fig & (D > 20) & (t > info["t_socket"] + 20)


def sprite_from_master(a, info, grow=8.0):
    """The master's head as an RGBA crop, with the socket point it must be pinned by."""
    m, _ = HL.head_mask(a, info.get("name"), grow=grow)
    ys, xs = np.where(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return dict(rgb=a[..., :3].astype(np.float32)[y0:y1, x0:x1],
                alpha=m[y0:y1, x0:x1].astype(np.float32),
                origin=np.array([x0, y0], float),
                socket=info["socket"], info=info)


def warp_sprite(sp, dst_socket, dtheta_deg, shape):
    """Rotate the sprite by dtheta about its socket and drop that socket on dst_socket."""
    c, s = np.cos(np.radians(dtheta_deg)), np.sin(np.radians(dtheta_deg))
    R = np.array([[c, -s], [s, c]])
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    src = (np.stack([xx, yy], -1).reshape(-1, 2) - dst_socket) @ R + sp["socket"]
    sx = src[:, 0] - sp["origin"][0]
    sy = src[:, 1] - sp["origin"][1]
    x0 = np.floor(sx).astype(int)
    y0 = np.floor(sy).astype(int)
    fx, fy = sx - x0, sy - y0
    H, W = sp["alpha"].shape
    ok = (x0 >= 0) & (x0 < W - 1) & (y0 >= 0) & (y0 < H - 1)
    rgb = np.zeros((h * w, 3), np.float32)
    al = np.zeros(h * w, np.float32)
    for dy, dx, wgt in ((0, 0, (1 - fx) * (1 - fy)), (0, 1, fx * (1 - fy)),
                        (1, 0, (1 - fx) * fy), (1, 1, fx * fy)):
        y2 = np.clip(y0 + dy, 0, H - 1)
        x2 = np.clip(x0 + dx, 0, W - 1)
        wgt = np.where(ok, wgt, 0.0)
        al += wgt * sp["alpha"][y2, x2]
        rgb += wgt[:, None] * sp["rgb"][y2, x2]
    al = np.clip(al, 0, 1)
    rgb = np.where(al[:, None] > 0, rgb / np.maximum(al, 1e-6)[:, None], 0)
    return rgb.reshape(h, w, 3), al.reshape(h, w)


def repair_frame(a, a_master, name=None, master_info=None, grow=8.0, paste_alpha=0.02):
    """Return (repaired RGBA frame, record). Raises hand_locator.Refuse when the frame cannot be read."""
    inf = HL.anatomy(a, name)
    sp = sprite_from_master(a_master, master_info, grow=grow)
    dtheta = inf["haft_deg"] - master_info["haft_deg"]
    erase, _ = HL.head_mask(a, name, grow=grow)
    rgb, al = warp_sprite(sp, inf["socket"], dtheta, (HL.N, HL.N))
    paste = al > paste_alpha

    out = a.copy()
    out[erase, :3] = WHITE
    out[erase, 3] = 255
    base = out[..., :3].astype(np.float32)
    base = np.where(paste[..., None], rgb * al[..., None] + base * (1 - al[..., None]), base)
    out[..., :3] = np.clip(np.round(base), 0, 255).astype(np.uint8)

    rec = dict(frame=name, dtheta=round(float(dtheta), 2),
               grip=[round(float(v), 1) for v in inf["grip"]],
               haft_deg=round(float(inf["haft_deg"]), 2),
               erase_px=int(erase.sum()), paste_px=int(paste.sum()),
               white_orphan_px=int((erase & ~paste).sum()),
               erase=erase, paste=paste, info=inf, sprite=sp)
    return out, rec
