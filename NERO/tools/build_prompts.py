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
import weapon_model as WM
import character_model as CM
import prompt_stamp as S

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
EFFECTS_LINE = """Effects in a character frame: a frame may carry a thin trail along the blade's own path and nothing else.
Detached fragments, sprays, bursts and impact clouds belong to the effects sheet, never to a character frame.
This is a standard, not a per-frame judgement: the same rule holds for every family.
"""

BACKGROUND = """Background: a completely plain pure white studio background (#FFFFFF), no gradient, no
floor, no horizon, no cast shadow, no vignette, no grid, no text, no labels, no watermark, no
border. The subject is lit so its edges stay clean against white, ready for a straight alpha key:
no green screen and no dark backdrop, because green turns the black plate black-on-black and a
dark key eats the shadowed face and the torso."""

# A form preview has no frame and no weapon on it, so it carries the background and not the frame-effects
# sentence: the effects rule is about a weapon's blade and would be a rule about nothing here.
STUDIO = EFFECTS_LINE + BACKGROUND
FORM_STUDIO = BACKGROUND

IDENTITY = CM.identity_paragraph()
BUILD = CM.build_paragraph()
CHARACTER_LOCK = CM.lock_paragraph()

# The form previews draw NERO alone: the character sheet is the person, and each family's weapon arrives with
# its own showcase. So they read the person-only identity text and a canvas that does not promise a weapon.
IDENTITY_PERSON = CM.identity_paragraph(weapon=False)
CHARACTER_LOCK_PERSON = CM.lock_paragraph(weapon=False)

CANVAS = WM.canvas_clause(cell=limb_spec.CELL_SHOWCASE)
FORM_CANVAS = WM.canvas_clause(weapon=False, second_image=True, cell=limb_spec.CELL_SHOWCASE)

# A COMPONENT IS NOT A FIGURE, and the figure sentence was the wrong sentence for one. It asks for the whole
# character from the crown to the soles of both feet, which a component does not contain, and asking for it is
# what pulls a component draw back toward a full body: every one of the 140 component prompts in the tree asked
# for an isolated piece and then, four paragraphs later, for a whole figure. What a component carries is the
# piece worn on the part of the body it covers, that part cut where the piece ends, so the piece reads as armour
# on a limb and never as an object on a stand. The draw is not asked for at rig size either: the fit brings it
# down to the rig's own bone length, and a large draw loses nothing when it is scaled, so the proportions are
# what this sentence has to hold and the size in the frame is not.
CANVAS_COMPONENT = (
    "Canvas: 1024x1024. The piece is drawn worn on the part of the body it covers, and that part is cut cleanly "
    "where the piece ends: nothing of the figure above or below the cut, no head, no torso, no other limb, and at "
    "each cut the body's own dark wrapped under-layer shows as a flat face filling the opening - near-black and "
    "matte, never pale, never a lit disc and never a bare bone end - so the armour reads as worn and never as an "
    "empty shell. Draw the piece as large as the frame holds while keeping clear white space on "
    "every side, because the fit brings it down to the rig's bone length and a draw clipped at an edge has lost "
    "pixels no fit can restore. One piece only, nothing from another slot, another tier or another variant "
    "anywhere in the image."
)

# THE READING EDGE. Judged at the size the asset ships at - 171 px tall on screen - the pieces that read were the
# ones carrying a single bright specular ridge down the middle of a dark plate, and the pieces that failed all put
# their brightest mark at a seam: a pale band at the top of a boot shaft, a bright line across the top of a shin, a
# band across the throat. Same failure in three places, and none of them visible at full resolution. So the rule is
# a prompt line rather than a redraw of the pieces that happen to show it: a bright edge on the lit side, running
# down the piece's own form, and the brightest mark never on a seam, a cuff, a rim or a cut.
READ_EDGE = (
    "READING EDGE: this piece is seen at 171 px tall on screen, so it has to read as armour at that size and not "
    "only at full resolution. SEPARATE FROM THE BODYSUIT IN VALUE FIRST: the suit underneath is near-black and so is "
    "the plate, and a piece that is the same darkness as the body under it is texture, not armour, at any resolution. "
    "A viewer has to be able to tell an armoured figure from an unarmoured one at that size. Do it either way round: a "
    "plate clearly lighter than the suit, or a silhouette that stands off the limb so the dark plate is read against "
    "the ground rather than against the body. Then give it one bright reading edge on the side the light comes from, "
    "running down the "
    "middle of the piece's own form, and let that edge carry the form's curve. The brightest mark on the piece must "
    "never sit on a seam, a cuff, a strap, a cut edge or the top rim: a bright horizontal line at a cuff or a rim "
    "reads as cloth - a sock, a rolled boot top, a choker - whatever the piece is drawn as. Boots and shins are "
    "where this goes wrong most often, and their brightest mark belongs on the front of the shaft, not on the band "
    "at the top of it."
)

# The rig knows both ends of each limb segment, so the prompt can say how long the piece is on the character
# instead of leaving its proportions to the eye. Read from the rig manifest here rather than copied into a
# sentence: a number written into prose in two places is two authorities for one fact.
_RIG = json.load(open(os.path.join(N, "manifests", "rig_manifest.json")))
_PIVOT = {b["id"]: (b["pivot"]["x"], b["pivot"]["y"]) for b in _RIG["bones"]}
_END = {b["id"]: b.get("notes", "").split(";")[0].replace("near ", "").replace("far ", "")
        for b in _RIG["bones"]}
_CHILD = {}
for _b in _RIG["bones"]:
    if _b.get("parent"):
        _CHILD.setdefault(_b["parent"], _b["id"])

SLOT_BONE = {
    "upper_arm_near": "upper_arm_near", "upper_arm_far": "upper_arm_far",
    "forearm_guard_near": "forearm_near", "forearm_guard_far": "forearm_far",
    "thigh_near": "thigh_near", "thigh_far": "thigh_far",
    "shin_near": "shin_near", "shin_far": "shin_far",
}


def component_span(slot):
    """The piece's length on the character, from the rig's own pivots, or an empty string where the rig gives the
    piece no second end."""
    bone = SLOT_BONE.get(slot)
    child = _CHILD.get(bone) if bone else None
    if not child or bone not in _PIVOT or child not in _PIVOT:
        return ""
    (x0, y0), (x1, y1) = _PIVOT[bone], _PIVOT[child]
    length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    return ("On the rig this piece runs from %s to %s, %.0f px on the %d px figure: the drawing's proportions "
            "have to match that, at whatever size it is drawn." %
            (_END.get(bone, bone), _END.get(child, child), length, _RIG["scale"]["character_height_px"]))

# The files every prompt written here is generated from. A prompt that cannot name the text it came from leaves the
# lane holding it unable to tell a current copy from a stale one, which is how 640 frame prompts went stale tonight.
STAMP_SOURCES = ["nero_data.py", "weapon_model.py", "character_model.py"]


def stamp_sources():
    return [(os.path.splitext(f)[0], "NERO/tools/" + f, S.source_hash(os.path.join(HERE, f)))
            for f in STAMP_SOURCES]


# Two files this builder writes are records rather than prompts and carry no stamp block: the side form is the sheet
# that was sent (editing a record to match a later rule is how a history stops being evidence), and the README is a
# document, not something a lane feeds to the model.
NO_STAMP = {"forms/base_side.txt", "README.md"}


def write(rel, text):
    """The prompt file holds the prompt and nothing else. Its provenance goes beside it.

    The header used to live inside this file, so a lane that did the obvious thing - open the prompt, feed it to the
    model - sent the stamp line along with the drawing instructions. The stamp is now in <name>.stamp.json, which is
    where a person reads it and where the header check looks for it.
    """
    body = textwrap.dedent(text).strip()
    p = os.path.join(PROMPTS, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(body + "\n")
    if rel not in NO_STAMP:
        S.write_sidecar(p, body, stamp_sources(), prompt_rel="NERO/prompts/" + rel)
    return p

def slot_info(slot_id):
    for s in D.SLOTS:
        if s[0] == slot_id:
            return s
    return (slot_id, "body", "optional", slot_id)

# WEIGHT, said out loud, because a tier ladder has nowhere to go if the bottom rung is already heavy. The first
# component drawn from these prompts came back with a tier-1 bracer as heavy as a tier-3 one, and main's ruling is
# that it is a prompt line rather than a redraw: tier 1 is the plainest of the three sets, so the other two have to
# have room above it. The weight is construction and cloth, never a bigger body, which is the same rule the armour
# ladder is judged on.
TIER_WEIGHT = {
    1: "Weight: tier 1 is the lightest of the three on the body. One layer over the cloth, thin plate plainly cut, "
       "no second band of plate anywhere, and the limb underneath still reads through the armour's shape. If this "
       "piece would pass as tier 2 of the same set, it is drawn too heavy.",
    2: "Weight: tier 2 adds to tier 1 - a second layer, strapping, a raised plate - and it must read heavier than "
       "tier 1 of the same piece without the body growing. What it adds is construction, never a bigger limb.",
    3: "Weight: tier 3 is the heaviest of the three and it is heaviest by construction and cloth, never by a bigger "
       "body: the limb keeps its build and its length, and the mass arrives as layered plate, articulation and "
       "cloth, exactly as the set's own growth rule says.",
}

# ---------------------------------------------------------------- 1. armor components
ARMOR_SLOTS = [s[0] for s in D.SLOTS]

# Which slots a piece fills at which tier, from nero_data, so the count of prompts is derived rather than asserted.
_absorbed = {}
for _slot, _tiers in D.CUIRASS_ABSORBS.items():
    for _tier, _covers in _tiers.items():
        _absorbed.setdefault(_tier, set()).update(_covers)
counts = {}

# ONE PROMPT PER SLOT PER TIER, not one per slot. The 140 files that stood here listed all three tiers under
# "tier escalation for this set" and then asked for one draw, so a lane drawing from one of them could not know
# which tier it was drawing and the model had three to mix. The armour showcase sprites are drawn one tier at a
# time; the components are prompted the same way, and a component prompt that does not name its tier is not a
# prompt a lane can draw from.
n = 0
for fam in D.ARMOR:
    for slot in ARMOR_SLOTS:
        sid, bone, role, desc = slot_info(slot)
        shared = role == "identity" or slot == "body"
        lead = ("This slot is a shared base layer, not a piece the set adds: it is provided here so every "
                "slot in the rig has a prompt, and the set itself must leave it visible rather than cover it."
                if shared else
                "One isolated armor piece, drawn on its own.")
        _span = component_span(slot)
        span = ("\n\n" + _span) if _span else ""
        for tier in (1, 2, 3):
            # A slot another piece fills at this tier is not prompted here. The cuirass is one worn object at tier 1
            # and it fills the chest plate, the collar, the near pauldron and the scarf; prompting those four anyway
            # would put four draws on the tree for pieces the tier-1 object already is.
            if slot in _absorbed.get(tier, ()):
                continue
            info = fam["tiers"][tier]
            absorb = ""
            if slot in D.CUIRASS_ABSORBS:
                covered = D.CUIRASS_ABSORBS[slot].get(tier)
                if covered:
                    absorb = ("\n\nTHIS ONE PIECE FILLS FOUR SLOTS AT TIER %d: %s. It is drawn as a single worn "
                              "object and judged as one piece on the body at 171 px, never as four. Those slots are "
                              "not drawn separately at this tier; they separate again at the tiers above."
                              % (tier, ", ".join(covered).replace("_", " ")))
            text = f"""NERO armor component: {fam['name']} / {slot} / tier {tier}

{lead} {desc}. Bone it mounts on: {bone}. Role in the set: {role}.{absorb}

THIS DRAW IS TIER {tier} OF THIS SET AND ONLY TIER {tier}: {info['summary']} | fracture lines: {info['fracture']} | energy: {info['energy']}
Tiers 1, 2 and 3 of this piece are three separate drawings. This one carries tier {tier}'s construction,
tier {tier}'s fracture and tier {tier}'s light, and nothing that belongs to another tier: a draw that mixes two
tiers is not a tier. Where the identity text below names something this tier's line says is not there yet - the
gold fracture web is the case, because the identity is the character's plate and the tier decides how much of it
has cracked - the tier wins on this piece.

Draw this slot and no other. The pieces either side of this one are their own prompts: a hand below the wrist is
the glove slot, a shoulder above the elbow is the pauldron slot, and neither is drawn here even where the body's
shape would pull the drawing on.

{TIER_WEIGHT[tier]}

{READ_EDGE}

{IDENTITY}

Family silhouette identity for {fam['name']}: {fam['design']}

This component must composite into the existing {fam['name']} showcase master without a relight:
same shared character scale (figure height 900 px on a 1024 frame, the soles of both feet at
y=968), same camera, same light direction from the upper front, same rim lights, same material
response.

DRAW THE PIECE IN THE GAMEPLAY SIDE VIEW, the same view as the rig it is placed on: the body seen
from the side, facing right, the near arm and the near leg toward the viewer and the far side behind
them. That is the view the components ship in and the view the fit places into. The showcase's
side-on-to-three-quarter presentation belongs to the showcase sheet alone: a component drawn in it
arrives turned away from the rig, and the fit can only correct a piece whose own long axis is already
within 45 degrees of its bone. So the piece is drawn at the angle its limb actually holds on the rig,
in silhouette as it reads from the side, and not straightened or turned to show more of its face.

The fit brings the piece down to the rig's bone length, so the draw does not have to arrive at the
right size. Its view, its proportions and its light do have to arrive right.

{STUDIO}

{CANVAS_COMPONENT}{span}

Edges must be transparent-ready: no white fringe baked into the silhouette, no soft glow bleeding
past the plate edge, and the joint areas left clean so a neighbouring component can overlap by at
least 24 px without a seam."""
            write(f"armor_components/{fam['id']}/{slot}_t{tier}.txt", text)
            n += 1
counts["armor_components"] = n

# ---------------------------------------------------------------- 2. form previews
n = 0
for form in D.FORMS:
    # The hand is a parameter, not a rewrite. A form sheet with a weapon in it hides the body the sheet exists to
    # show, and the base form was drawn holding the shadow_blade across its own legs. A form that wants a weapon
    # names the family here; the base form names none and says so in words.
    breakdown_hand = ", and the weapon held clear of the hand" if form.get("hand") else ""
    if form.get("hand"):
        hand_sentence = (" In his hands he holds the %s, held clear of the body so that no part of it crosses the "
                         "torso, the legs or the face." % form["hand"])
    else:
        hand_sentence = (" Both hands are empty and plated: this sheet is the character and the armour, and each "
                         "family's weapon arrives with its own showcase.")
    text = f"""NERO form preview: {form['name']} ({form['id']})

Full-body, front-facing assembled showcase pose of NERO in the {form['name']}, looking toward the
viewer, the whole figure visible, standing with both soles level at the bottom of the frame and the
weight even: he stands on nothing, so there is no floor, no horizon, no line at the soles and no shadow
under the feet, and the figure floats on the white with air below the boots.{hand_sentence} This is a
selection and inventory screen pose, not a gameplay frame.

Progression for this form: {form['progression']}
Energy: {form['energy']}
Silhouette delta against the base form: {form['silhouette_delta']}
Reference anchor: {form['reference_anchor']}
Identity checks that must hold: {", ".join(form['identity_checks'])}

The layers are arranged in a fixed order, recorded in the manifest and not written on the image: base body, head in
shadow, hair mass, chest plate, pauldrons, arms, gauntlets, waist wrap, skirt, legs, shins, boots{breakdown_hand}.
Nothing on the image carries a word: no caption, no number, no callout. A layer fused into another is not modular, and
the order is what says so - in the manifest, where a machine reads it, not on the picture, where it only distracts.

{IDENTITY_PERSON}
{BUILD}

{CHARACTER_LOCK_PERSON}

{FORM_STUDIO}

{FORM_CANVAS}"""
    write(f"forms/{form['id']}.txt", text)
    n += 1
counts["forms"] = n


# ---------------------------------------------------------------- 2b. the profile production sheet
# The side form is a production piece, not a presentation one: the rig can only move pixels that exist, so
# every clause below asks for a piece to be drawn as its own shape with air around it. Each one is a failure
# the cut-out rig test produced on the front sheet, recorded where it is prevented rather than after a draw.
SIDE_POSE = """Full-body profile of NERO in the Base Form, standing in profile and facing the right of the
image, the weight on the back leg and the front foot forward, both feet flat and level with each other, the
legs apart and both legs drawn in full from hip to foot with both shins visible and separated, the far arm
and the far leg drawn complete and offset far enough from the body to be seen rather than hidden behind it,
the near arm hanging clear of the torso and not crossing it. He stands on nothing, so there is no floor, no
horizon, no line at the soles and no shadow under the feet, and the figure floats on the white with air
below the boots."""

SIDE_RIG = """Drawn for a cut-out rig, not for presentation. Each of these is a requirement, not a preference:
- both legs complete and separated, both shins visible, feet flat, legs apart: at knee height and again at
  90 percent of the figure's height the near leg and the far leg are separated by at least 5 percent of the
  figure's height of clear white between their outlines, measured as separate ink runs across the figure at
  those two heights and not at the hips, so a planted foot can bend at the knee as the pelvis moves and a
  second shin exists all the way down;
- the far leg offset toward the back of the image with its own complete outline clear of the near leg, so a
  second shin exists to rotate rather than being hidden behind the first;
- the arms the same way, because an arm can close up against the body exactly as the legs did: the near arm
  hangs with at least 5 percent of the figure's height of clear white between its outline and the torso at
  waist height, and the far arm is offset far enough that its own outline is visible clear of the near arm,
  since a limb welded to the body gives the rig nothing to rotate;
- the hair reads as spikes in silhouette from every angle and in every view, profile included and the crown
  included, a spiked mass with a violet underlayer along the fringe and the outer spikes and never a smooth
  cap, a helmet shape or a rounded dome;
- and the hair also hangs as three or four separate tufts, each with its own complete outline and a gap
  between the hair and the shoulder, never one welded mass, so the spiked crown and the separate tufts are
  both drawn rather than one traded for the other;
- the skirt as separate free strips, each hanging free with air between them and never painted onto the
  thighs, and the wrap and the strips are the same near-black as the plate and never grey: where a strip
  leaves the waist wrap its edge is a lit edge on a black strip, not a pale band, and if a pale edge and a
  black strip cannot both be drawn then the strip is black and the outline does the work;
- armour as overlapping segments, each with its own complete outline: thigh plate over knee plate, boot over
  shin, upper arm plate over forearm plate;
- no gold fracture line crosses an elbow, a knee, a hip or an ankle;
- the near pauldron sits on the shoulder and does not swallow the upper arm: the upper arm stays visible
  below it and its outline stays readable."""

SIDE_LIGHT = """Lighting: flat, soft and even across the whole figure. No baked rim light on any edge, no glowing
edge highlight, no hard key from one side, no cast shadow from one piece onto another. The red and violet rim
is composited in code after the cut-out, which is the only way it stays on the correct edge when a limb turns,
so this sheet is drawn without it and a presentation copy carries the rim instead. Plain white background,
clean closed outlines, generous margin: no part of the figure touches or crosses an edge."""

n = 0
for form in D.FORMS:
    if not form.get("side_variant"):
        continue
    text = f"""NERO production form sheet, profile: {form['name']} ({form['id']}) side view

{SIDE_POSE} Both hands are empty and plated: this sheet is the character and the armour, and each family's
weapon arrives with its own showcase. This is the second form of the same character, a profile variant of the
front sheet and not a different character: the identity block, the colours, the gold fracture web, the
pauldron handedness and the build are the front sheet's, and only the view changes.

{SIDE_RIG}

{SIDE_LIGHT}

Progression for this form: {form['progression'].replace("red near-side rim light, violet far-side rim light", "no rim light on this sheet, because the rim is composited later in code")}
Energy: none on this sheet: it carries no rim and no energy effect, by design.
Silhouette delta against the base form: {form['silhouette_delta']}
Reference anchor: {form['reference_anchor']}
Identity checks that must hold: {", ".join(form['identity_checks'])}

The layers are arranged in a fixed order, recorded in the manifest and not written on the image: base body, head in
shadow, hair mass split into its tufts, chest plate, pauldrons, upper arms, forearms, gauntlets, waist wrap, skirt
strips, thighs, shins, boots. Nothing on the image carries a word: no caption, no number, no callout. A layer fused
into another is not modular, and the order is what says so - in the manifest, where a machine reads it, not on the
picture, where it only distracts.

{CM.identity_paragraph(weapon=False, view="side", rim=False)}
{CM.build_paragraph()}

{CM.lock_paragraph(weapon=False, view="side", rim=False)}

{FORM_STUDIO}

{FORM_CANVAS}"""
    write(f"forms/{form['id']}_side.txt", text)
    n += 1
counts["forms_side"] = n

# ---------------------------------------------------------------- 3. weapon showcase poses
n = 0
# SHADOW BLADE and TWIN FANGS belong to the other weapons lane; their showcase prompts are theirs
for fam in [f for f in D.WEAPONS if f["id"] not in ("shadow_blade", "twin_fangs")]:
    for tier in (1, 2, 3):
        grip_cap = WM.grip_sentence(fam['id'])
        grip_cap = grip_cap[0].upper() + grip_cap[1:]
        text = f"""NERO weapon showcase pose: {fam['name']} tier {tier}

Front-facing, full-body showcase pose of NERO holding the {fam['name']} at tier {tier}, looking
toward the viewer. {limb_spec.size_and_showcase_framing(fam['id'])}{(' ' + WM.frame_note(fam['id'])) if WM.frame_note(fam['id']) else ''} {WM.handedness_clause(fam['id'])}
{grip_cap} This is a shop and upgrade screen pose.

Weapon: the {fam['name']}, {WM.finish(fam['id'])}.
The weapon's own glow is {WM.glow(fam['id'])}; it is the family's colour and never the same colour
as the armour or the backdrop.
Reach, mass and balance: {fam['reach_px']} px reach, {fam['mass']} mass, {fam['balance']}.
Tier {tier} raises material, finish and restrained effect only; the construction must not change
between tiers.

{WM.stays_clause(fam['id'])}
The weapon is a separate object held in the hands, not fused into the body: the hands are closed on it,
the figure carries its weight, and it is never resting on a surface and never propped against him.

{WM.lock_paragraph(fam['id'])}

{IDENTITY}

{BUILD}

{CHARACTER_LOCK}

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

Weapon it belongs to: {fam['name']}, {WM.finish(fam['id'])}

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

# Frames are written by build_family_prompts.py for all eight families, from the weapon model.
# This section used to write a second, older-style set for six of them from a hard-coded GLOW map
# and a hands-and-grip line. Two writers for one prompt is the duplicate-authority defect, and the
# copy here was the stale one, so the loop is gone rather than made to agree with the other writer.
counts["frames"] = 0

index = f"""# NERO generation prompts

Every prompt still owed by the library, as files ready to feed straight to the image model. Nothing
here is art; `tools/build_prompts.py` writes all of it from `nero_data.py` and the manifests, so the
prompts cannot drift from the contracts they serve.

- `armor_components/<family>/<slot>.txt` - 28 slots per set, 5 sets, 140 files. One isolated piece per
  prompt, scaled and lit to composite into that set's showcase master without a relight.
- `forms/<form>.txt` - the 5 form previews, each asking for the assembled pose and naming the layer order that the
  manifest records. They do not ask for a second image: the image route returns one image per creation, so a sentence
  asking for two cannot be honoured as written and a draw made from it half-satisfies it without saying which half.
- `weapon_showcase/<family>_t<tier>.txt` - front-facing showcase pose per tier, 6 families, 18 files.
  SHADOW BLADE and TWIN FANGS are the other weapons lane's, so they are not written here.
- `effects/<effect>.txt` - 46 effect layers, each carrying its anchor, z-order, blend and frame count
  from `weapon_manifest.json`, drawn to composite over the weapon without hiding it.
- `frames/<family>/<ANIMATION>_f<NN>.txt` - one prompt per frame, 80 per family, for the four families
  with no art yet: Doom Axe, War Hammer, War Claws, Twinblade. 320 files.
- `compact/frames/<family>/<ANIMATION>_f<NN>.txt` - the same frames under the composer's 1,812-character
  limit, for an image surface that cannot take the full prompt. Built from the full prompt files by
  `tools/build_prompts_compact.py`, which parses each frame's LIMB SPEC line instead of recomputing it,
  so the two cannot disagree; `tools/check_prompt_numbers.py` fails if one does.

  Twinblade has no compact set, and that is a decision rather than an omission. A twinblade frame cannot
  be said inside 1,812 characters without dropping a count, a colour or a part name: the two-object spec
  and the weapon sentence together need about 240 more than the composer allows, so the builder refuses
  instead of trimming a property away, and the set was deleted rather than left as a copy of superseded
  prompts. It would get one if the composer's limit rose above roughly 2,070 characters, or if a frame's
  prompt were split across two sends; neither is worth the cost to serve one family of eight.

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

## Four things that will save you a day

**A count appears once, and everything else reads it.** `ARMOR_COMPONENTS` was a hand-written list beside
`SLOTS`, and after three slots came out it still named them while its length happened to land on the same number as
the slot count, so a manifest reported 25 component slots while the tree held a different 25. Nothing failed, because
the number looked right. It is derived from `SLOTS` now. If you find yourself writing the same fact down twice, one of
the two is going to be wrong and it will not be the one you are looking at.

**One slot change forces five builders.** `build_prompts.py`, `build_tier_prompts.py`,
`build_void_spear_redraw_prompts.py`, `build_manifests.py` and `build_docs.py` all read `nero_data.py`, so adding or
removing a slot makes every prompt and manifest built from it stale and the header check goes red on files you did not
touch. Run all five, then run a forced rebuild of all five and confirm it changes no file.

**A slot id and a rig bone can share a name.** Five do: `thigh_near`, `thigh_far`, `shin_near`, `shin_far`,
`upper_arm_near`. An edit aimed at one by pattern hits whichever comes first in `nero_data.py` - that is how a slot
removal once deleted a rig bone and failed nothing. Edit by line, then run:

```
python3 NERO/tools/slot_rig_guard.py --check     # fails if the bones moved or the collision set changed
python3 NERO/tools/slot_rig_guard.py --record    # re-record deliberately, in its own commit
```

A legitimate rig change is re-recorded with the new hash and the reason, in its own commit. A guard that fires on a
legitimate change is worse than no guard, because it teaches everyone to skip it.

**A cuirass is one object that fills five slots at tier 1.** `CUIRASS_ABSORBS` names what it covers and
`CUIRASS_ABSORB_REASONS` says why each one is in the list. Absorbed slots get no tier-1 prompt, and the piece is
judged as one piece on the body at 171 px. They separate again at tiers 2 and 3.

Every prompt carries its own provenance beside it rather than inside it, and the frames carry a different stamp on
purpose. A stamped
prompt names the sha256 of its body and the hash of each file it was generated from, so a holder can tell a
hand-edited file from a rebuilt one and a current prompt from a stale one; `tools/prompt_header_check.py`
checks all of them. The frames name the family's rendered weapon block rather than the weapon model file,
because that is the thing a frame actually consumes: a comment added to the model changes no frame, and
re-stamping 640 files for a comment teaches everyone to ignore the number. The stamped groups name the model
file, which does fire on a comment - that is the cheap side of the trade, and the other side is 640 frame
prompts quietly telling the model a clause that was changed hours earlier.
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
_vn = check_prompt_numbers.void_note()
if _vn:
    print(_vn)
