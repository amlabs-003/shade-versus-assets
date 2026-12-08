"""Frame operations for NERO weapon animation frames.

key_green  -> cut the pure-green background to real alpha, despill
head_anchor-> find the head by shape (crown -> neck), never a fixed band
normalize  -> scale from head height, place crown at rig crown, head centre on body centre
measure    -> per-frame numbers used as hard gates
sheet      -> one horizontal row, frames exactly 1024x1024
"""
import numpy as np
from PIL import Image

CANVAS = 1024
CROWN_Y = 68
BODY_CENTRE_X = 512
TARGET_HEAD_W = 127   # head width at canonical scale (900 px tall character)
GROUND_Y = 968


def key_green(path, despill=True):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = g - np.maximum(r, b)                      # greenness
    alpha = np.clip((40.0 - m) / 40.0, 0.0, 1.0)  # m>=40 clear, m<=0 solid
    if despill:
        limit = np.maximum(r, b)
        g2 = np.where(alpha > 0.02, np.minimum(g, limit + 6), g)
        a[..., 1] = g2
    rgba = np.dstack([a, alpha * 255.0]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def key_dark(path, thresh=48):
    """Key a near-black studio background by flood filling from the frame border."""
    from PIL import ImageDraw
    im = Image.open(path).convert("RGB")
    w, h = im.size
    marker = (255, 0, 255)
    seeds = [(1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2), (w // 2, 1), (w // 2, h - 2), (1, h // 2), (w - 2, h // 2)]
    for sd in seeds:
        px = im.getpixel(sd)
        if sum(px) > 150:
            continue
        ImageDraw.floodfill(im, sd, marker, thresh=thresh)
    a = np.asarray(im)
    bg = (a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255)
    rgb = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    alpha = np.where(bg, 0.0, 255.0)
    rgba = np.dstack([rgb, alpha]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA"), float(bg.mean())


def key_light(path, hi=242, lo=205):
    """Key a plain white studio background. The character is dark, so a luminance
    ramp from 205 to 242 gives clean edges without touching the steel of the blade."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    lum = a.max(axis=2)
    alpha = np.clip((hi - lum) / (hi - lo), 0.0, 1.0)
    rgba = np.dstack([a, alpha * 255.0]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA"), float((alpha < 0.02).mean())


def key_auto(path):
    """Green plate if the frame has one, otherwise the dark studio background."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    green = ((a[..., 1] > 150) & (a[..., 0] < 100) & (a[..., 2] < 100)).mean()
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]).max(axis=1)
    if border.mean() > 200:
        img, frac = key_light(path)
        return img, frac, "light"
    if green > 0.15:
        img, _ = key_green(path)
        return img, float(green), "green"
    img, frac = key_dark(path)
    return img, frac, "dark"


def _alpha(img):
    return np.asarray(img)[..., 3] > 24



def head_probe(img):
    """Shape-anchored head probe.

    Crown = topmost opaque row. The probe row sits 5% of the silhouette height below
    the crown, which is always inside the hair mass and above the shoulder line.
    The run through the crown column at that row gives the head width; walking back up
    that same run gives the top of the head. A narrow run means the crown is a weapon
    tip, not the head, so the probe steps down until it reaches the hair.
    """
    mask = _alpha(img)
    rows = np.where(mask.any(axis=1))[0]
    if len(rows) == 0:
        return None
    top, bottom = int(rows[0]), int(rows[-1])
    H = bottom - top
    if H < 40:
        return None
    def run_at(y, cx):
        xs = np.where(mask[y])[0]
        if len(xs) == 0:
            return None
        splits = np.where(np.diff(xs) > 1)[0]
        for r in np.split(xs, splits + 1):
            if r[0] - 2 <= cx <= r[-1] + 2:
                return int(r[0]), int(r[-1])
        return None
    cx = int(np.where(mask[top])[0].mean())
    cands = []
    for depth in (0.04, 0.05, 0.06):
        y = top + max(6, int(H * depth))
        for _ in range(40):
            if y >= bottom:
                break
            r = run_at(y, cx)
            if r and (r[1] - r[0]) >= max(30, int(H * 0.02)):
                cands.append((y, r)); break
            y += 2
    if not cands:
        return None
    probe = min(cands, key=lambda pr: pr[1][1] - pr[1][0])
    probe_y, (x0, x1) = probe
    hw = x1 - x0 + 1
    cxc = (x0 + x1) / 2.0
    # walk up the same run to the top of the head
    head_top = probe_y
    while head_top - 1 > top - 1:
        r = run_at(head_top - 1, int(cxc))
        if r is None or (r[1] - r[0] + 1) < 0.45 * hw:
            break
        head_top -= 1
        cxc = (r[0] + r[1]) / 2.0
    return {"head_w": int(hw), "head_cx": float(cxc), "head_top": int(head_top),
            "probe_y": int(probe_y), "crown_y": top, "bottom_y": bottom,
            "head_aspect": round(hw / max(1.0, probe_y - head_top), 4)}


def head_anchor(img):
    """Locate the head by shape: crown row, then the neck as the narrowest
    connected run below it, within the top third of the silhouette."""
    mask = _alpha(img)
    rows = np.where(mask.any(axis=1))[0]
    if len(rows) == 0:
        return None
    top = int(rows[0])
    bottom = int(rows[-1])
    h = bottom - top
    limit = top + max(8, int(h * 0.33))
    widths, spans = [], []
    for y in range(top, limit):
        xs = np.where(mask[y])[0]
        if len(xs) == 0:
            widths.append(0); spans.append((0, 0)); continue
        # split into runs, keep the run that overlaps the previous head run
        splits = np.where(np.diff(xs) > 1)[0]
        runs = np.split(xs, splits + 1)
        if spans and spans[-1][1] > 0:
            px0, px1 = spans[-1]
            centre = (px0 + px1) / 2.0
            best = min(runs, key=lambda r: abs((r[0] + r[-1]) / 2.0 - centre))
        else:
            best = max(runs, key=len)
        widths.append(len(best)); spans.append((int(best[0]), int(best[-1])))
    widths = np.array(widths)
    if widths.max() == 0:
        return None
    peak = int(np.argmax(widths))
    tail = widths[peak:]
    # neck: first clear minimum after the widest row of the head
    neck = None
    for i in range(peak + 2, len(tail) - 1):
        if tail[i] <= tail[i - 1] and tail[i] <= tail[i + 1] and tail[i] < widths.max() * 0.72:
            neck = peak + i
            break
    if neck is None:
        neck = peak + max(4, int(len(tail) * 0.55))
    neck_y = top + neck
    head_w = int(widths[: neck + 1].max())
    hh = max(1, neck_y - top)
    cx = (spans[peak][0] + spans[peak][1]) / 2.0
    return {
        "crown_y": top,
        "neck_y": neck_y,
        "head_h": hh,
        "head_w": head_w,
        "head_aspect": head_w / hh,
        "head_cx": cx,
        "silhouette_top": top,
        "silhouette_bottom": bottom,
    }


def silhouette(img):
    m = _alpha(img)
    rows = np.where(m.any(axis=1))[0]
    if len(rows) == 0:
        return None
    return int(rows[0]), int(rows[-1])


def normalize(img, master, lift=0, clamp=0.50):
    """Scale from the head, then place on the rig.

    master: dict with master_head_w and row_scale (canonical scale for the family master).
    lift:   authored pixels the figure is raised off the ground line (jump / fall arcs).
    """
    h = head_probe(img)
    if h is None:
        return None, None
    row_scale = float(master["row_scale"])
    raw = float(master["master_head_w"]) / h["head_w"] * row_scale
    s = min(max(raw, row_scale * (1 - clamp)), row_scale * (1 + clamp))
    w = max(1, int(round(img.width * s)))
    hh = max(1, int(round(img.height * s)))
    im = img.resize((w, hh), Image.LANCZOS)
    h2 = head_probe(im)
    sl = silhouette(im)
    if h2 is None or sl is None:
        return None, None
    dx = int(round(BODY_CENTRE_X - h2["head_cx"]))
    dy = int(round((GROUND_Y - lift) - sl[1]))
    out = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    out.alpha_composite(im, (dx, dy))
    return out, {"scale": round(s, 4), "clamped": abs(s - raw) > 1e-6,
                 "raw_scale": round(raw, 4), "lift": lift,
                 "src_head_w": h["head_w"]}


def measure(img):
    a = np.asarray(img)[..., 3]
    mask = a > 24
    cov = float(mask.mean())
    rows = np.where(mask.any(axis=1))[0]
    cols = np.where(mask.any(axis=0))[0]
    h = head_probe(img) or {}
    return {
        "coverage": round(cov, 4),
        "bbox": [int(cols[0]), int(rows[0]), int(cols[-1]), int(rows[-1])] if len(rows) else None,
        "bottom_y": int(rows[-1]) if len(rows) else None,
        "head_w": h.get("head_w"),
        "head_aspect": h.get("head_aspect"),
        "head_cx": round(h.get("head_cx", 0), 1),
        "head_top": h.get("head_top"),
        "crown_y": h.get("crown_y"),
    }


def sheet(frames, out_path):
    n = len(frames)
    s = Image.new("RGBA", (n * CANVAS, CANVAS), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        assert f.size == (CANVAS, CANVAS), f.size
        s.alpha_composite(f, (i * CANVAS, 0))
    s.save(out_path)
    return s


def contact(frames, out_path, bg=(24, 24, 28), scale=0.25):
    n = len(frames)
    cw = int(CANVAS * scale)
    c = Image.new("RGB", (n * cw, cw), bg)
    for i, f in enumerate(frames):
        t = f.resize((cw, cw), Image.LANCZOS)
        c.paste(t, (i * cw, 0), t)
    c.save(out_path)
    return c
