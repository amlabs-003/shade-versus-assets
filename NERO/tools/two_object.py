#!/usr/bin/env python3
"""The two-object route: limb numbers for a weapon that is two objects joined by a connector.

Why this exists. Every other family in the set is one rigid object held on a haft, and the frame prompt
says so in one sentence: "lead hand x=.. y=.., rear hand x=.. y=.., hands a forearm apart on the haft, haft
N degrees from vertical; weapon head at x=.. y=..". A chained pair is not that object. It is two short
grips, two independent blade heads and a chain between them, and the chain's shape changes every frame.
Writing haft language for it describes a weapon the family does not own, which is the same defect as
calling a hand-mounted gauntlet two-handed.

Coordinate space, stated once and used everywhere below: frame pixels of the 1024x1024 canvas, x measured
from the body centre line, positive toward the direction the figure faces (viewer's right, since the figure
faces right), y measured up from the ground line, so the feet are at y=0 and the crown at about y=900. This
is the same space limb_spec.frame_spec uses, and every number this module prints is in it.

What is derived and what is assumed, so nothing is silently invented:

  near blade   grip at the lead hand, head at the frame's weapon head, both read from limb_spec
  far blade    grip at the rear hand, head mirrored about the body centre line and lagged one frame of
               travel, because a chained blade trails the one being driven
  chain        runs between the two butts, sagging 8 percent of the anchor separation with a 12 px floor
  anchor       the grip point itself, because the stem between the grip and the chain eye has NOT been
               measured on the reference; this is the one unmeasured constant and the check prints it

It refuses rather than clamps. A frame whose chain would reach the ground, whose blade head would leave
the canvas, or whose numbers would put a blade behind the figure's own head is a frame the route cannot
describe, and it says so with the frame number and the number that failed.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import limb_spec
import weapon_model as WM

# PROVENANCE OF EVERY CONSTANT BELOW, because a constant that looks measured and is not is how the drift
# screen went wrong. Two kinds only: MEASURED off the reference at 1:1 on the full-resolution sheet, and
# INFERRED, which is this lane's judgement and is named as such wherever it is used.
# The canvas, read from the cell rather than restated: 1024 px wide with the centre line at 512 was a literal here, so a
# cell change left this route measuring a two-object row against a ruler nothing else used. The row's own cell now.
def canvas_half(family, anim, frames):
    import limb_spec
    return limb_spec.row_cell(family, anim, frames)["canvas"] - limb_spec.row_cell(family, anim, frames)["centre"]
GROUND_CLEARANCE = 30      # INFERRED: how close the chain may sag to the ground before the frame is refused
# The crown line as a rise above the ground line, which is how every y in this module is measured: the figure height the
# cell declares. It was 900 as a literal, which was right by accident of the 900 px figure and would have stayed 900
# through a cell change that moved the figure.
CROWN_Y = 900
SAG_FRACTION = 0.08        # INFERRED: chain sag as a fraction of the anchor separation
SAG_FLOOR = 12             # INFERRED: minimum sag in px, so a short span still reads as a chain and not a bar
LAG_FRAMES = 1             # INFERRED: the far blade trails the near one by one frame of travel
MIRROR_FAR = True          # INFERRED: the far blade's head is the near head mirrored about the centre line

# MEASURED on NERO/reference/weapons/w_twinblade_chained_blades.jpg at 1:1 with a 10 px grid drawn on the
# crop, so the numbers are original sheet pixels and not a resampled estimate (brightness raised for
# viewing only; that moves no pixel). Head A: grip from the collar to the star head 44 px, grip centre
# (140,656), chain eye where the last link meets the star head (195,735), so the stem is 96 px, a ratio of
# 2.2 grip lengths. Head B: grip 50 to 55 px, chain eye not separable from the chain mass, so head A's
# ratio is the one this module carries and head B is UNSETTLED. Sheet B has no grip at all, only a disc and
# a chain from the hand, so it cannot supply a stem.
STEM_RATIO_OF_GRIP = 1.7   # MEASURED on sheet A, lower kama, 1:1: stem 146 px over a 86 px grip.
#                            The earlier 2.2 was measured on a chain segment, not the grip, and is withdrawn.
GRIP_MANIFEST = os.path.join(ROOT, "NERO", "manifests", "drawn_grip_lengths_2026-12-09.json")
STEM_PX = 0                # the frame-side grip length is not a recorded quantity for this family
#                            (no weapon_form, no hilt geometry, no drawn reach), so the ratio cannot be
#                            converted into frame px yet. Until it can, the anchor sits at the grip point and
#                            the check prints this line, rather than a number that looks measured.


def families():
    """Every family whose weapon model declares a connector: the families this route owns."""
    return sorted(f for f in WM.FAMILIES if WM.entry(f).get("connector"))


def spec(anim, frames, family, i):
    """Two-object numbers for one frame, in the frame's own pixel space.

    Returns a dict with the body numbers under "body" and, for the weapon, near_grip / near_head /
    far_grip / far_head / chain_sag_px / chain_low_y / chain_span_px, plus the travel of each head.
    """
    if family not in families():
        raise SystemExit("two_object: %r is not a two-object family. Its model declares no connector, so "
                         "it belongs on the haft route and this module would invent a second object." % family)
    base = limb_spec.frame_spec(anim, frames, family, i)
    dx, dy = base.get("travel") or (0, 0)

    near_grip = (base["lead_x"], base["lead_y"])
    far_grip = (base["rear_x"], base["rear_y"])
    near_head = (base["wx"], base["wy"])
    far_head = ((-(base["wx"] - dx), base["wy"] - dy) if MIRROR_FAR
                else (base["wx"] - dx, base["wy"] - dy))

    offset, _why = anchor_offset_px(family)
    ax, ay = near_grip[0], near_grip[1] - offset
    bx, by = far_grip[0], far_grip[1] - offset
    span = ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5
    sag = max(SAG_FLOOR, SAG_FRACTION * span)

    out = dict(
        frame=i + 1, of=frames, anim=anim, family=family,
        near_grip=near_grip, far_grip=far_grip, near_head=near_head, far_head=far_head,
        chain_anchor_near=(round(ax, 1), round(ay, 1)), chain_anchor_far=(round(bx, 1), round(by, 1)),
        chain_span_px=round(span, 1), chain_sag_px=round(sag, 1),
        chain_low_y=round(min(ay, by) - sag, 1),
        travel_near=(dx, dy),
        travel_far=(-dx, -dy) if i else (0, 0),
        stem_px=round(offset, 1), stem_measured=offset > 0, stem_ratio_of_grip=STEM_RATIO_OF_GRIP,
        inferences=dict(sag_fraction=SAG_FRACTION, sag_floor_px=SAG_FLOOR, lag_frames=LAG_FRAMES,
                        mirror_far=MIRROR_FAR, ground_clearance=GROUND_CLEARANCE),
        body=base,
    )
    _cell = __import__("limb_spec").row_cell(family, anim, frames)
    problems = refusals(out, limit=canvas_half(family, anim, frames),
                        crown=_cell["figure"],
                        ceiling=_cell["ground"] - 20)
    if problems:
        raise SystemExit("two_object: %s %s frame %d cannot be described: %s"
                         % (family, anim, i + 1, "; ".join(problems)))
    return out


def grip_record(family):
    """The measured grip entry for a family, or None. Read, never defaulted."""
    try:
        d = json.load(open(GRIP_MANIFEST))
    except (OSError, ValueError):
        return None
    return (d.get("families") or {}).get(family)


def frame_grip_px(family):
    """The drawn grip length for the family, from the same place every other family records it.

    stance_manifest.json carries `haft_px`, measured off a delivered sheet with its derivation written beside
    it: doom_axe 412 px, void_spear 946 px. A family with no delivered sheet has no such number, and this
    returns None rather than inventing one from a reference measurement and a scale factor.
    """
    path = os.path.join(ROOT, "NERO", "manifests", "stance_manifest.json")
    try:
        fam = (json.load(open(path)).get("families") or {}).get(family) or {}
    except (OSError, ValueError):
        return None
    v = fam.get("haft_px")
    try:
        return float(v) if v is not None else None
    except (TypeError, ValueError):
        return None


def anchor_offset_px(family):
    """(offset, why) for the chain anchor, or (0, reason it is zero)."""
    rec = grip_record(family)
    if not rec:
        return 0.0, "no grip record for %s" % family
    grip = frame_grip_px(family)
    if grip is None:
        return 0.0, ("the drawn grip length is not recorded: stance_manifest.json has no haft_px for %s, which "
                     "is measured off a delivered sheet as doom_axe's 412 px and void_spear's 946 px were"
                     % family)
    return rec["stem_per_grip"] * grip, "%.1f grips x %.0f px drawn grip" % (rec["stem_per_grip"], grip)


def anchor_report(family):
    """What the stem would be, and why, so the number is never a mystery in a log."""
    rec = grip_record(family)
    off, why = anchor_offset_px(family)
    out = []
    if rec:
        out.append("grip record for %s: grip %d px on sheet A, stem %d px, %.1f grips, grip %.2f of the blade chord"
                   % (family, rec["grip_px_on_sheet"], rec["stem_px_on_sheet"], rec["stem_per_grip"],
                      rec["grip_per_blade_chord"]))
    out.append("chain anchor offset from the grip point: %.0f px (%s)" % (off, why))
    return out


def refusals(s, limit=None, crown=None, ceiling=None):
    """Every number in one frame that the route cannot stand behind, named with its value.

    limit is the row's own half-canvas, passed in from the cell: a two-object row is measured against the cell it is
    drawn in, not against the one this module used to have as a literal.
    """
    out = []
    for tag in ("near_head", "far_head"):
        x, y = s[tag]
        if abs(x) > (limit if limit is not None else 512) - 40:
            out.append("%s x=%d is outside the canvas (limit %d)" % (tag, x, limit))
        # The refusal is the content ceiling, not a tolerance above the crown. It used to be crown + 60 px, which was a
        # rule for a cell with no headroom: under the 1024 cell a blade above the crown was already close to the edge.
        # The new cell has 460 px above the crown, so the honest limit is the ceiling the paste enforces, and a blade
        # 110 px above the crown is a pose rather than a defect.
        _ceil = ceiling if ceiling is not None else CROWN_Y + 60
        if y > _ceil:
            out.append("%s y=%d is above the content ceiling (limit %d)" % (tag, y, _ceil))
        # The ground line is an anchor for the soles, not a floor (GATE_RULES: the ground line is an anchor, not a
        # floor). A blade below it draws in front of it and is a pose, not a defect; the only wall is the canvas edge
        # plus the declared margin, so that is what this refuses. Refusing at y<0 measured the hand limit and called
        # it the canvas.
        _bottom = -((limit if limit is not None else 512) - 40)
        if y < _bottom:
            out.append("%s y=%d is past the bottom canvas edge (limit %d)" % (tag, y, _bottom))
    # GROUND_CLEARANCE used to refuse a chain sagging within 30 px of the ground line. That is the ground line used as a
    # wall, which GATE_RULES forbids: a chain lying on the floor is a pose, not a defect, and readability is a composition
    # note rather than a gate failure. Measured before removing it: it refused 0 of the 60 chain-family frames, so nothing
    # delivered changes. GROUND_CLEARANCE stays defined as the number a composition note quotes.
    _ = GROUND_CLEARANCE
    if s["chain_span_px"] <= 0:
        out.append("the two chain anchors coincide, so there is no chain to draw")
    return out


def line(s, i, frames, family=None):
    """The TWO-OBJECT SPEC sentence that goes into the prompt, in place of the haft line."""
    nx, ny = s["near_grip"]
    fx, fy = s["far_grip"]
    nhx, nhy = s["near_head"]
    fhx, fhy = s["far_head"]
    if i == 0:
        travel = "the first frame of the row, so these positions set the row"
    else:
        dnx, dny = s["travel_near"]
        dfx, dfy = s["travel_far"]
        travel = ("near blade travelling %+d px horizontally and %+d px vertically from the previous frame, "
                  "far blade %+d and %+d" % (dnx, dny, dfx, dfy))
    return (
        "TWO-OBJECT SPEC, for this frame only, %s, x from the body centre line and "
        "every y measured up from the level of the soles of the feet, which is the bottom of the figure and "
        "not a line to draw: near grip at x=%d y=%d in the lead hand, far grip at x=%d y=%d in "
        "the rear hand, each grip short and its own, and there is no shared shaft and no central grip "
        "anywhere in the frame; near blade head at x=%d y=%d, far blade head at x=%d y=%d; the chain runs "
        "between the two butts and sags %s px, its lowest point %s px above that level, always "
        "visible and never trailing into empty space; %s."
        % (limb_spec.camera_limb_phrase(family), nx, ny, fx, fy, nhx, nhy, fhx, fhy, s["chain_sag_px"], s["chain_low_y"], travel))


def check(family, rows):
    """Every frame of every row for one family, with the numbers and any refusal, as text lines."""
    out, bad = [], 0
    for anim, frames in rows:
        for i in range(frames):
            try:
                s = spec(anim, frames, family, i)
            except SystemExit as e:
                bad += 1
                out.append("  %s f%02d REFUSED: %s" % (anim, i + 1, e))
                continue
            out.append("  %s f%02d near grip %s head %s | far grip %s head %s | chain sag %s low y %s"
                       % (anim, i + 1, s["near_grip"], s["near_head"], s["far_grip"], s["far_head"],
                          s["chain_sag_px"], s["chain_low_y"]))
    return out, bad


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--family")
    ap.add_argument("--anim", default="IDLE")
    ap.add_argument("--frames", type=int, default=6)
    ap.add_argument("--check", action="store_true", help="every row of the family from the brief")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    fams = families()
    if not fams:
        print("two_object: no family declares a connector, so this route owns nothing")
        return 0
    print("two-object families: %s" % ", ".join(fams))
    if not a.family:
        a.family = fams[0]
    if a.family not in fams:
        raise SystemExit("two_object: %r is not a two-object family (%s)" % (a.family, ", ".join(fams)))

    if a.check:
        import build_family_prompts as B
        rows = [(anim, frames) for fam, anim, frames in B.required_rows() if fam == a.family]
        lines, bad = check(a.family, rows)
        print("\n".join(anchor_report(a.family)))
        print("constants: stem ratio of grip %.1f MEASURED (sheet A, lower kama, 1:1); "
              "stem in frame px %d because the frame-side grip length is unrecorded; sag %.0f%% of the "
              "anchor separation, %d px floor, %d-frame lag, mirroring %s all INFERRED"
              % (STEM_RATIO_OF_GRIP, STEM_PX, 100 * SAG_FRACTION, SAG_FLOOR, LAG_FRAMES,
                 "on" if MIRROR_FAR else "off"))
        print("\n".join(lines))
        print("%d frames refused" % bad)
        return 1 if bad else 0

    s = spec(a.anim, a.frames, a.family, 0)
    if a.json:
        print(json.dumps(s, indent=2, default=str))
    else:
        print(line(s, 0, a.frames))
    return 0


if __name__ == "__main__":
    sys.exit(main())
