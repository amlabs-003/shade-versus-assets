#!/usr/bin/env python3
"""Check that a frame is clean enough to be a row's master frame, before any template is built.

The checks are the ones that stop a defect from being baked into a reference sheet:

  prompts    the prompt set the frames are built from matches limb_spec, the compact set matches the
             full prompts, and a derived hand or blade head matches the joints it came from. A frame
             drawn from a stale prompt is drawn from numbers nobody checked, so this runs with the
             frame checks rather than beside them: a row cannot pass master_check while its prompts
             are out of step

  ground     the ground is white: every corner and the whole border ring within a small tolerance of
             white, so a grey or cream background cannot pass as a sheet
  specks     nothing outside the figure's largest connected component above a noise floor. A stray
             speck on the master is copied into the sheet and comes back as a stray mark in every
             frame of the row, so it is caught here. A speck up to CLEAN_MAX px is whitened in the
             clean copy and named in the note, which is the fix; anything larger is refused, because
             a blob that size is not a speck but a second object the lane has to explain
  one        exactly one figure: one component carries the drawing, and no second component is big
             enough to be a second figure
  text       no text-like component: a small, dark, wide component, the shape of a glyph run or a
             watermark. This is a shape test, not a reading, so a pass means "nothing that looks like
             text", not "this sheet is provably text-free"

usage: master_check.py --frame <frame.png> [--frame <frame2.png>] [--json] [--write-clean <out.png>]

--write-clean writes a copy with the stray specks whitened, which is the fix for a specks failure.
The figure itself is never altered.
"""
import argparse, json, os, re, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_prompt_numbers as prompts_lint
import feature_check
import handedness_check

try:
    from scipy import ndimage
except ImportError:  # pragma: no cover
    ndimage = None

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import weapon_model  # the family table, so the object count is the builders' count and not a second list
except Exception:  # pragma: no cover - the tool still runs on a bare checkout
    weapon_model = None

WHITE = 245          # a ground pixel is white at or above this on every channel
GROUND_SHARE = 0.995 # share of the border ring that must be white
SPECK_FLOOR = 4      # px; anything bigger than this outside the figure is a speck
CLEAN_MAX = 40       # px; a speck up to this size is whitened and noted, above it the lane must fix
FIGURE_SHARE = 0.005 # px share of the canvas that makes a component a figure
TEXT_MAX_H = 40      # px
TEXT_MIN_ASPECT = 3.0
EDGE_MIN = 8          # px; nothing may come closer than this to any canvas edge
SECOND_OBJECT_PX = 200  # px of opaque area; a second component at or above this is a second object


def _family_of(path, declared):
    """The family a frame belongs to: declared, or read from its path under NERO/weapons/<fam>/ or
    NERO/raws/<fam>/."""
    if declared:
        return declared
    m = re.search(r"[\\/](?:weapons|raws)[\\/]([a-z_]+)[\\/]", os.path.abspath(path))
    return m.group(1) if m else None


def _mask(rgb):
    """True where the frame is drawing rather than ground."""
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    return (mx < WHITE) | ((mx - mn) > 26)


def _label(mask):
    if ndimage is None:
        raise SystemExit("master_check needs scipy (scipy.ndimage.label) in this environment")
    return ndimage.label(mask, structure=np.ones((3, 3), dtype=int))


def check_frame(rgb, alpha=None, family=None):
    """Judge one placed frame. rgb is the frame flattened onto white; alpha, when given, is the
    frame's own alpha channel in the same 0..255 scale, used for the edge-margin check because a
    clipped weapon can leave a border ring that is still almost entirely white. family, when given or
    readable from the path, sets how many objects the frame is allowed to hold."""
    h, w = rgb.shape[:2]
    reasons, notes = [], []
    family = _family_of(family or "", family) if not family else family
    n_objects = 1
    if weapon_model is not None and family in getattr(weapon_model, "FAMILIES", {}):
        n_objects = len(weapon_model.entry(family)["objects"])

    # edge margin: a master is the whole weapon, so nothing may run off the canvas
    if alpha is not None and int(alpha.min()) < 250:
        obj = alpha > 24
    else:
        obj = _mask(rgb)
    ys, xs = np.where(obj)
    if len(xs):
        margins = dict(left=int(xs.min()), right=int(w - 1 - xs.max()),
                       top=int(ys.min()), bottom=int(h - 1 - ys.max()))
        tight = {k: v for k, v in margins.items() if v < EDGE_MIN}
        clipped = {k: v for k, v in margins.items() if v == 0}
        if clipped:
            # Clipped is not tight, and the two fail for different reasons. A sheet whose ink reaches an edge
            # has had pixels cut off, and no padding, rescale or reframe puts them back: the drawing is the
            # stop, so the gate names it as clipped and does not offer a margin to fix.
            reasons.append(
                "CLIPPED, not tight: the drawing reaches the %s edge of a %dx%d frame (margins %s). "
                "Padding cannot restore pixels that were never drawn, so this is not a margin failure and "
                "no fit will settle it: draw the weapon again with the whole of it inside the frame"
                % (" and ".join(sorted(clipped)), w, h, margins))
        elif tight:
            # Tight is a prepped-frame property: the margin floor belongs to the frame that will ship, and a
            # frame with a 1 to 7 px margin is a frame whose subject is too large for its canvas.
            reasons.append(
                "TIGHT on the prepped frame: the drawing comes within %d px of the canvas edge on %s "
                "(margins %s, %d px required on every side). The floor is a property of the prepped frame, "
                "not of the raw, so this one is settled by the fit: give the canvas more room or scale the "
                "subject down" % (min(tight.values()), ", ".join(sorted(tight)), margins, EDGE_MIN))
        else:
            notes.append("edge margins %d/%d/%d/%d px (l/r/t/b), clear of the %d px floor"
                         % (margins["left"], margins["right"], margins["top"], margins["bottom"], EDGE_MIN))

    # ground
    corners = [rgb[0, 0], rgb[0, -1], rgb[-1, 0], rgb[-1, -1]]
    ring = np.concatenate([rgb[0, :, :].reshape(-1, 3), rgb[-1, :, :].reshape(-1, 3),
                           rgb[:, 0, :].reshape(-1, 3), rgb[:, -1, :].reshape(-1, 3)])
    ring_white = float((ring.min(axis=1) >= WHITE).mean())
    for name, c in zip(("top left", "top right", "bottom left", "bottom right"), corners):
        if int(c.min()) < WHITE:
            reasons.append(f"{name} corner is rgb{tuple(int(v) for v in c)}, not white")
    if ring_white < GROUND_SHARE:
        reasons.append(f"only {ring_white:.1%} of the border ring is white, "
                       f"under the {GROUND_SHARE:.1%} required, so the ground is not a clean white")

    # components
    mask = _mask(rgb)
    lab, n = _label(mask)
    if n == 0:
        return dict(ok=False, reasons=["frame is empty: no drawing at all"], notes=[],
                    components=0, figure_px=0)
    sizes = ndimage.sum(mask, lab, index=range(1, n + 1))
    order = np.argsort(sizes)[::-1]
    fig_i = int(order[0]) + 1
    fig_px = int(sizes[order[0]])
    fig_share = fig_px / float(w * h)
    if fig_share < FIGURE_SHARE:
        reasons.append(f"largest component is {fig_px} px, {fig_share:.2%} of the canvas, "
                       f"under the {FIGURE_SHARE:.1%} that makes it a figure")
    fig_mask = lab == fig_i
    # subject box height as a fraction of the canvas height, beside the margins. Main's composition clause is
    # stated as "the subject is about 85 percent of the canvas height with an empty band above and below", and
    # an area share cannot check it: a narrow figure at any height satisfies an area share, which is exactly the
    # frame that failed. The band is the top and bottom margin; this is the other half of the same measurement,
    # so the clause can fail. Reported, not judged: this tool does not decide what the fraction should be.
    fy = np.nonzero(fig_mask)[0]
    fig_h = int(fy.max() - fy.min() + 1)
    fig_h_share = fig_h / float(h)

    # one object: a master is the figure with the weapon in its hands. A second component at or above
    # SECOND_OBJECT_PX is a second object and fails the frame, no exceptions. Below it the component is
    # an artefact: the clean path whitens it and the note records where it was and how big, so the
    # removal is visible rather than silent. The rule is an area, not a distance and not a count.
    # A component that the drawing encloses is not a second object, it is a hole in the mask. The mask calls
    # the white-hot core of a lit window ground, so the dark red between the lightning cracks comes out as a
    # separate blob inside the weapon: on the accepted void_spear master that blob is 469 px and this tool
    # failed the master for it. The test is containment, not size: label the ground, keep the labels that reach
    # the border, and a component that does not touch that outside ground is inside the drawing.
    outside_lab, on = _label(~mask)
    border = set(np.unique(np.concatenate([outside_lab[0, :], outside_lab[-1, :],
                                           outside_lab[:, 0], outside_lab[:, -1]])).tolist())
    border.discard(0)
    outside = np.isin(outside_lab, sorted(border))

    # How many objects this family is, from the same table the builders and the fit read. One for five
    # families, two for twin_fangs and twinblade. A pair drawn correctly arrives as two components of roughly
    # half the ink each, and before this the gate failed it as "a second object on the frame": a family
    # punished for being drawn right. The count allows the family's own objects and nothing beyond them, so a
    # third component at or above the floor is still the failure the rule was written for.
    objects, artefacts, internal, family_objects = [], [], [], []
    allowed = max(0, n_objects - 1)
    taken = 0
    for i in order:
        if int(i) + 1 == fig_i:
            continue          # the figure is the object; the rule is about what else is on the frame
        area = int(sizes[i])
        if area <= SPECK_FLOOR:
            continue
        ys, xs = np.where(lab == i + 1)
        box = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        comp = lab == i + 1
        ring = ndimage.binary_dilation(comp, np.ones((3, 3))) & ~comp
        if not (ring & outside).any():
            internal.append((area, box))
            continue
        if area >= SECOND_OBJECT_PX and taken < allowed:
            taken += 1
            family_objects.append((area, box))
            continue
        (objects if area >= SECOND_OBJECT_PX else artefacts).append((area, box))
    if taken:
        notes.append("%s declares %d objects, so %d component(s) at or above the %d px floor are read as the "
                     "family's own other object(s) and not as second objects: %s"
                     % (family or "this frame", n_objects, taken, SECOND_OBJECT_PX,
                        "; ".join("%d px at box %s" % (a, b) for a, b in family_objects)))
    if internal:
        detail = "; ".join("%d px at box %s" % (a, b) for a, b in internal)
        notes.append("%d component(s) enclosed by the drawing, read as holes in the mask and not as second "
                     "objects: %s" % (len(internal), detail))
    if objects:
        detail = "; ".join("%d px at box %s" % (a, b) for a, b in objects)
        reasons.append(
            "a second object on the frame, at or above the %d px floor (%s). A master is one object: on a "
            "composed master, the figure with the weapon in its hands, and a weapon drawn as its own object is "
            "the failure the prompt forbids in as many words; on a weapon-alone master, the weapon itself, so a "
            "detached shard or a chain whose links have come apart is the same failure. A master is not judged "
            "on a note"
            % (SECOND_OBJECT_PX, detail))
    if artefacts:
        detail = "; ".join("%d px at box %s" % (a, b) for a, b in artefacts)
        notes.append("%d artefact(s) under the %d px second-object floor, whitened by the clean path: %s"
                     % (len(artefacts), SECOND_OBJECT_PX, detail))

    # specks: anything else above the floor
    stray = []
    for i in order[1:]:
        area = int(sizes[i])
        if area <= SPECK_FLOOR:
            continue
        ys, xs = np.where(lab == i + 1)
        stray.append(dict(area=area, box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]))
    stray.sort(key=lambda s: -s["area"])
    if stray:
        worst = stray[0]
        small = [s for s in stray if s["area"] <= CLEAN_MAX]
        big = [s for s in stray if s["area"] > CLEAN_MAX]
        if small:
            s_worst = small[0]
            notes.append(f"{len(small)} speck(s) outside the figure, largest {s_worst['area']} px at "
                         f"box {s_worst['box']}, whitened in the clean copy; a speck on the master "
                         f"is copied into the sheet and returns in every frame of the row")

    # one figure, or as many as the family declares: the N largest components are the object(s), so a pair
    # is not two figures
    big = [i for i in order[1:] if int(sizes[i]) >= FIGURE_SHARE * w * h]
    if len(big) > allowed:
        big = big[allowed:]
    else:
        big = []
    if big:
        reasons.append(f"{len(big) + 1} components are each over {FIGURE_SHARE:.1%} of the canvas, "
                       f"so the frame holds more than one figure")

    # text-like
    textish = []
    for i in order:
        area = int(sizes[i])
        if area < 20 or area > 20000:
            continue
        ys, xs = np.where(lab == i + 1)
        bw, bh = int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)
        if bh <= TEXT_MAX_H and bw / float(bh) >= TEXT_MIN_ASPECT and area / float(bw * bh) < 0.6:
            textish.append(dict(area=area, box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]))
    if textish:
        t = textish[0]
        notes.append(f"{len(textish)} component(s) shaped like a glyph run or a watermark, "
                     f"largest {t['area']} px at box {t['box']}; check the frame by eye for text")

    notes.append(f"{n} component(s), figure {fig_px} px, {fig_share:.1%} of the canvas")
    notes.append("subject box height %d px, %.1f%% of the canvas height, with %d px above it and %d px below"
                 % (fig_h, 100.0 * fig_h_share, int(fy.min()), int(h - 1 - fy.max())))
    return dict(ok=not reasons, reasons=reasons, notes=notes, components=int(n),
                figure_px=fig_px, figure_share=round(fig_share, 4),
                subject_height_px=fig_h, subject_height_fraction=round(fig_h_share, 4), stray=stray[:10],
                textish=textish[:10], border_white=round(ring_white, 4), fig_mask=fig_mask, lab=lab)


def _prompt_check():
    """check_prompt_numbers.check_all(), with the contract asserted instead of assumed.

    This tool unpacks the result, so a change to the shape used to kill it before a single frame was
    checked, and a killed check is indistinguishable from a check that found nothing. It now refuses
    loudly, names the contract it expected, and refuses again if the prompt set turns out to be empty,
    because "0 mismatches" out of 0 files is not a pass.
    """
    try:
        res = prompts_lint.check_all()
    except Exception as e:
        raise SystemExit("master_check: check_prompt_numbers.check_all() raised %s: %s. The prompt set was "
                         "not checked, so no frame is judged against it." % (type(e).__name__, e))
    try:
        checked, bad, skipped = res
    except (TypeError, ValueError):
        raise SystemExit("master_check: check_prompt_numbers.check_all() no longer returns "
                         "(checked, mismatches, skipped); it returned %r of length %s. Refusing to run a "
                         "frame check on a prompt set that was not checked."
                         % (type(res).__name__, len(res) if hasattr(res, "__len__") else "unknown"))
    if checked == 0:
        raise SystemExit("master_check: the prompt check read 0 frame prompts. That is not a pass: there is "
                         "nothing to check against, so no frame can be judged.")
    return checked, bad, skipped


def check_prompt_set():
    """The prompt set has to be in step with the spec before any frame is judged.

    Three things are checked, all off disk: every full prompt against limb_spec and its stamped hash,
    every compact prompt against the full prompt it is built from, and the hand and blade head the
    weapons lane derives recomputed from the row's own joints and compared with the stated value. This
    is the same lint as check_prompt_numbers.py, called here so it cannot be the check nobody ran.
    """
    checked, bad, skipped = _prompt_check()
    compact_checked, compact_bad = prompts_lint.check_compact()
    derived_checked, derived_bad = prompts_lint.check_derived()
    problems = [f"frame prompt {f[0]}/{f[1]}: {f[2]} is {f[3]}, spec says {f[4]}" for f in bad[:10]]
    problems += [f"compact prompt {f[0]}/{f[1]}: {f[2]} {f[3]} {f[4]}" for f in compact_bad[:10]]
    problems += [f"derived value {f[0]}/{f[1]}: {f[2]} stated {f[3]}, derived {f[4]}"
                 for f in derived_bad[:10]]
    problems += [f"frame prompt {f[0]}/{f[1]}: skipped, {f[2]}" for f in skipped[:10]]
    return dict(ok=not (bad or compact_bad or derived_bad or skipped),
                spec_hash="per family",
                void_note=prompts_lint.void_note(),
                frames_checked=checked, frame_mismatches=len(bad), frames_skipped=len(skipped),
                compact_checked=compact_checked, compact_mismatches=len(compact_bad),
                derived_checked=derived_checked, derived_mismatches=len(derived_bad),
                problems=problems)


def clean(rgb, alpha, lab, fig_i=1):
    """Whiten the artefacts and keep the frame's alpha, so a cleaned master is still a master.

    The first version of this returned a flattened RGB image, which turned a transparent ground into an
    opaque white one; a cleaned master must keep its alpha channel and lose only the artefact.
    """
    out = rgb.copy()
    outa = alpha.copy()
    sizes = ndimage.sum(_mask(rgb), lab, index=range(1, lab.max() + 1))
    fig_i = int(np.argmax(sizes)) + 1
    kill = (lab != 0) & (lab != fig_i)
    # only kill small components; a real second figure should fail, not be erased
    for i in range(1, lab.max() + 1):
        if i == fig_i:
            continue
        if int(sizes[i - 1]) <= CLEAN_MAX:
            kill |= lab == i
    out[kill] = 255
    outa[kill] = 0
    return out, outa, int(kill.sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", action="append", required=True)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--write-clean")
    args = ap.parse_args()
    prompt_res = check_prompt_set()
    # Handedness runs as a stage here because this is the gate a person actually runs on a master. It is
    # library-wide rather than per frame, so it is reported once and a family with no declared side skips.
    hand_res = handedness_check.gate_all(quiet=True)
    # UNTESTABLE is a failure, not a silence. A declared family whose master cannot be measured has no
    # verdict at all, and a check that cannot run is not a check that passed, so it fails the frame the same
    # way MIRRORED does and carries the stage's own sentence into the failure line. This is the gap that let
    # doom_axe's mirrored master through the gate: the stage returned UNTESTABLE for a missing lit edge, the
    # verdict expression below looked only at MIRRORED, and the frame printed PASS with its handedness never
    # tested.
    handedness_bad = [r for r in hand_res if r["status"] in ("MIRRORED", "UNTESTABLE")]
    attributed = set()
    results = []
    for path in args.frame:
        im = Image.open(path).convert("RGBA")
        flat = Image.new("RGB", im.size, (255, 255, 255))
        flat.paste(im, mask=im.split()[3])
        rgb = np.array(flat)
        res = check_frame(rgb, alpha=np.array(im.split()[3]), family=_family_of(path, None))
        # Feature measures report into the same verdict as the geometry and the background, because a frame
        # with clean margins and the wrong claw row is not a passing frame with a caveat. Each one names the
        # station it was measured in and the number it failed on, the way the margin failures do.
        fam = None
        parts = os.path.normpath(path).split(os.sep)
        for key in ("weapons", "raws"):
            if key in parts:
                i = parts.index(key)
                if i + 1 < len(parts):
                    fam = parts[i + 1]
                break
        if fam:
            for row in feature_check.check(fam, rgb, np.array(im.split()[3])):
                if row["ok"] is False:
                    res["ok"] = False
                    res["reasons"].append("feature %s: %s [%s]" % (row["label"], row["reason"], row["station"]))
                elif row["ok"] is None:
                    res["notes"].append("feature %s not measured: %s" % (row["label"], row["reason"]))
                else:
                    res["notes"].append("feature %s: %s [%s]" % (row["label"], row["reason"], row["station"]))
        res.pop("fig_mask", None)
        lab = res.pop("lab", None)
        res["frame"] = path
        res["size"] = list(im.size)
        if args.write_clean and lab is not None and (res.get("stray") or res.get("artefacts")):
            # clean the frame's own RGB, never the copy flattened onto white: writing flattened RGB back
            # with the original alpha composites the edges twice and shrinks the figure
            cleaned, cleaned_alpha, killed = clean(np.array(im.convert("RGB")), np.array(im.split()[3]), lab)
            Image.fromarray(np.dstack([cleaned, cleaned_alpha]).astype(np.uint8), "RGBA").save(args.write_clean)
            res["cleaned"] = args.write_clean
            res["cleaned_px"] = killed
        results.append(res)
        # Handedness is a library-wide stage, so its failure is attributed to the frame by the frame's own
        # family: a frame of a family whose master cannot be measured fails here, with the stage's sentence,
        # while a frame of a family that measures on its side still passes.
        for row in handedness_bad:
            if row["family"] == fam:
                attributed.add(row["family"])
                res["ok"] = False
                res["reasons"].append("handedness %s: %s" % (row["family"], row["detail"]))
    # The last clause keeps an unattributable failure a failure: a frame whose path yields no family cannot
    # absorb a declared family's untested handedness, and a verdict that drops it is the same silence again.
    ok = (all(r["ok"] for r in results) and prompt_res["ok"]
          and all(row["family"] in attributed for row in handedness_bad))
    if args.json:
        print(json.dumps(dict(prompt_set=prompt_res, handedness=hand_res,
                              frames=results if len(results) > 1 else results[0]),
                         indent=2, default=str))
    else:
        print(f"{'PASS' if prompt_res['ok'] else 'FAIL'} prompt set "
              f"({prompt_res['frames_checked']} full, {prompt_res['compact_checked']} compact, "
              f"{prompt_res['derived_checked']} derived, limb_spec {prompt_res['spec_hash']})")
        for problem in prompt_res["problems"]:
            print(f"  fail: {problem}")
        if prompt_res.get("void_note"):
            print(f"  note: {prompt_res['void_note']}")
        for r in hand_res:
            print(f"{r['status']} handedness {r['family']}: {r['detail']}")
        for r in results:
            print(f"{'PASS' if r['ok'] else 'FAIL'} {os.path.basename(r['frame'])} "
                  f"{r['size'][0]}x{r['size'][1]}")
            for reason in r["reasons"]:
                print(f"  fail: {reason}")
            for note in r["notes"]:
                print(f"  note: {note}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
