#!/usr/bin/env python3
"""Key the flat magenta backdrop out of generated art, normalise it onto the NERO
rig, write the final PNGs, measure them, and emit measured.json."""
import os, sys, json, hashlib, glob
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import nero_data as D

RAW = "/downloads"
OUT = os.path.join(HERE, "measured.json")

def path_for(key):
    if key == "base_body":
        return "base/body/nero_body_base_side_v01.png"
    if key == "base_head_face":
        return "base/body/nero_head_face_identity_side_v01.png"
    if key == "base_hair":
        return "base/body/nero_hair_side_v01.png"
    if key.startswith("armor_"):
        body = key[len("armor_"):]
        fam, t = body.rsplit("_t", 1)
        return f"armor/{fam}/t{t}/armor_{fam}_t{t}_showcase_front_v01.png"
    if key.startswith("weapon_"):
        body = key[len("weapon_"):]
        fam, t = body.rsplit("_t", 1)
        return f"weapons/{fam}/t{t}/weapon_{fam}_t{t}_sprite_v01.png"
    raise SystemExit("unknown key " + key)

PLACEMENT = {
    "base_body": ("full_body", 900, 968),
    "base_head_face": ("head", 210, 56),
    "base_hair": ("head", 230, 44),
}

def placement(key):
    if key in PLACEMENT:
        return PLACEMENT[key]
    if key.startswith("armor_"):
        return ("full_body", 900, 968)
    return ("weapon", 900, None)

def key_out(rgb):
    a = rgb.astype(np.float32)
    patch = 24
    corners = np.concatenate([
        a[:patch, :patch].reshape(-1, 3), a[:patch, -patch:].reshape(-1, 3),
        a[-patch:, :patch].reshape(-1, 3), a[-patch:, -patch:].reshape(-1, 3)])
    bg = np.median(corners, axis=0)
    dist = np.sqrt(((a - bg) ** 2).sum(axis=2))
    magenta_bg = bool(bg[0] > 180 and bg[2] > 180 and bg[1] < 140)
    if magenta_bg:
        g_ok = a[:, :, 1] < 150
        strong = (a[:, :, 0] > 170) & (a[:, :, 2] > 170) & g_ok & (dist < 120)
        soft = np.clip((dist - 55.0) / 75.0, 0.0, 1.0)
        alpha = np.where(strong, soft, 1.0)
    else:
        alpha = np.clip((dist - 40.0) / 60.0, 0.0, 1.0)
    alpha8 = (alpha * 255).round().astype(np.uint8)
    return np.dstack([rgb, alpha8]).astype(np.uint8), bg, ("magenta key" if magenta_bg else "distance key")

def despill(arr):
    a = arr.astype(np.float32)
    r, g, b, al = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
    edge = (al > 4) & (al < 250)
    cap = np.minimum(r, b)
    g2 = np.where(edge, np.maximum(g, cap - 40), g)
    a[:, :, 1] = np.clip(g2, 0, 255)
    return a.astype(np.uint8)

def normalise(rgba, mode, target, anchor):
    im = Image.fromarray(rgba, "RGBA")
    alpha = np.array(im)[:, :, 3]
    ys, xs = np.where(alpha > 8)
    if len(ys) == 0:
        raise SystemExit("empty key")
    top, bot, left, right = ys.min(), ys.max(), xs.min(), xs.max()
    subject = im.crop((int(left), int(top), int(right) + 1, int(bot) + 1))
    sw, sh = subject.size
    scale = (target / max(sw, sh)) if mode == "weapon" else (target / sh)
    nw, nh = max(1, round(sw * scale)), max(1, round(sh * scale))
    subject = subject.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    x = (1024 - nw) // 2
    y = (1024 - nh) // 2 if mode == "weapon" else (anchor if mode == "head" else anchor - nh)
    if y < 0:
        y = 0
    if x < 0 or y + nh > 1024 or x + nw > 1024:
        raise SystemExit("subject does not fit the frame after scaling")
    canvas.alpha_composite(subject, (int(x), int(y)))
    return canvas, {"scale": round(scale, 5), "placed_at": {"x": int(x), "y": int(y)}, "placed_size": {"w": nw, "h": nh}}

def measure(im, path):
    arr = np.array(im)
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 8)
    bbox = {"x": int(xs.min()), "y": int(ys.min()), "w": int(xs.max() - xs.min() + 1), "h": int(ys.max() - ys.min() + 1)}
    total = alpha.size
    transparent = int((alpha == 0).sum())
    corners = [int(alpha[0, 0]), int(alpha[0, -1]), int(alpha[-1, 0]), int(alpha[-1, -1])]
    return {
        "width": im.size[0], "height": im.size[1], "mode": im.mode,
        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
        "alpha_transparent_px": transparent,
        "alpha_opaque_px": int((alpha == 255).sum()),
        "subject_coverage": round(1.0 - transparent / total, 4),
        "bbox": bbox, "corner_alpha": corners,
        "alpha_verified": bool(transparent > 0 and int((alpha == 255).sum()) > 0 and max(corners) == 0),
        "normalized": True,
    }

def main():
    measured = json.load(open(OUT)) if os.path.exists(OUT) else {}
    done = []
    for raw in sorted(glob.glob(os.path.join(RAW, "raw_*.png"))):
        key = os.path.basename(raw)[4:-4]
        try:
            rel = path_for(key)
        except SystemExit:
            continue
        im0 = Image.open(raw).convert("RGB")
        rgba, bg, keynote = key_out(np.array(im0))
        rgba = despill(rgba)
        mode, target, anchor = placement(key)
        im, place = normalise(rgba, mode, target, anchor)
        dest = os.path.join(N, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        im.save(dest, "PNG")
        m = measure(im, dest)
        m.update({"source": os.path.basename(raw), "key": keynote,
                  "bg_colour": [int(v) for v in bg], "placement": place})
        measured[key] = m
        done.append((key, m["bbox"], m["subject_coverage"], m["alpha_verified"]))
    json.dump(measured, open(OUT, "w"), indent=1)
    for d in done:
        print(d)
    print("processed", len(done), "total measured", len(measured))

if __name__ == "__main__":
    main()
