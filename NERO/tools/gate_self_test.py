#!/usr/bin/env python3
"""Both directions for the clipping and sizing gates.

A gate that has never rejected anything is a formality. This builds, from a delivered frame, a known-good case and a
deliberately broken one, and requires the gate to pass the first and report the second. The bad case is the point: it is
the only evidence that the gate is measuring what its proxy line says it measures.

    python3 NERO/tools/gate_self_test.py            # prints one line per case, exits 1 if any case misbehaves

Case construction is on pixels, not on a tolerance: the good case is the delivered frame untouched, the clip case slides
the ink until it touches an edge, and the squash case scales the figure to 60% about the ground line.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clip_gate as CG
import figure_box as FB
import head_box as HB
import build_anim_sheets as BAS
import band_motion as BM
import weapon_gate as WG

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(N, "anim", "shadow_blade", "anim_shadow_blade_JUMP_6x1024_v01.png")
OUT = "/tmp/gate_self_test"
SQUASH = 0.60


def cell(src, index=0):
    im = Image.open(src).convert("RGBA")
    f = im.size[1]
    return im.crop((index * f, 0, (index + 1) * f, f))


def ink(rgba):
    return np.array(rgba)[:, :, 3] > 8


def slide_to_edge(rgba, edge="left"):
    """Move the ink so it touches the named edge, which is exactly what the gate must catch."""
    a = np.array(rgba)
    ys, xs = np.where(a[:, :, 3] > 8)
    if not len(xs):
        raise SystemExit("gate_self_test: source frame is empty")
    dx = -xs.min() if edge == "left" else (a.shape[1] - 1 - xs.max())
    out = np.zeros_like(a)
    if dx >= 0:
        out[:, dx:] = a[:, : a.shape[1] - dx]
    else:
        out[:, : a.shape[1] + dx] = a[:, -dx:]
    return Image.fromarray(out)


def squash(rgba, k=SQUASH):
    a = np.array(rgba)
    ys, xs = np.where(a[:, :, 3] > 8)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    fig = Image.fromarray(a[y0:y1, x0:x1])
    w = max(1, int(round(fig.size[0] * k)))
    h = max(1, int(round(fig.size[1] * k)))
    fig = fig.resize((w, h), Image.LANCZOS)
    out = Image.new("RGBA", (a.shape[1], a.shape[0]), (0, 0, 0, 0))
    cx = (x0 + x1) // 2
    out.paste(fig, (cx - w // 2, y1 - h), fig)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    good = cell(SRC)
    gp = os.path.join(OUT, "good.png")
    good.save(gp)

    cases = []

    # clip_gate: good case must report nothing, clipped case must name the edge.
    clipped = slide_to_edge(good)
    cp = os.path.join(OUT, "clipped_left.png")
    clipped.save(cp)
    g = CG.cells_clipping(gp)
    b = CG.cells_clipping(cp)
    cases.append(("clip_gate", "delivered frame", "no clipping", not g, g))
    cases.append(("clip_gate", "ink slid to the left edge", "reports left", bool(b) and "left" in b[0][1], b))

    # figure_box: good case must reproduce the source height, squashed case must come out shorter by the scale.
    h_good = FB.figure_box(good)[3] - FB.figure_box(good)[1]
    sq = squash(good)
    sp = os.path.join(OUT, "squashed.png")
    sq.save(sp)
    h_bad = FB.figure_box(sq)[3] - FB.figure_box(sq)[1]
    ratio = h_bad / float(h_good) if h_good else 0.0
    cases.append(("figure_box", "delivered frame", "height measured", h_good > 0, h_good))
    cases.append(("figure_box", "figure squashed to %d%%" % int(SQUASH * 100), "height reports the squash",
                  abs(ratio - SQUASH) < 0.06, "%.3f of source" % ratio))

    # head_box: good case is a delivered frame where the finder does fire, bad case is that same frame with the head
    # erased. A gate that only ever sees a good case proves nothing, so the pair is chosen by the good case existing.
    good_head = None
    for path in sorted(__import__("glob").glob(os.path.join(N, "anim", "*", "*.png"))):
        sheet = Image.open(path).convert("RGBA")
        f = sheet.size[1]
        for i in range(sheet.size[0] // f):
            a = np.array(sheet.crop((i * f, 0, (i + 1) * f, f)))
            r = HB.find(a)
            if r.get("box"):
                good_head = (path, a, r)
                break
        if good_head:
            break
    if good_head is None:
        cases.append(("head_box", "no delivered frame yields a head", "a good case exists", False, "none found"))
    else:
        path, a, r = good_head
        cases.append(("head_box", "delivered frame %s" % os.path.basename(path)[:24], "finds a head", True, r["method"]))
        ys, xs = np.where(a[:, :, 3] > 8)
        y0 = ys.min()
        h = ys.max() - y0
        d = a.copy()
        d[y0:y0 + int(h * 0.22), :, :] = 0
        rb = HB.find(d)
        cases.append(("head_box", "same frame, head erased", "reports no head",
                      rb.get("box") is None and bool(rb.get("reasons")), rb.get("reasons")))

    # build_anim_sheets.assert_content_edges: it used to be top-only, so content 2 px off the bottom of the cell passed
    # and nothing caught it. Good case inside both edges, bad case past the bottom edge, reported with the number.
    def edges(top, bottom):
        try:
            BAS.assert_content_edges("selftest", "IDLE", 1, top, bottom)
            return None
        except SystemExit as e:
            return str(e)

    cases.append(("edges", "content inside both edges", "no refusal",
                  edges(BAS.MARGIN, BAS.FRAME - BAS.EDGE) is None, "top %d bottom %d" % (BAS.MARGIN, BAS.FRAME - BAS.EDGE)))
    past = BAS.FRAME - BAS.EDGE + 2
    msg = edges(900, past)
    cases.append(("edges", "content 2 px past the bottom edge", "refuses and names the row",
                  msg is not None and str(past) in msg, (msg or "no refusal")[:60]))

    # The assembler must know which layer it is assembling. A weapon layer is placed by the pose transform and must be
    # refused with a non-zero exit; a figure layer is pinned to the declared ground, and JUMP and FALL are excluded by
    # name. Both are cheap to prove from a synthetic figure, so they are proved rather than assumed.
    import subprocess
    fig = os.path.join(OUT, "synth_figure.png")
    arr = np.zeros((1024, 1024, 4), np.uint8)
    arr[200:968, 470:560] = (200, 200, 200, 255)
    Image.fromarray(arr).save(fig)

    def assemble(anim, layer):
        cmd = [sys.executable, os.path.join(N, "tools", "build_anim_sheets.py"), "--family", "shadow_blade",
               "--anim", anim, "--frames", "1", "--raw", fig + ":1", "--layer", layer, "--dry-run"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        return r.returncode, (r.stdout + r.stderr)

    rc, out = assemble("WALK", "weapon")
    cases.append(("assembler", "weapon layer handed to it", "refuses, exit 2", rc == 2 and "pose transform" in out,
                  "exit %d" % rc))
    rc, out = assemble("WALK", "figure")
    cases.append(("assembler", "figure layer, grounded row", "pinned, sole_pin_px 0",
                  rc == 0 and '"sole_pin_px": 0' in out, "exit %d" % rc))
    rc, out = assemble("JUMP", "figure")
    cases.append(("assembler", "figure layer, JUMP", "excluded by name",
                  rc == 0 and '"pin_excluded": true' in out, "exit %d" % rc))
    cases.append(("assembler", "figure layer, soles on the declared ground", "sole row 1360, delta 0",
                  rc == 0 and '"sole_row_measured_px": 1360' in out and '"soles_above_ground_px": 0' in out,
                  "exit %d" % rc))

    # band_motion: the declared ground row is required, so a call that omits it must refuse rather than measure the ink.
    a_sheet = sorted(__import__("glob").glob(os.path.join(N, "anim", "*", "anim_*x1024_v01.png")))[0]
    cellarr = np.array(Image.open(a_sheet).convert("RGBA"))[:, :1024, 3]
    try:
        BM.support_x(cellarr)
        refused = False
    except TypeError:
        refused = True
    cases.append(("band_motion", "support_x with no ground row", "refuses", refused, "TypeError" if refused else "returned a number"))
    g = BM.declared_ground_row(a_sheet)
    cases.append(("band_motion", "declared ground row from the sheet name", "reads it", g > 0, g))
    cases.append(("band_motion", "declared reference on a delivered cell", "gives a support column",
                  BM.support_x(cellarr, ground_row=g) is not None, "ok"))

    # weapon_gate's angle wrap: an error of -5 degrees and an error of +355 degrees are the same error. The unwrapped
    # form reported 355 for one of them, which is how p90 came out at 284 degrees across the delivered set.
    cases.append(("weapon_gate", "angle -5 vs 0", "5 degrees", WG.angle_delta(-5, 0) == 5.0, WG.angle_delta(-5, 0)))
    cases.append(("weapon_gate", "angle 355 vs 0", "the same 5 degrees", WG.angle_delta(355, 0) == WG.angle_delta(-5, 0),
                  WG.angle_delta(355, 0)))
    cases.append(("weapon_gate", "angle 180 vs -180", "0 degrees", WG.angle_delta(180, -180) == 0.0, WG.angle_delta(180, -180)))

    # weapon_gate's blade length along the DECLARED angle. The measure that shipped read a window around the tip, and a
    # window holds a different share of a rotated blade, so a whole blade came back 16 percent short. The declared
    # measure is proved in both directions: it must reproduce a known length at every angle, and it must fail when the
    # angle it is given is wrong by the amount the old measure was effectively wrong by.
    import math
    L, W, HAND = 400.0, 40.0, np.array([200.0, 100.0])

    def blade_frame(theta_deg, length=L, width=W):
        a = np.zeros((900, 900, 4), np.uint8)
        th = math.radians(theta_deg)
        u = np.array([math.sin(th), math.cos(th)])
        v = np.array([-u[1], u[0]])
        ts = np.linspace(0.0, length, int(length) + 1)
        ws = np.linspace(-width / 2.0, width / 2.0, int(width) + 1)
        for t in ts[::2]:
            for w in ws[::2]:
                x, y = HAND + t * u + w * v
                if 0 <= int(y) < 900 and 0 <= int(x) < 900:
                    a[int(y), int(x)] = (220, 220, 220, 255)
        a[int(HAND[1]), int(HAND[0])] = (220, 220, 220, 255)
        return a

    got = [WG.declared_length(blade_frame(t), HAND, t) for t in (0, 15, 30, 45, 90)]
    cases.append(("weapon_gate", "declared blade length, 0 to 90 degrees", "400 px at every angle",
                  all(abs(v - L) <= 2.0 for v in got), [round(v, 1) for v in got]))
    wrong = WG.declared_length(blade_frame(30), HAND, 0)
    # cos(30) for the axis, plus half the blade's width times sin(30) because the far corner of a 40 px blade sits
    # off the axis: 0.8660 + 0.05 * 0.5 = 0.8910. The correction is stated rather than absorbed into a tolerance.
    want = math.cos(math.radians(30)) + (W / 2.0 / L) * math.sin(math.radians(30))
    cases.append(("weapon_gate", "declared measure given the wrong angle", "under-reads by cos(30) + w/2L sin(30)",
                  abs(wrong / L - want) < 0.005, "%s vs %.4f" % (round(wrong / L, 4), want)))

    # provenance must describe the pixels it is read against. A tip that lands where the sheet has no ink is evidence
    # about a different build, and measuring through it would report a length for a frame that was never drawn that way.
    f_on = blade_frame(0)
    prov_on = {"per_frame": [{"i": 1, "hand": [200, 100], "blade_angle_deg": 0, "tip_est": [200, 500]}]}
    prov_off = {"per_frame": [{"i": 1, "hand": [200, 100], "blade_angle_deg": 0, "tip_est": [700, 800]}]}
    ok_on, why_on = WG.provenance_matches_sheet(prov_on, [f_on])
    ok_off, why_off = WG.provenance_matches_sheet(prov_off, [f_on])
    cases.append(("weapon_gate", "provenance whose tip is on the ink", "accepted", ok_on, why_on))
    cases.append(("weapon_gate", "provenance whose tip is on blank ground", "refused", not ok_off, why_off))
    # provenance is read from the row's own directory and nowhere else: a file in NERO/manifests must not be paired with
    # a sheet of the same name somewhere else
    # the scenario is a sheet in anim/, not the row find_sheet now prefers: the rows directory carries its own sidecar,
    # so a case built on find_sheet would be testing the paired path and asserting the unpaired one
    sheet_attack = None
    for cand in sorted(glob.glob(os.path.join(N, "anim", "shadow_blade", "anim_shadow_blade_ATTACK_1_*x1024_v01.png"))):
        if "rejected" in cand or "comparison" in cand:
            continue
        sheet_attack = cand
        break
    stray = os.path.join(N, "manifests", "superseded", "shadow_blade_t3_ATTACK_1.provenance.json")
    if not os.path.exists(stray):
        stray = os.path.join(N, "manifests", "shadow_blade_t3_ATTACK_1.provenance.json")
    if sheet_attack and os.path.exists(stray):
        pv, why = WG.provenance_for("shadow_blade", "ATTACK_1", sheet_attack)
        cases.append(("weapon_gate", "provenance in manifests, sheet in anim", "not paired",
                      pv is None and why is not None and "beside the row" in why,
                      (why or "paired, so the manifests file was used")[:60]))
        beside = os.path.splitext(sheet_attack)[0] + ".provenance.json"
        cases.append(("weapon_gate", "the row directory is where it looks", "names the beside-the-row path",
                      why is not None and beside in why, os.path.basename(beside)))

    # the haft has two references and frame 1 is neither of them
    r_sb = WG.run("shadow_blade", "ATTACK_1")
    ref = r_sb.get("haft_reference") or {}
    cases.append(("weapon_gate", "a row whose provenance names a sprite", "the sprite width and expected width are reported",
                  ref.get("expected") is not None and ref.get("sprite_width") is not None,
                  "%s px expected" % ref.get("expected")))
    cases.append(("weapon_gate", "the same row against its own consensus", "a frame that jumped is named by ratio",
                  any((f.get("haft_width_vs_row") or 1) > 2.0 for f in r_sb["per_frame"]),
                  max((f.get("haft_width_vs_row") or 0) for f in r_sb["per_frame"])))
    # the fixture is named explicitly: this case is about a sheet whose provenance names no sprite, and the
    # default now lands on the pipeline's rows, whose sidecars do name one. The property under test is the
    # refusal, not which directory the default happens to land in - the same reason the case below names its
    # sheet explicitly.
    sr_sheet = sorted(glob.glob(os.path.join(N, "anim", "soul_reaper", "anim_soul_reaper_ATTACK_2_*_v01.png")))
    r_sr = WG.run("soul_reaper", "ATTACK_2", sr_sheet[-1] if sr_sheet else None)
    ref2 = r_sr.get("haft_reference") or {}
    cases.append(("weapon_gate", "a row whose provenance names no sprite", "says it is not checked, not frame 1",
                  ref2.get("expected") is None and bool(ref2.get("note")), (ref2.get("note") or "")[:40]))

    # both row name forms are found, and the rebuilt one (no cell in the name) is the live one
    found_idle = WG.find_sheet("shadow_blade", "IDLE")
    cases.append(("weapon_gate", "a rebuilt row named row_<ANIM>.png beside a pre-rebuild row", "the rebuilt row is used",
                  os.path.basename(found_idle) == "row_IDLE.png", os.path.basename(found_idle)))
    found_block = WG.find_sheet("shadow_blade", "BLOCK")
    cases.append(("weapon_gate", "a row with only the pre-rebuild form", "it is found and used",
                  os.path.basename(found_block).startswith("row_BLOCK"), os.path.basename(found_block)))

    # a record that does not hold its own weapon is never returned by find_sheet
    q = WG.quarantined(sorted(glob.glob(os.path.join(N, "anim", "shadow_blade", "anim_shadow_blade_ATTACK_1_*x1024_v01.png"))))
    cases.append(("weapon_gate", "a record the audit says is not this weapon", "never returned",
                  q == [], "%d of %d left" % (len(q), 13)))
    kept = WG.quarantined(sorted(glob.glob(os.path.join(N, "anim", "soul_reaper", "anim_soul_reaper_ATTACK_1_*x1024_v01.png"))))
    cases.append(("weapon_gate", "a record the audit passed", "still returned",
                  len(kept) > 0, "%d left" % len(kept)))

    # a live sheet wins over a .pre_rebuild record of a superseded build, whichever way the names sort
    pair = [os.path.join(N, "weapons", "x", "t3", "rows", "row_IDLE_6x1536.pre_rebuild.png"),
            os.path.join(N, "weapons", "x", "t3", "rows", "row_IDLE_6x1536.png")]
    picked = WG.prefer_live(list(reversed(pair)))
    cases.append(("weapon_gate", "a .pre_rebuild record beside the live sheet", "the live name is chosen",
                  os.path.basename(picked[-1]) == "row_IDLE_6x1536.png", os.path.basename(picked[-1])))
    only = [os.path.join(N, "weapons", "x", "t3", "rows", "row_WALK_8x1536.pre_rebuild.png")]
    cases.append(("weapon_gate", "a row not yet rebuilt, only a pre_rebuild sheet", "it is used and named as such",
                  os.path.basename(WG.prefer_live(only)[-1]).endswith(".pre_rebuild.png"),
                  os.path.basename(WG.prefer_live(only)[-1])))

    # a row with no declared angle must read incomplete, never pass: a measure that examined nothing cannot return the
    # answer of a measure that examined everything and was satisfied
    # the scenario is a sheet with no sidecar beside it. find_sheet now prefers the pipeline's rows, which do carry
    # sidecars, so the case is built on the anim sheet explicitly: the property under test is the refusal, not which
    # directory the default happens to land in.
    anim_block = None
    for cand in sorted(glob.glob(os.path.join(N, "anim", "shadow_blade", "anim_shadow_blade_BLOCK_*x1024_v01.png"))):
        if "rejected" in cand or "comparison" in cand:
            continue
        anim_block = cand
        break
    r_block = WG.run("shadow_blade", "BLOCK", path=anim_block)
    cases.append(("weapon_gate", "long_blade row with no provenance", "incomplete, blade_length unmeasured",
                  r_block.get("verdict") == "incomplete" and "blade_length" in (r_block.get("unmeasured") or []),
                  r_block.get("verdict")))
    # and when it does read one, it names which file, so a sidecar describing an earlier build is visible in the result
    r_rows = WG.run("shadow_blade", "ATTACK_1")
    used = (r_rows.get("declared_blade") or {}).get("provenance")
    cases.append(("weapon_gate", "a row read through a sidecar", "names the provenance file it used",
                  bool(used) and used.endswith(".json"), used))

    # pad_delivery: the cell is declared. Naming the gameplay cell must produce its canvas, and a --canvas that
    # disagrees with the named cell must be refused rather than silently preferred.
    pad_src = os.path.join(OUT, "pad_in.png")
    arr = np.zeros((400, 300, 4), np.uint8)
    arr[50:350, 100:200] = (200, 200, 200, 255)
    Image.fromarray(arr).save(pad_src)
    pad_out = os.path.join(OUT, "pad_out.png")
    script = os.path.join(N, "tools", "pad_delivery.py")

    def pad(*extra):
        return subprocess.run([sys.executable, script, pad_src, pad_out] + list(extra),
                              capture_output=True, text=True)

    r = pad("--cell", "gameplay")
    size = Image.open(pad_out).size if r.returncode == 0 and os.path.exists(pad_out) else None
    cases.append(("pad_delivery", "gameplay cell named", "1536 square", size == (1536, 1536), size))
    r2 = pad("--cell", "showcase", "--canvas", "1536")
    cases.append(("pad_delivery", "canvas disagrees with the named cell", "refused",
                  r2.returncode != 0 and "disagrees" in (r2.stdout + r2.stderr), r2.returncode))

    # haft thickness is the one measure carrying a real gate, calibrated from the accepted set (0.80 to 1.20). Both
    # directions: a ratio inside the band passes, one outside it is named. The comparison is the gate's own.
    cls_c, _ = WG.gate_class("doom_axe")
    tol = cls_c.get("haft_width_tol")
    inside = abs(0.844 - 1.0) <= tol
    outside = abs(1.25 - 1.0) > tol
    cases.append(("weapon_gate", "haft width 0.844", "inside the band",
                  inside, "tol %s" % tol))
    cases.append(("weapon_gate", "haft width 1.25, a quarter over", "outside the band", outside, "tol %s" % tol))

    # the replacement instrument must read a bar it knows the width of, before the gate is trusted to use it
    try:
        import haft_measure as HM
        bar = HM._bar()
        bw = HM.width(bar, (450.0, 150.0), 0.0, 60.0, scale=1.0, mode="axis")
        cases.append(("haft_measure", "a 38 px bar, axis stations", "38 px within 1",
                      bw is not None and abs(bw - 38.0) <= 1.0, bw))
        pw = HM.width(bar, (450.0, 150.0), 0.0, 60.0, scale=1.0, mode="page")
        cases.append(("haft_measure", "the same bar, page stations", "38 px within 1 too, on an unrotated bar",
                      pw is not None and abs(pw - 38.0) <= 1.0, pw))
    except Exception as e:
        cases.append(("haft_measure", "instrument importable", "imports", False, repr(e)))

    # haft angle is a pose descriptor: it must be present in per_frame and must never appear in a row's fails
    r_idle = WG.run("shadow_blade", "IDLE")
    has_angle = any(f.get("haft_vs_forearm_delta") is not None for f in r_idle.get("per_frame", []))
    angle_fails = [f for f in r_idle.get("fails", []) if "haft angle" in f]
    cases.append(("weapon_gate", "haft angle on a delivered row", "recorded, never a failure",
                  has_angle and not angle_fails, "%d angle fails" % len(angle_fails)))

    bad = 0
    for gate, what, expect, ok, got in cases:
        print("%-11s %-32s %-28s %s  (got %s)" % (gate, what, expect, "PASS" if ok else "FAIL", got))
        if not ok:
            bad += 1
    print("\n%d of %d cases behave" % (len(cases) - bad, len(cases)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
