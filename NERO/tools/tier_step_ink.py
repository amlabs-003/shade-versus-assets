#!/usr/bin/env python3
"""How much of the weapon changes state between two tiers?

Main's third and final form of the top-tier rule, 02:53: "at the top tier a LARGE part of the picture has to change,
and the change has to be readable without comparing details... the measurable version: the share of ink that differs
between the two tiers, not just its brightness. A pair whose differing ink is a small patch fails even when the
luminance steps up." His reason is the one the user gave twice in five words: if he cannot see it, it is not there.

STATUS: A DIAGNOSTIC, NOT THE BAR (main, 02:57). The gate is differing ink, `silhouette_step.py` at 20 points. This
instrument reads the share of ink carrying light, and it is a description of a step rather than a verdict on it.

It is now hue-aware, which it was not when the ruling was made. The first version counted a pixel as lit on an absolute
luminance of 160, a number taken from twin_fangs' bright palette: on shadow_blade, a dark-red family, it reported 2 to 4
percent lit and could not tell a lit flat from a dark one, and a per-family threshold adjusted after the fact would be
an instrument that agrees with whoever holds it. The lit test now reads the family's own declared glow hue, requires
colour as well as brightness, and measures value against the frame's own range. It reproduces all three known answers
and separates them wider than the absolute version did: twin_fangs tier 2 to tier 3 reads +0.5 points against +5.5
before, and tier 1 to tier 2 reads +52.9. shadow_blade now reads 5.1 / 13.9 / 16.7 percent across the delivered set
instead of 2 to 4.

What it still cannot do: a family whose unlit material shares its glow hue reads a non-zero floor. twin_fangs' unlit
tier 1 reads 20.9 percent because charcoal-ember is an orange material, so the number is a step between two frames and
never an absolute claim that a frame is lit.

WHAT THIS MEASURES, AND WHAT IT REFUSES TO MEASURE
The first reading of "share of ink that differs" was a pixelwise comparison of the two frames: pixels whose luminance
moved by a threshold, or whose ink membership changed, over the union of their ink. On the delivered frames that does
not reproduce the answers we already know. twin_fangs tier 2 to tier 3, the pair he rejected as no difference, scores
68.5% at a 40-level threshold, while shadow_blade tier 1 to tier 2 scores 53.9%; a coarse-cell version of the same idea
inverts it the same way (59.3% against 39.1% on a 32x32 grid). The reason is structural and not a tuning problem: two
tiers are independent drawings, so a pixelwise difference mostly measures "this was drawn again", and it cannot tell a
redraw from a change. A measure that scores the rejected pair above a pair that reads as a change is not a measure, so
that definition is recorded here as rejected rather than used.

What does reproduce the known answers is the share of the weapon's own ink that carries light in each frame, and the
step between consecutive tiers. It is the same quantity read in a way two independent drawings can support: it does not
need the two frames to line up pixel for pixel, and it answers the question the eye asks, which is how much of the
picture changed state. twin_fangs goes 6.5 / 44.7 / 50.2 (steps +38.3 and +5.5), shadow_blade goes 2.2 / 3.4 / 3.6
(steps +1.2 and +0.2). The rejected pair is an order of magnitude below the pair that reads.

LIT_MIN is not chosen here. It is the threshold the draw lane's own recorded numbers imply: at 160 the shares are
0.0647, 0.4472 and 0.5022, which are the bright_fraction values in
NERO/manifests/tier_identity_twin_fangs_redraw_set_2026-12-10.json to four decimals. That is this instrument's
known-answer check on its own threshold, and it is checked on every run.

LIMITS. A step that changes the silhouette but adds little lit area - a thin flare past a tip - scores low here even
though the outline changed, so this is one of the two questions and not both; light_step_check.py reads the sentence
for the boundary crossing and this reads the delivered frame for the share. A tier that rearranges a large lit area
without changing how much is lit also scores low, and that is the case worth arguing about when it appears.
"""
import glob, json, os, sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ALPHA_MIN = 24          # the ink threshold the extent manifest uses
LIT_MIN = 160           # reproduces the recorded bright_fraction values; see the docstring
BAR_POINTS = 20.0       # a fifth of the weapon's ink must change state; the known answers sit at +5.5 and +38.3
SETS = "NERO/manifests/tier_identity_*_redraw_set_*.json"

# (label, family, lower path, upper path, recorded answer, where the answer comes from)
KNOWN = [
    ("twin_fangs t2->t3", "twin_fangs",
     "NERO/weapons/twin_fangs/t2/weapon_twin_fangs_t2_sprite_v04.png",
     "NERO/weapons/twin_fangs/t3/weapon_twin_fangs_t3_sprite_v06.png", False,
     "the user, 02:50, on the delivered pair: no difference between tier 2 and tier 3"),
    ("twin_fangs t1->t2", "twin_fangs",
     "NERO/weapons/twin_fangs/t1/weapon_twin_fangs_t1_sprite_v06.png",
     "NERO/weapons/twin_fangs/t2/weapon_twin_fangs_t2_sprite_v04.png", True,
     "unlit to lit across the whole blade, delivered and never questioned"),
    ("shadow_blade t2->t3", "shadow_blade",
     "NERO/weapons/shadow_blade/t2/weapon_shadow_blade_t2_sprite_v03.png",
     "NERO/weapons/shadow_blade/t3/weapon_shadow_blade_t3_sprite_v03.png", False,
     "the draw lane's boundary test: no light leaves the weapon, the model lit the guard openwork instead"),
]

# The threshold check: the shares this instrument computes at LIT_MIN on this set must be the bright_fraction values the
# delivery record already carries.
RECORDED_BRIGHT = ("NERO/manifests/tier_identity_twin_fangs_redraw_set_2026-12-10.json",
                   {"t1": 0.0647, "t2": 0.4472, "t3": 0.5022})


# The hue-aware test, which is the one this instrument was told to grow: a pixel carries the weapon's light when it is
# the weapon's own glow hue, has colour rather than only brightness, and sits high in the frame's own value range. The
# colour test is what an absolute luminance cannot do - a dark-red flat is a lit surface with a low value, and a dark
# blade with bright grey lines on it is unlit with a high one.
HUE_DEG = {"red": 0, "crimson": 350, "orange": 25, "amber": 40, "yellow": 55, "green": 120, "teal": 180, "cyan": 190,
           "blue": 220, "violet": 275, "purple": 285, "pink": 330, "white": None}
HUE_TOL = 35
CHROMA_MIN = 0.30
VALUE_REL = 0.45


def hsv(path):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(np.float32) / 255.0
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    mx = a[:, :, :3].max(axis=2)
    mn = a[:, :, :3].min(axis=2)
    d = mx - mn
    sat = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0.0)
    hue = np.zeros_like(mx)
    m = (mx == r) & (d > 0); hue[m] = ((g - b)[m] / d[m]) % 6
    m = (mx == g) & (d > 0); hue[m] = ((b - r)[m] / d[m]) + 2
    m = (mx == b) & (d > 0); hue[m] = ((r - g)[m] / d[m]) + 4
    return a[:, :, 3] * 255.0, hue * 60.0, sat, mx


def glow_hue(fam):
    """The family's declared glow, read for its hue name. Refuses rather than defaulting: a family with no declared hue
    would silently be measured against red."""
    import weapon_model as W
    words = [w.strip(",") for w in str(W.glow(fam)).lower().replace(";", " ").split()]
    for w in words:
        if w in HUE_DEG:
            return w
    raise SystemExit("tier_step_ink: no hue name in %r's declared glow (%r)" % (fam, W.glow(fam)))


def luminance(path):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(np.float32)
    return a[:, :, 3], 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]


def lit_share_absolute(path):
    """The first definition: an absolute luminance threshold. Kept only because the recorded bright_fraction values were
    measured this way, so it is the check on the threshold and not a reading of a dark palette."""
    alpha, lum = luminance(path)
    ink = alpha >= ALPHA_MIN
    return 100.0 * float(((lum >= LIT_MIN) & ink).sum()) / max(int(ink.sum()), 1)


def lit_share(path, fam):
    """Hue-aware: the share of the weapon's ink carrying the weapon's own light."""
    alpha, hue, sat, val = hsv(path)
    ink = alpha >= ALPHA_MIN
    if not ink.any():
        return 0.0
    target = HUE_DEG[glow_hue(fam)]
    if target is None:
        p99 = float(np.percentile(val[ink], 99))
        lit = ink & (sat < CHROMA_MIN) & (val >= 0.6 * p99)
    else:
        dist = np.abs((hue - target + 180.0) % 360.0 - 180.0)
        p99 = float(np.percentile(val[ink], 99))
        lit = ink & (dist <= HUE_TOL) & (sat >= CHROMA_MIN) & (val >= VALUE_REL * p99)
    return 100.0 * float(lit.sum()) / max(int(ink.sum()), 1)


def delivered_pairs():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, SETS))):
        d = json.load(open(f))
        # Two record shapes in the tree: the draw lane writes "sprites" with a path, and the newer set writes "tiers"
        # with a file. A reader that knew only one shape silently dropped a family from the table, which is the kind of
        # gap that makes a measure look like it passed.
        rows = d.get("sprites") or d.get("tiers") or []
        by = {s["tier"]: (s.get("path") or s.get("file")) for s in rows}
        for lo, hi in (("t1", "t2"), ("t2", "t3")):
            if lo in by and hi in by:
                out.append((d.get("family", "?"), lo, hi, by[lo], by[hi]))
    return out


def main():
    bad = 0
    print("threshold check (absolute definition): shares at LIT_MIN=%d against the recorded bright_fraction" % LIT_MIN)
    path, recorded = RECORDED_BRIGHT
    d = json.load(open(os.path.join(ROOT, path)))
    by = {s["tier"]: s["path"] for s in d["sprites"]}
    for t, want in sorted(recorded.items()):
        got = lit_share_absolute(os.path.join(ROOT, by[t])) / 100.0
        ok = abs(got - want) <= 0.0006
        print("  %-3s computed %.4f  recorded %.4f  %s" % (t, got, want, "reproduces" if ok else "DISAGREES"))
        bad += 0 if ok else 1

    print("\nknown answers, read hue-aware (the share of the weapon's ink carrying its own glow hue)")
    for label, fam, lo, hi, want, why in KNOWN:
        step = lit_share(os.path.join(ROOT, hi), fam) - lit_share(os.path.join(ROOT, lo), fam)
        got = step >= BAR_POINTS
        print("  %-22s step %+6.1f points  reads %-4s recorded %-4s  %s"
              % (label, step, "pass" if got else "fail", "pass" if want else "fail",
                 "reproduces" if got == want else "DISAGREES WITH ITS RECORDED ANSWER"))
        if got != want:
            bad += 1
        if want:
            print("      recorded because: %s" % why)

    print("\nevery delivered pair in the tree, bar %.0f points" % BAR_POINTS)
    print("%-13s %-6s %-8s %-8s %s" % ("family", "step", "lower", "upper", "step in points"))
    for fam, lo, hi, plo, phi in delivered_pairs():
        a, b = lit_share(os.path.join(ROOT, plo), fam), lit_share(os.path.join(ROOT, phi), fam)
        print("%-13s %-6s %7.1f%% %7.1f%%  %+6.1f  %s" % (fam, lo + "->" + hi, a, b, b - a,
                                                          "reads" if b - a >= BAR_POINTS else "small patch"))
    print("\nA measure of the delivered frames, not of the drawing's intent: the sentence that asks for the change is")
    print("light_step_check.py's question, and this one is whether the frame delivered the change.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
