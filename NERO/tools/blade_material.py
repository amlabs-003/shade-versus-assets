"""Blade material gate: does a drawn frame carry the family's blade, or a different weapon?

Written because three Twin Fangs RUN frames came back with both blades in gold and flame, and every
existing gate passed them: on the ground line, inside the canvas, right size, right silhouette. The
defect was material, and material was being judged by eye on a contact sheet at one-eighth scale,
which is where a gold blade looks like a dark one.

WHAT ACTUALLY SEPARATES THE DEFECT, measured before choosing a criterion

  frame set                     gold share   red-edge share   red-edge hue
  t1 sprite (the reference)         0.1 %     8.8 %            2 deg
  correct frames (8 of them)      0.8-1.6 %   11.1-18.0 %    355-0 deg
  the three gold frames           8.9-9.3 %   11.1-13.4 %    358-359 deg

So the red-edge share does not separate them: the gold frames sit inside the same 11 to 18 percent
band as the correct ones, and a 0.6x to 1.4x band around the sprite's 8.8 percent would fail the
correct frames (1.25 to 2.03x) while catching only one of the three bad ones. The red-edge hue does
not separate them either, once the mean is taken as a circular mean instead of a naive one across
the 0/360 wrap: everything with a red edge lands within 7 degrees of the sprite whatever the rest of
the blade is doing.

The gold-band share separates them by a factor of six. That is the gate. The other two numbers are
reported on the same line, because the next person should see what was measured and why the gate is
where it is rather than trusting a threshold.

CRITERIA

  gold share    a frame fails when its share of lit pixels in the gold band (hue 20-55, saturation
                above 0.35, value above 0.35) exceeds both three times the sprite's share and the
                sprite's share plus two percentage points. Against a sprite at 0.1 percent that is a
                floor of 2.1 percent: correct frames at 0.8 to 1.6 pass, gold frames at 8.9 to 9.3
                fail by four times over.

  measurability  a frame whose red mask cannot be built (under 200 red pixels or 0.2 percent of lit
                pixels) is a named failure, not a pass. "Cannot measure" is not "matches". The same
                applies to the sprite: with no reference there is no gate.

Luminance is deliberately not a discriminator. The character is nearly black, and the boot highlights
that a bad key punched out were the brightest thing on the figure, so a luminance band here would
fail on armour rather than on the blade.
"""

import numpy as np
from PIL import Image

RED_MIN_PIXELS = 200
RED_MIN_SHARE = 0.2          # percent of lit pixels
GOLD_RATIO = 3.0
GOLD_MARGIN_PTS = 2.0
BASELINE_RATIO = 1.6        # a frame may sit this far above its family's accepted rows
HUE_TOLERANCE_DEG = 10.0


def _hsv(rgba):
    a = np.asarray(rgba, dtype=float)
    rgb = a[..., :3] / 255.0
    alpha = a[..., 3] if a.shape[-1] == 4 else np.full(a.shape[:2], 255.0)
    mx = rgb.max(2)
    mn = rgb.min(2)
    df = mx - mn
    h = np.zeros_like(mx)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    m = df > 1e-6
    i = (mx == r) & m
    h[i] = ((g[i] - b[i]) / df[i]) % 6
    i = (mx == g) & m
    h[i] = ((b[i] - r[i]) / df[i]) + 2
    i = (mx == b) & m
    h[i] = ((r[i] - g[i]) / df[i]) + 4
    h *= 60.0
    sat = np.where(mx > 0, df / np.maximum(mx, 1e-6), 0.0)
    return h, sat, mx, alpha > 16


def _circular_hue(degrees):
    if not degrees.size:
        return float('nan')
    a = np.radians(degrees)
    return float(np.degrees(np.arctan2(np.sin(a).mean(), np.cos(a).mean())) % 360.0)


def _hue_gap(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def metrics(path):
    h, sat, val, solid = _hsv(Image.open(path).convert('RGBA'))
    lit = solid & (val > 0.12)
    red = solid & ((h < 15) | (h > 345)) & (sat > 0.45) & (val > 0.30)
    gold = solid & (h >= 20) & (h <= 55) & (sat > 0.35) & (val > 0.35)
    n = max(int(lit.sum()), 1)
    return dict(path=str(path), lit=n, red_px=int(red.sum()),
                red_share=100.0 * float(red.sum()) / n,
                red_hue=_circular_hue(h[red]),
                gold_share=100.0 * float(gold.sum()) / n)


def baseline(family, repo_root):
    """The gold share an accepted row of this family measured, or None.

    The sprite is a weapon on a plain plate; a delivered frame is a character wearing gold fracture
    lines on the armour by design. Measured on shadow_blade RUN: the sprite carries 0.04 percent and
    the frames carry 1.5 to 1.8, so a sprite-only floor of 2.04 percent would pass them by 0.2 and
    fail the first frame whose armour catches a little more light. The sprite still decides whether
    the family's blade has any gold at all; the accepted row decides how much gold a correct frame
    of this character carries.
    """
    import json, os
    path = os.path.join(repo_root, "NERO", "weapons", family, "material_baseline.json")
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def check(family, frames, sprite, repo_root=None):
    """Per-frame verdicts for a row against the family's sprite and its accepted baseline."""
    ref = metrics(sprite)
    out = dict(family=family, sprite=ref, frames=[], ok=True, failures=[])
    threshold = max(GOLD_RATIO * ref['gold_share'], ref['gold_share'] + GOLD_MARGIN_PTS)
    base = baseline(family, repo_root) if repo_root else None
    out['baseline'] = base
    if base and base.get('gold_share_max') is not None:
        threshold = max(threshold, BASELINE_RATIO * float(base['gold_share_max']))
        out['calibration'] = (f"floor raised to {threshold:.2f} percent by the family baseline: "
                              f"{base['gold_share_max']} percent measured on {base.get('source_row')}")
    else:
        out['calibration'] = ("sprite-only floor: no accepted row recorded for this family yet, so "
                             "the floor does not yet allow for the gold the costume carries")
    out['gold_threshold'] = threshold
    if ref['red_px'] < RED_MIN_PIXELS or ref['red_share'] < RED_MIN_SHARE:
        out['ok'] = False
        out['failures'].append(
            f"{family}: cannot measure, the sprite's own red edge is {ref['red_px']} px at "
            f"{ref['red_share']:.2f} percent of lit pixels, too small to set a reference")
        return out['ok'], out
    for p in frames:
        m = metrics(p)
        rec = dict(m)
        rec['gold_ratio'] = (m['gold_share'] / ref['gold_share']) if ref['gold_share'] else float('inf')
        rec['hue_gap'] = _hue_gap(m['red_hue'], ref['red_hue'])
        rec['share_ratio'] = (m['red_share'] / ref['red_share']) if ref['red_share'] else float('nan')
        why = []
        if m['red_px'] < RED_MIN_PIXELS or m['red_share'] < RED_MIN_SHARE:
            why.append(f"cannot measure: {m['red_px']} red px, {m['red_share']:.2f} percent of lit "
                       f"pixels, under the {RED_MIN_SHARE} percent floor")
        elif m['gold_share'] > threshold:
            why.append(f"gold share {m['gold_share']:.1f} percent of lit pixels is {rec['gold_ratio']:.1f}x "
                       f"the sprite's {ref['gold_share']:.1f}, over the {threshold:.1f} percent floor: "
                       f"the blade is not this family's blade")
        rec['ok'] = not why
        rec['why'] = why
        out['frames'].append(rec)
        if why:
            out['ok'] = False
            out['failures'].append(f"{family} {p}: " + '; '.join(why))
    return out['ok'], out


def line(report):
    """One line per row, the way the other gates print."""
    f = report['frames']
    if not f:
        return f"blade material: {report['family']}: nothing to measure"
    gold_lo = min(x['gold_share'] for x in f)
    gold_hi = max(x['gold_share'] for x in f)
    worst_hue = max(x['hue_gap'] for x in f)
    state = 'pass' if report['ok'] else 'FAIL'
    return (f"blade material: {report['family']}: {state}, gold share {gold_lo:.1f} to {gold_hi:.1f} "
            f"percent against the sprite's {report['sprite']['gold_share']:.1f} "
            f"(floor {report['gold_threshold']:.1f}), worst red-edge hue gap {worst_hue:.0f} deg")
