#!/usr/bin/env python3
"""Frame prompts for the two weapons-lane families, in the house shape at the house path."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TOOLS = os.path.join(REPO, "tools")
sys.path.insert(0, TOOLS)
import limb_spec, nero_data as D, check_prompt_numbers as C
X_LIMIT, Y_TOP, Y_BOTTOM = 472, 928, 30
PAD = 10.0   # keep the blade inside the margin rather than on it

STUDIO = """Background: a completely plain pure white studio background (#FFFFFF), no gradient, no
floor, no horizon, no cast shadow, no vignette, no grid, no text, no labels, no watermark, no
border. The subject is lit so its edges stay clean against white, ready for a straight alpha key:
no green screen and no dark backdrop, because green turns the black plate black-on-black and a
dark key eats the shadowed face and the torso."""

IDENTITY = """Character identity, fixed by the approved reference: spiky black hair with a violet edge,
black plate armour with thin gold fracture lines, red rim light on the near side, violet rim light
on the far side, torn skirt, spiked pauldrons and shins, and a head held in shadow with no readable
facial features. Never invent a face, a glow inside the chest, or a flame where the reference has
none. The reference image is the authority for construction, not this description."""

CANVAS = """Canvas: 1024x1024, the subject fully inside it with generous margin, nothing touching the
edge, one subject only, nothing from another pose or another variant anywhere in the image."""

CARRY_SINGLE = """The weapon stays gripped in the hand in this frame: it never detaches, never floats
free, never lies on the ground, is never left standing beside him, and there is exactly one weapon
in the image. The free left hand stays empty and balances the swing; it never holds the blade."""

CARRY_PAIR = """The weapons stay gripped in the hands in this frame: one dagger in each hand, both
blades visible, neither blade detached, floating free, laid on the ground or left standing beside
him, and there are exactly two weapons in the image, never one sword drawn twice. The two hands and
the two blades move independently: they are at different heights and different angles in this frame,
and a frame where both hands match is the wrong frame."""

PHASES = {
    "IDLE": ["settle", "breath in", "breath out", "small weight shift", "shoulder settle", "return to guard"],
    "WALK": ["contact", "down", "passing", "up", "contact opposite", "down", "passing", "up"],
    "RUN": ["drive", "flight", "reach", "land", "compress", "drive opposite", "flight", "recover"],
    "BLOCK": ["brace", "impact settle", "absorb", "hold"],
    "HIT": ["impact", "recoil", "recover"],
    "ATTACK_1": ["anticipation", "load", "accelerate", "contact", "follow through", "recover"],
    "ATTACK_2": ["anticipation", "first arc", "turn", "wide arc", "peak", "carry", "follow through", "recover"],
    "SPECIAL_ATTACK": ["gather", "load", "charge peak", "first strike", "turn", "second strike", "accelerate", "impact", "hold", "recover"],
    "JUMP": ["crouch", "launch", "rise", "apex", "descend", "land"],
    "FALL": ["drop", "spread", "steady", "brace"],
    "GET_UP": ["kneel", "plant the weapon", "push", "rise", "stand in guard"],
    "DEATH": ["impact", "stagger", "knees buckle", "one knee", "fall to the side", "collapsed, weapon still in hand"],
    "VICTORY": ["settle", "chest lift", "weapon turns", "raise", "hold", "hold"],
}

def hand_at(sh, el):
    """Gripping hand position from the arm angles: forward of the shoulder by the raise, and high
    while the elbow is folded. The hafted-weapon hand anchors in the shared spec assume a haft held
    across the body, which is not how a sword or a dagger pair is carried."""
    x = 80.0 + 0.40 * sh
    y = 720.0 - 2.2 * sh + 0.60 * el
    return x, max(420.0, min(780.0, y))


def head_raw(hand_x, hand_y, sh, reach, scale=1.0, bias_deg=0.0):
    """Blade head from the gripping hand at the weapon's own carry angle, at its true reach.

    The angle starts from the shoulder and is then the one closest to it that keeps the tip inside
    the margin, swept outward in both directions. Reach is never shortened here: a fit that shortens
    each blade until it clears the margin makes a 620 px sword and a 300 px dagger come out with the
    same head position, and reach is the number that tells them apart. A long blade carried at the
    side therefore rides flatter, or trails behind the figure, and a short one still rides high.
    """
    th0 = math.radians(52.0 - 0.6 * sh + bias_deg)
    r = reach * scale

    def head(t):
        return hand_x + r * math.cos(t), hand_y + r * math.sin(t)

    def fits(t):
        x, y = head(t)
        return abs(x) <= X_LIMIT - PAD and Y_BOTTOM + PAD <= y <= Y_TOP - PAD

    if fits(th0):
        return head(th0)
    for step in range(1, 181):
        for t in (th0 - math.radians(step), th0 + math.radians(step)):
            if fits(t):
                return head(t)
    return head(th0)   # a 1024 canvas always leaves some angle, so this is unreachable


def row_factor(raw, hands):
    """The smallest factor that puts this row's heads inside the margin, measured from the hand."""
    s = 1.0
    for (x, y), (hx, hy) in zip(raw, hands):
        if y > hy:
            s = min(s, (Y_TOP - hy) / (y - hy))
        elif y < hy:
            s = min(s, (hy - Y_BOTTOM) / (hy - y))
        if x > hx:
            s = min(s, (X_LIMIT - hx) / (x - hx))
        elif x < hx:
            s = min(s, (-X_LIMIT - hx) / (x - hx))
    return max(0.0, min(1.0, s))


def scale_row(raw, hands, s):
    """Map a row's heads with one factor, about each frame's own hand, so the blade keeps one angle."""
    return [(int(round(hx + (x - hx) * s)), int(round(hy + (y - hy) * s)))
            for (x, y), (hx, hy) in zip(raw, hands)]


_FAMILY_FACTOR = {}


def family_factor(family):
    """One foreshortening constant for the whole family, so its rows share one blade length.

    A safety net, not the carry: head_raw already keeps each frame inside the margin at true reach,
    so this is 1.0 unless a row would still leave the canvas. It is per family rather than per row
    because a per-row fit is what erased the difference between a 620 px sword and a 300 px dagger.
    """
    if family in _FAMILY_FACTOR:
        return _FAMILY_FACTOR[family]
    fam = next(w for w in D.WEAPONS if w["id"] == family)
    reach = fam["reach_px"]
    s = 1.0
    for anim, frames, *_ in D.ANIMATIONS:
        specs = [limb_spec.frame_spec(anim, frames, family, i) for i in range(frames)]
        hands = [hand_at(sp["sh"], sp["el"]) for sp in specs]
        raw = [head_raw(h[0], h[1], sp["sh"], reach) for h, sp in zip(hands, specs)]
        s = min(s, row_factor(raw, hands))
        if fam["hands"] != "one":
            hands_l = [hand_at(sp["fsh"], sp["fel"]) for sp in specs]
            raw_l = [head_raw(h[0], h[1], sp["fsh"], reach, 0.9, -22.0)
                     for h, sp in zip(hands_l, specs)]
            s = min(s, row_factor(raw_l, hands_l))
    _FAMILY_FACTOR[family] = s
    return s


def family_row(family, joints):
    """The derived numbers for one row, from that row's joints alone.

    joints is one dict per frame carrying the shoulder and elbow values. Everything the prompt
    states about the gripping hand and the blade head comes out of here, so the writer and the value
    check call the same code and cannot disagree. The row is derived as a row: the fit is row-wide.
    """
    fam = next(w for w in D.WEAPONS if w["id"] == family)
    reach = fam["reach_px"]
    single = fam["hands"] == "one"
    s = family_factor(family)
    hands = [hand_at(sp["sh"], sp["el"]) for sp in joints]
    raw_r = [head_raw(h[0], h[1], sp["sh"], reach) for h, sp in zip(hands, joints)]
    fitted_r = scale_row(raw_r, hands, s)
    if single:
        return [{"hand_r": (int(round(hx)), int(round(hy))), "head_r": (bx, by)}
                for (hx, hy), (bx, by) in zip(hands, fitted_r)]
    hands_l = [hand_at(sp["fsh"], sp["fel"]) for sp in joints]
    raw_l = [head_raw(h[0], h[1], sp["fsh"], reach, 0.9, -22.0) for h, sp in zip(hands_l, joints)]
    fitted_l = scale_row(raw_l, hands_l, s)
    out = []
    for i, ((hx, hy), (bx, by), (lx, ly)) in enumerate(zip(hands, fitted_r, fitted_l)):
        if abs(lx - bx) < 12:
            lx = max(-X_LIMIT, lx - 30)
        out.append({"hand_r": (int(round(hx)), int(round(hy))), "head_r": (bx, by),
                    "hand_l": (int(round(hands_l[i][0])), int(round(hands_l[i][1]))),
                    "head_l": (lx, ly)})
    return out


def build(family):
    fam = next(w for w in D.WEAPONS if w["id"] == family)
    reach = fam["reach_px"]
    outs = [os.path.join(REPO, f"prompts/frames/{family}"),
            os.path.join(REPO, f"weapons/{family}/prompts")]
    single = fam["hands"] == "one"
    carry = CARRY_SINGLE if single else CARRY_PAIR
    grip = (f"The weapon is the {fam['name']}, {fam['construction']}. Grip: {fam['grip']}"
            + ("; there is no haft, the sword is carried by the one hand and wrist."
               if single else "; there is no haft, so each blade is carried by its own hand and wrist."))
    rule = (f"""Reach is {reach} px from the grip to the tip, mass {fam['mass']}, balance
{fam['balance']}; the pose must show that weight and that working distance, not a generic swing. A
weapon at full reach stays inside the frame: the blade head is held within {X_LIMIT} px of the body
centre line and between {Y_BOTTOM} and {Y_TOP} px above the ground line, so the furthest point on the
canvas leaves at least 40 px of margin and nothing touches an edge. Where the head would pass that
line the blade angles rather than the weapon shortening, which is the same rule a polearm obeys at
full extension.""")
    n = 0
    for anim, frames, *_ in D.ANIMATIONS:
        specs = [limb_spec.frame_spec(anim, frames, family, i) for i in range(frames)]
        geom = family_row(family, specs)
        prev = None
        for i, spec in enumerate(specs):
            hx, hy = geom[i]["hand_r"]
            bx, by = geom[i]["head_r"]
            if single:
                blades = (f"sword head at x={bx} px from the body centre line, y={by} px above the "
                          f"ground line, the gripping hand at x={hx} y={hy}, "
                          + ("the first frame of the row, so it sets the head position the rest of the "
                             "row moves from" if prev is None else
                             f"the head travelling {bx - prev[0]:+d} px horizontally and {by - prev[1]:+d} px "
                             f"vertically from the previous frame"))
                hands_txt = (f"right hand: shoulder +{spec['sh']:.1f} raised forward, elbow {spec['el']:.1f} "
                             f"flexed, gripping hand at x={hx} y={hy}; left arm: shoulder +{spec['fsh']:.1f}, "
                             f"elbow {spec['fel']:.1f}, empty hand balancing away from the blade")
            else:
                lx, ly = geom[i]["head_l"]
                blades = (f"right-hand blade head at x={bx} px from the body centre line, y={by} px "
                          f"above the ground line, the gripping hand at x={hx} y={hy}, "
                          + ("the first frame of the row, so it sets the right-hand blade position the "
                             "rest of the row moves from" if prev is None else
                             f"the right-hand blade travelling {bx - prev[0]:+d} px horizontally and "
                             f"{by - prev[1]:+d} px vertically from the previous frame")
                          + f"; left-hand blade head at x={lx} y={ly} above the ground line, carried by "
                            f"the other hand at x={geom[i]['hand_l'][0]} y={geom[i]['hand_l'][1]}, at a different "
                            f"height and angle from the right-hand blade")
                hands_txt = (f"right hand: shoulder +{spec['sh']:.1f} raised forward, elbow {spec['el']:.1f} "
                             f"flexed, gripping hand at x={hx} y={hy}; left hand: shoulder +{spec['fsh']:.1f}, "
                             f"elbow {spec['fel']:.1f}, gripping hand at x={geom[i]['hand_l'][0]} y={geom[i]['hand_l'][1]}")
            limb = (
                "LIMB SPEC, for this frame only, side view facing right, angles in degrees from the "
                f"neutral joint, every y measured up from the ground line: {hands_txt}; haft "
                f"{spec['haft']:+.1f} degrees from vertical; hip {spec['hip']:.1f} flexed, knee "
                f"{spec['knee']:.1f} flexed, head pitched {spec['head']:+.1f}; front foot {spec['ff']} "
                f"px ahead of the body centre line, back foot {spec['fb']} px behind it, weight over "
                f"the {spec['weight']} foot; {blades}.")
            text = f"""NERO gameplay frame, one pose only: {fam['name']} {anim}, frame {i + 1} of {frames}
Limb spec {limb_spec.fingerprint(family)} (NERO/tools/limb_spec.py). A prompt whose hash is not the current
spec is stale: rebuild it rather than drawing from it.

A single 2D fighting-game sprite frame. One figure, one pose, no sheet layout, no strip, no second
pose anywhere in the image, no border or frame lines. Strict 2D side view, character facing RIGHT,
full body from head to feet.

Animation context for {anim}: {fam['choreography'].get(anim, '')}

POSE: {PHASES[anim][i]}.
{limb}
THE POSE COMES FROM THE LIMB SPEC NUMBERS, NOT FROM A MOOD WORD. If the generated body does not
match the shoulder, elbow, hand, hip, knee, foot and blade head values above, the frame is wrong
even if it looks good. Every frame in this row carries different numbers, so a row generated from
these prompts animates instead of repeating one pose.

Weapon: {grip}
{carry}
{rule}

{IDENTITY}

Framing: figure height 900 px on the 1024 canvas, feet on the ground line at y=968, centred on
x=512, the whole weapon inside the frame with margin at every point of the arc.

{STUDIO}

{CANVAS}"""
            for out in outs:
                os.makedirs(out, exist_ok=True)
                open(os.path.join(out, f"{anim}_f{i + 1:02d}.txt"), "w").write(text)
            prev = (bx, by)
            n += 1
    return n, outs[0]

def main():
    for family in ("shadow_blade", "twin_fangs"):
        n, path = build(family)
        print(f"{family}: {n} files -> {path}")

    import re
    bad_clause = []; bad_head = []; dup = []; same_blades = []
    req = ["LIMB SPEC", "Canvas: 1024x1024", "full reach stays inside the frame", "feet on the ground line at y=968"]
    for family in ("shadow_blade", "twin_fangs"):
        for anim, frames, *_ in D.ANIMATIONS:
            lines = []
            for i in range(frames):
                p = os.path.join(REPO, f"prompts/frames/{family}/{anim}_f{i + 1:02d}.txt")
                t = open(p).read()
                for r in req:
                    if r not in t: bad_clause.append((family, anim, i + 1, r))
                lim = [l for l in t.splitlines() if l.startswith("LIMB SPEC")][0]
                lines.append(lim)
                for m in re.finditer(r"head at x=(-?\d+) px[^;]*?y=(-?\d+) px", lim):
                    x, y = int(m.group(1)), int(m.group(2))
                    if abs(x) > X_LIMIT or not (Y_BOTTOM <= y <= Y_TOP):
                        bad_head.append((family, anim, i + 1, x, y))
                if family == "twin_fangs":
                    mm = re.findall(r"blade head at x=(-?\d+)", lim)
                    if len(mm) == 2 and mm[0] == mm[1]:
                        same_blades.append((anim, i + 1))
            if len(set(lines)) != len(lines): dup.append((family, anim))
    print("files missing a required clause:", len(bad_clause))
    print("blade heads outside the margin:", len(bad_head), bad_head[:3])
    print("rows with a duplicate limb line:", len(dup))
    print("frames where both blades share x:", len(same_blades))
    # the derived head is what the frame draws, so this reads the derived head rather than the
    # shared spec: a row whose blade head never moves passed the old check three times
    travel = []
    for family in ("shadow_blade", "twin_fangs"):
        for anim, frames, *_ in D.ANIMATIONS:
            specs = [limb_spec.frame_spec(anim, frames, family, i) for i in range(frames)]
            pts = [g["head_r"] for g in family_row(family, specs)]
            travel.append((family, anim, sum(abs(b[0] - a[0]) + abs(b[1] - a[1])
                                             for a, b in zip(pts, pts[1:]))))
    dead = [r for r in travel if r[2] < 12]
    print("rows whose derived blade head does not move:", len(dead), dead[:4])
    print("smallest derived head travel:", sorted(travel, key=lambda r: r[2])[:3])

    # Last step, same shape as build_prompts.py: a prompt whose numbers or spec hash do not
    # match what limb_spec computes for that frame fails the build instead of shipping.
    checked, bad = C.check_all()
    compact_checked, compact_bad = C.check_compact()
    derived_checked, derived_bad = C.check_derived()
    stamps = ", ".join(f"{f} {limb_spec.fingerprint(f)}" for f in ("shadow_blade", "twin_fangs"))
    print(f"value check: {checked} frame prompts against limb_spec {stamps}")
    print(f"value check: {compact_checked} compact prompts against their full prompts")
    print(f"value check: {derived_checked} derived hand and blade head values")
    if bad or compact_bad or derived_bad:
        for row in (bad + compact_bad + derived_bad)[:40]:
            print("   MISMATCH", row)
        print(f"value check FAILED: {len(bad)} frame prompts, {len(compact_bad)} compact prompts and "
          f"{len(derived_bad)} derived values disagree with the spec")
        raise SystemExit(1)
    print("value check: 0 mismatches")


if __name__ == "__main__":
    main()
