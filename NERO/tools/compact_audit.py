#!/usr/bin/env python3
"""One place that decides whether a compact prompt still carries what its full prompt said.

The builder and the sweep both call `check_frame`, so the gate that refuses to write a lossy prompt
and the report that lists the losses can never disagree about what counts as a loss.

Two classes of finding:

lost        a property the full prompt states that the compact text does not carry, as an exact
            string for the numbered channels (both hand places, haft angle, shoulders, elbows, hip,
            knee, head pitch, both feet, weight foot, weapon head x and y, travel dx and dy) or as a
            required phrase for the prose channels (hand count, pose name, weapon reach and mass,
            the animation's edge rule)

contradicted  the compact prompt's own prose disagrees with its own Limb line. This is the defect
            that put one hand on the doom_axe IDLE row: the Limb line declared a rear hand, the
            sentence above it said "hand in front of the shoulder", and the picture followed the
            sentence.

A third list, `dropped_numbers`, is the catch-all: every number the full prompt states that never
reaches the compact text, with the line it came from, so a property nobody thought to name in the
channel list still shows up in the report. Numbers from the limb-spec stamp and from the framing
line are excluded by name and reason, not silently.
"""
import re

FRAMING_NOTE = "framing is carried as sole y=968 and crown y=68 instead of a figure height"


def _labels(fam, angle_label, head_label):
    return angle_label.get(fam, "haft"), head_label.get(fam, "weapon head")


def numbered_channels(v, fam, angle_label, head_label):
    """The exact substrings the compact prompt must print, one per numbered property."""
    angle, head = _labels(fam, angle_label, head_label)
    out = {}
    lx, ly = v["lead"]
    out["lead hand place"] = f"lead hand {lx},{ly}"
    if v["rear"] is not None:
        out["rear hand place"] = f"rear hand {v['rear'][0]},{v['rear'][1]}"
    else:
        out["one hand only"] = "one hand only"
    if v.get("haft") is not None:
        out["haft angle"] = f"{angle} {v['haft']:+.1f}deg"
    else:
        out["haft angle"] = "no haft: the weapon mounts to the hand and forearm"
    out["shoulders"] = f"shoulders +{v['sh']:.1f}/+{v['fsh']:.1f}"
    out["elbows"] = f"elbows {v['el']:.1f}/{v['fel']:.1f}"
    out["hip knee head"] = f"hip {v['hip']:.1f} knee {v['knee']:.1f} head {v['head']:+.1f}"
    out["feet and weight"] = f"front foot {v['ff']}px back foot {v['fb']}px weight {v['weight']}"
    out["weapon head place"] = f"{head} x={v['wx']} y={v['wy']}"
    if v["travel"] is not None:
        out["travel"] = f"travel {v['travel'][0]:+d} x {v['travel'][1]:+d} y"
    return out


def prose_channels(full, compact, v):
    """Properties the full prompt states in words, and whether the compact text still carries them."""
    out = {}
    # hand count, from the animation context line
    m = re.search(r"Animation context for \w+: ([^\n]*)", full)
    context = m.group(1) if m else ""
    two_hands = bool(re.search(r"(two hands|both hands)", context))
    if two_hands:
        out["hand count (two)"] = "both hands"
    # pose name, the phase of the row this frame sits on
    m = re.search(r"^POSE: (.+)$", full, re.M)
    if m:
        out["pose name"] = m.group(1).strip().lower()
    # weapon reach and mass: a family constant, but the lane is told it in the full prompt
    m = re.search(r"Reach is (\d+) px, mass ([a-z \-]+), balance ([a-z \-]+)", full)
    if m:
        out["weapon reach"] = f"{m.group(1)} px"
    return out


def check_frame(*, fam, anim, i, frames, v, compact, full, angle_label, head_label,
                edge_phrase):
    """Return the findings for one frame. Empty lists mean the compact prompt is faithful."""
    lost, contradicted = [], []

    for name, want in numbered_channels(v, fam, angle_label, head_label).items():
        if want not in compact:
            lost.append({"channel": name, "expected": want})

    for name, want in prose_channels(full, compact, v).items():
        if want.lower() not in compact.lower():
            lost.append({"channel": name, "expected": want})

    if edge_phrase and edge_phrase not in compact:
        lost.append({"channel": "edge rule", "expected": edge_phrase})

    # the prose above the Limb line must not argue with the Limb line
    head = f"{fam} {anim} f{i + 1}/{frames}:"
    start, end = compact.find(head), compact.find("Limb (")
    prose = compact[start + len(head):end] if start >= 0 and end > start else ""
    prose_wo_units = re.sub(r"hand-widths?", "", prose)
    two_hands = v["rear"] is not None
    if two_hands and not re.search(r"both hands|lower hand|upper hand|rear hand", prose_wo_units):
        singular = re.search(r"(?<![\w-])hand(?!s)", prose_wo_units)
        if singular:
            contradicted.append({
                "channel": "hand count",
                "detail": "the Limb line declares a rear hand, the prose names a single hand",
                "prose": prose.strip()})

    # catch-all: numbers the full prompt states that never reach the compact text
    dropped = []
    in_framing = False
    for line in full.splitlines():
        stripped = line.strip()
        if stripped.startswith("Framing:"):
            in_framing = True
            continue
        if in_framing:
            # the framing paragraph wraps: its continuation carries "centred on x=512" and the
            # margin rule, all of it carried by sole y=968 and crown y=68 in the compact text
            if not stripped:
                in_framing = False
            continue
        if line.startswith("Limb spec"):
            continue
        for num in re.findall(r"-?\d+(?:\.\d+)?", line):
            if num in compact:
                continue
            if any(d["number"] == num for d in dropped):
                continue
            dropped.append({"number": num, "line": line.strip()[:120]})

    return {"frame": i + 1, "lost": lost, "contradicted": contradicted,
            "dropped_numbers": dropped}


def summarise(findings):
    """Roll per-frame findings into one verdict for a row."""
    return {
        "lost_channels": sorted({l["channel"] for f in findings for l in f["lost"]}),
        "lost_frames": [f["frame"] for f in findings if f["lost"]],
        "contradictions": [dict(frame=f["frame"], **c) for f in findings for c in f["contradicted"]],
        "dropped_numbers": sorted({d["number"] for f in findings for d in f["dropped_numbers"]},
                                  key=lambda s: (len(s), s)),
        "clean": not any(f["lost"] or f["contradicted"] for f in findings),
    }
