#!/usr/bin/env python3
"""Build the SHADE VERSUS skill tree assets and manifest from PROMPT 11.

Inputs (generated art, flat magenta backdrop): /downloads/raw_icon_*.png,
/downloads/raw_header_*.png
Outputs: NERO/skill_tree/** plus skill_tree_manifest.json

Run: python3 build_skill_tree.py [--only manifest|icons|headers|cards|overview]
"""
import os, sys, json, hashlib, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skill_tree_data as D

ROOT = "/downloads/shade-versus-assets"
OUT = os.path.join(ROOT, "NERO", "skill_tree")
RAW = "/downloads"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf"

ICON_STATES = ["locked", "available", "purchased", "max_rank"]
MISSING = []


# ---------------------------------------------------------------- image utils
def key_out(rgb):
    """Key the flat magenta backdrop out, same approach as the NERO library tool."""
    a = rgb.astype(np.float32)
    patch = 24
    corners = np.concatenate([
        a[:patch, :patch].reshape(-1, 3), a[:patch, -patch:].reshape(-1, 3),
        a[-patch:, :patch].reshape(-1, 3), a[-patch:, -patch:].reshape(-1, 3)])
    bg = np.median(corners, axis=0)
    dist = np.sqrt(((a - bg) ** 2).sum(axis=2))
    magenta_bg = bool(bg[0] > 150 and bg[2] > 150 and bg[1] < 150)
    if magenta_bg:
        g_ok = a[:, :, 1] < 150
        strong = (a[:, :, 0] > 150) & (a[:, :, 2] > 150) & g_ok & (dist < 130)
        soft = np.clip((dist - 55.0) / 75.0, 0.0, 1.0)
        alpha = np.where(strong, soft, 1.0)
    else:
        alpha = np.clip((dist - 40.0) / 60.0, 0.0, 1.0)
    alpha8 = (alpha * 255).round().astype(np.uint8)
    return np.dstack([rgb, alpha8]).astype(np.uint8), magenta_bg


def despill(arr):
    a = arr.astype(np.float32)
    r, g, b, al = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
    edge = (al > 4) & (al < 250)
    cap = np.minimum(r, b)
    g2 = np.where(edge, np.maximum(g, cap - 40), g)
    a[:, :, 1] = np.clip(g2, 0, 255)
    # pull magenta fringe out of the red channel too
    m = np.clip(r - np.maximum(g, b) * 0.85, 0, 255)
    r2 = np.where(edge, r - m * 0.5, r)
    a[:, :, 0] = np.clip(r2, 0, 255)
    return a.astype(np.uint8)


def load_keyed(path):
    im = Image.open(path)
    if im.mode in ("RGBA", "LA"):
        arr = np.array(im.convert("RGBA"))
        if arr[:20, :20, 3].mean() < 12:
            # the generator already returned genuine transparency: keep it
            a = arr.astype(np.float32)
            a[:, :, 3] = np.where(a[:, :, 3] < 8, 0, a[:, :, 3])
            out = Image.fromarray(a.astype(np.uint8), "RGBA")
            bbox = out.getbbox()
            if bbox is None:
                raise SystemExit("empty alpha: " + path)
            return out.crop(bbox)
    im = im.convert("RGB")
    rgba, magenta = key_out(np.array(im))
    rgba = despill(rgba)
    out = Image.fromarray(rgba, "RGBA")
    if not magenta:
        MISSING.append("not magenta background: " + path)
    bbox = out.getbbox()
    if bbox is None:
        raise SystemExit("empty key: " + path)
    return out.crop(bbox)


def fit(im, box):
    w, h = im.size
    s = min(box / w, box / h)
    return im.resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def glow(alpha, colour, radius, strength):
    g = alpha.filter(ImageFilter.GaussianBlur(radius))
    a = np.array(g).astype(np.float32) * strength
    a = np.clip(a, 0, 255).astype(np.uint8)
    layer = Image.new("RGBA", alpha.size, colour + (0,))
    layer.putalpha(Image.fromarray(a))
    return layer


def vgrad(size, top, bottom):
    w, h = size
    t = np.linspace(0, 1, h)[:, None]
    arr = np.zeros((h, w, 3), np.float32)
    for i in range(3):
        arr[:, :, i] = top[i] + (bottom[i] - top[i]) * t
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def font(path, size):
    return ImageFont.truetype(path, size)


def text(d, xy, s, f, fill, anchor="la"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


# ---------------------------------------------------------------- icon states
def render_icon(art, accent, state, size=256):
    pad = 10
    inner = size - pad * 2
    base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    r = int(size * 0.22)
    plate_top, plate_bot = (26, 29, 37), (12, 13, 18)
    if state == "max_rank":
        plate_top, plate_bot = (44, 34, 18), (18, 15, 10)
    plate = vgrad((size, size), plate_top, plate_bot).convert("RGBA")
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=r, fill=255)
    base.paste(plate, (0, 0), mask)

    emblem = fit(art, int(inner * 0.86))
    ex = (size - emblem.width) // 2
    ey = (size - emblem.height) // 2

    if state == "locked":
        g = np.array(emblem.convert("RGBA")).astype(np.float32)
        lum = (0.299 * g[:, :, 0] + 0.587 * g[:, :, 1] + 0.114 * g[:, :, 2]) * 0.42
        g[:, :, 0] = g[:, :, 1] = g[:, :, 2] = lum
        g[:, :, 3] *= 0.80
        emblem = Image.fromarray(g.clip(0, 255).astype(np.uint8), "RGBA")
        rim = (70, 76, 88)
        rim_w = 4
        halo_strength = 0.0
    elif state == "available":
        rim = hexrgb(accent)
        rim_w = 5
        halo_strength = 0.55
    elif state == "purchased":
        rim = (176, 142, 72)
        rim_w = 4
        halo_strength = 0.0
    else:
        rim = (250, 214, 120)
        rim_w = 6
        halo_strength = 1.0

    if halo_strength > 0:
        halo = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        hg = glow(emblem.split()[3].resize((emblem.width, emblem.height)), rim, 16, halo_strength)
        halo.alpha_composite(hg, (ex, ey))
        base.alpha_composite(Image.composite(halo, Image.new("RGBA", (size, size), (0, 0, 0, 0)),
                                             mask))

    base.alpha_composite(emblem, (ex, ey))

    d = ImageDraw.Draw(base)
    d.rounded_rectangle([1, 1, size - 2, size - 2], radius=r, outline=rim + (255,), width=rim_w)
    if state == "max_rank":
        d.rounded_rectangle([rim_w + 5, rim_w + 5, size - rim_w - 6, size - rim_w - 6],
                            radius=r - 6, outline=(150, 112, 44, 220), width=2)
    if state == "locked":
        # padlock, bottom right
        bx, by, bw, bh = size - 70, size - 68, 42, 34
        d.rounded_rectangle([bx, by + 12, bx + bw, by + 12 + bh], radius=6,
                            fill=(26, 29, 36, 245), outline=(176, 184, 198, 255), width=3)
        d.arc([bx + 7, by - 6, bx + bw - 7, by + 26], 180, 360, fill=(176, 184, 198, 255), width=4)
        d.ellipse([bx + bw // 2 - 4, by + 24, bx + bw // 2 + 4, by + 32], fill=(176, 184, 198, 255))
    if state == "purchased":
        cx, cy = size - 48, size - 46
        d.ellipse([cx - 21, cy - 21, cx + 21, cy + 21], fill=(24, 26, 32, 240), outline=(196, 158, 84, 255), width=3)
        d.line([cx - 10, cy + 1, cx - 2, cy + 9, cx + 11, cy - 9], fill=(226, 190, 104, 255), width=4, joint="curve")
    if state == "max_rank":
        for i in range(3):
            px = size // 2 - 30 + i * 30
            d.polygon([(px, size - 30), (px + 7, size - 36), (px + 14, size - 30), (px + 7, size - 24)],
                      fill=(246, 210, 110, 255))
    return base


def build_icons():
    for sk in D.SKILLS:
        raw = os.path.join(RAW, "raw_icon_%s.png" % sk["id"])
        if not os.path.exists(raw):
            MISSING.append("missing icon art: " + raw)
            continue
        art = load_keyed(raw)
        branch = next(b for b in D.BRANCHES if b["id"] == sk["branch"])
        d = os.path.join(OUT, "icons", sk["id"])
        os.makedirs(d, exist_ok=True)
        for st in ICON_STATES:
            im = render_icon(art, branch["accent"], st, 256)
            im.save(os.path.join(d, "icon_%s_%s_v01.png" % (sk["id"], st)))


# ---------------------------------------------------------------- headers
def build_headers():
    os.makedirs(os.path.join(OUT, "headers"), exist_ok=True)
    for b in D.BRANCHES:
        raw = os.path.join(RAW, "raw_header_%s.png" % b["id"])
        if not os.path.exists(raw):
            MISSING.append("missing header art: " + raw)
            continue
        im = Image.open(raw).convert("RGB")
        w, h = im.size
        target = 1024 / 512
        if w / h > target:
            nw = int(h * target)
            im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = int(w / target)
            im = im.crop((0, 0, w, nh))
        im.resize((1024, 512), Image.LANCZOS).save(
            os.path.join(OUT, "headers", "branch_header_%s_v01.png" % b["id"]))


# ---------------------------------------------------------------- rank cards
def effect_text(sk, i):
    v = sk["effect_values"][i]
    k = sk["effect_key"]
    if isinstance(v, dict):
        if k == "lethal_hit_survival":
            return "survive lethal hit at 1 HP, 1x per fight"
        if k == "dodge_start_invuln_frames":
            return "invulnerable frames %d-%d (%d ms @60fps)" % (
                v["starts_at_frame"], v["starts_at_frame"] + v["invuln_frames"] - 1, v["invuln_ms_at_60fps"])
        return str(v)
    if v is None:
        return "VALUE PENDING DESIGNER"
    if k == "damage_bonus_pct":
        return "+%d%% all damage" % v
    if k == "combo_window_bonus_pct":
        return "+%d%% combo window" % v
    if k == "heavy_attack_damage_bonus_pct":
        return "+%d%% heavy attack damage" % v
    if k == "heavy_attack_defense_ignore_pct":
        return "ignore %d%% of enemy defense" % v
    if k == "third_combo_hit_bonus_pct":
        return "+%d%% on the third combo hit" % v
    if k == "block_absorb_bonus_pct":
        return "+%d%% damage absorbed while blocking" % v
    if k == "incoming_damage_reduction_pct":
        return "-%d%% incoming damage" % v
    if k == "movement_speed_bonus_pct":
        return "+%d%% movement speed" % v
    if k == "dodge_distance_bonus_pct":
        return "+%d%% dodge distance" % v
    if k == "attack_move_speed_retained_pct":
        return "keep %d%% move speed while attacking" % v
    if k == "hit_recovery_reduction_pct":
        return "%d%% faster recovery after being hit" % v
    if k == "block_stamina_cost_reduction_pct":
        return "-%d%% block stamina cost" % v
    if k == "post_dodge_recovery_reduction_pct":
        return "%d%% faster recovery after a dodge" % v
    return str(v)


def build_cards():
    os.makedirs(os.path.join(OUT, "previews"), exist_ok=True)
    W, H = 1200, 430
    for sk in D.SKILLS:
        branch = next(b for b in D.BRANCHES if b["id"] == sk["branch"])
        acc = hexrgb(branch["accent"])
        card = vgrad((W, H), (22, 24, 31), (11, 12, 16)).convert("RGBA")
        d = ImageDraw.Draw(card)
        d.rectangle([0, 0, 8, H], fill=acc + (255,))
        icon_path = os.path.join(OUT, "icons", sk["id"], "icon_%s_available_v01.png" % sk["id"])
        if os.path.exists(icon_path):
            ic = Image.open(icon_path).convert("RGBA").resize((230, 230), Image.LANCZOS)
            card.alpha_composite(ic, (44, (H - 230) // 2))
        x = 310
        text(d, (x, 46), sk["name"], font(FONT_B, 52), (240, 242, 248))
        chip = sk["classification"]
        cw = d.textlength(chip, font=font(FONT_B, 24)) + 26
        d.rounded_rectangle([x, 116, x + cw, 154], radius=8,
                            fill=(acc[0] // 4, acc[1] // 4, acc[2] // 4, 255), outline=acc + (255,), width=2)
        text(d, (x + 13, 135), chip, font(FONT_B, 24), acc, anchor="lm")
        text(d, (x + cw + 22, 135), branch["name"] + " BRANCH", font(FONT_B, 24), (128, 136, 152), anchor="lm")
        desc = sk["description"]
        # wrap
        words, line, lines = desc.split(), "", []
        for wd in words:
            t = (line + " " + wd).strip()
            if d.textlength(t, font=font(FONT_R, 26)) > W - x - 60:
                lines.append(line); line = wd
            else:
                line = t
        lines.append(line)
        yy = 178
        for ln in lines[:2]:
            text(d, (x, yy), ln, font(FONT_R, 26), (176, 184, 198))
            yy += 34
        # three rank rows
        ry = 262
        for i in range(3):
            row = (30, 33, 42) if i % 2 == 0 else (25, 28, 36)
            d.rounded_rectangle([x, ry, W - 34, ry + 44], radius=8, fill=row + (255,))
            text(d, (x + 16, ry + 22), "RANK %d" % (i + 1), font(FONT_B, 24), (232, 236, 244), anchor="lm")
            text(d, (x + 140, ry + 22), effect_text(sk, i), font(FONT_R, 24), (196, 204, 218), anchor="lm")
            if sk.get("placeholder"):
                text(d, (W - 50, ry + 22), "PENDING", font(FONT_B, 20), (214, 160, 84), anchor="rm")
            else:
                text(d, (W - 50, ry + 22), "cost %d %s" % (D.COST_PLACEHOLDER["amounts"][i],
                                                           D.COST_PLACEHOLDER["currency_id"]),
                     font(FONT_R, 20), (120, 128, 142), anchor="rm")
            ry += 50
        card.convert("RGB").save(os.path.join(OUT, "previews", "skill_%s_ranks_v01.png" % sk["id"]))


# ---------------------------------------------------------------- overview
def build_overview():
    W, H = 1760, 1180
    bg = vgrad((W, H), (14, 15, 20), (6, 7, 9)).convert("RGBA")
    d = ImageDraw.Draw(bg)
    text(d, (W // 2, 58), "NERO  ·  SKILL TREE", font(FONT_B, 62), (238, 240, 248), anchor="mm")
    text(d, (W // 2, 108), "3 branches  ·  15 skills  ·  3 ranks each  ·  weapon-independent",
         font(FONT_R, 26), (132, 140, 156), anchor="mm")
    colw = (W - 120) // 3
    for bi, b in enumerate(D.BRANCHES):
        acc = hexrgb(b["accent"])
        x0 = 40 + bi * colw
        x1 = x0 + colw - 20
        hdr_path = os.path.join(OUT, "headers", "branch_header_%s_v01.png" % b["id"])
        hy = 168
        if os.path.exists(hdr_path):
            hdr = Image.open(hdr_path).convert("RGB")
            hw = x1 - x0
            hh = int(hw * 0.5)
            hdr = hdr.resize((hw, hh), Image.LANCZOS)
            shade = Image.new("RGBA", (hw, hh), (0, 0, 0, 0))
            sd = ImageDraw.Draw(shade)
            for yy in range(hh):
                a = int(150 * (yy / hh) ** 1.6)
                sd.line([(0, yy), (hw, yy)], fill=(6, 7, 10, a))
            hdr = Image.alpha_composite(hdr.convert("RGBA"), shade)
            bg.alpha_composite(hdr, (x0, hy))
            d.rectangle([x0, hy, x1, hy + hh], outline=acc + (200,), width=2)
            text(d, (x0 + 18, hy + hh - 22), b["name"], font(FONT_B, 44), (245, 246, 250), anchor="ls")
            text(d, (x1 - 18, hy + hh - 24), b["identity"].split(" visual")[0], font(FONT_R, 20),
                 (208, 214, 226), anchor="rs")
            y = hy + hh + 26
        else:
            y = hy
        skills = [s for s in D.SKILLS if s["branch"] == b["id"]]
        for si, sk in enumerate(skills):
            row_h = 132
            d.rounded_rectangle([x0, y, x1, y + row_h - 12], radius=10, fill=(20, 22, 29, 255),
                                outline=(38, 42, 52, 255), width=1)
            ip = os.path.join(OUT, "icons", sk["id"], "icon_%s_available_v01.png" % sk["id"])
            if os.path.exists(ip):
                ic = Image.open(ip).convert("RGBA").resize((104, 104), Image.LANCZOS)
                bg.alpha_composite(ic, (x0 + 12, y + 8))
            tx = x0 + 130
            text(d, (tx, y + 26), sk["name"], font(FONT_B, 28), (234, 238, 246))
            text(d, (tx, y + 60), effect_text(sk, 2), font(FONT_R, 19), (168, 176, 192))
            tag = sk["classification"]
            tw = d.textlength(tag, font=font(FONT_B, 16)) + 14
            d.rounded_rectangle([tx, y + 86, tx + tw, y + 108], radius=5,
                                fill=(acc[0] // 5, acc[1] // 5, acc[2] // 5, 255), outline=acc + (200,), width=1)
            text(d, (tx + 7, y + 97), tag, font(FONT_B, 16), acc, anchor="lm")
            if sk.get("requires_animation"):
                text(d, (tx + tw + 12, y + 97), "dedicated animation", font(FONT_R, 16), (150, 158, 172), anchor="lm")
            # rank pips
            for i in range(3):
                px = x1 - 26 - (2 - i) * 26
                d.polygon([(px, y + 92), (px + 8, y + 84), (px + 16, y + 92), (px + 8, y + 100)],
                          fill=(246, 210, 110, 255) if i < 3 else (60, 64, 74, 255))
            if si < len(skills) - 1:
                d.line([(x0 + 64, y + row_h - 12), (x0 + 64, y + row_h + 4)], fill=acc + (140,), width=3)
            y += row_h
    text(d, (W // 2, H - 26), "icons shown in the AVAILABLE state; locked, purchased and max-rank states ship per skill",
         font(FONT_R, 20), (96, 104, 118), anchor="mm")
    bg.convert("RGB").save(os.path.join(OUT, "previews", "skill_tree_overview_v01.png"))


# ---------------------------------------------------------------- manifest
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def rel(path):
    return os.path.relpath(path, os.path.join(ROOT, "NERO"))


def icon_entry(sk):
    base = os.path.join(OUT, "icons", sk["id"])
    out = {}
    for st in ICON_STATES:
        p = os.path.join(base, "icon_%s_%s_v01.png" % (sk["id"], st))
        out[st] = rel(p) if os.path.exists(p) else None
    return out


def build_manifest():
    branches = []
    for b in D.BRANCHES:
        skills = []
        for sk in [s for s in D.SKILLS if s["branch"] == b["id"]]:
            entry = {
                "skill_id": sk["id"],
                "skill_name": sk["name"],
                "order_in_branch": sk["order"],
                "description": sk["description"],
                "classification": sk["classification"],
                "max_rank": 3,
                "effect_key": sk["effect_key"],
                "effect_units": sk["effect_units"],
                "effect_values_by_rank": sk["effect_values"],
                "upgrade_cost_by_rank": [
                    {"rank": i + 1, "amount": D.COST_PLACEHOLDER["amounts"][i],
                     "currency_id": D.COST_PLACEHOLDER["currency_id"], "placeholder": True}
                    for i in range(3)],
                "current_unlock_state": {
                    "state": "locked",
                    "purchased_rank": 0,
                    "note": "Default state in a fresh profile. Unlock state is runtime data owned by the game, not by this manifest; the manifest records the default so the UI has a starting value.",
                },
                "requires_dedicated_character_animation": bool(sk.get("requires_animation", False)),
                "required_animation_paths": sk.get("animations", []),
                "required_effect_paths": sk.get("effects", []),
                "skill_icon_paths": icon_entry(sk),
                "rank_preview_path": "skill_tree/previews/skill_%s_ranks_v01.png" % sk["id"],
                "gameplay_tuning_notes": sk["tuning_notes"],
                "values_require_designer_approval": bool(sk.get("placeholder") or sk.get("rank_curve_unresolved") or sk.get("agent_pick")),
                "placeholder_basis": sk.get("placeholder_basis"),
                "value_provenance": sk.get("provenance", "from PROMPT 11"),
                "source_in_prompt": sk["source"],
                "weapon_independent": True,
            }
            if sk.get("rank_curve_unresolved"):
                entry["open_design_question"] = (
                    "The brief gives one value for this skill but three ranks. Rank differentiation "
                    "needs a designer decision; until then every rank carries the brief's single value.")
            skills.append(entry)
        branches.append({
            "branch_id": b["id"],
            "branch_name": b["name"],
            "order": b["order"],
            "visual_identity": b["identity"],
            "description": b["description"],
            "accent_colour": b["accent"],
            "header_illustration_path": "skill_tree/headers/branch_header_%s_v01.png" % b["id"],
            "skill_count": len(skills),
            "skills": skills,
        })
    manifest = {
        "schema": "shade_versus.skill_tree_manifest/v1",
        "project": D.TREE_META["project"],
        "character": D.TREE_META["character"],
        "source_prompt": D.TREE_META["prompt_source"],
        "global_contract": D.TREE_META["global_contract"],
        "generated": "2026-12-08",
        "independent_of_weapon_system": True,
        "rig": {
            "rig_manifest": D.TREE_META["rig_manifest"],
            "canvas": D.TREE_META["canvas"],
            "icon_canvas_px": D.TREE_META["icon_canvas"],
            "ability_frame_rule": "every ability frame is exactly 1024x1024, NERO in side view facing right, sole on the y=968 baseline, body centre on x=512",
            "layer_order_for_abilities": {
                "fx_aura_back": 80,
                "character_ability_frames": 50,
                "weapon_far": 84,
                "weapon_near": 88,
                "fx_ability_front": 92,
            },
            "weapon_attachment": "weapons attach at the rig grip anchors; ability frames are authored with empty hands and no weapon in frame",
        },
        "totals": {
            "branches": len(branches),
            "skills": len(D.SKILLS),
            "ranks_per_skill": 3,
            "icon_states": ICON_STATES,
            "icon_assets": len(D.SKILLS) * len(ICON_STATES),
            "branch_headers": len(D.BRANCHES),
            "rank_previews": len(D.SKILLS),
            "tree_overview_previews": 1,
            "dedicated_animation_skills": len([s for s in D.SKILLS if s.get("requires_animation")]),
            "passive_skills_without_activation_animation": len(
                [s for s in D.SKILLS if not s.get("requires_animation")]),
        },
        "upgrade_cost_policy": D.COST_PLACEHOLDER,
        "stacking_rules": D.STACKING_RULES,
        "weapon_independence": D.WEAPON_INDEPENDENCE,
        "passive_vs_triggered_policy": {
            "triggered": ["second_wind", "afterimage"],
            "passive": [s["id"] for s in D.SKILLS if s["classification"] == "PASSIVE"],
            "rule": "Only SECOND WIND and AFTERIMAGE receive dedicated full-body animation. The thirteen passive skills modify existing gameplay behaviour and must not be given invented activation animations; they get UI icons and effect layers only.",
        },
        "ability_asset_root": "ability/",
        "previews": {
            "skill_tree_overview": "skill_tree/previews/skill_tree_overview_v01.png",
            "second_wind_no_weapon": "ability/previews/second_wind_preview_no_weapon_v01.png",
            "second_wind_with_weapon": "ability/previews/second_wind_preview_with_weapon_v01.png",
            "afterimage_no_weapon": "ability/previews/afterimage_preview_no_weapon_v01.png",
            "afterimage_with_weapon": "ability/previews/afterimage_preview_with_weapon_v01.png",
        },
        "branches": branches,
    }
    p = os.path.join(OUT, "skill_tree_manifest.json")
    json.dump(manifest, open(p, "w"), indent=1)
    # integrity block: file sizes and hashes of everything the manifest points at
    files = {}
    for base in (OUT, os.path.join(ROOT, "NERO", "ability")):
        for root, _, names in os.walk(base):
            for n in sorted(names):
                if n.endswith(".png"):
                    fp = os.path.join(root, n)
                    files[rel(fp)] = {"bytes": os.path.getsize(fp), "sha256": sha(fp)}
    json.dump(files, open(os.path.join(OUT, "asset_checksums.json"), "w"), indent=1)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="all")
    a = ap.parse_args()
    if a.only in ("all", "icons"):
        build_icons()
    if a.only in ("all", "headers"):
        build_headers()
    if a.only in ("all", "cards"):
        build_cards()
    if a.only in ("all", "overview"):
        build_overview()
    if a.only in ("all", "manifest"):
        print("manifest:", build_manifest())
    if MISSING:
        print("ISSUES:")
        for m in MISSING:
            print("  -", m)


if __name__ == "__main__":
    main()
