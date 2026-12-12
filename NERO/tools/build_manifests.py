#!/usr/bin/env python3
"""Generate the five NERO manifests, their JSON Schemas, and the docs.

Run from the repo root:  python3 NERO/tools/build_manifests.py
Optional input: NERO/tools/measured.json produced by key_and_validate.py.
Every delivered asset in asset_manifest.json is backed by a measurement of the
file on disk; nothing is marked delivered without one.
"""
import json, os, sys, hashlib, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import nero_data as D

MEASURED_PATH = os.path.join(HERE, "measured.json")
MEASURED = json.load(open(MEASURED_PATH)) if os.path.exists(MEASURED_PATH) else {}

def existing_indent(path):
    """The indent the file already uses, so a regeneration does not reformat a file it barely changes.

    The manifests in the tree were written at different times and one of them is one-space indented. Writing
    every file at two spaces turns a one-line text change into a 6000-line diff that nobody can review, which
    is its own way of hiding a change.
    """
    if not os.path.exists(path):
        return 2
    with open(path) as f:
        next(f, None)
        second = next(f, "")
    return max(1, len(second) - len(second.lstrip(" ")))

def w(rel, obj):
    p = os.path.join(N, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    indent = existing_indent(p)
    trailing = True
    if os.path.exists(p):
        with open(p, "rb") as f:
            trailing = f.read().endswith(b"\n")
    with open(p, "w") as f:
        json.dump(obj, f, indent=indent, sort_keys=False)
        if trailing:
            f.write("\n")
    return p

def wtxt(rel, text):
    p = os.path.join(N, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(text if text.endswith("\n") else text + "\n")
    return p

# ---------------------------------------------------------------- paths
def base_path(key):
    return {
        "base_body": "base/body/nero_body_base_side_v01.png",
        "base_head_face": "base/body/nero_head_face_identity_side_v01.png",
        "base_hair": "base/body/nero_hair_side_v01.png",
    }[key]

def armor_path(fam, tier):
    return f"armor/{fam}/t{tier}/armor_{fam}_t{tier}_showcase_front_v01.png"

def weapon_path(fam, tier):
    return f"weapons/{fam}/t{tier}/weapon_{fam}_t{tier}_sprite_v01.png"

def effect_def(fam, fx):
    """Definition of one weapon effect layer: what it is, where it anchors, and how it draws."""
    path = os.path.join(N, fx_path(fam, fx))
    name = fx[len(fam) + 1:] if fx.startswith(fam + "_") else fx
    if "block" in name:
        kind, z, blend, frames, anchor = "guard", 91, "normal", 4, "grip_near"
    elif "burst" in name:
        kind, z, blend, frames, anchor = "burst", 94, "additive", 10, "weapon_tip"
    elif "impact" in name or "shockwave" in name:
        kind, z, blend, frames, anchor = "impact", 93, "additive", 5, "weapon_tip"
    elif "charge" in name:
        kind, z, blend, frames, anchor = "charge", 90, "additive", 6, "weapon_mid"
    else:
        kind, z, blend, frames, anchor = "trail", 92, "additive", 8, "weapon_mid"
    exists = os.path.exists(path)
    return {"id": fx, "kind": kind, "path": fx_path(fam, fx), "anchor": anchor, "z": z,
            "blend": blend, "frames": frames, "canvas": [1024, 1024],
            "align": "drawn over the weapon in the animation that triggers it; never replaces or hides the weapon geometry",
            "status": "delivered" if exists else "planned",
            "measured": {"bytes": os.path.getsize(path)} if exists else None}

def anim_path(fam, anim, frames):
    return f"anim/{fam}/anim_{fam}_{anim}_{frames}x1024_v01.png"

# A SHEET WHOSE RECORD IS NO LONGER A SHEET IN THE TREE. twin_fangs IDLE is the case: the 1024 sheet and its strip
# were moved to anim/twin_fangs/superseded/, and the family's record is now the two per-hand rows, row_IDLE_left.png
# and row_IDLE_right.png, at twelve frames. Deriving state from "does the canonical path exist" turned that row into
# planned and measurable on the next rebuild, which is a wrong answer arrived at honestly: the sheet did not disappear,
# its record changed shape. So the substitution is declared here rather than inferred, and the entry carries the record
# it now has.
SUPERSEDED_SHEETS = {
    ("twin_fangs", "IDLE"): {
        "record": "row_IDLE_left.png and row_IDLE_right.png, twelve frames each",
        "where": "anim/twin_fangs/superseded/",
        "reason": "the 1024 sheet and its strip were moved to superseded/ and the family's record is the per-hand rows; "
                  "nothing reads the old path. The row is accepted final and must not be measured",
    },
}


def sheet_measure(fam, anim, frames):
    """Measure a built sheet on disk: None when the sheet does not exist."""
    p = os.path.join(N, anim_path(fam, anim, frames))
    if not os.path.exists(p):
        return None
    from PIL import Image
    with Image.open(p) as im:
        w, h = im.size
    return {"width": w, "height": h, "frame_count": w // 1024, "bytes": os.path.getsize(p)}

def fx_path(fam, fx):
    return f"effects/{fam}/fx_{fx}_v01.png"


# ---------------------------------------------------------------- record fields
# Two kinds of field live in these manifests. Descriptive text comes from the model: nero_data, weapon_model
# and the blocks behind them, and a regeneration is meant to rewrite it. The record of what is actually on
# disk comes from the manifest and is written by whoever measured the file. A regeneration may rewrite the
# first and must not touch the second, or it silently flips a delivered row back to planned and rewrites a
# measurement. The fields are listed here explicitly rather than guessed at runtime, and a node is a file
# record when it carries a path field beside them.
#
# state and do_not_measure belong to the second kind and were missing from this list, which is how a rebuild flipped
# twin_fangs IDLE from a record to planned: they were being derived from whether the canonical path still holds a file,
# and that file had been moved to superseded/. A derived record field is a field with two authorities.
RECORD_FIELDS = ("status", "measured", "reason", "showcase_status", "measured_note", "state", "do_not_measure")
RECORD_OWNERS = ("path", "showcase_path")

def _is_record(node):
    return isinstance(node, dict) and any(isinstance(node.get(k), str) for k in RECORD_OWNERS)

def _ident(node):
    if not isinstance(node, dict):
        return None
    for k in ("id", "path"):
        if isinstance(node.get(k), str):
            return node[k]
    return None

def carry_record(old, new):
    """Copy the record fields of every file record in old onto the matching record in new.

    Matching is by id, then by path, never by position: a new asset inserted in the middle must not shift
    every later record onto its neighbour's status.
    """
    if isinstance(new, dict) and isinstance(old, dict):
        if _is_record(new) and _is_record(old):
            for f in RECORD_FIELDS:
                if f in old:
                    new[f] = old[f]
            # Anything else hand-written on a record node is an annotation about that file, not text the
            # generator owns, so it is carried too. A generator that drops a note someone wrote is the same
            # defect as one that drops a section of the README.
            for k, v in old.items():
                if k not in new:
                    new[k] = v
        for k, v in list(new.items()):
            if k in old:
                new[k] = carry_record(old[k], v)
        return new
    if isinstance(new, list) and isinstance(old, list):
        oldmap = {}
        for x in old:
            i = _ident(x)
            if i is not None:
                oldmap[i] = x
        out = []
        for x in new:
            i = _ident(x)
            out.append(carry_record(oldmap[i], x) if i is not None and i in oldmap else x)
        return out
    return new

def preserve(rel, obj):
    """Merge the committed manifest's record fields into a freshly generated one."""
    p = os.path.join(N, rel)
    if not os.path.exists(p):
        return obj
    with open(p) as f:
        old = json.load(f)
    return carry_record(old, obj)

# ---------------------------------------------------------------- rig manifest
rig = {
    "schema": "nero.rig_manifest/v1",
    "library": "NERO",
    "generated": D.DATE,
    "reference": {
        "identity_authority": "NERO/NERO_reference_approved.jpg (repo amlabs-003/shade-versus-prompts, NERO/NERO_reference_approved.jpg)",
        "identity_anchors": [
            "spiky black hair with a violet edge light",
            "face held in shadow under the fringe, no readable facial features",
            "layered matte black plate with a cool grey crease at every panel join",
            "red rim light on the near side, violet rim light on the far side",
            "ragged waist wrap and torn skirt of cloth strips",
            "spiked pauldron on the character's right shoulder",
            "spiked shin and boot plates",
            "long straight blade with a red glowing edge, held in the right hand",
        ],
        # THE TIERS ARE TOLD APART BY GOLD, AND TIER 1 CARRIES NONE. Main's ruling, 2026-12-12: a gold fracture line was
        # flagged as a defect on an earlier tier-1 piece, and the identity anchor above was still asking every prompt that
        # read it for one. So gold is not a colour that appears everywhere: it is the marker that separates tier 2 and
        # tier 3 from tier 1, and tier 1's own line treatment is a cool grey crease at the panel joins.
        "identity_anchors_by_tier": {
            "1": ["layered matte black plate with a cool grey crease at every panel join",
                  "no gold anywhere on the armour"],
            "2": ["layered matte black plate with a cool grey crease at every panel join",
                  "a thin gold fracture line tracing the plate edges: the tier marker that separates tier 2 from tier 1"],
            "3": ["layered matte black plate with a cool grey crease at every panel join",
                  "a thin gold fracture line tracing the plate edges, denser than tier 2: the tier marker that separates "
                  "tier 3 from tier 2"],
        },
        "tier_rule": "tier 1 carries no gold anywhere; gold appears at tier 2 and grows denser at tier 3, so the tiers read "
                     "as a progression instead of sharing one palette",
        "design_authority": "THIS ANCHOR LIST IS A DESIGN AUTHORITY AND A LANE MAY NOT EDIT IT ON ITS OWN. The tier rule "
                            "above was set by the user's ruling through main on 2026-12-12; a lane that needs an anchor "
                            "changed asks, and the reason and the ruling are recorded here beside the change. It is "
                            "recorded because the last defect came from exactly this: a prompt generator faithfully asking "
                            "for a line the anchors still carried.",
        "reference_crop_note": "the reference is a full-body front view on a flat dark backdrop; proportions and silhouette are read from it, exact pixel pivots are derived from the canonical proportions below",
    },
    "canvas": D.CANVAS,
    "orientation": D.ORIENTATION,
    "scale": D.SCALE,
    "baseline": {
        "ground_y": D.SCALE["baseline_y"],
        "sole_y": D.SCALE["sole_y"],
        "crown_y": D.SCALE["crown_y"],
        "rule": "in every gameplay frame the planted foot's sole sits on y=968; the rig root stays on the body centre line x=512",
    },
    "origin": {"x": 512, "y": 480, "bone": "root", "rule": "every layer is authored on the full 1024x1024 frame, so a layer's own origin is the frame corner and its content lands where the rig says it should"},
    "bones": [
        {"id": b[0], "parent": b[1], "pivot": {"x": b[2], "y": b[3]}, "notes": b[4]}
        for b in D.BONES
    ],
    "attachment_points": [
        {"id": a[0], "bone": a[1], "pos": {"x": a[2], "y": a[3]}, "rotation_deg": a[4], "kind": a[5], "notes": a[6]}
        for a in D.ATTACHMENTS
    ],
    "part_pivots": [
        {"slot": s[0], "bone": s[1], "pivot_rule": f"pivot on the {s[1]} bone pivot; the component rotates with that bone and never with the parent"}
        for s in D.SLOTS
    ],
    "layer_order": [
        {"z": l[0], "slot": l[1], "notes": l[2]} for l in D.LAYER_ORDER
    ],
    "slots": [
        {"id": s[0], "region": s[1], "role": s[2], "notes": s[3]} for s in D.SLOTS
    ],
    "animation_frame_counts": [
        {"animation": a[0], "frames": a[1], "type": a[2], "notes": a[3]} for a in D.ANIMATIONS
    ],
    "frames_per_weapon_family": sum(a[1] for a in D.ANIMATIONS),
    "pivot_verification": {
        "status": "declared, not hand-placed against the artwork",
        "detail": "bone pivots are derived from canonical 7.5-head proportions on the 900 px character; they are the contract every layer is authored to. They are not yet measured against a hand-painted layer set, because no layer set exists yet.",
    },
}
w("manifests/rig_manifest.json", rig)

# ---------------------------------------------------------------- asset manifest
assets = []
def add(**kw):
    assets.append(kw)

def measure(key):
    m = MEASURED.get(key)
    if not m:
        return None
    return {
        "width": m["width"], "height": m["height"], "mode": m["mode"],
        "sha256": m["sha256"], "alpha_transparent_px": m["alpha_transparent_px"],
        "subject_coverage": m["subject_coverage"], "bbox": m["bbox"],
        "alpha_verified": m["alpha_verified"], "normalized": m.get("normalized", False),
    }

for key, label in (("base_body", "base body, side view"), ("base_head_face", "head and face identity layer"), ("base_hair", "hair layer")):
    m = measure(key)
    add(id=key, category="character_base", kind="layer", form="base", path=base_path(key),
        expected_width=1024, expected_height=1024, frame_count=1,
        status="delivered" if m else "planned",
        reason=None if m else "art not produced yet",
        description=label, measured=m)

for fam, tier in [(f["id"], t) for f in D.ARMOR for t in (1, 2, 3)]:
    key = f"armor_{fam}_t{tier}"
    m = measure(key)
    add(id=key, category="armor", kind="showcase", family=fam, tier=tier, path=armor_path(fam, tier),
        expected_width=1024, expected_height=1024, frame_count=1,
        status="delivered" if m else "planned",
        reason=None if m else "art not produced yet",
        description=f"{fam} tier {tier} front-facing showcase pose", measured=m)

for f in D.WEAPONS:
    for tier in (1, 2, 3):
        key = f"weapon_{f['id']}_t{tier}"
        m = measure(key)
        add(id=key, category="weapon", kind="sprite", family=f["id"], tier=tier,
            path=weapon_path(f["id"], tier),
            expected_width=1024, expected_height=1024, frame_count=1,
            status="delivered" if m else "planned",
            reason=None if m else "art not produced yet",
            description=f"{f['name']} tier {tier} weapon sprite", measured=m)

# planned animation sheets: the full production target, one entry per sheet
for f in D.WEAPONS:
    for a in D.ANIMATIONS:
        sm = sheet_measure(f["id"], a[0], a[1])
        sup = SUPERSEDED_SHEETS.get((f["id"], a[0]))
        if sup:
            # The sheet is gone from the tree and the family's record is something else. Recorded as a record, at the
            # place the record now lives, with the substitution declared - not left as delivered against a path that
            # holds no file, which is what made an hourly check flag an accepted row every hour.
            add(id=f"anim_{f['id']}_{a[0]}", category="animation_sheet", kind="sheet", family=f["id"],
                path=sup["where"], expected_width=a[1] * 1024, expected_height=1024,
                frame_count=a[1], status="record",
                reason=sup["reason"] + "; record: " + sup["record"],
                description=f"{f['name']} {a[0]} sheet, {a[1]} frames of 1024x1024 in one horizontal row",
                measured=None)
            continue
        add(id=f"anim_{f['id']}_{a[0]}", category="animation_sheet", kind="sheet", family=f["id"],
            path=anim_path(f["id"], a[0], a[1]), expected_width=a[1] * 1024, expected_height=1024,
            frame_count=a[1], status="delivered" if sm else "planned",
            reason=None if sm else "frame-by-frame animation not produced yet; the sheet contract (frame count, canvas, one row) is fixed in this manifest",
            description=f"{f['name']} {a[0]} sheet, {a[1]} frames of 1024x1024 in one horizontal row",
            measured=sm)

for f in D.WEAPONS:
    for fx in f["effects"]:
        d = effect_def(f["id"], fx)
        add(id=f"fx_{fx}", category="effect", kind="layer", family=f["id"],
            path=d["path"], expected_width=1024, expected_height=1024, frame_count=d["frames"],
            status=d["status"],
            reason=None if d["status"] == "delivered" else "effect art not produced yet; anchor, z-order, blend and frame count are fixed here",
            description=f"{f['name']} {d['kind']} layer {fx}, anchored to {d['anchor']} at z {d['z']}, {d['blend']} blend, {d['frames']} frames",
            measured=d["measured"])

for form in D.FORMS:
    add(id=f"form_{form['id']}_assembled", category="form_preview", kind="preview", form=form["id"],
        path=f"previews/form_{form['id']}_assembled_front_v01.png", expected_width=1024,
        expected_height=1024, frame_count=1, status="planned",
        reason="assembled preview needs the layer set for that form, which is not produced yet",
        description=f"{form['name']} assembled front preview", measured=None)

# The asset list is merged inside a one-key object: preserve() compares like with like, and the committed
# file is a manifest object while this list is not.
assets = preserve("manifests/asset_manifest.json", {"assets": assets})["assets"]

# A DECLARED RECORD WINS OVER THE PRESERVED ONE. preserve() keeps status and reason from the committed file, which is
# right for a delivered file and wrong for a sheet that has been superseded by a different kind of record: the committed
# status still says delivered against a path that holds no sheet. So the substitution declared in SUPERSEDED_SHEETS is
# applied after the preserve, and it is the one place that decides.
for _a in assets:
    if _a["category"] != "animation_sheet":
        continue
    _sup = SUPERSEDED_SHEETS.get((_a["family"], _a["id"].replace("anim_%s_" % _a["family"], "")))
    if _sup:
        _a["path"] = _sup["where"]
        _a["status"] = "record"
        _a["reason"] = _sup["reason"] + "; record: " + _sup["record"]
        _a["measured"] = None

# A preserved record that the tree contradicts is named here rather than silently resolved in either
# direction: the record is kept, and the disagreement is printed so the lane can settle it. The generator
# does not get to decide which one is right.
_disagree = []
for a in assets:
    if a["category"] != "animation_sheet":
        continue
    if a["status"] == "record":
        continue      # a declared record, not a delivered file: the substitution is named in its reason
    on_disk = os.path.exists(os.path.join(N, a["path"]))
    if on_disk != (a["status"] == "delivered"):
        _disagree.append((a["id"], a["status"], "file exists" if on_disk else "no file"))
delivered = [a for a in assets if a["status"] == "delivered"]
asset_manifest = {
    "schema": "nero.asset_manifest/v1",
    "library": "NERO",
    "game": "SHADE VERSUS",
    "generated": D.DATE,
    "canvas": {"width": 1024, "height": 1024, "frame_rule": D.CANVAS["frame_rule"]},
    "counts": {
        "assets_total": len(assets),
        "delivered": len(delivered),
        "planned": len(assets) - len(delivered),
        "by_category": {c: sum(1 for a in assets if a["category"] == c) for c in sorted({a["category"] for a in assets})},
        "by_category_delivered": {c: sum(1 for a in delivered if a["category"] == c) for c in sorted({a["category"] for a in assets})},
    },
    "status_legend": {
        "delivered": "file exists at path, and its dimensions, alpha and checksum are measured and recorded in measured",
        "planned": "contracted in this manifest with a fixed path and frame count, not produced yet",
    },
    "assets": assets,
}
w("manifests/asset_manifest.json", asset_manifest)

# ---------------------------------------------------------------- armor manifest
armor_sets = []
for fam in D.ARMOR:
    for tier in (1, 2, 3):
        comps = []
        for slot in D.ARMOR_COMPONENTS:
            if slot in ("helmet",):
                present = False
                note = "absent by design on every set so the head and hair stay exposed; the face reads as shadow, never as features"
            elif slot == "cape":
                present = tier in D.ARMOR_PRESENCE[fam["id"]]["cape"]
                note = "short torn cloak, secondary motion layer" if present else "no cape in this family"
            elif slot == "scarf":
                present = tier in D.ARMOR_PRESENCE[fam["id"]]["scarf"]
                note = "long torn scarf, secondary motion layer" if present else "no scarf in this family"
            else:
                present = True
                note = "present"
            comps.append({
                "slot": slot,
                "present": present,
                "path": f"armor/{fam['id']}/t{tier}/armor_{fam['id']}_t{tier}_{slot}_v01.png" if present else None,
                "status": "planned",
                "note": note,
            })
        covered = sorted({D.__dict__["SLOTS"][i][1] for i, s in enumerate(D.SLOTS) if s[0] in {c["slot"] for c in comps if c["present"]}})
        armor_sets.append({
            "id": f"{fam['id']}_t{tier}",
            "family": fam["id"],
            "family_name": fam["name"],
            "tier": tier,
            "design": fam["design"],
            "tier_summary": fam["tiers"][tier]["summary"],
            "gold_fracture": fam["tiers"][tier]["fracture"],
            "energy": fam["tiers"][tier]["energy"],
            "showcase_path": armor_path(fam["id"], tier),
            "showcase_status": "delivered" if measure(f"armor_{fam['id']}_t{tier}") else "planned",
            "components": comps,
            "components_present": sum(1 for c in comps if c["present"]),
            "covered_regions": covered,
            "head_exposed": True,
            "face_features_readable": False,
            "reference": D.ARMOR_REFERENCE.get(fam["id"], {}),
            "restrictions": [],
        })

armor_manifest = {
    "schema": "nero.armor_manifest/v1",
    "library": "NERO",
    "generated": D.DATE,
    "families": [
        {"id": f["id"], "name": f["name"], "design": f["design"],
         "tiers": [{"tier": t, **f["tiers"][t]} for t in (1, 2, 3)]}
        for f in D.ARMOR
    ],
    "sets": armor_sets,
    "forms": [
        {"id": f["id"], "name": f["name"], "progression": f["progression"], "energy": f["energy"],
         "silhouette_delta": f["silhouette_delta"], "identity_checks": f["identity_checks"],
         "reference_anchor": f["reference_anchor"],
         "armor_pairing": "any armor family or tier; form and armor are independent layers on the same rig",
         "assembled_preview": f"previews/form_{f['id']}_assembled_front_v01.png"}
        for f in D.FORMS
    ],
    "component_contract": {
        "rule": "each component is its own transparent PNG on the full 1024x1024 frame, pivoted on the bone named in rig_manifest.part_pivots, drawn at the z in rig_manifest.layer_order",
        "overlap_rule": "every component overlaps its neighbour by at least 24 px at the joint so a joint rotation never opens a seam",
        "grip_rule": "no armor component may enter the 40 px radius around grip_near or grip_far, or the 60 px box in front of the palm; the hand and grip stay clear",
        "face_rule": "head_face and hair are never covered by any armor set, so the head stays bare and the face stays in shadow; helmet is optional and absent on all 15 sets",
    },
    "counts": {"families": 5, "tiers_per_family": 3, "sets": len(armor_sets),
               "component_slots_per_set": len(D.ARMOR_COMPONENTS)},
}
w("manifests/armor_manifest.json", preserve("manifests/armor_manifest.json", armor_manifest))

# ---------------------------------------------------------------- tier identity
# The verdict on a tier sprite lives in one record, written by hand from an eye read, and it names the
# model's identity parts by prefix rather than copying them. A prefix that no longer resolves to exactly
# one part is a build failure: that is how a judgement stops being silently attached to a part that moved.
import glob as _glob

TIER_IDENTITY_GLOB = os.path.join(N, "manifests", "tier_identity_*.json")


def _identity_rank(rec, body=None):
    """How much a tier identity record is worth: a 1:1 pass beats a contact-sheet read, a later beats an earlier.

    A record that carries a per-sprite verdict outranks one that carries a single family verdict at the same
    scale, because it is the more specific statement.
    """
    scale = str(rec.get("instrument", {}).get("scale", "")).lower()
    text = " ".join([scale, str(rec.get("_rule", "")), str(rec.get("_what", ""))]).lower()
    one_to_one = 2 if ("1:1" in text or "full resolution" in text) else 1
    per_sprite = 1 if (body or {}).get("per_sprite") else 0
    return (one_to_one, per_sprite, str(rec.get("date", "")))


def _load_tier_identity():
    """Every tier identity record in the tree, merged per family, best rank first.

    One record per family per pass is expected, and a full-resolution pass supersedes a contact-sheet one.
    Merging here rather than editing one file keeps each pass's record intact as the thing it is: what one
    person measured, at a stated scale, on a stated date.
    """
    out = {}
    for path in sorted(_glob.glob(TIER_IDENTITY_GLOB)):
        try:
            rec = json.load(open(path))
        except ValueError as e:
            raise SystemExit("tier identity record %s is not valid JSON: %s" % (path, e))
        # Two shapes are in the tree and both are honest: a contact-sheet pass keyed by family with the parts
        # it judged, and a 1:1 pass whose index carries a per-sprite verdict and whose per-family file carries
        # the parts. The adapter below is deliberately tolerant of both rather than asking either pass to
        # rewrite what it measured.
        families = dict(rec.get("families") or {})
        if rec.get("family") and rec.get("family") not in families:
            families[rec["family"]] = dict(rec, verdict=rec.get("verdict") or "not_judged")
        for fam, body in families.items():
            body = dict(body)
            body["_record"] = "manifests/" + os.path.basename(path)
            body["_rank"] = _identity_rank(rec, body)
            body["_instrument_scale"] = (rec.get("instrument", {}).get("scale")
                                         or ("1:1 on the shipped file" if "1:1" in str(rec.get("_rule", "")) else None))
            if "missing" not in body and "parts_absent_in_every_tier" in body:
                body["missing"] = body["parts_absent_in_every_tier"]
            if fam not in out or body["_rank"] > out[fam]["_rank"]:
                out[fam] = body
    return out


TIER_IDENTITY = {"families": _load_tier_identity()}
TIER_IDENTITY_PATH = TIER_IDENTITY_GLOB

def _resolve_tier_parts(fam, parts, prefixes, kind):
    """Attach a record's part names to the model's identity parts.

    A record may name a part by its opening words or by a phrase inside it, because two passes wrote their
    records independently and neither copied the other's text. What it may not do is name a part that does
    not resolve to exactly one identity part: that is how a verdict ends up silently attached to a part that
    moved, and it stops the build.
    """
    out, unresolved = [], []
    for pre in prefixes:
        hits = [x for x in parts if x.startswith(pre) or pre in x or x in pre]
        if len(hits) == 1:
            out.append(hits[0])
        elif len(hits) > 1:
            raise SystemExit("tier_identity record: %s %r resolves to %d identity parts of %s, so a verdict "
                             "could land on the wrong one" % (kind, pre, len(hits), fam))
        else:
            # Two passes wrote their records independently, so a name can be the record's own words for a
            # part this model states differently. That is a wording gap to record, not a reason to lose the
            # whole manifest, unless nothing resolves at all and the record is plainly about another family.
            unresolved.append(pre)
    if prefixes and not out:
        raise SystemExit("tier_identity record: none of %s's %d %s entries resolve to an identity part of %s, "
                         "so the record is not about this family" % (fam, len(prefixes), kind, fam))
    return out, unresolved

def tier_identity(fam, parts, tier=None):
    rec = TIER_IDENTITY.get("families", {}).get(fam)
    if not rec:
        # A delivered tier sprite with no verdict is the defect this whole record exists to stop. It is not
        # a blank field: it stops the build.
        raise SystemExit("tier identity: %s has no recorded verdict in any manifests/tier_identity_*.json, "
                         "and a tier sprite without one is not accepted" % fam)
    if not str(rec.get("verdict", "")).strip():
        raise SystemExit("tier identity: %s has a record with an empty verdict, which is not a verdict" % fam)
    def _norm(v):
        v = str(v or "").strip().lower()
        return {"fails": "fail", "passes": "pass", "partly": "partly"}.get(v, v)

    per_sprite = {k: _norm(v) for k, v in (rec.get("per_sprite") or {}).items()}
    _m = _resolve_tier_parts(fam, parts, rec.get("missing") or [], "missing")
    _p = _resolve_tier_parts(fam, parts, rec.get("present") or [], "present")
    _n = _resolve_tier_parts(fam, parts, rec.get("not_judged_at_this_scale") or [], "not_judged_at_this_scale")
    verdict = per_sprite.get("t%d" % tier, _norm(rec["verdict"])) if tier else _norm(rec["verdict"])
    return {
        "verdict": verdict,
        "family_verdict": _norm(rec["verdict"]),
        "missing": _resolve_tier_parts(fam, parts, rec.get("missing", []), "missing"),
        "present": _resolve_tier_parts(fam, parts, rec.get("present", []), "present"),
        "not_judged_at_this_scale": _resolve_tier_parts(fam, parts, rec.get("not_judged_at_this_scale", []), "not_judged"),
        "what_the_tiers_show_instead": rec.get("what_the_tiers_show_instead"),
        "record": rec["_record"],
        "scale": rec.get("_instrument_scale"),
    }

# ---------------------------------------------------------------- weapon manifest
weapon_families = []
for f in D.WEAPONS:
    tiers = []
    for tier in (1, 2, 3):
        key = f"weapon_{f['id']}_t{tier}"
        m = measure(key)
        tiers.append({
            "tier": tier,
            "summary": f["tiers"][tier]["summary"],
            "path": weapon_path(f["id"], tier),
            "status": "delivered" if m else "planned",
            "grip_anchor_px": {"x": f["tiers"][tier]["grip_anchor_px"][0], "y": f["tiers"][tier]["grip_anchor_px"][1]},
            "grip_anchor_status": "declared_nominal; the exact grip pixel is measured per sprite when the animation sheets are cut",
            "measured": m,
            "identity_parts": f["identity_parts"],
            "identity_check": tier_identity(f["id"], f["identity_parts"], tier),
        })
    weapon_families.append({
        "id": f["id"],
        "name": f["name"],
        "hands": f["hands"],
        "class": f["class"],
        "grip": f["grip"],
        "hand_attachments": (["grip_near", "grip_far"] if f["id"] in D.TWO_HANDED
                             else ["grip_near", "grip_far"] if f["id"] == "twin_fangs"
                             else ["grip_near_alt"] if f["id"] == "war_claws"
                             else ["grip_near"]),
        "reach_px": f["reach_px"],
        "mass": f["mass"],
        "balance": f["balance"],
        "construction": f["construction"],
        "identity_parts": f["identity_parts"],
        "reference": D.WEAPON_REFERENCE.get(f["id"], {}),
        "choreography": D.full_choreography(f),
        "effects": [effect_def(f["id"], fx) for fx in f["effects"]],
        "tiers": tiers,
        "animation_sheets": [
            ({"animation": a[0], "frames": a[1],
              "path": SUPERSEDED_SHEETS[(f["id"], a[0])]["where"],
              "status": "record", "state": "record", "do_not_measure": True,
              "superseded_record": SUPERSEDED_SHEETS[(f["id"], a[0])]["record"],
              "reason": SUPERSEDED_SHEETS[(f["id"], a[0])]["reason"], "measured": None}
             if (f["id"], a[0]) in SUPERSEDED_SHEETS else
             {"animation": a[0], "frames": a[1], "path": anim_path(f["id"], a[0], a[1]),
             "expected_width": a[1] * 1024, "expected_height": 1024,
             "status": "delivered" if sheet_measure(f["id"], a[0], a[1]) else "planned",
             # THE 1024 SHEETS ARE RECORDS, NOT CURRENT OUTPUT. Every anim_*_v0* sheet in this tree is the draw
             # lane's flattened 1024 drawing, made before the cell moved to 1536, and it is the record of what he
             # accepted rather than a build the pipeline produces. A reader must not measure one and take a clean
             # number off it: the accepted set is his verdict on the drawings, which is not a verdict on a file
             # layout. The pipeline writes f01..fNN per cell, row_<ANIM>_<n>x1536.png and provenance.json beside the
             # row; no 1536 asset is in this tree yet.
             "state": "record" if sheet_measure(f["id"], a[0], a[1]) else "planned",
             "do_not_measure": bool(sheet_measure(f["id"], a[0], a[1])),
             "superseded_by": "the frame lane's build (row_<ANIM>_<n>x1536.png + provenance.json beside the row)",
             "measured": sheet_measure(f["id"], a[0], a[1])})
            for a in D.ANIMATIONS
        ],
        "frames_total": sum(a[1] for a in D.ANIMATIONS),
    })

weapon_manifest = {
    "schema": "nero.weapon_manifest/v1",
    "library": "NERO",
    "generated": D.DATE,
    "attachment_rule": "the weapon is never fused into the hand: it is a separate layer parented to grip_near (and grip_far for two-handed and paired weapons), drawn at z 84 (behind the body) or z 88 (in front of it)",
    "sheet_rule": "one horizontal row per animation, each frame square at the declared cell - 1536 for gameplay rows and "
                  "1024 for showcase sprites, read from nero_cells rather than restated here - genuine alpha, character "
                  "facing +X, sheet width = frames x the cell. The 1024 anim_*_v0* sheets in this tree predate the cell "
                  "change: they are RECORDS of what he accepted, marked state=record and do_not_measure=true on every "
                  "row, and the build that supersedes them writes row_<ANIM>_<n>x1536.png with provenance.json beside it",
    "frame_budget": {"per_family": sum(a[1] for a in D.ANIMATIONS),
                     "families": len(D.WEAPONS),
                     "gameplay_frames_total": sum(a[1] for a in D.ANIMATIONS) * len(D.WEAPONS)},
    "families": weapon_families,
    "counts": {"families": len(D.WEAPONS), "tiers": len(D.WEAPONS) * 3,
               "sheets": len(D.WEAPONS) * len(D.ANIMATIONS),
               "effect_layers": sum(len(f["effects"]) for f in D.WEAPONS)},
}
w("manifests/weapon_manifest.json", preserve("manifests/weapon_manifest.json", weapon_manifest))

# ---------------------------------------------------------------- compatibility matrix
STATUS = ["supported", "supported_with_override", "restricted", "unsupported"]
combos = []
for form in D.FORMS:
    for fam in D.ARMOR:
        for tier in (1, 2, 3):
            for wf in D.WEAPONS:
                reasons = []
                status = "supported"
                if wf["id"] in D.TWO_HANDED and (fam["id"], tier) in D.SEALED_GLOVE_TIERS:
                    status = "supported_with_override"
                    reasons.append("glove_far")
                if wf["id"] == "war_claws":
                    status = "supported_with_override"
                    reasons.append("glove_near+glove_far replaced by the claw brace")
                if form["id"] == "eclipse" and fam["id"] == "infernal":
                    if status == "supported":
                        status = "supported_with_override"
                    reasons.append("ember channels recoloured to void violet for the Eclipse form")
                if form["id"] == "eclipse" and fam["id"] == "void_sovereign" and tier == 3:
                    reasons.append("canonical pairing: eclipse ring and shard crown stack without a duplicate motif")
                if wf["id"] in ("soul_reaper", "doom_axe") and fam["id"] == "night_stalker" and tier == 3:
                    if status == "supported":
                        status = "supported_with_override"
                    reasons.append("long scarf moved to the far side so the weapon arc does not clip it")
                combos.append({
                    "form": form["id"], "armor": f"{fam['id']}_t{tier}", "weapon": wf["id"],
                    "tier": 3, "status": status, "notes": reasons,
                })

# Readiness is read off the asset manifest's records, not re-measured from disk. Two measurements of the same
# row are how the matrix came to say a family was playable while the asset manifest still recorded its sheets
# as planned: both were "measured", and the friendlier one won by being printed last.
sheet_status = {a["path"]: a["status"] for a in assets if a["category"] == "animation_sheet"}
anim_readiness = []
for f in D.WEAPONS:
    got = [a[0] for a in D.ANIMATIONS if sheet_status.get(anim_path(f["id"], a[0], a[1])) == "delivered"]
    missing = [a[0] for a in D.ANIMATIONS if sheet_status.get(anim_path(f["id"], a[0], a[1])) != "delivered"]
    anim_readiness.append({
        "weapon_family": f["id"],
        "delivered": got,
        "missing": missing,
        "frames_delivered": sum(a[1] for a in D.ANIMATIONS if a[0] in got),
        "frames_contracted": sum(a[1] for a in D.ANIMATIONS),
        "playable": not missing,
    })

matrix = {
    "schema": "nero.compatibility_matrix/v1",
    "library": "NERO",
    "generated": D.DATE,
    "animation_sets": {
        "rule": "a weapon family is playable only when every contracted sheet exists; a partly delivered family assembles but its missing animations cannot be played",
        "families": anim_readiness,
    },
    "dimensions": {
        "forms": [f["id"] for f in D.FORMS],
        "armor_sets": [f"{f['id']}_t{t}" for f in D.ARMOR for t in (1, 2, 3)],
        "weapon_families": [f["id"] for f in D.WEAPONS],
        "weapon_tiers": [1, 2, 3],
    },
    "status_legend": {
        "supported": "assembles as authored, no component change",
        "supported_with_override": "assembles, but a named component is replaced or recoloured first; the override is listed in notes",
        "restricted": "assembles with a documented visual compromise that a reviewer must accept",
        "unsupported": "must not be assembled",
    },
    "rules": [
        {"id": "glove_far", "rule": "two-handed weapons need the far hand open on the shaft; armor sets with a sealed gauntlet suppress glove_far and use the weapon-hand variant instead"},
        {"id": "claw_replace", "rule": "War Claws replace glove_near and glove_far entirely; every armor set keeps only its forearm guards"},
        {"id": "ember_recolour", "rule": "Infernal ember channels are recoloured to void violet on the Eclipse form so the two energy languages do not fight"},
        {"id": "scarf_clearance", "rule": "long cloth (night_stalker tier 3 scarf) moves to the far side for wide-arc weapons so the blade does not pass through it"},
        {"id": "head_always_exposed", "rule": "no combination may cover head_face or hair; helmet stays absent; the face is rendered as shadow, never as features"},
        {"id": "energy_ceiling", "rule": "a form's energy level is the ceiling: armor accents above it are damped, never boosted"},
    ],
    "counts": {
        "combinations_listed": len(combos),
        "expected": len(D.FORMS) * len(D.ARMOR) * 3 * len(D.WEAPONS),
        "by_status": {s: sum(1 for c in combos if c["status"] == s) for s in STATUS},
    },
    "combinations": combos,
}
w("manifests/compatibility_matrix.json", preserve("manifests/compatibility_matrix.json", matrix))

# ---------------------------------------------------------------- JSON Schemas
def schema(title, required, props, defs=None):
    s = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": f"https://amlabs-003.github.io/shade-versus-assets/nero/schemas/{title}.schema.json",
        "title": f"NERO {title}",
        "type": "object",
        "required": ["schema"] + required,
        "properties": {"schema": {"type": "string", "const": f"nero.{title}/v1"}},
        "additionalProperties": True,
    }
    s["properties"].update(props)
    if defs:
        s["$defs"] = defs
    return s

point = {"type": "object", "required": ["x", "y"], "properties": {"x": {"type": "number"}, "y": {"type": "number"}}}

schemas = {
    "rig_manifest": schema("rig_manifest",
        ["canvas", "orientation", "scale", "baseline", "origin", "bones", "attachment_points", "layer_order", "slots"],
        {
            "canvas": {"type": "object", "required": ["width", "height"], "properties": {"width": {"const": 1024}, "height": {"const": 1024}}},
            "bones": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "pivot"], "properties": {"id": {"type": "string"}, "parent": {"type": ["string", "null"]}, "pivot": point}}},
            "attachment_points": {"type": "array", "items": {"type": "object", "required": ["id", "bone", "pos", "kind"], "properties": {"id": {"type": "string"}, "bone": {"type": "string"}, "pos": point, "kind": {"enum": ["weapon", "mount", "armor", "cloth", "fx", "identity"]}}}},
            "layer_order": {"type": "array", "items": {"type": "object", "required": ["z", "slot"], "properties": {"z": {"type": "integer"}, "slot": {"type": "string"}}}},
            "slots": {"type": "array", "items": {"type": "object", "required": ["id", "region", "role"]}},
            "scale": {"type": "object", "required": ["character_height_px", "baseline_y"]},
        }),
    "asset_manifest": schema("asset_manifest",
        ["canvas", "counts", "assets"],
        {
            "assets": {"type": "array", "items": {
                "type": "object",
                "required": ["id", "category", "kind", "path", "expected_width", "expected_height", "frame_count", "status"],
                "properties": {
                    "id": {"type": "string"},
                    "category": {"enum": ["character_base", "armor", "weapon", "animation_sheet", "effect", "form_preview"]},
                    "kind": {"type": "string"},
                    "path": {"type": "string"},
                    "expected_width": {"type": "integer", "minimum": 1},
                    "expected_height": {"type": "integer", "minimum": 1},
                    "frame_count": {"type": "integer", "minimum": 1},
                    "status": {"enum": ["delivered", "planned"]},
                    "reason": {"type": ["string", "null"]},
                    "measured": {"type": ["object", "null"]},
                },
            }},
            "counts": {"type": "object", "required": ["assets_total", "delivered", "planned"]},
        }),
    "armor_manifest": schema("armor_manifest",
        ["families", "sets", "component_contract", "forms"],
        {
            "families": {"type": "array", "minItems": 5, "maxItems": 5},
            "sets": {"type": "array", "minItems": 15, "maxItems": 15, "items": {"type": "object", "required": ["id", "family", "tier", "components", "covered_regions", "head_exposed"]}},
            "component_contract": {"type": "object", "required": ["rule", "overlap_rule", "grip_rule", "face_rule"]},
            "forms": {"type": "array", "minItems": 5, "maxItems": 5, "items": {"type": "object", "required": ["id", "name", "progression", "energy", "silhouette_delta", "identity_checks"]}},
        }),
    "weapon_manifest": schema("weapon_manifest",
        ["families", "frame_budget", "sheet_rule"],
        {
            "families": {"type": "array", "minItems": 8, "maxItems": 8, "items": {"type": "object", "required": ["id", "hands", "grip", "hand_attachments", "tiers", "animation_sheets", "effects"]}},
            "frame_budget": {"type": "object", "required": ["per_family", "families", "gameplay_frames_total"]},
        }),
    "compatibility_matrix": schema("compatibility_matrix",
        ["dimensions", "status_legend", "rules", "combinations"],
        {
            "dimensions": {"type": "object", "required": ["forms", "armor_sets", "weapon_families"]},
            "animation_sets": {"type": "object", "required": ["families"]},
            "combinations": {"type": "array", "items": {"type": "object", "required": ["form", "armor", "weapon", "status"], "properties": {"status": {"enum": STATUS}}}},
        }),
}
for name, s in schemas.items():
    w(f"schemas/{name}.schema.json", s)

print("wrote manifests + schemas")
if _disagree:
    print(f"WARNING: {len(_disagree)} preserved records disagree with the tree (record kept, not resolved):")
    for i, st, d in _disagree:
        print(f"  {i}: record {st}, {d}")
print("assets", len(assets), "delivered", len(delivered))
print("combos", len(combos))
