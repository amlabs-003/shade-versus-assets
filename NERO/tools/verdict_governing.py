"""The governing verdict artifact, generated from band_motion.judge() and nothing else.

usage: python3 NERO/tools/verdict_governing.py [family ...]

Writes NERO/manifests/motion_verdicts_2026-12-09_aligned.json. One entry point builds the report and
the verdict together, so the artifact cannot carry numbers from a series other than the one judged.
"""
import glob
import json
import hashlib
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import band_motion as BM

OUT = os.path.join(ROOT, "NERO", "manifests", "motion_verdicts_governing_2026-12-09.json")
CACHE = "/tmp/governing_rows_v2.json"


def commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        return "unknown"


PLANTED = json.load(open(os.path.join(ROOT, "NERO/manifests/planted_weapon_rows.json")))["rows"]


def header():
    return {
        "what": ("The governing motion verdicts. Regenerated from band_motion.judge() at the instrument "
                 "commit below: band centroid on the full silhouette with the weapon in it, on frames "
                 "aligned by translation only, limits from docs/CLASS_LIMITS.md, "
                 "reversal deadband at 0.006 of figure height, foot slide judged only where the brief "
                 "plants the feet. Supersedes every earlier verdict artifact: same rows, current build."),
        "measure": BM.MEASURE,
        "instrument_commit": commit(),
        "alpha_min": BM.ALPHA_MIN,
        "canvas": BM.CANVAS,
        "limits_source": "NERO/docs/CLASS_LIMITS.md (band_motion.CLASS_RULES)",
        "reversal_deadband": "0.006 of figure height, the idle class noise floor",
        "foot_slide": ("a quarter of the row's own foot length, taken from frames with one contact group, "
                       "then the family median, then the library median marked borrowed; judged on idle and "
                       "block only, recorded and unjudged elsewhere"),
        "no_truncation_rule": "every band is judged on every frame of the row or unjudged",
        "hand_and_grip": ("unmeasurable library-wide, not per row: the hand is drawn merged into the haft "
                          "and the body, so the profile along the haft has no isolated bump to find, on "
                          "every frame tested and in every coordinate space. See docs/CLASS_LIMITS.md, "
                          "method limits."),
        "head_band": ("recorded on every row and judged on none: it is not one of the verdict checks. On "
                      "rows where a held weapon overlaps the head it is not a head measurement at all, "
                      "which on void_spear IDLE showed as a 179 px step between frames whose heads are "
                      "139 and 100 px tall."),
    }


DEFECT_REASONS = ("body_box_above_head", "no_head_box", "figure_too_small", "will_not_fit",
                  "no_figure", "figure_lost", "weapon_lost_on_unmap")
METHOD_REASONS = ("no_fist", "no_haft", "no_body_span", "weapon_set_not_carried", "weapon_count_short",
                  "no_weapon", "no_silhouette")


def reason_code(exc):
    """(code, why) for a refused row.

    defect        the instrument or the pipeline cannot measure it yet, and the row is waiting on a fix
    method_limit  the method genuinely cannot measure it, and the row is waiting on nothing
    no_frames     the frames do not exist

    The distinction is who is waiting. A defect row is not a result and is never counted as one; a
    method limit is a result about the method, and the table shows both counts by reason so a reader can
    see how many unmeasurable rows would come back if the instrument were finished.
    """
    why = str(exc)
    reason = ""
    for r in ("body_box_above_head", "no_head_box", "no_fist", "no_haft", "no_body_span",
              "weapon_set_not_carried", "weapon_count_short", "no_weapon", "figure_too_small",
              "will_not_fit", "no_figure", "figure_lost", "weapon_lost_on_unmap"):
        if r in why:
            reason = r
            break
    if reason in DEFECT_REASONS:
        return "defect", why
    if reason in METHOD_REASONS:
        return "method_limit", why
    return "defect", why or type(exc).__name__


def summarise(rows):
    by_result, by_reason = {}, {}
    for v in rows.values():
        res = v.get("result") or ("pass" if v.get("passes") else "fail")
        by_result[res] = by_result.get(res, 0) + 1
        if res == "unmeasurable":
            c = v.get("reason_code") or "unknown"
            by_reason[c] = by_reason.get(c, 0) + 1
    passing_unjudged = sum(1 for v in rows.values()
                           if (v.get("result") or ("pass" if v.get("passes") else "fail")) == "pass"
                           and (v.get("unjudged") or v.get("unjudged_checks")))
    accepted = sorted(n for n, v in rows.items() if v.get("user_accepted"))
    return {"by_result": by_result, "by_reason": by_reason,
            "passing_rows_with_an_unjudged_check": passing_unjudged,
            "rows_accepted_by_user": len(accepted),
            "accepted_by_user": accepted,
            "acceptance_rule": ("a row accepted by the user stays a fail and its numbers stand; the "
                                "acceptance is a separate record saying he saw the evidence and chose "
                                "not to spend a redraw on it, and it is not a pass"),
            "display_rule": ("no number appears without the limit it was compared against, the class it "
                             "was judged under and whether it was judged at all: an attack row's limits "
                             "are loose because an attack is supposed to move, and a recorded but unjudged "
                             "number is not a verdict"),
            "rule": ("a defect row is not a result and is never counted as one; method_limit means the "
                     "method cannot measure it and the row is waiting on nothing; no_frames means the "
                     "frames do not exist")}


# Rows the user has looked at, with the evidence in front of him, and accepted as they are. A row
# stays a fail: the measurement said what it said and this record does not change a number. It says
# the person who owns the library decided the defect is not worth a redraw, which is a decision the
# instrument cannot make and must not be allowed to hide.
USER_ACCEPTED = {
    "anim_shadow_blade_RUN_8x1024_v01.png": {
        "on": "2026-12-09", "at": "04:14 EET",
        "what_he_saw": "the RUN contact strip: hips -179.1 into f5 with the step either side of it",
        "decision": "accepted as drawn, no redraw",
        "source": "main relayed the user's own messages on his WhatsApp channel: 'good, all of them', "
                  "'adopt them', 'the frames'"},
    "anim_soul_reaper_RUN_8x1024_v01.png": {
        "on": "2026-12-09", "at": "04:14 EET",
        "what_he_saw": "the RUN contact strip and the re-cut of f3 to f6 showing f4 out of pose",
        "decision": "accepted as drawn, no redraw",
        "source": "main relayed the user's own messages on his WhatsApp channel, same batch"},
    "anim_void_spear_RUN_8x1024_v01.png": {
        "on": "2026-12-09", "at": "04:14 EET",
        "what_he_saw": "the RUN contact strip: legs -231.7 into f4 and +282.4 out of it",
        "decision": "accepted as drawn, no redraw",
        "source": "main relayed the user's own messages on his WhatsApp channel, same batch"},
    "anim_twin_fangs_RUN_8x1024_v01.png": {
        "on": "2026-12-09", "at": "04:14 EET",
        "what_he_saw": "the RUN contact strip, including the two hip steps 3 px over the 91.1 px limit",
        "decision": "accepted as drawn, no redraw; the run-limit question for this row is closed",
        "source": "main relayed the user's own messages on his WhatsApp channel, same batch"},
}


# Rows main has decided not to spend a redraw on, with the number that decided it. Distinct from
# USER_ACCEPTED: the user has not seen these. They stay fails in the count unless the rule that failed
# them has been changed, and the record says which of the two happened.
MAIN_DECISIONS = {
    # the drawn v02 sheet, renamed to the comparison path on 2026-12-09 when the derived row took v01
    "anim_doom_axe_IDLE_6x1024_v02_drawn_comparison.png": {
        "on": "2026-12-09", "at": "04:17 EET", "by": "main",
        "decision": "within noise, no redraw",
        "the_number": "legs 8.1 px against a 6.9 px limit, 1.2 px over, on a legs band whose noise floor "
                      "is 0.63 px; every other check on the row passes, including the foot slide",
    },
    "anim_soul_reaper_IDLE_6x1024_v01.png": {
        "on": "2026-12-09", "at": "04:17 EET", "by": "main",
        "decision": "accepted, no redraw, reopenable",
        "the_number": "hips 11.1 px against a 6.8 px limit, a smooth two-sided sway of 2, 1, 3, 8 and 11 px "
                      "rather than a displaced frame; a one percent sway in an idle was judged acceptable",
        "reopen_if": "the user ever says the idle looks dead",
    },
}


# Rows the main agent has ruled on after a check failed them, where the ruling is that the check cannot
# carry a verdict on this row. Distinct from MAIN_DECISIONS, which records a redraw not being spent: here
# the row's result is changed, and the failing check stays on the row beside the ruling so a reader sees
# both the number and the reason it does not stand.
MAIN_RULINGS = {
    "anim_shadow_blade_RUN_8x1024_v01.png": {
        "on": "2026-12-09", "at": "05:33 EET", "by": "main", "ruled_result": "pass",
        "decision": "pass; the loop check cannot separate this row's defect from its own noise",
        "the_number": "wrap step 85.1 px against 81.4 px, 3.7 px over on an 814 px figure, which is inside "
                      "the instrument's noise floor",
    },
    "anim_twin_fangs_RUN_8x1024_v01.png": {
        "on": "2026-12-09", "at": "05:33 EET", "by": "main", "ruled_result": "pass",
        "decision": "pass; 1.19x the adjacent tolerance is inside the spread of a run cycle",
        "the_number": "wrap step 108.4 px against 91.1 px on a 911 px figure; the wrap is one stride among "
                      "strides that already vary",
    },
}


def apply_rulings(rows):
    """Put the main agent's rulings on the rows, and mark the check each ruling overrules."""
    for name, rec in MAIN_RULINGS.items():
        row = rows.get(name)
        if not row:
            continue
        row["result"] = rec["ruled_result"]
        row["main_ruling"] = rec
        for c in row.get("checks") or []:
            if c.get("pass") is False:
                c["overruled_by"] = ("main ruling 2026-12-09: %s. The number stays on the row; it is not a "
                                     "verdict on this row" % rec["decision"])



# Where a human verdict and the instrument's verdict disagree, the human verdict governs the row's state
# and the instrument's result is recorded beside it in full, never instead of it and never erased by it.
# An instrument that cannot see the defect does not overrule the verdict that saw it, and it does not get
# to hide its own number either. Main's ruling 2026-12-09.
MAIN_VERDICTS = {
    "anim_soul_reaper_VICTORY_6x1024_v01.png": {
        "on": "2026-12-09", "at": "08:35 EET", "by": "main",
        "row_state": "rejected",
        "decision": "rejected on the stance clause",
        "instrument_detail": "frame mode, pass on the two band steps: hips 68.0 px, legs 74.3 px, and foot "
                             "slide 495.3 px against a 33.0 px limit recorded and unjudged for the victory class",
        "why": "the instrument measures band motion and does not measure a stance clause, so a pass here is "
               "silent on the thing that rejected the row",
    },
}


def apply_verdicts(rows):
    """Put a human verdict on the row beside the instrument's result, and make the pass read honestly."""
    for name, rec in MAIN_VERDICTS.items():
        row = rows.get(name)
        if not row:
            continue
        row["instrument_result"] = row.get("result")
        row["row_state"] = rec["row_state"]
        row["main_verdict"] = rec
        row["read_this_first"] = ("main %s on 2026-12-09 (%s). The instrument result beside it is %s and is "
                                  "silent on the thing that rejected the row; it is not the row's state."
                                  % (rec["decision"], rec["why"], row.get("result")))


MODE_RECORD = os.path.join(ROOT, "NERO", "manifests", "drafts", "derived_rows.json")


def record_disagreements(rows):
    """Name the other measurement where it differs from this artifact's own, and leave both numbers.

    The governing artifact is authoritative for the number it carries. Where another measurement of the same
    row disagrees, the artifact keeps its own and names the other with its source and the fact that they
    differ: a discrepancy is information, and a discrepancy resolved by picking the friendlier number is how
    a record starts lying. Main's ruling 2026-12-09.
    """
    try:
        modes = json.load(open(MODE_RECORD)).get("rows") or {}
    except Exception:
        return
    for path, mode in modes.items():
        key = os.path.basename(path)
        row = rows.get(key)
        if not row or not mode.get("verdict"):
            continue
        theirs, mine, out = mode["verdict"], row, {}
        pairs = (("hips_step_px", (row.get("hips") or {}).get("worst_step_px")),
                 ("legs_step_px", (row.get("legs") or {}).get("worst_step_px")),
                 ("foot_slide_px", (row.get("foot") or {}).get("slide_px")))
        for name, myval in pairs:
            their = theirs.get(name)
            if their is None or myval is None:
                continue
            if abs(float(their) - float(myval)) > 0.05:
                out[name] = {"this_artifact": myval, "the_other_measurement": their,
                             "source": os.path.relpath(MODE_RECORD, ROOT),
                             "note": "two measurements of the same row in the same mode disagree; both are "
                                     "kept, this artifact's number is the one it carries, and neither is "
                                     "reconciled by preference"}
        if out:
            row["disagreements"] = out

BRIEF = os.path.join(ROOT, "NERO", "docs", "NERO_modular_asset_prompts.md")


def expected_rows():
    """(family, animation, frames) for every row the brief requires, read from the brief itself.

    A family with no sheets must still appear. An absent family is worse than one marked no_frames,
    because a reader adds up what is there and never learns what is missing.
    """
    out = []
    if not os.path.exists(BRIEF):
        return out
    cur = None
    for line in open(BRIEF, encoding="utf-8"):
        m = re.match(r"#\s*PROMPT\s+\d+\s*—\s*(.+)", line.strip())
        if m:
            cur = re.sub(r"[^a-z]+", "_", m.group(1).strip().lower()).strip("_")
            continue
        mm = re.match(r"-\s*`([A-Z_0-9]+)`\s*(\d+)", line.strip())
        if cur and mm:
            out.append((cur, mm.group(1), int(mm.group(2))))
    return out


def class_limits(cls):
    rule = BM.CLASS_RULES.get(cls) or {}
    out = {}
    for band, spec in (rule.get("gated") or {}).items():
        out[band] = {"fraction": spec.get("max_step_fraction"), "source": spec.get("source")}
    return out


def row_modes():
    """The instrument mode each derived row must be judged in, from the assembly lane's mode record.

    A derived row is one drawing resampled, so the per-frame weapon finder and the per-frame body box are
    both the wrong instrument: judging one in frame mode records a finder failure as a row failure.
    """
    p = os.path.join(ROOT, "NERO/manifests/drafts/derived_rows.json")
    if not os.path.exists(p):
        return {}
    try:
        return json.load(open(p)).get("rows") or {}
    except Exception:
        return {}


def sheet_sha(path):
    """sha256 of the sheet a row's numbers were measured from.

    A path is a label and a rename moves labels onto different things, so the merge keys on this and not
    on the path: an entry is only accepted when the file at its path is still the file it scored.
    """
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def _missing_paths(data):
    """Rows whose key names a sheet that is not in the tree and that do not declare the absence."""
    bad = []
    for key, rec in data.get("rows", {}).items():
        fam = rec.get("family") or ""
        if os.path.exists(os.path.join(ROOT, "NERO/anim", fam, key)):
            continue
        if rec.get("reason_code") == "no_frames" or rec.get("sheet_absent"):
            continue
        bad.append(key)
    return bad


def _filler_shadowing(data):
    """Rows that claim no_frames while their sheet is on disk: the filler outlived the row."""
    out = []
    for key, rec in data.get("rows", {}).items():
        if rec.get("reason_code") != "no_frames":
            continue
        fam = rec.get("family") or ""
        if os.path.exists(os.path.join(ROOT, "NERO/anim", fam, key)):
            out.append(key)
    return out


def _derived_without_mask(data):
    """Derived rows whose record names a box mode but no weapon mask."""
    out = []
    for key in ROW_MODES:
        row = data.get("rows", {}).get(key)
        if not row:
            continue
        if row.get("box_mode") and not row.get("weapon_mask"):
            out.append(key)
    return out


def _write(data):
    """Write the governing artifact, refusing any record that disagrees with the tree.

    Dropping a stale key fixes one case; this fixes the class, because whatever the cache holds, the
    artifact cannot name a path that is not there unless the row says the absence out loud.
    """
    bad = _missing_paths(data)
    if bad:
        raise SystemExit("refusing to write %s: %d row(s) name a sheet that does not exist in the tree and "
                         "do not declare it absent: %s" % (OUT, len(bad), ", ".join(sorted(bad)[:8])))
    maskless = _derived_without_mask(data)
    if maskless:
        raise SystemExit("refusing to write %s: %d derived row(s) name a box mode but no weapon mask, so a "
                         "re-run cannot be shown to have asked the same question: %s"
                         % (OUT, len(maskless), ", ".join(sorted(maskless)[:8])))
    shadow = _filler_shadowing(data)
    if shadow:
        raise SystemExit("refusing to write %s: %d row(s) say no_frames while the sheet is on disk: %s"
                         % (OUT, len(shadow), ", ".join(sorted(shadow)[:8])))
    json.dump(data, open(OUT, "w"), indent=1)
    # no side cache: the artifact above is the record, and an untracked mirror in /tmp is what drifted


def main(families):
    # the governing artifact is its own cache. It used to merge a side file in /tmp, which is untracked,
    # survived across sessions and drifted from the tree: that is how three pre-rename doom_axe IDLE keys
    # came back after they had been renamed away.
    global ROW_MODES
    ROW_MODES = row_modes()
    rows = {}
    if os.path.exists(OUT):
        try:
            got = json.load(open(OUT)).get("rows")
        except Exception:
            got = None
        if isinstance(got, dict):
            rows = got
    # a key whose sheet is no longer in the tree is retired here rather than carried, so a regeneration
    # cannot restore a path that is gone. The record of what it scored is kept under retired_paths.
    retired = {}
    for key in list(rows):
        rec = rows[key]
        fam = rec.get("family") or ""
        if rec.get("reason_code") == "no_frames":
            continue
        path = os.path.join(ROOT, "NERO/anim", fam, key)
        if not os.path.exists(path):
            retired[key] = {"was_result": rec.get("result"),
                            "why": "the sheet this key names is not in the tree; dropped on regeneration"}
            del rows[key]
            print("retired %s (%s): sheet not in the tree" % (key, rec.get("result")), flush=True)
            continue
        want = rec.get("sheet_sha256")
        if want is None:
            retired[key] = {"was_result": rec.get("result"),
                            "why": "no sheet sha recorded, so nothing says which file these numbers came "
                                   "from; dropped rather than trusted"}
            del rows[key]
            print("retired %s (%s): no sheet sha" % (key, rec.get("result")), flush=True)
            continue
        got = sheet_sha(path)
        if got != want:
            retired[key] = {"was_result": rec.get("result"),
                            "why": "the file at this path is not the sheet this entry scored: recorded "
                                   "sha %s, file on disk %s. The numbers below belong to a different file, "
                                   "so the row is left unmeasured by this instrument rather than carrying "
                                   "a verdict it did not earn" % (want[:16], got[:16]),
                            "recorded_sha256": want, "file_sha256": got}
            del rows[key]
            print("retired %s (%s): file replaced at this path" % (key, rec.get("result")), flush=True)

    # the no_frames filler is written for a row the brief requires and no sheet exists for. It is added
    # before the sheet loop, not after it, so a sheet that lands later is judged in the same run instead of
    # waiting a run and being read as a row that cannot be measured. A filler row whose sheet now exists is
    # deleted here and the sheet loop judges the row.
    for family, anim, k in expected_rows():
        key = "anim_%s_%s_%dx1024_v01.png" % (family, anim, k)
        rec = rows.get(key)
        if rec and rec.get("reason_code") == "no_frames":
            if os.path.exists(os.path.join(ROOT, "NERO/anim", family, key)):
                del rows[key]
                print("filler %s removed: the sheet exists, so the row is judged" % key, flush=True)
            continue
        if rec is None:
            # a filler is only written for a row with no sheet. If the sheet exists the sheet loop below
            # judges the row, and writing a filler here would be the shadow that hid shadow_blade DEATH
            # and VICTORY, and then twin_fangs IDLE, for hours.
            if os.path.exists(os.path.join(ROOT, "NERO/anim", family, key)):
                continue
            rows[key] = {
                "result": "unmeasurable", "reason_code": "no_frames",
                "reason": "the brief requires this row and no sheet exists for it",
                "family": family, "animation": anim, "frames": k,
                "class": BM.row_class(anim), "passes": None, "unjudged_checks": ["row"], "unjudged": ["row"],
                "class_limits": class_limits(BM.row_class(anim))}
    data = header()
    # rows measured before the display fields existed keep their numbers and gain the fields here, so a
    # resumed regeneration does not leave half the artifact without the class limits a reader needs
    for name, rec in USER_ACCEPTED.items():
        if name in rows:
            rows[name]["user_accepted"] = rec
    for name, rec in MAIN_DECISIONS.items():
        if name in rows:
            rows[name]["main_decision"] = rec
    apply_rulings(rows)
    for v in rows.values():
        if v.get("class") and not v.get("class_limits"):
            v["class_limits"] = class_limits(v["class"])
        if "unjudged" not in v:
            v["unjudged"] = v.get("unjudged_checks") or []
    data = header()
    data["rows"] = rows
    if retired:
        data["retired_paths"] = retired
    for p in sorted(glob.glob(os.path.join(ROOT, "NERO/anim/*/anim_*.png"))):
        n = os.path.basename(p)
        m = re.search(r"anim_([a-z_]+)_([A-Z_0-9]+)_(\d+)x1024_v(\d+)\.png", n)
        if not m or (families and m.group(1) not in families):
            continue
        family, anim, k = m.group(1), m.group(2), int(m.group(3))
        if BM.row_class(anim) is None:
            continue
        only = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")]
        only = set(x for v in only for x in v.split(",")) if only else None
        if only and n not in only:
            continue      # re-judge exactly the rows a change touches, not the whole library
        # a no_frames filler row must not shadow a sheet that lands later: the filler is written for a row
        # the brief requires and no sheet exists for, so if the sheet now exists the row has never been
        # measured and it is judged here rather than staying unmeasurable forever
        if n in rows and "--force" not in sys.argv and rows[n].get("reason_code") != "no_frames":
            continue      # the instrument is frozen; a row already measured stays measured
        try:
            mode = ROW_MODES.get(os.path.relpath(p, ROOT)) or {}
            r = BM.judge(p, k, family=family,
                         box_mode=mode.get("box_mode", "frame"),
                         weapon=mode.get("weapon_mask", "frame"))
        except Exception as e:
            code, why = reason_code(e)
            data["rows"][n] = {"family": family, "animation": anim, "frames": k,
                               "result": "unmeasurable", "reason_code": code, "reason": why,
                               "class": BM.row_class(anim), "passes": None,
                               "unjudged_checks": ["row"]}
            _write(data)
            print(f"{family:12s} {anim:14s} {k:2d}f UNMEASURABLE {code}: {why[:90]}", flush=True)
            continue
        v = r["verdict"]
        rep = r["report"]
        planted = PLANTED.get(n)
        # a planted weapon holds the ground line, so the band centroids see the weapon's hold as well as
        # the body; the main agent ruled on 2026-12-09 that a fail on a planted row is unjudged, not failed.
        # The numbers stay: they are information, and the row is named, not deleted.
        result = "pass" if v["passes"] else "fail"
        if planted and result == "fail":
            result = "unjudged"
        uj = list(v.get("unjudged_checks") or [])
        if planted:
            uj.append("planted_weapon")
        data["rows"][n] = {
            "result": result,
            "planted_weapon": planted, "reason_code": "planted_weapon" if result == "unjudged" else None,
            "family": family, "animation": anim, "frames": k,
            "class": v["class"], "passes": v["passes"],
            "unjudged_checks": uj,
            "measure": v.get("measure"),
            "hips": {"worst_step_px": rep["hips"]["worst_step_px"], "reversals": rep["hips"]["reversals"],
                     "figure_height_px": rep["hips"]["figure_height_px"],
                     "unavailable_frames": rep["hips"]["unavailable_frames"],
                     "occluded_frames": rep["hips"]["occluded_frames"]},
            "legs": {"worst_step_px": rep["legs"]["worst_step_px"], "reversals": rep["legs"]["reversals"],
                     "unavailable_frames": rep["legs"]["unavailable_frames"]},
            "foot": {"slide_px": v["foot_slide_px"], "limit_px": v["foot_slide_limit_px"],
                     "length_px": v["foot_len_px"], "length_from": v["foot_len_from"]},
            "align_shift_px": rep["_align"]["shifts_px"],
            "checks": v["checks"],
            # every number in a row carries the class it was judged under and that class's own limits,
            # because an attack is supposed to move and its limits are loose on purpose: 184 px of hip
            # travel on a 1150 px figure is 16 percent of stature, which passes an attack and would fail
            # an idle. A reader who is skimming must not be able to compare the two by accident.
            "class_limits": class_limits(v["class"]),
            # a check that exists is judged; anything recorded but not judged is named here so a large
            # number on a passing row is visibly not a verdict on that number
            "unjudged": v.get("unjudged_checks") or [],
            # the box the bands were measured against, carried out of judge() so a reader can tell a
            # measured figure box from an assumed one: the band-position check compares the band frame
            # against the row's own box, so a wrong box passes it and this is the input it cannot verify
            "sheet_sha256": sheet_sha(p),
            "box_mode": v.get("box_mode"),
            "weapon_mask": v.get("weapon_mask"),
            "instrument": {"box_mode": v.get("box_mode"), "weapon_mask": v.get("weapon_mask"),
                           "why_both": "the box mode and the weapon mask are two different questions and a "
                                       "row can pass one and fail the other: twin_fangs IDLE passes at 0.6 px "
                                       "in the row mask and fails at 31.5 px in the frame mask, so a re-run in "
                                       "the default mode would write a failure that never happened"},
            "figure_box": {"recorded": v.get("box_mode") is not None,
                           "source": ("box_mode carried out of band_motion.judge(): " + str(v.get("box_mode"))
                                      if v.get("box_mode") else
                                      "not recorded by this generation: judge() returned no box_mode")},
        }
        _write(data)
        print(f"{family:12s} {anim:14s} {k:2d}f {result.upper() if result != 'fail' else 'FAIL'} "
              f"hips {data['rows'][n]['hips']['worst_step_px']} legs {data['rows'][n]['legs']['worst_step_px']} "
              f"slide {v['foot_slide_px']}/{v['foot_slide_limit_px']}", flush=True)
    apply_rulings(data["rows"])
    apply_verdicts(data["rows"])
    record_disagreements(data["rows"])
    data["summary"] = summarise(data["rows"])
    json.dump(data, open(OUT, "w"), indent=1)
    print("rows in artifact:", len(data["rows"]), "| instrument", data["instrument_commit"])
    print("by result:", data["summary"]["by_result"])
    print("by reason:", data["summary"]["by_reason"])


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("-")])
