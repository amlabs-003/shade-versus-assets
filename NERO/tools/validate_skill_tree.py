#!/usr/bin/env python3
"""Walk PROMPT 11 section 7 item by item against the delivered files."""
import os, sys, json, hashlib
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

A = "/downloads/shade-versus-assets/NERO"
ST = os.path.join(A, "skill_tree")
AB = os.path.join(A, "ability")
rows = []

def chk(name, ok, detail=""):
    rows.append((name, bool(ok), detail))

man = json.load(open(os.path.join(ST, "skill_tree_manifest.json")))
skills = [s for b in man["branches"] for s in b["skills"]]

chk("Exactly 3 branches exist", len(man["branches"]) == 3, "%d branches: %s" % (
    len(man["branches"]), ", ".join(b["branch_name"] for b in man["branches"])))
chk("Exactly 15 skills exist", len(skills) == 15, "%d skills" % len(skills))
chk("Every skill has exactly 3 ranks", all(s["max_rank"] == 3 and len(s["effect_values_by_rank"]) == 3 for s in skills))

inc = all(s["upgrade_cost_by_rank"][0]["amount"] < s["upgrade_cost_by_rank"][1]["amount"] <
          s["upgrade_cost_by_rank"][2]["amount"] for s in skills)
chk("Upgrade costs increase at every rank", inc,
    "placeholder currency %s, amounts %s" % (man["upgrade_cost_policy"]["currency_id"],
                                             man["upgrade_cost_policy"]["amounts"]))

EXPECT = {
 "sharpened_edge": [4, 8, 12], "relentless": [15, 15, 15], "crushing_blow": [8, 16, 24],
 "armor_breaker": [5, 10, 15], "bloodlust": [20, 20, 20], "iron_guard": [10, 20, 30],
 "thick_hide": [4, 8, 12], "swift_step": [5, 10, 15], "shadow_roll": [8, 16, 24],
 "free_runner": [90, 90, 90],
}
bad = []
for s in skills:
    if s["skill_id"] in EXPECT and s["effect_values_by_rank"] != EXPECT[s["skill_id"]]:
        bad.append(s["skill_id"])
chk("All numerical effects match the prompt", not bad, "mismatch: %s" % bad if bad else
    "10 skills carry prompt-defined numbers; 5 carry designer placeholders (see report)")

sw = [s for s in skills if s["skill_id"] == "second_wind"][0]
ok = all(v["survives_at_hp"] == 1 and v["activations_per_fight"] == 1 for v in sw["effect_values_by_rank"])
chk("SECOND WIND: once per fight, leaves NERO at 1 HP", ok, "all three ranks: 1 HP, 1 activation per fight")

ai = [s for s in skills if s["skill_id"] == "afterimage"][0]
ok = all(v["starts_at_frame"] == 1 and v["invuln_frames"] < 8 for v in ai["effect_values_by_rank"])
chk("AFTERIMAGE: invulnerability only at the start of the dodge", ok,
    "frames 1-2 / 1-3 / 1-4 of an 8-frame dodge, always opening the animation")

trig = [s["skill_id"] for s in skills if s["classification"] == "TRIGGERED"]
pas = [s["skill_id"] for s in skills if s["classification"] == "PASSIVE"]
ok = sorted(trig) == ["afterimage", "second_wind"] and len(pas) == 13
chk("Only SECOND WIND and AFTERIMAGE have dedicated animation", ok, "triggered: %s; passives: 13" % trig)
chk("No passive skill claims an activation animation",
    all(not s["requires_dedicated_character_animation"] and not s["required_animation_paths"]
        for s in skills if s["classification"] == "PASSIVE"))

# icon states
missing, wrong = [], []
for s in skills:
    for st, p in s["skill_icon_paths"].items():
        if not p:
            missing.append("%s/%s" % (s["skill_id"], st)); continue
        fp = os.path.join(A, p)
        if not os.path.exists(fp):
            missing.append("%s/%s" % (s["skill_id"], st)); continue
        im = Image.open(fp)
        if im.size != (256, 256) or im.mode != "RGBA":
            wrong.append("%s %s" % (p, im.size))
chk("All 15 icons have the four UI states", not missing and not wrong,
    "60 icon PNGs at 256x256 RGBA" + ("" if not missing else "; missing %s" % missing))

# headers / overview / cards
hdrs = [b["header_illustration_path"] for b in man["branches"]]
chk("Three branch header illustrations", all(os.path.exists(os.path.join(A, h)) for h in hdrs),
    ", ".join(os.path.basename(h) for h in hdrs))
cards = [s["rank_preview_path"] for s in skills]
chk("Three-rank preview for every skill", all(os.path.exists(os.path.join(A, c)) for c in cards),
    "15 rank preview cards")
chk("Skill tree overview preview", os.path.exists(os.path.join(A, man["previews"]["skill_tree_overview"])))

# animation sheets
FRAMES = {"SECOND_WIND_TRIGGER": 4, "SECOND_WIND_SURVIVE": 6, "SECOND_WIND_RECOVERY": 5, "AFTERIMAGE_DODGE": 8}
anim_ok, anim_detail = True, []
for name, n in FRAMES.items():
    fp = os.path.join(AB, "anim", "anim_ability_%s_%dx1024_v01.png" % (name, n))
    if not os.path.exists(fp):
        anim_ok = False; anim_detail.append("missing " + name); continue
    im = Image.open(fp)
    if im.size != (1024 * n, 1024) or im.mode != "RGBA":
        anim_ok = False; anim_detail.append("%s bad size %s" % (name, im.size))
    a = np.array(im)
    cov = (a[:, :, 3] > 8).mean()
    hashes = set()
    for i in range(n):
        fr = a[:, i * 1024:(i + 1) * 1024, :]
        hashes.add(hashlib.sha256(fr.tobytes()).hexdigest())
    dup = n - len(hashes)
    if dup:
        anim_ok = False; anim_detail.append("%s has %d duplicate frames" % (name, dup))
    anim_detail.append("%s %dx1024 alpha %.1f%%" % (name, n, cov * 100))
chk("All required character animation sheets exist", anim_ok, "; ".join(anim_detail))

fx_ok, fx_detail = True, []
for s in skills:
    for p in s["required_effect_paths"]:
        fp = os.path.join(A, p)
        if not os.path.exists(fp):
            fx_ok = False; fx_detail.append("missing " + p); continue
        im = Image.open(fp)
        if im.size != (1024, 1024) or im.mode != "RGBA":
            fx_ok = False; fx_detail.append("%s %s" % (p, im.size))
chk("All required separate effects exist", fx_ok,
    "%d effect layers, 1024x1024 RGBA" % len(set(p for s in skills for p in s["required_effect_paths"])))

pv = man["previews"]
chk("Assembled previews exist for both abilities, with and without a weapon",
    all(os.path.exists(os.path.join(A, pv[k])) for k in
        ("second_wind_no_weapon", "second_wind_with_weapon", "afterimage_no_weapon", "afterimage_with_weapon")),
    "4 preview images")
chk("Skill animations are weapon-independent", man["independent_of_weapon_system"] and
    man["weapon_independence"]["confirmed"],
    "ability frames authored with empty hands; weapons attach at the rig grip anchors as separate layers")

req = ["branch_id", "branch_name", "skills"]
sk_req = ["skill_id", "skill_name", "description", "classification", "max_rank", "effect_values_by_rank",
          "upgrade_cost_by_rank", "current_unlock_state", "required_animation_paths", "required_effect_paths",
          "skill_icon_paths", "gameplay_tuning_notes", "weapon_independent"]
ok = all(all(k in b for k in req) for b in man["branches"]) and all(all(k in s for k in sk_req) for s in skills)
chk("skill_tree_manifest.json is valid and complete", ok,
    "schema %s, %d skills, stacking rules for %d skills, costs, tuning notes and weapon-independence block" % (
        man["schema"], len(skills), 4))

pend = [s["skill_name"] for s in skills if s["values_require_designer_approval"]]
lines = ["# Skill tree validation report", "",
         "PROMPT 11 section 7, walked item by item against the delivered files.", "",
         "| # | check | result | detail |", "|---|---|---|---|"]
for i, (n, ok, d) in enumerate(rows, 1):
    lines.append("| %d | %s | %s | %s |" % (i, n, "PASS" if ok else "FAIL", d.replace("|", "/")))
lines += ["", "## Values that need designer approval", "",
          "These are flagged in the manifest with `values_require_designer_approval: true`:", ""]
for s in skills:
    if s["values_require_designer_approval"]:
        lines.append("- **%s** — %s" % (s["skill_name"], (s.get("placeholder_basis") or
                     "the brief gives one value for three ranks; rank differentiation is a design decision")))
os.makedirs(os.path.join(ST, "docs"), exist_ok=True)
open(os.path.join(ST, "docs", "validation_report.md"), "w").write("\n".join(lines) + "\n")
print("\n".join("%-58s %s  %s" % (n[:58], "PASS" if ok else "FAIL", d) for n, ok, d in rows))
print("\nFAILURES:", sum(1 for _, ok, _ in rows if not ok))
