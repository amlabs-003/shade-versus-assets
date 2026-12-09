#!/usr/bin/env python3
"""Write every generation prompt still owed by the NERO library, as files.

Nothing here generates art. Each file is a prompt a lane can feed straight to the
image model: armor components, form previews and breakdowns, weapon showcase poses,
effect layers, and one prompt per frame for the families with no art yet.

Run from the repo root:  python3 NERO/tools/build_prompts.py
Writes under NERO/prompts/<group>/... and prints a count per group.
"""
import limb_spec
import os, sys, json, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import nero_data as D

if __name__ == "__main__":
    # refuse to write prompts from a source that is not the committed one
    limb_spec.assert_source_committed("--allow-uncommitted-source" in sys.argv)

PROMPTS = os.path.join(N, "prompts")

# The two-handed families carry a pose profile per animation (limb_spec.AXE_OVERRIDES), so their
# animation context and grip wording come from that profile. A mood line such as "axe head low and
# outside the leg" fights the shoulder rest, and "two-handed" fights a one-hand idle frame.
GUARD_CTX = {
    "IDLE": "shoulder rest: the head rests behind the shoulder at or above the shoulder line, both "
            "hands on the haft, the lead hand in front of the shoulder at chest height and the rear "
            "hand further down the haft toward the butt, the haft runs from the head behind the "
            "shoulder forward and down to a butt in front of the hip, one haft, one head, one butt",
    "WALK": "two hands on the haft, guard carried lower than the attack rows, head up and forward",
    "RUN": "two hands on the haft, guard carried lower than the attack rows, head up and forward, "
           "edge clear of the body",
    "ATTACK_1": "two-handed guard: lead hand under the head, rear hand further along the same haft line "
                "toward the butt, hands about a forearm apart, head above shoulder height, edge forward",
    "ATTACK_2": "two-handed guard: lead hand under the head, rear hand further along the same haft line "
                "toward the butt, hands about a forearm apart, head above shoulder height, edge forward",
    "SPECIAL_ATTACK": "two-handed guard: lead hand under the head, rear hand further along the same haft "
                      "line toward the butt, hands about a forearm apart, head above shoulder height, "
                      "edge forward",
}
# A family's own stance words, where its stance is not the axe group's. The numbers live in
# NERO/manifests/stance_manifest.json; these are the plain words that carry the pose, because the lane
# reads a sentence and the numbers only confirm it.
GUARD_CTX_FAM = {
    "war_hammer": {
        "IDLE": "head resting low in front: both hands on the haft at waist height, the haft running "
                "down and forward from the hands, the block head near the ground in front of the lead "
                "foot, head level, one haft, one head",
    },
}
GUARD_GRIP_ONE = ("one hand closed on the haft under the head, haft behind the fingers and in front of "
                  "the palm, every finger curled over the front, thumb on the near side, the other hand free")

# ---------------------------------------------------------------- shared blocks
STUDIO = """Effects in a character frame: a frame may carry a thin trail along the blade's own path and nothing else.
Detached fragments, sprays, bursts and impact clouds belong to the effects sheet, never to a character frame.
This is a standard, not a per-frame judgement: the same rule holds for every family.
Background: a completely plain pure white studio background (#FFFFFF), no gradient, no
floor, no horizon, no cast shadow, no vignette, no grid, no text, no labels, no watermark, no
border. The subject is lit so its edges stay clean against white, ready for a straight alpha key:
no green screen and no dark backdrop, because green turns the black plate black-on-black and a
dark key eats the shadowed face and the torso."""

IDENTITY = """Character identity, fixed by the approved reference: spiky black hair with a violet edge,
black plate armour with thin gold fracture lines, red rim light on the near side, violet rim light
on the far side, torn skirt, spiked pauldrons and shins, and a head held in shadow with no readable
facial features. Never invent a face, a glow inside the chest, or a flame where the reference has
none. The reference image is the authority for construction, not this description.
Hands are black plated gauntlets with gold fracture lines, fingers segmented in plate, no bare skin
anywhere: the figure is fully armoured and a bare hand breaks identity on every frame.
The head is bare: no hood, no helm, no horn, no visor, no mask. The face stays in shadow under the
fringe with no readable features. A helm, a horn or a lit face is identity drift, not a detail."""

CANVAS = """Canvas: 1024x1024, the subject fully inside it with generous margin, nothing touching the
edge, one subject only, nothing from another pose or another variant anywhere in the image."""

def write(rel, text):
    p = os.path.join(PROMPTS, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(textwrap.dedent(text).strip() + "\n")
    return p

def slot_info(slot_id):
    for s in D.SLOTS:
        if s[0] == slot_id:
            return s
    return (slot_id, "body", "optional", slot_id)

def tier_language(fam):
    out = []
    for t in (1, 2, 3):
        info = fam["tiers"][t]
        out.append(f"  tier {t}: {info['summary']} | fracture lines: {info['gold_fracture']} | energy: {info['energy']}")
    return "\n".join(out)

# ---------------------------------------------------------------- 1. armor components
ARMOR_SLOTS = [s[0] for s in D.SLOTS]  # all 28 slots: 28 x 5 sets = 140 prompts
counts = {}

n = 0
for fam in D.ARMOR:
    for slot in ARMOR_SLOTS:
        sid, bone, role, desc = slot_info(slot)
        shared = role == "identity" or slot == "body"
        lead = ("This slot is a shared base layer, not a piece the set adds: it is provided here so every "
                "slot in the rig has a prompt, and the set itself must leave it visible rather than cover it."
                if shared else
                "One isolated armor piece, drawn on its own.")
        text = f"""NERO armor component: {fam['name']} / {slot}

{lead} {desc}. Bone it mounts on: {bone}. Role in the set: {role}.

{IDENTITY}

Family silhouette identity for {fam['name']}: {fam['design']}

Tier escalation for this set, applied to this component only:
{tier_language(fam)}

This component must composite into the existing {fam['name']} showcase master without a relight:
same shared character scale (figure height 900 px on a 1024 frame, feet on the ground line at
y=968), same camera, same light direction from the upper front, same rim lights, same material
response. Draw the piece in the same 2D side-on-to-three-quarter presentation the showcase uses,
facing right, so it drops onto the master with no rotation.

{STUDIO}

{CANVAS}

Edges must be transparent-ready: no white fringe baked into the silhouette, no soft glow bleeding
past the plate edge, and the joint areas left clean so a neighbouring component can overlap by at
least 24 px without a seam."""
        write(f"armor_components/{fam['id']}/{slot}.txt", text)
        n += 1
counts["armor_components"] = n

# ---------------------------------------------------------------- 2. form previews
n = 0
for form in D.FORMS:
    text = f"""NERO form preview and breakdown: {form['name']} ({form['id']})

Full-body, front-facing assembled showcase pose of NERO in the {form['name']}, looking toward the
viewer, the whole figure and the weapon visible, feet on the ground line. This is a selection and
inventory screen pose, not a gameplay frame.

Progression for this form: {form['progression']}
Energy: {form['energy']}
Silhouette delta against the base form: {form['silhouette_delta']}
Reference anchor: {form['reference_anchor']}
Identity checks that must hold: {", ".join(form['identity_checks'])}

Second image in the same request: a breakdown sheet of the same form, showing the layers separated
and labelled by position only (no text in the image): base body, head in shadow, hair mass, chest
plate, pauldrons, arms, waist wrap, skirt, legs, shins, and the weapon held clear of the hand. The
breakdown exists to prove the layers are modular, so no layer may be fused into another.

{IDENTITY}

{STUDIO}

{CANVAS}"""
    write(f"forms/{form['id']}.txt", text)
    n += 1
counts["forms"] = n

# ---------------------------------------------------------------- 3. weapon showcase poses
n = 0
# SHADOW BLADE and TWIN FANGS belong to the other weapons lane; their showcase prompts are theirs
for fam in [f for f in D.WEAPONS if f["id"] not in ("shadow_blade", "twin_fangs")]:
    for tier in (1, 2, 3):
        text = f"""NERO weapon showcase pose: {fam['name']} tier {tier}

Front-facing, full-body showcase pose of NERO holding the {fam['name']} at tier {tier}, looking
toward the viewer, the whole weapon visible from butt to tip, both hands where the family's grip
requires ({fam['hands']}-handed, grip: {fam['grip']}). This is a shop and upgrade screen pose.

Weapon construction: {fam['construction']}
Reach, mass and balance: {fam['reach_px']} px reach, {fam['mass']} mass, {fam['balance']}.
Tier {tier} finish follows the family's tier escalation; the construction must not change between
tiers, only material, finish and restrained effect.

The weapon is a separate layer parented to the grip: it is never fused into the hand, and the hand
must be visibly closed on the grip.

{IDENTITY}

{STUDIO}

{CANVAS}"""
        write(f"weapon_showcase/{fam['id']}_t{tier}.txt", text)
        n += 1
counts["weapon_showcase"] = n

# ---------------------------------------------------------------- 4. effect layers
n = 0
for fam in D.WEAPONS:
    for fx in fam["effects"]:
        name = fx[len(fam["id"]) + 1:] if fx.startswith(fam["id"] + "_") else fx
        if "block" in name:
            kind, z, blend, frames, anchor, how = ("guard", 91, "normal", 4, "grip_near",
                "a small braced flare where the shaft or head takes the hit, hugging the guard line")
        elif "burst" in name:
            kind, z, blend, frames, anchor, how = ("burst", 94, "additive", 10, "weapon_tip",
                "the special attack's discharge: a compact burst at the striking end, brightest at the tip and fading outward")
        elif "impact" in name or "shockwave" in name:
            kind, z, blend, frames, anchor, how = ("impact", 93, "additive", 5, "weapon_tip",
                "a contact flash and a short radial shockwave at the point of impact, with the ground ring kept low and flat")
        elif "charge" in name:
            kind, z, blend, frames, anchor, how = ("charge", 90, "additive", 6, "weapon_mid",
                "energy gathering along the shaft or haft, running toward the striking end, thin and directional")
        else:
            kind, z, blend, frames, anchor, how = ("trail", 92, "additive", 8, "weapon_mid",
                "a motion trail following the weapon's own arc, tight to the blade or head so the weapon silhouette stays readable")
        text = f"""NERO effect layer: {fx}

A single effect layer, drawn on its own with nothing else in the image: {how}.

Layer contract, fixed by weapon_manifest.json: kind {kind}, anchored to {anchor}, drawn at z {z},
{blend} blend, {frames} frames, 1024x1024 canvas. The layer composites OVER the weapon and must
never replace or hide the weapon geometry: keep the area where the shaft, haft or blade sits clear
enough that the weapon still reads, and put the brightness beside it rather than on top of it.

Weapon it belongs to: {fam['name']}, {fam['construction']}

{STUDIO}

{CANVAS}

Colour follows the family: {'violet and cold white' if fam['id'] in ('void_spear', 'void_sovereign') else 'red and ember orange'} with no green anywhere in the effect."""
        write(f"effects/{fx}.txt", text)
        n += 1
counts["effects"] = n

# ---------------------------------------------------------------- 5. frame prompts
FAMILIES = ["doom_axe", "shadow_blade", "twin_fangs", "war_hammer", "war_claws", "twinblade"]
# Weapon glow colour per family. nero_data carries no colour field yet, so the mapping lives here,
# beside the effect-colour rule below, until it moves into the data module.
GLOW = {
    "doom_axe": "red and ember orange",
    "war_hammer": "red and ember orange",
    "war_claws": "red and ember orange",
    "twinblade": "red and ember orange",
}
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
    "VICTORY": ["settle", "lift", "turn the weapon", "display", "hold", "final hold"],
}

n = 0
for fam_id in FAMILIES:
    fam = next(f for f in D.WEAPONS if f["id"] == fam_id)
    choreo = D.full_choreography(fam)
    for anim, frames in [(a[0], a[1]) for a in D.ANIMATIONS]:
        phases = PHASES.get(anim, [f"pose {i + 1}" for i in range(frames)])
        for i in range(frames):
            phase = phases[i] if i < len(phases) else f"pose {i + 1}"
            spec = limb_spec.frame_spec(anim, frames, fam_id, i)
            limb = limb_spec.limb_line(spec, i, frames, family=fam_id, anim=anim)
            profiled = limb_spec.has_stance(fam_id)
            own = GUARD_CTX_FAM.get(fam_id, {}).get(anim)
            ctx = ((own or GUARD_CTX.get(anim, choreo.get(anim, ''))) if profiled
                   else choreo.get(anim, ''))
            if profiled and spec["hands"] == 1:
                grip = GUARD_GRIP_ONE
            elif fam["grip"].startswith("no handle"):
                grip = fam["grip"]
            else:
                grip = f"{fam['hands']}-handed, {fam['grip']}"
            text = f"""NERO gameplay frame, one pose only: {fam['name']} {anim}, frame {i + 1} of {frames}
Limb spec {limb_spec.fingerprint(fam_id)} (NERO/tools/limb_spec.py). A prompt whose hash is not the current
spec is stale: rebuild it rather than drawing from it.

A single 2D fighting-game sprite frame. One figure, one pose, no sheet layout, no strip, no second
pose anywhere in the image, no border or frame lines. Strict 2D side view, character facing RIGHT,
full body from head to feet.

Animation context for {anim}: {ctx}

POSE: {phase}.
{limb}
THE POSE COMES FROM THE LIMB SPEC NUMBERS, NOT FROM A MOOD WORD. If the generated body does not
match the shoulder, elbow, wrist, hip, knee, foot and weapon head values above, the frame is wrong
even if it looks good. Every frame in this row carries different numbers, so a row generated from
these prompts animates instead of repeating one pose.

Weapon: the {fam['name']}, {fam['construction']}. Grip: {grip}.
The weapon's own glow is {GLOW[fam_id]}; it is the family's colour and never the same colour as the
far-side rim light.
The weapon stays gripped in the hands in this frame: it never detaches, never floats free, never
lies on the ground, is never left standing beside him, and there is only one weapon in the image.
Reach is {fam['reach_px']} px, mass {fam['mass']}, balance {fam['balance']}; the pose must show that
weight and leverage, not a generic sword swing.

{IDENTITY}

Framing: figure height 900 px on the 1024 canvas, feet on the ground line at y=968, centred on
x=512, the whole weapon inside the frame with margin.

{STUDIO}

{CANVAS}"""
            write(f"frames/{fam_id}/{anim}_f{i + 1:02d}.txt", text)
            n += 1
counts["frames"] = n

index = f"""# NERO generation prompts

Every prompt still owed by the library, as files ready to feed straight to the image model. Nothing
here is art; `tools/build_prompts.py` writes all of it from `nero_data.py` and the manifests, so the
prompts cannot drift from the contracts they serve.

- `armor_components/<family>/<slot>.txt` - 28 slots per set, 5 sets, 140 files. One isolated piece per
  prompt, scaled and lit to composite into that set's showcase master without a relight.
- `forms/<form>.txt` - the 5 form previews, each asking for the assembled pose and the layer breakdown.
- `weapon_showcase/<family>_t<tier>.txt` - front-facing showcase pose per tier, 6 families, 18 files.
  SHADOW BLADE and TWIN FANGS are the other weapons lane's, so they are not written here.
- `effects/<effect>.txt` - 46 effect layers, each carrying its anchor, z-order, blend and frame count
  from `weapon_manifest.json`, drawn to composite over the weapon without hiding it.
- `frames/<family>/<ANIMATION>_f<NN>.txt` - one prompt per frame, 80 per family, for the four families
  with no art yet: Doom Axe, War Hammer, War Claws, Twinblade. 320 files.
- `compact/frames/<family>/<ANIMATION>_f<NN>.txt` - the same 320 frames under the 1,550-character limit,
  for an image surface whose composer cannot take the full prompt. Built from the full prompt files by
  `tools/build_prompts_compact.py`, which parses each frame's LIMB SPEC line instead of recomputing it,
  so the two cannot disagree; `tools/check_prompt_numbers.py` fails if one does.

Two rules are baked into every file because both cost a day to rediscover:

1. Plain pure white studio background. Never green, never dark: green turns the black plate black on
   black, and a dark key eats the shadowed face and torso.
2. One pose per generation for any wide-motion row. Rows that crowd produce overlapping neighbours and
   the split drags a second pair of legs into a frame, so wide-motion animation is written as single
   poses for `build_anim_sheets.py` to compose.
3. Every frame carries a LIMB SPEC line of numbers: shoulder raise, elbow flexion, wrist height above
   the ground line, hip and knee flexion, head pitch, front and back foot positions either side of the
   centre line, which foot carries the weight, and the weapon head position plus its travel in px from
   the previous frame. The numbers come from an arc profile per animation in `tools/limb_spec.py`, so
   every frame of every row carries different values. Mood-only frame text returns near-identical
   frames, which is a row that passes every static check and does not animate.
"""
write("README.md", index)
print(json.dumps(counts, indent=1))
print("total prompt files:", sum(counts.values()))

# ---------------------------------------------------------------- last: refuse to finish stale
import check_prompt_numbers
_res = check_prompt_numbers.check_all()
try:
    _checked, _bad, _skipped = _res
except (TypeError, ValueError):
    raise SystemExit("BUILD FAILED: check_prompt_numbers.check_all() no longer returns "
                     "(checked, mismatches, skipped); got %r. The value check did not run, so the build "
                     "cannot claim the prompts match their spec." % (type(_res).__name__,))
if _skipped:
    print(f"BUILD FAILED: {len(_skipped)} frame prompts could not be checked at all")
    for row in _skipped[:20]:
        print("  ", row)
    raise SystemExit(1)
if _bad:
    print(f"BUILD FAILED: {len(_bad)} frame prompt values disagree with limb_spec")
    for row in _bad[:20]:
        print("  ", row[0], row[1], row[2], "file", row[3], "spec", row[4])
    raise SystemExit(1)
print(f"value check: {_checked} frame prompts match their family's limb_spec stamp")
