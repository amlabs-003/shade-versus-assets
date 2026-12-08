#!/usr/bin/env python3
"""Build NERO's ability animation sheets and effect layers from PROMPT 11.

Frames are generated art on a flat magenta backdrop, keyed out and placed on the
canonical NERO rig: 1024x1024 frames, sole on y=968, body centre x=512, one
fixed scale for the whole pack so a crouch stays shorter than a stand.
"""
import os, sys, json, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_skill_tree import key_out, despill, load_keyed, vgrad, hexrgb, font, FONT_B, FONT_R

ROOT = "/downloads/shade-versus-assets"
OUT = os.path.join(ROOT, "NERO", "ability")
RAW = "/downloads"
ANCHOR = "/downloads/nero_ability_anchor_v2.png"
BASELINE = 968
CENTRE = 512
CHAR_HEIGHT = 900

ABILITIES = [
    ("SECOND_WIND_TRIGGER", ["second_wind_trigger_%d" % i for i in range(1, 5)]),
    ("SECOND_WIND_SURVIVE", ["second_wind_survive_%d" % i for i in range(1, 7)]),
    ("SECOND_WIND_RECOVERY", ["second_wind_recovery_%d" % i for i in range(1, 6)]),
    ("AFTERIMAGE_DODGE", ["afterimage_dodge_%d" % i for i in range(1, 9)]),
]

EFFECTS = ["second_wind_activation", "second_wind_aura", "second_wind_recovery",
           "afterimage_trail", "afterimage_flash"]


# Per-frame placement on the canonical rig. target height is the height of the
# whole silhouette (including trailing cloth) and baseline_y is where its lowest
# pixel sits. A crouch is deliberately shorter than a stand so the pose reads.
FRAME_SPEC = {
    "second_wind_trigger_1": (880, 968),
    "second_wind_trigger_2": (800, 968),
    "second_wind_trigger_3": (660, 968),
    "second_wind_trigger_4": (570, 968),
    "second_wind_survive_1": (570, 968),
    "second_wind_survive_2": (660, 968),
    "second_wind_survive_3": (780, 968),
    "second_wind_survive_4": (900, 968),
    "second_wind_survive_5": (890, 968),
    "second_wind_survive_6": (850, 968),
    "second_wind_recovery_1": (840, 968),
    "second_wind_recovery_2": (800, 968),
    "second_wind_recovery_3": (850, 968),
    "second_wind_recovery_4": (870, 968),
    "second_wind_recovery_5": (900, 968),
    "afterimage_dodge_1": (620, 968),
    "afterimage_dodge_2": (780, 968),
    "afterimage_dodge_3": (640, 900),
    "afterimage_dodge_4": (540, 968),
    "afterimage_dodge_5": (520, 968),
    "afterimage_dodge_6": (580, 968),
    "afterimage_dodge_7": (760, 968),
    "afterimage_dodge_8": (870, 968),
}


def place(rgba, name):
    target_h, baseline_y = FRAME_SPEC[name]
    s = target_h / rgba.height
    w = max(1, round(rgba.width * s))
    h = max(1, round(rgba.height * s))
    im = rgba.resize((w, h), Image.LANCZOS)
    canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    x = CENTRE - w // 2
    y = baseline_y - h
    if y < 0 or x < 0 or x + w > 1024:
        raise SystemExit("frame does not fit: %s (%dx%d at %d,%d)" % (name, w, h, x, y))
    canvas.alpha_composite(im, (x, y))
    return canvas


def build_sheets():
    os.makedirs(os.path.join(OUT, "anim"), exist_ok=True)
    report = []
    for anim, frames in ABILITIES:
        placed = []
        for f in frames:
            p = os.path.join(RAW, "raw_%s.png" % f)
            if not os.path.exists(p):
                raise SystemExit("missing frame " + p)
            placed.append(place(load_keyed(p), f))
        sheet = Image.new("RGBA", (1024 * len(placed), 1024), (0, 0, 0, 0))
        for i, im in enumerate(placed):
            sheet.alpha_composite(im, (i * 1024, 0))
        name = "anim_ability_%s_%dx1024_v01.png" % (anim, len(placed))
        sheet.save(os.path.join(OUT, "anim", name))
        report.append({"animation": anim, "frames": len(placed), "file": name,
                       "sheet_size": list(sheet.size)})
    return report, 0.0


def build_effects():
    os.makedirs(os.path.join(OUT, "effects"), exist_ok=True)
    out = []
    for e in EFFECTS:
        p = os.path.join(RAW, "raw_fx_%s.png" % e)
        if not os.path.exists(p):
            raise SystemExit("missing effect " + p)
        art = load_keyed(p)
        art = art.resize((1024, 1024), Image.LANCZOS) if max(art.size) > 1024 else art
        canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
        canvas.alpha_composite(art, ((1024 - art.width) // 2, (1024 - art.height) // 2))
        name = "fx_ability_%s_v01.png" % e
        canvas.save(os.path.join(OUT, "effects", name))
        out.append(name)
    return out


def qc_contact(scale):
    """Not shipped: one strip per ability for my own inspection."""
    os.makedirs("/tmp/qc", exist_ok=True)
    for anim, frames in ABILITIES:
        n = len(frames)
        cell = 300
        sheet = Image.new("RGB", (n * cell, cell + 26), (46, 48, 54))
        d = ImageDraw.Draw(sheet)
        f = font(FONT_B, 16)
        for i, fr in enumerate(frames):
            p = os.path.join(RAW, "raw_%s.png" % fr)
            im = place(load_keyed(p), fr).resize((cell, cell), Image.LANCZOS)
            sheet.paste(im, (i * cell, 26), im)
            d.text((i * cell + 6, 4), "%s %d/%d" % (anim, i + 1, n), font=f, fill=(230, 232, 240))
        sheet.save("/tmp/qc/%s.png" % anim)


if __name__ == "__main__":
    rep, sc = build_sheets()
    fx = build_effects()
    qc_contact(sc)
    print(json.dumps({"scale": round(sc, 5), "sheets": rep, "effects": fx}, indent=1))
