#!/usr/bin/env python3
"""Frame prompts for the two weapons-lane families, in the house shape at the house path."""
import json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TOOLS = os.path.join(REPO, "tools")
sys.path.insert(0, TOOLS)
import limb_spec, nero_data as D, check_prompt_numbers as C
X_LIMIT, Y_TOP, Y_BOTTOM = 472, 928, 30
PAD = 10.0   # keep the blade inside the margin rather than on it

# The carry is decided per row, not per family. A row either draws the blade at true reach with a
# carry that fits (it trails behind him or sits beside him), or it is canvas-limited by construction
# and records the shortening factor that let it fit. Never silently: every row records its class, its
# factor and the reason in NERO/manifests/drafts/<family>_<ANIM>.json, so the call is auditable later
# instead of looking implicit in the numbers.
TRAILING_ROWS = ("IDLE", "WALK", "RUN", "BLOCK", "HIT", "JUMP", "FALL", "GET_UP", "DEATH")
FORWARD_ROWS = ("ATTACK_1", "ATTACK_2", "SPECIAL_ATTACK", "VICTORY")

ROW_CARRY_REASON = {
    ("shadow_blade", "IDLE"): "rests low and behind the hip, tip down, as the approved master carries it; that carry fits at full reach",
    ("shadow_blade", "WALK"): "carried back along the trailing side while he walks, behind him, so full reach fits",
    ("shadow_blade", "RUN"): "trails the driving arm in the run; the blade follows the body instead of leading it",
    ("shadow_blade", "BLOCK"): "held across the body with the tip low and to the side of the guard, beside him, at full reach",
    ("shadow_blade", "HIT"): "the guard is pushed inward by the impact, so the blade stays beside and behind the recoiling body instead of extending",
    ("shadow_blade", "ATTACK_1"): "a diagonal cut from the high near side extends forward; the blade is drawn reaching the frame edge and the factor records what the canvas allows",
    ("shadow_blade", "ATTACK_2"): "a committed horizontal arc extends forward across the frame; drawn to the frame edge, factor recorded",
    ("shadow_blade", "SPECIAL_ATTACK"): "the lunging cut at the end of the charge extends forward; drawn to the frame edge, factor recorded",
    ("shadow_blade", "JUMP"): "a blade in the air trails the body rather than extending; full reach, tip down and behind",
    ("shadow_blade", "FALL"): "a blade in the air trails the body rather than extending; full reach, tip down and behind",
    ("shadow_blade", "GET_UP"): "he plants the blade and pushes, ending in guard with the tip down, beside him, at full reach",
    ("shadow_blade", "DEATH"): "the weapon stays in his hand as he collapses and lies beside him, at full reach, never left standing",
    ("shadow_blade", "VICTORY"): "the blade is presented forward and across the body as it lifts; drawn to the frame edge, factor recorded",
}
DAGGER_REASON = ("a 300 px dagger pair fits at full reach in every row, so no factor is applied "
                 "and both blades are drawn at their true length")

_ROW_CARRY = {}
DRAFTS = os.path.join(REPO, "manifests", "drafts")


def canvas_limited(family, anim):
    """Whether this row is canvas-limited, which is a fact about the row and the weapon together.

    The blade extends forward and its own carry direction cannot fit on a 1024 canvas, so the row is
    drawn to the frame edge and its factor is recorded. The 300 px dagger pair fits at true reach in
    every row, so no twin_fangs row is canvas-limited: shortening a dagger would erase the only
    number that tells it apart from a sword.
    """
    return family == "shadow_blade" and anim in FORWARD_ROWS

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


def head_raw(hand_x, hand_y, sh, reach, scale=1.0, bias_deg=0.0, sweep=True):
    """Blade head from the gripping hand at the weapon's own carry angle, at its true reach.

    The angle starts from the shoulder and is then the one closest to it that keeps the tip inside
    the margin, swept outward in both directions. Reach is never shortened here: a fit that shortens
    each blade until it clears the margin makes a 620 px sword and a 300 px dagger come out with the
    same head position, and reach is the number that tells them apart. A long blade carried at the
    side therefore rides flatter, or trails behind the figure, and a short one still rides high.

    sweep=False keeps the row's own carry direction and lets the row factor shorten the drawn
    distance instead. That is only for rows that extend forward, where the direction is the row's
    meaning and rotating the blade to fit would draw a different attack.
    """
    th0 = math.radians(52.0 - 0.6 * sh + bias_deg)
    r = reach * scale

    def head(t):
        return hand_x + r * math.cos(t), hand_y + r * math.sin(t)

    def fits(t):
        x, y = head(t)
        return abs(x) <= X_LIMIT - PAD and Y_BOTTOM + PAD <= y <= Y_TOP - PAD

    if not sweep:
        # A forward row keeps its own direction, but not past the top margin. Where the derived
        # angle would push the tip over it, the blade flattens to that margin and the row factor
        # then comes from the side margin. The alternative, letting one steep frame shorten the
        # whole row, drew the same sword at 42% of its length in a victory pose.
        if head(th0)[1] > Y_TOP - PAD:
            th0 = min(th0, math.asin(max(-1.0, min(1.0, (Y_TOP - PAD - hand_y) / r))))
        return head(th0)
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


def row_carry(family, anim):
    """The carry class and factor the last build used for one row, for the draft."""
    return _ROW_CARRY.get((family, anim))


def family_row(family, joints, anim=None):
    """The derived numbers for one row, from that row's joints alone.

    joints is one dict per frame carrying the shoulder and elbow values. Everything the prompt
    states about the gripping hand and the blade head comes out of here, so the writer and the value
    check call the same code and cannot disagree. The row is derived as a row: the fit is row-wide.

    The carry class comes from the row, not the family. A trailing or beside row is drawn at true
    reach and its carry is the one that fits, with no factor. A forward row keeps its own direction,
    is drawn reaching the frame edge, and its factor is recorded rather than applied in silence.
    """
    fam = next(w for w in D.WEAPONS if w["id"] == family)
    reach = fam["reach_px"]
    single = fam["hands"] == "one"
    hands = [hand_at(sp["sh"], sp["el"]) for sp in joints]
    hands_l = None if single else [hand_at(sp["fsh"], sp["fel"]) for sp in joints]
    forward = canvas_limited(family, anim)
    flattened, held_frames = [], []
    if forward:
        # The angle is solved at the length the blade is actually drawn at, not at full reach.
        # Clamping at full reach forced the blade almost flat (16 degrees on VICTORY f1) to fit a tip
        # that is only ever drawn at 0.57 of that length, which cost the lift; and picking the first
        # fitting angle rather than the one with the most headroom let the old sweep flip past
        # vertical, pointing the blade back over the shoulder. So: solve the row factor and the angles
        # together, cap each frame's angle at the top margin at the drawn length, and never allow an
        # angle past vertical.
        pose = [math.radians(52.0 - 0.6 * sp["sh"]) for sp in joints]
        HOLD_TOL = math.radians(5.0)
        s = 1.0
        angles = pose
        for _ in range(5):
            angles = []
            for (hx, hy), th in zip(hands, pose):
                room = (Y_TOP - PAD - hy) / max(1e-6, s * reach)
                cap = math.asin(max(-1.0, min(1.0, room)))
                angles.append(min(th, cap))
            raw_r = [(hx + reach * math.cos(t), hy + reach * math.sin(t))
                     for (hx, hy), t in zip(hands, angles)]
            s = row_factor(raw_r, hands)
        # hold a flattened angle until the pose returns within HOLD_TOL of it, so a gather does not
        # snap from one angle to the pose's own in a single frame
        held = None
        for i, (th, pth) in enumerate(zip(angles, pose), start=1):
            if th < pth - 1e-9:
                flattened.append(i)
                held = th
            elif held is not None and pth > held + HOLD_TOL:
                angles[i - 1] = held
                held_frames.append(i)
        raw_r = [(hx + reach * math.cos(t), hy + reach * math.sin(t))
                 for (hx, hy), t in zip(hands, angles)]
        s = row_factor(raw_r, hands)
        if hands_l:
            raw_l = [head_raw(h[0], h[1], sp["fsh"], reach, 0.9, -22.0, sweep=False)
                     for h, sp in zip(hands_l, joints)]
            s = min(s, row_factor(raw_l, hands_l))
    else:
        s = family_factor(family)
        raw_r = [head_raw(h[0], h[1], sp["sh"], reach) for h, sp in zip(hands, joints)]
    fitted_r = scale_row(raw_r, hands, s)
    if anim is not None:
        _ROW_CARRY[(family, anim)] = {"class": "canvas-limited" if forward else "true reach",
                                      "factor": round(s, 4),
                                      "drawn_reach_px": round(reach * s, 1),
                                      "flattened_frames": flattened if forward else [],
                                      "held_frames": held_frames if forward else []}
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


def carry_rule(fam, reach, anim):
    """The reach paragraph for one row: trailing rows carry at true reach, forward rows stop at the edge."""
    head = (f"Reach is {reach} px from the grip to the tip, mass {fam['mass']}, balance\n"
            f"{fam['balance']}; the pose must show that weight and that working distance, not a "
            "generic swing.")
    if canvas_limited(fam["id"], anim):
        c = _ROW_CARRY.get((fam["id"], anim), {})
        return (head + f"""
This row is canvas-limited by construction: it extends the blade forward, and {reach} px of blade
cannot cross a 1024 px canvas from the gripping hand without leaving it. Draw the tip reaching the
frame edge and stopping just inside the margin, at the working distance the head numbers below give
(about {c.get('factor', 1.0):.2f} of true reach; the row's draft records that factor and why). The
weapon is not shorter in this row: it is aimed at the near edge of the frame, so its drawn length is
what the frame allows, and nothing touches an edge.""")
    return (head + f"""
The blade is carried behind or beside him and drawn at that full reach: its head stays within
{X_LIMIT} px of the body centre line and between {Y_BOTTOM} and {Y_TOP} px above the ground line, so
the furthest point on the canvas leaves at least 40 px of margin and nothing touches an edge. Reach
is never shortened to fit: the carry is the one that fits, and the blade angles rather than the
weapon shortening.""")


def write_carry_draft(family, anim, frames, geom, reach):
    """Record a row's carry class, factor and reason in that row's draft.

    The classification is a decision about how the row is drawn, so it is written next to the row
    rather than only living inside the prompt text: a later reader can audit the call instead of
    inferring it from the numbers. Anything already in the draft is kept, because the draft is also
    where the drawing lane keeps frames, sources and gate results for the same row.
    """
    c = _ROW_CARRY.get((family, anim))
    if not c:
        return None
    os.makedirs(DRAFTS, exist_ok=True)
    path = os.path.join(DRAFTS, f"{family}_{anim}.json")
    rec = {}
    if os.path.exists(path):
        try:
            rec = json.load(open(path))
        except ValueError:
            rec = {}
    rec.setdefault("row", f"{family}/{anim}")
    rec["date"] = time.strftime("%Y-%m-%d")
    rec["frames"] = frames
    rec["carry"] = {
        "class": c["class"],
        "factor": c["factor"],
        "reach_px": reach,
        "drawn_reach_px": c["drawn_reach_px"],
        "reason": ROW_CARRY_REASON.get((family, anim), "" if family != "twin_fangs" else DAGGER_REASON),
        "flattened_frames": c.get("flattened_frames", []),
        "held_frames": c.get("held_frames", []),
        "head_x": [min(g["head_r"][0] for g in geom), max(g["head_r"][0] for g in geom)],
        "head_y": [min(g["head_r"][1] for g in geom), max(g["head_r"][1] for g in geom)],
    }
    with open(path, "w") as fh:
        json.dump(rec, fh, indent=1)
        fh.write("\n")
    return path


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
    rule = None
    n = 0
    for anim, frames, *_ in D.ANIMATIONS:
        specs = [limb_spec.frame_spec(anim, frames, family, i) for i in range(frames)]
        geom = family_row(family, specs, anim)
        rule = carry_rule(fam, reach, anim)
        write_carry_draft(family, anim, frames, geom, reach)
        if canvas_limited(family, anim):
            framing_txt = ("the blade tip reaching the frame edge without crossing it, nothing "
                           "touching an edge")
        else:
            framing_txt = "the whole weapon inside the frame with margin at every point of the arc"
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
x=512, {framing_txt}.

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
    # the reach clause is now per class, so each row must carry its own: a forward row says the tip
    # reaches the frame edge, a trailing row says reach is never shortened to fit
    req = ["LIMB SPEC", "Canvas: 1024x1024", "feet on the ground line at y=968", "Reach is"]
    for family in ("shadow_blade", "twin_fangs"):
        for anim, frames, *_ in D.ANIMATIONS:
            lines = []
            for i in range(frames):
                p = os.path.join(REPO, f"prompts/frames/{family}/{anim}_f{i + 1:02d}.txt")
                t = open(p).read()
                cls = (["reaching the frame edge"] if canvas_limited(family, anim)
                       else ["is never shortened to fit"])
                for r in req + cls:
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
            pts = [g["head_r"] for g in family_row(family, specs, anim)]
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
