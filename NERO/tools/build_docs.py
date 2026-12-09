#!/usr/bin/env python3
"""Generate the NERO README and the component breakdown docs from nero_data."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
N = os.path.join(ROOT, "NERO")
sys.path.insert(0, HERE)
import nero_data as D

def wtxt(rel, text):
    p = os.path.join(N, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(text.rstrip() + "\n")

asset = json.load(open(os.path.join(N, "manifests/asset_manifest.json")))
counts = asset["counts"]

def readme():
    L = []
    a = L.append
    a("# NERO modular asset library")
    a("")
    a("Modular production assets for NERO, the SHADE VERSUS hero. Built to PROMPT 00 of the")
    a("production brief archived at `NERO/NERO_modular_asset_prompts.md` in the")
    a("`amlabs-003/shade-versus-prompts` repo, alongside the approved reference")
    a("`NERO_reference_approved.jpg`.")
    a("")
    a("The library is assembled at runtime from shared layers. There is one rig, one canvas and one")
    a("naming scheme, and no full character is redrawn per combination.")
    a("")
    a("## What is in here")
    a("")
    a("```")
    a("NERO/")
    a("  README.md                     this file")
    a("  reference/                    the approved reference library, with the family mapping")
    a("    README.md                   which reference image anchors which family, and what is authored")
    a("  manifests/                    the five manifests (generated, do not hand-edit)")
    a("    asset_manifest.json         every asset, its path, size, frame count and status")
    a("    rig_manifest.json           bones, pivots, attachment points, origin, baseline, scale")
    a("    armor_manifest.json         five families x three tiers, components and covered regions")
    a("    weapon_manifest.json        eight families x three tiers, grips, choreography, sheets")
    a("    compatibility_matrix.json   all 600 form x armor x weapon combinations")
    a("  schemas/                      JSON Schema for each manifest")
    a("  docs/                         component breakdowns and production specs")
    a("    generation_routes.md        browser generator verdict, and the limb-level frame prompt standard")
    a("  base/body/                    base body, face layer, hair layer")
    a("  armor/<family>/t<tier>/       showcase pose per set, component PNGs when built")
    a("  weapons/<family>/t<tier>/     weapon sprite per tier")
    a("  anim/<family>/                one horizontal sheet per animation, per weapon family")
    a("  effects/<family>/             weapon and impact effects")
    a("  previews/                     assembled previews and overviews")
    a("  tools/                        generators and the validator")
    a("```")
    a("")
    a("## Status right now")
    a("")
    a("- Manifests: all five written and schema-validated.")
    a(f"- Assets contracted in `asset_manifest.json`: {counts['assets_total']}.")
    a(f"- Delivered and measured: {counts['delivered']}.")
    a(f"- Planned: {counts['planned']} (animation sheets, effect layers, armor component PNGs, form previews).")
    a("")
    a("Delivered means the file exists at the declared path and its width, height, colour mode,")
    a("alpha coverage and SHA-256 are measured and stored in the manifest. Planned means the path and")
    a("frame count are fixed but the art does not exist yet. Nothing in this repo is marked delivered")
    a("on the strength of intent.")
    a("")
    a("## Canonical rig")
    a("")
    a(f"- Canvas {D.CANVAS['width']}x{D.CANVAS['height']}, origin top-left, +X screen right, +Y screen down, sRGB, straight alpha.")
    a(f"- Character height {D.SCALE['character_height_px']} px, {D.SCALE['head_units']} heads of {D.SCALE['head_height_px']} px.")
    a(f"- Ground baseline y={D.SCALE['baseline_y']}; crown y={D.SCALE['crown_y']}; body centre line x={D.SCALE['body_center_x']}.")
    a(f"- Scale {D.SCALE['pixels_per_meter']} px per metre, character {D.SCALE['character_height_m']} m tall.")
    a("- Gameplay view is a side view, NERO faces +X. Showcase view is front-facing, full body.")
    a("- `near` means the character's right side (camera-near in the side view); `far` means his left.")
    a("  `left_asset` / `right_asset` on paired weapons means the character's left and right hand.")
    a("")
    a("## Layer order")
    a("")
    a("Draw order is fixed by `rig_manifest.json`. Back to front:")
    a("")
    a("| z | slot |")
    a("|---|---|")
    for z, slot, _ in D.LAYER_ORDER:
        a(f"| {z} | {slot} |")
    a("")
    a("## Naming conventions")
    a("")
    a("```")
    a("nero_<slot>_<variant>_v01.png                       character layers")
    a("armor_<family>_t<tier>_<slot>_v01.png               one armor component")
    a("armor_<family>_t<tier>_showcase_front_v01.png       front-facing showcase pose for that set")
    a("weapon_<family>_t<tier>_sprite_v01.png              weapon sprite")
    a("anim_<family>_<ANIMATION>_<frames>x1024_v01.png     one horizontal sheet, frames x 1024 wide")
    a("fx_<family>_<effect>_v01.png                        one effect layer")
    a("form_<form>_assembled_front_v01.png                 assembled preview for a form")
    a("```")
    a("")
    a("Family ids: " + ", ".join(f["id"] for f in D.ARMOR) + " (armor);")
    a("" + ", ".join(f["id"] for f in D.WEAPONS) + " (weapons).")
    a("")
    a("Form ids: " + ", ".join(f["id"] for f in D.FORMS) + ".")
    a("Animation ids: " + ", ".join(x[0] for x in D.ANIMATIONS) + ".")
    a("")
    a("Version suffix is `_v01`, `_v02` and so on. A new version is a new file; published files are")
    a("never overwritten in place.")
    a("")
    a("## Import settings")
    a("")
    a("Unity: Texture Type Sprite (2D and UI), Sprite Mode Single for component layers and Multiple")
    a("with a one-row grid for sheets, Pixels Per Unit 450, Pivot Custom at the frame corner (0,0) and")
    a("the rig pivot applied per bone in the prefab, Filter Mode Bilinear, Compression None,")
    a("sRGB on, Alpha Is Transparency on, Mip Maps off, Max Size 2048.")
    a("")
    a("Godot: import as Texture2D, filter on, mipmaps off, and slice sheets with AtlasTexture regions")
    a("of 1024 px per frame. Compress to Lossless.")
    a("")
    a("Unreal: import as Texture with Compression Settings UserInterface2D, alpha channel as")
    a("transparency, Mip Gen Settings NoMipmaps, Filter Bilinear.")
    a("")
    a("Everywhere: premultiplied alpha off, one sprite per layer, no atlasing across z layers that")
    a("have to interleave with the weapon.")
    a("")
    a("## Assembly")
    a("")
    a("1. Load the form's base body, face and hair layers (`base/body/`).")
    a("2. Load the armor set's present components from `armor_manifest.json`, in `layer_order` z order.")
    a("3. Parent each component to the bone named in `part_pivots`; do not parent to the bone's parent.")
    a("4. Apply the compatibility overrides from `compatibility_matrix.json` for this form, armor set")
    a("   and weapon: `glove_far` suppressed for sealed gauntlets on two-handed weapons, gloves")
    a("   replaced by the War Claws brace, Infernal ember channels recoloured on the Eclipse form.")
    a("5. Attach the weapon to `grip_near` (plus `grip_far` for two-handed and paired weapons) at")
    a("   z 88 in front of the body or z 84 behind it. The weapon is never merged into the hand layer.")
    a("6. Play the animation sheet for the weapon family; effects draw at z 92 in front of the weapon.")
    a("")
    a("## Identity")
    a("")
    a("The approved reference is the only authority for NERO's identity. The identity anchors the rig")
    a("and every layer must preserve:")
    a("")
    for k in ["spiky black hair with a violet edge light", "face held in shadow under the fringe, no readable facial features",
              "layered matte black plate with thin gold fracture lines", "red rim light on the near side, violet on the far side",
              "ragged waist wrap and torn skirt of cloth strips", "spiked pauldron on the right shoulder",
              "spiked shin and boot plates", "long straight blade with a red glowing edge in the right hand"]:
        a(f"- {k}")
    a("")
    a("The face layer keeps the silhouette and the shadow; it does not invent facial features, because")
    a("the reference does not show any.")
    a("")
    a("## Known limitations")
    a("")
    a("- Bone pivots are declared from canonical proportions and are not yet hand-fitted to a painted")
    a("  layer set. The contract is fixed; the fit is still to be verified against real layers.")
    a("- Weapon grip anchors are declared nominal per family. The exact grip pixel is measured when a")
    a("  family's sheets are cut, and then written back into `weapon_manifest.json`.")
    a("- No effect layer, armor component PNG or assembled form preview exists yet. All of them are")
    a("  contracted with fixed paths and marked planned.")
    a("- Animation sheets are model-authored rows, not hand-animated frames: the image model draws the")
    a("  row and build_anim_sheets.py keys it, splits it and normalises every frame onto the rig.")
    a("  Identity is anchored to the reference images, but the in-between motion is the model's.")
    a("- Wide-motion rows are the known failure: the model draws neighbouring figures overlapping, so")
    a("  the split drags a limb or cloak from the next pose into a frame. Void Spear ATTACK_1, ATTACK_2")
    a("  and SPECIAL_ATTACK are held back for that reason. The next attempt generates one pose per")
    a("  generation and composes the row.")
    a("- The limb-spec stamp hashes all of `limb_spec.py`, so any edit to that module, a comment")
    a("  included, re-stamps every prompt in the library: the carry-class change moved 670 files, 658")
    a("  of them on the stamp line alone. The fix is one line's shape: hash the per-family frame")
    a("  numbers the spec emits instead of the module bytes, so a gate change cannot move a stamp. Not")
    a("  done yet because it redefines what every existing stamp means, which is a decision to take")
    a("  deliberately rather than inside another change.")
    a("- doom_axe IDLE was delivered with one hand on the haft and the rear hand free, which is what its")
    a("  prompt asked for at the time, while PROMPT 08 of the brief calls the axe family two-handed: both")
    a("  hands grip the handle for leverage. The stance now records two hands and the prompts are")
    a("  rebuilt, so the six delivered frames are superseded and wait in the draw queue behind the rows")
    a("  already ahead of them. Read the old strip as superseded, not as correct. It was the only")
    a("  one-hand stance in the manifest, so no other family is affected.")
    a("")
    a("## Where the raws live, and when they move")
    a("")
    a("The raw renders are in git, one file per frame, under `NERO/weapons/<family>/raw/`, with no")
    a("LFS. LFS would add a tool the owner has to install before he can clone his own project, and the")
    a("failure this project has actually hit is a sandbox lost mid-run, not repository size. So the")
    a("raws stay in the working tree until one of two triggers fires:")
    a("")
    a("1. The repository passes one gigabyte of history, or")
    a("2. a family is accepted and its re-cut is signed off.")
    a("")
    a("When a trigger fires for a family, that family's raws move out of the working tree into a")
    a("release asset. The tree keeps the box files, the sheets and a pointer naming the release. The")
    a("trigger is per family, so an accepted family's raws can move while a family still being drawn")
    a("keeps its raws where the drawing tools expect them. Nothing moves on a family that has not been")
    a("accepted.")
    a("")
    a("Size as measured on 2026-12-09: 1.4 GB of history and 386 MB of working tree, so trigger 1 is")
    a("met. The move is deliberately delayed while four lanes are pushing, because moving raws out of")
    a("the tree mid-flight would break them. It is the first chore once tonight's rows have landed,")
    a("not a question of whether the repository will get there.")
    a("")
    a("## What a pasted row must show")
    a("")
    a("Every pasted row is judged on these, in this order:")
    a("")
    a("1. No cell touches the 1024 cell edge; the brief asks for a 20 px margin and a frame that crops")
    a("   is a brief-level failure, not a tolerance question.")
    a("2. No detached fragments near the weapon. A component counts as a fragment when it is not part")
    a("   of the figure's own mass, it sits at least 10 px clear of that mass, and its centroid lies")
    a("   within 200 px of the blade's tip in the pasted cell. The radius is measured from the tip and")
    a("   along the swing, and 200 px is the number to change if a family's reach makes it wrong. A")
    a("   frame carrying a fragment is redrawn, not argued about.")
    a("")
    a("   OPEN, NOT YET ENFORCED: the rule above is stated and is not an automated check. The tip's")
    a("   position per frame comes from the limb spec in its own coordinate space, and mapping that")
    a("   onto the builder's placement in the pasted cell is not pinned down yet. Until it is, a row")
    a("   is judged on this rule by hand, and the whole-cell count printed per cell is context only.")
    a("   Do not read this section as a gate that runs. When the check is built it is first tested on")
    a("   shadow_blade SPECIAL_ATTACK f08 as it was drawn at 358d265f, which carries a real spray: a")
    a("   gate that cannot fail a frame known to carry a fragment is not a gate.")
    a("")
    a("   What this cannot see: it catches fragments thrown off the weapon and it will not catch one")
    a("   thrown off a fist or a boot. No row has produced that yet; if one does, the clause gets")
    a("   widened then rather than now.")
    a("")
    a("   Do not use a whole-cell connected-component count as the test. It was tried: a tattered cape")
    a("   reads as a dozen components in any pose where the strips come apart, so the count measures")
    a("   the costume and not the effect. The count is still printed per cell as context, not as a gate.")
    a("3. Every frame on the row's ground baseline, and the row's scale from the family scale in the")
    a("   stance manifest, never a per-frame rescale.")
    a("")
    a("## The brief")
    a("")
    a("`docs/NERO_modular_asset_prompts.md` is the brief itself, 478 lines, copied into this")
    a("repository because every number in this project comes from it and a lane that cannot open")
    a("it is one step removed from the source. It is the authority. A summary of it, a record of")
    a("it, or a lane's restatement of a number from it is not the authority, and a number quoted")
    a("anywhere else must name the line it came from.")
    a("")
    a("The motion and identity measures, and what each one would miss, are in")
    a("`docs/motion_and_identity_spec.md`.")
    a("")
    for line in r"""## Record and disk

One rule, because the same disagreement happened four times in one night and each time it was treated as
an incident:

**Anything that names a file is checked against the tree when it is written and again when the tree
changes, and anything generated is regenerated rather than edited.**

In practice:

- A path written into a record, a manifest or a doc is verified with an existence check at the moment it
  is written. Not remembered, not inferred from a previous file.
- When a file is renamed or replaced, every reference to it is swept in the same change: `git grep` for
  the old basename across the tree, then each hit either repointed or marked as measuring what it
  measured. A reference that pointed at the old file and would silently point at the new one is the
  dangerous case, so it is repointed to the renamed file and annotated, never left to resolve by luck.
- A generated artifact is regenerated from its source, never hand-edited. Where the generator cannot be
  rerun (a retired instrument, a superseded measure), the artifact is annotated with what it measured and
  which commit produced it, and that annotation says the numbers do not describe the current file.
- A record that has to keep a delivered-but-superseded file names the path that still holds those frames,
  and says what the canonical path means now. `superseded` means the delivery is not the current state of
  the row, never that the file is gone.
- A row, sheet or artifact whose status cannot be established is marked unknown with the reason. A field
  that says honestly unknown is worth more than a field that says measured because measured was the
  default.

The four that produced this rule: a `no_frames` filler row that shadowed a sheet which landed later; a
canonical path pointing at a version that was not the row; measurements of drawn sheets that stayed
readable as measurements of the row after the drawn sheets became comparison material; and a generator
whose cache re-inserts keys for files that no longer exist.

## Instrument verdict and human verdict

**Where an instrument's verdict and a human verdict disagree, the human verdict governs the row's state
and the instrument result is recorded beside it, with its limits named.** Never instead of it, and never
erased by it. An instrument that cannot see the defect does not overrule the verdict that saw it, and it
does not get to hide its own number either. A library that quietly flips rejected rows back to pass because
the gate cannot see the defect is worse than one with no gates at all.

In the record that means a row can carry both: `row_state` is what the row is, `instrument_result` is what
the measure said, and a `read_this_first` line says which one a skimming reader is looking at.

**Two measurements of the same row.** The governing artifact is authoritative for the number it carries.
Where another measurement of the same row disagrees with it, the artifact records its own number and names
the other with where it came from and the fact that they differ. A discrepancy is information. A
discrepancy resolved by picking the friendlier number is how a record starts lying. The row carries it as a
`disagreements` block, generated by comparing the artifact's own numbers against every other record that
measures the same row, so it cannot go stale by being forgotten.

## One authority per fact

Every fact in this repository has exactly one authoritative copy, and everything else is generated from it or
does not exist.

- A row's state is the governing artifact's. A table, a summary or a lane note that restates it is a copy, and
  a copy is regenerated, never hand-patched. If it cannot be regenerated it is marked as a dated reading of
  the artifact at a commit, and it says so at the top.
- A cache is a copy. A cache that is not in the tree drifts from the tree, and a second record always wins
  eventually because it is the one that is already there. The governing artifact is its own cache.
- A path in a record is checked against the tree when it is written and again when the tree changes.
- A generated artifact is regenerated rather than edited, and refuses to write a record that disagrees with
  the tree.
- Where two records of the same fact disagree, both numbers stay and the disagreement is named with its
  sources. Where a human verdict and an instrument verdict disagree, the human verdict governs the row's state
  and the instrument result sits beside it.

This has now been the same failure four different ways in one night: a `no_frames` filler that outlived its
row, a canonical path pointing at the wrong version, measurements of drawn sheets that stayed readable as
measurements of the row after the drawn sheets became comparison material, and a `/tmp` cache that came back
after a rename. Each looked like its own bug. It is one bug: a second copy of a fact.
""".split("\n"):
        a(line)
    a("## Regenerating")
    a("")
    a("```")
    a("python3 NERO/tools/build_manifests.py    # manifests + schemas from nero_data.py")
    a("python3 NERO/tools/build_docs.py         # this README and the docs")
    a("python3 NERO/tools/validate.py           # schema + file + alpha audit -> docs/validation_report.md")
    a("```")
    return "\n".join(L)

wtxt("README.md", readme())

def forms_doc():
    L = []
    a = L.append
    a("# NERO forms: modular component breakdown")
    a("")
    a("Five states of one character, not five designs. The rig never changes, so any form can wear any")
    a("armor set and carry any weapon. Progression is carried by detail, material and energy, never by")
    a("a new silhouette.")
    a("")
    a("## Shared layer set")
    a("")
    a("Every form is assembled from the same slots:")
    a("")
    a("| slot | role | region |")
    a("|---|---|---|")
    for s in D.SLOTS:
        a(f"| `{s[0]}` | {s[2]} | {s[1]} |")
    a("")
    a("## Per form")
    a("")
    for f in D.FORMS:
        a(f"### {f['name']} (`{f['id']}`)")
        a("")
        a(f"- Progression: {f['progression']}.")
        a(f"- Energy: {f['energy']}.")
        a(f"- Silhouette delta from Base: {f['silhouette_delta']}.")
        a(f"- Reference anchor: {f['reference_anchor']}.")
        a("- Identity checks that must pass in every frame: " + ", ".join(f["identity_checks"]) + ".")
        a("")
    a("## Build order for a form")
    a("")
    a("1. `torso_underlayer` and the limb layers from the Base Form body, retinted only if the form's")
    a("   material changes.")
    a("2. `head_face` and `hair` layers: identical across all five forms. Identity is not a progression")
    a("   variable.")
    a("3. The form's plate layers, in `layer_order`.")
    a("4. The form's energy accents: `fx_aura_back` at z 80 and `fx_weapon_front` at z 92.")
    a("")
    a("## What must not change between forms")
    a("")
    a("- Head, face shadow, hair silhouette.")
    a("- Torn skirt silhouette (it may gain one panel at Ascended and Elite).")
    a("- Blade profile and red edge on the near-side weapon.")
    a("- Height, baseline, hip and shoulder width inside 3 percent.")
    return "\n".join(L)

wtxt("docs/component_breakdown_forms.md", forms_doc())

def armor_doc():
    L = []
    a = L.append
    a("# Armor library: modular component breakdown")
    a("")
    a("Five families, three tiers each, fifteen sets. Every set is a set of independent component")
    a("layers fitted to one rig, not a redrawn character.")
    a("")
    a("## Component contract")
    a("")
    a("- Each component is its own transparent PNG on the full 1024x1024 frame.")
    a("- Each component pivots on the bone named in `rig_manifest.part_pivots`.")
    a("- Each component overlaps its neighbour by at least 24 px at the joint.")
    a("- No component enters the 40 px radius around `grip_near` / `grip_far`, or the 60 px box in")
    a("  front of the palm, so the grip stays clear for every weapon family.")
    a("- `head_face` and `hair` are never covered. `helmet` exists as an optional layer and is absent")
    a("  on all fifteen sets, so the head stays bare and the face stays in shadow in every set.")
    a("")
    a("## Component slots")
    a("")
    a("| slot | region | notes |")
    a("|---|---|---|")
    for s in D.SLOTS:
        if s[0] in D.ARMOR_COMPONENTS:
            a(f"| `{s[0]}` | {s[1]} | {s[3]} |")
    a("")
    a("## The fifteen sets")
    a("")
    for fam in D.ARMOR:
        a(f"### {fam['name']} (`{fam['id']}`)")
        a("")
        a(f"{fam['design']}.")
        a("")
        a("| tier | construction | gold fracture lines | energy | extra cloth |")
        a("|---|---|---|---|---|")
        for t in (1, 2, 3):
            extra = []
            if t in D.ARMOR_PRESENCE[fam["id"]]["cape"]:
                extra.append("short torn cloak")
            if t in D.ARMOR_PRESENCE[fam["id"]]["scarf"]:
                extra.append("long torn scarf")
            a(f"| {t} | {fam['tiers'][t]['summary']} | {fam['tiers'][t]['gold_fracture']} | {fam['tiers'][t]['energy']} | {', '.join(extra) or 'none'} |")
        a("")
    a("## Progression rules across tiers")
    a("")
    a("- Tier 1 is the plainest construction of the family: fewer plates, no gold fracture lines,")
    a("  weakest energy.")
    a("- Tier 2 adds reinforcement and the first gold fracture lines, without changing the family's")
    a("  silhouette identity.")
    a("- Tier 3 is the finished harness: full plate coverage, crisp gold lines, both rim lights, and")
    a("  the family's signature cloth piece where it has one.")
    a("- A tier never adds height or changes the baseline. Shoulder width may grow by at most 6 percent")
    a("  from tier 1 to tier 3.")
    a("")
    a("## Restrictions")
    a("")
    a("- Sealed gauntlets (Iron Reaper 2-3, Void Sovereign 2-3) suppress `glove_far` on two-handed")
    a("  weapons; the weapon-hand variant is used instead.")
    a("- War Claws replace both gloves; the set keeps only its forearm guards.")
    a("- Infernal ember channels are recoloured to void violet on the Eclipse form.")
    a("- Long cloth (Night Stalker tier 3 scarf) moves to the far side for wide-arc weapons.")
    return "\n".join(L)

wtxt("docs/component_breakdown_armor.md", armor_doc())

def weapons_doc():
    L = []
    a = L.append
    a("# Weapon library: modular breakdown")
    a("")
    a("Eight families, three visual tiers each. Each family has its own grip, idle, block, attack")
    a("choreography, special and victory. Tiers change materials and finish, never construction, so the")
    a("animation set is authored once per family and reused across its three tiers.")
    a("")
    a(f"Frames per family: {sum(x[1] for x in D.ANIMATIONS)} across {len(D.ANIMATIONS)} sheets.")
    a(f"Gameplay frames for the whole weapon library: {sum(x[1] for x in D.ANIMATIONS) * len(D.WEAPONS)}.")
    a("")
    a("## Sheet contract")
    a("")
    a("| animation | frames | type |")
    a("|---|---|---|")
    for an in D.ANIMATIONS:
        a(f"| `{an[0]}` | {an[1]} | {an[2]} |")
    a("")
    a("One horizontal row per animation. Every frame exactly 1024x1024, so a sheet is")
    a("`frames x 1024` wide and 1024 tall. Genuine alpha, character facing +X, no duplicated filler")
    a("frames, no off-canvas weapon or effect.")
    a("")
    for f in D.WEAPONS:
        a(f"## {f['name']} (`{f['id']}`)")
        a("")
        a(f"- Hands: {f['hands']}. Grip: {f['grip']}.")
        a(f"- Class: {f['class']}. Reach: {f['reach_px']} px. Mass: {f['mass']}. Balance: {f['balance']}.")
        a(f"- Construction: {f['construction']}.")
        a("")
        a("| animation | choreography |")
        a("|---|---|")
        for an in D.ANIMATIONS:
            a(f"| `{an[0]}` | {D.full_choreography(f)[an[0]]} |")
        a("")
        a("Tiers: " + "; ".join(f"T{t} {f['tiers'][t]['summary']}" for t in (1, 2, 3)) + ".")
        a("")
        a("Effects: " + ", ".join(f"`{e}`" for e in f["effects"]) + ".")
        a("")
    a("## What makes a set weapon-specific")
    a("")
    a("- Grip count and spacing differ per family: one hand, two hands, one per hand, hand-mounted.")
    a("- Reach decides the attack path: a thrust family never uses a horizontal cleave, a heavy")
    a("  family always shows anticipation and recovery, a paired family never moves as one blade.")
    a("- Block pose is built from the weapon's own geometry: blade flat, crossed daggers, shaft angle,")
    a("  hammer brace, clawed forearms, connected-weapon guard.")
    a("- Victory displays the weapon the way the weapon wants to be held: planted butt for polearms,")
    a("  low guard for the sword, both ends for the twinblade.")
    return "\n".join(L)

wtxt("docs/component_breakdown_weapons.md", weapons_doc())

def anim_doc():
    L = []
    a = L.append
    a("## Assembly")
    a("")
    a("1. Load base_body, then base_head_face, then base_hair at the pivots in rig_manifest.part_pivots.")
    a("2. Stack the armor components for the chosen set and tier in rig_manifest.layer_order; every")
    a("   component is a full 1024x1024 transparent PNG sharing the same origin, so no offset maths is")
    a("   needed at runtime.")
    a("3. Parent the weapon layer to grip_near (and grip_far for two-handed and paired weapons) at")
    a("   z 84 behind the body or z 88 in front. The weapon is never fused into the hand.")
    a("4. Play the animation sheet for the weapon family, one frame at a time, 1024x1024 per frame.")
    a("5. Draw the effect layer at the z its definition names, over the weapon, additive where declared.")
    a("")
    a("## Import settings")
    a("")
    a("- PNG, RGBA, straight (non-premultiplied) alpha, sRGB, no colour profile embedded.")
    a("- Sprite import: never mipmap a sheet; the frames sit edge to edge and mipmapping bleeds one")
    a("  frame into the next.")
    a("- Sheet import: slice by fixed width (1024), not by transparency, because a wide weapon can")
    a("  reach the edge of its own frame.")
    a("- Pivot: feet centre at x=512, ground line y=968, so the sheet plays without per-frame offsets.")
    a("- Texture compression: keep the alpha channel lossless for sheets; lossy alpha shows as grey")
    a("  fringing against dark backgrounds.")
    a("")
    a("## Animation sheets")
    a("")
    a("Delivered sheets live at anim/<family>/anim_<family>_<ANIMATION>_<frames>x1024_v01.png, one")
    a("horizontal row, every frame exactly 1024x1024, genuine alpha, character facing +X, ground line")
    a("at y=968 and figure height 900px so every frame shares the rig.")
    a("")
    a("Built by tools/build_anim_sheets.py from the model's raw row, then tools/splice_frame.py when a")
    a("single frame has to be replaced or cleaned. tools/build_anim_family.py rebuilds a whole family")
    a("from tools/anim_raws.json, so a sheet can be reproduced rather than remembered.")
    a("")
    a("# Animation set specification")
    a("")
    a("## Frame counts")
    a("")
    a("| animation | frames | type | what the sheet must show |")
    a("|---|---|---|---|")
    for an in D.ANIMATIONS:
        a(f"| `{an[0]}` | {an[1]} | {an[2]} | {an[3]} |")
    a(f"| **total** | **{sum(x[1] for x in D.ANIMATIONS)}** | | per weapon family |")
    a("")
    a("## Sheet rules")
    a("")
    a("- One animation per file, one horizontal row, frames in play order left to right.")
    a("- Every frame is exactly 1024x1024. Sheet width is `frames x 1024`, height 1024.")
    a("- Genuine transparency. No checkerboard, white, black or coloured background painted in.")
    a("- Character scale, origin, baseline and pivots identical in every frame of every family.")
    a("- No clipping, no crop, no frame overlap, no off-canvas weapon or effect.")
    a("- No duplicated frames as filler: every frame is a distinct point in motion.")
    a("- Gameplay character faces +X.")
    a("")
    a("## Timing")
    a("")
    a("Frame counts are fixed by the brief, so timing comes from playback rate. Suggested rates at 60")
    a("fps: IDLE 8 frames per loop iteration, WALK 10, RUN 6, BLOCK 12, HIT 4, ATTACK_1 4, ATTACK_2 4,")
    a("SPECIAL_ATTACK 5, JUMP 6, FALL 8, GET_UP 6, DEATH 8, VICTORY 10. Tune per weapon mass: heavier")
    a("families hold anticipation and recovery frames longer.")
    a("")
    a("## Effect alignment")
    a("")
    a("Effects are separate layers aligned to the weapon's actual motion in the same frame index. They")
    a("never replace or hide the weapon geometry, and they draw at z 92 in front of the weapon.")
    return "\n".join(L)

wtxt("docs/animation_set_spec.md", anim_doc())

def manifest_doc():
    L = []
    a = L.append
    a("# Manifest field reference")
    a("")
    a("All five manifests are generated by `tools/build_manifests.py` from `tools/nero_data.py`, and")
    a("each has a JSON Schema in `schemas/`. Do not hand-edit a manifest: change the data module and")
    a("regenerate, so schemas, docs and art stay in step.")
    a("")
    a("## rig_manifest.json")
    a("")
    a("| field | meaning |")
    a("|---|---|")
    a("| `canvas` | frame size, origin, axis direction, colour space, alpha convention |")
    a("| `orientation` | gameplay facing, showcase facing, camera side, near/far naming rule |")
    a("| `scale` | character height, head height, head units, pixels per metre |")
    a("| `baseline` | ground y, sole y, crown y, and the planting rule |")
    a("| `origin` | the rig root position every layer is authored against |")
    a("| `bones` | id, parent, pivot, notes. 30 bones including cloth and hair chains |")
    a("| `attachment_points` | id, bone, position, rotation, kind, notes |")
    a("| `part_pivots` | which bone each slot pivots on |")
    a("| `layer_order` | z, slot, notes. Back to front |")
    a("| `slots` | id, region, role, notes |")
    a("| `animation_frame_counts` | the 13 animations and their frame counts |")
    a("")
    a("## asset_manifest.json")
    a("")
    a("| field | meaning |")
    a("|---|---|")
    a("| `assets[]` | id, category, kind, family, tier, form, path, expected size, frame count, status |")
    a("| `status` | `delivered` (file measured on disk) or `planned` (contracted, not produced) |")
    a("| `measured` | width, height, mode, sha256, transparent pixel count, subject coverage, bbox |")
    a("| `counts` | totals overall and per category, for all assets and for delivered ones |")
    a("")
    a("## armor_manifest.json")
    a("")
    a("| field | meaning |")
    a("|---|---|")
    a("| `families[]` | family id, name, design language, three tier descriptions |")
    a("| `sets[]` | one per family-tier: components with presence and path, covered regions, showcase path, restrictions |")
    a("| `component_contract` | the pivot, overlap, grip and face rules every component obeys |")
    a("")
    a("## weapon_manifest.json")
    a("")
    a("| field | meaning |")
    a("|---|---|")
    a("| `families[]` | id, hands, grip, hand attachments, reach, mass, balance, construction |")
    a("| `choreography` | one line per animation describing what that sheet must show |")
    a("| `tiers[]` | tier summary, sprite path, grip anchor, measured block |")
    a("| `animation_sheets[]` | animation, frames, path, expected sheet width |")
    a("| `frame_budget` | frames per family, families, total gameplay frames |")
    a("")
    a("## compatibility_matrix.json")
    a("")
    a("| field | meaning |")
    a("|---|---|")
    a("| `dimensions` | the forms, armor sets and weapon families the matrix covers |")
    a("| `status_legend` | supported, supported_with_override, restricted, unsupported |")
    a("| `rules` | the six assembly rules that produce the overrides |")
    a("| `combinations[]` | all 600 form x armor set x weapon family combinations with status and notes |")
    return "\n".join(L)

wtxt("docs/manifest_reference.md", manifest_doc())
print("docs written")
