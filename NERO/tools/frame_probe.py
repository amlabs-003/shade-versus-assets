"""Compare a candidate frame against the Muse frame for the same slot.

usage: frame_probe.py <candidate.png> <muse_frame.png>

Both are read as RGBA and reduced to a silhouette the same way the gate and the audit do, so the
comparison is the same measurement the rest of the lane uses. Prints one JSON line.
"""
import json, sys
sys.path.insert(0, '/home/sandbox/projects/shade-versus-assets/NERO/tools')
import numpy as np
from PIL import Image
import head_box


def _frame(path, size=None):
    """Read a frame as RGBA, resampled to `size` when the two frames differ.

    The platform returns a 1K image at 1254 px square, not the 1024 canvas the prompt asks for, so a
    probe that assumes both frames share a canvas dies on a shape mismatch instead of reporting a
    number. The resample is recorded in the output, because every length below is then in the muse
    frame's pixels rather than in the candidate's own.
    """
    im = Image.open(path).convert('RGBA')
    if size is not None and im.size != size:
        im = im.resize(size, Image.LANCZOS)
    return np.array(im)


def load(path, size=None):
    a = _frame(path, size)
    return a, head_box._mask(a)


def geom(m):
    ys, xs = np.where(m)
    if not len(ys):
        return dict(px=0)
    return dict(px=int(m.sum()), height=int(ys.max() - ys.min() + 1),
                width=int(xs.max() - xs.min() + 1), top=int(ys.min()), bottom=int(ys.max()),
                left=int(xs.min()), right=int(xs.max()), cx=round(float(xs.mean()), 1))


def head(path, size=None):
    a = _frame(path, size)
    try:
        r = head_box.find(a)
        box = r.get('box')
        return dict(box=[int(v) for v in box] if box else None,
                    w=int(box[2] - box[0]) if box else None,
                    h=int(box[3] - box[1]) if box else None)
    except Exception as e:
        return dict(error='%s: %s' % (type(e).__name__, e))


def main(cand, muse):
    muse_size = Image.open(muse).size
    cand_size = Image.open(cand).size
    A, ma = load(cand, muse_size)
    B, mb = load(muse)
    iou = float((ma & mb).sum() / max((ma | mb).sum(), 1))
    ga, gb = geom(ma), geom(mb)
    hc, hm = head(cand, muse_size), head(muse)
    out = dict(candidate=cand, muse=muse, candidate_native_size=list(cand_size),
               compared_at=list(muse_size), iou_silhouette=round(iou, 4),
               candidate_geom=ga, muse_geom=gb, candidate_head=hc, muse_head=hm)
    if ga.get('px') and gb.get('px'):
        out['height_delta_pct'] = round(100.0 * (ga['height'] / gb['height'] - 1.0), 2)
        out['baseline_delta_px'] = ga['bottom'] - gb['bottom']
        out['centre_delta_px'] = round(ga['cx'] - gb['cx'], 1)
    if hc.get('w') and hm.get('w'):
        out['head_width_ratio'] = round(hc['w'] / hm['w'], 3)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
