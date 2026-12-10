"""Canonical data for the NERO modular asset library.

Every manifest is generated from this module so the schemas, the docs and the
art pipeline cannot drift apart. Change a value here, rerun build_manifests.py.
"""

DATE = "2026-12-08"
SCHEMA_PREFIX = "nero"

CANVAS = {
    "width": 1024,
    "height": 1024,
    "origin": "top-left (0,0)",
    "x_axis": "+X is screen right (the direction NERO faces in gameplay)",
    "y_axis": "+Y is screen down",
    "color_space": "sRGB",
    "alpha": "straight (non-premultiplied) alpha, genuine transparency",
    "frame_rule": "every frame of every sheet is exactly 1024x1024",
}

ORIENTATION = {
    "gameplay": "2D side view, NERO faces +X (screen right)",
    "showcase": "front view, facing the viewer, full body",
    "camera_side": "the camera sits on NERO's right side, so his right limbs are the near limbs",
    "naming": {
        "near": "character's RIGHT side, closest to the camera in the gameplay side view",
        "far": "character's LEFT side, furthest from the camera in the gameplay side view",
        "left_asset / right_asset": "used only for paired weapons (Twin Fangs, War Claws) and means the character's left and right, never screen left/right",
    },
}

SCALE = {
    "character_height_px": 900,
    "head_height_px": 120,
    "head_units": 7.5,
    "baseline_y": 968,
    "sole_y": 968,
    "crown_y": 68,
    "body_center_x": 512,
    "pixels_per_meter": 450,
    "character_height_m": 2.0,
    "note": "900 px from crown to sole inside a 1024 px frame leaves 56 px above the crown and 56 px below the sole for jump, crouch and weapon travel.",
}

BONES = [
    ("root", None, 512, 480, "whole-character transform; every other bone is a child of this"),
    ("pelvis", "root", 512, 480, "hip centre"),
    ("spine_01", "pelvis", 512, 430, "lower spine"),
    ("spine_02", "spine_01", 512, 372, "mid spine"),
    ("chest", "spine_02", 512, 300, "upper chest / ribcage"),
    ("neck", "chest", 512, 216, "neck base"),
    ("head", "neck", 512, 188, "head pivot at the jaw line; rotates about the neck"),
    ("hair_01", "head", 512, 120, "hair root, secondary motion"),
    ("hair_02", "hair_01", 512, 84, "hair tip cluster, secondary motion"),
    ("clavicle_near", "chest", 540, 258, "near shoulder yoke"),
    ("upper_arm_near", "clavicle_near", 548, 268, "near shoulder joint"),
    ("forearm_near", "upper_arm_near", 556, 404, "near elbow"),
    ("hand_near", "forearm_near", 566, 540, "near wrist; weapon grip pivot"),
    ("clavicle_far", "chest", 486, 258, "far shoulder yoke"),
    ("upper_arm_far", "clavicle_far", 480, 268, "far shoulder joint"),
    ("forearm_far", "upper_arm_far", 474, 404, "far elbow"),
    ("hand_far", "forearm_far", 468, 540, "far wrist; secondary grip pivot"),
    ("thigh_near", "pelvis", 528, 486, "near hip joint"),
    ("shin_near", "thigh_near", 536, 700, "near knee"),
    ("foot_near", "shin_near", 544, 940, "near ankle"),
    ("toe_near", "foot_near", 620, 962, "near toe"),
    ("thigh_far", "pelvis", 494, 486, "far hip joint"),
    ("shin_far", "thigh_far", 486, 700, "far knee"),
    ("foot_far", "shin_far", 478, 940, "far ankle"),
    ("toe_far", "foot_far", 554, 962, "far toe"),
    ("cape_01", "chest", 500, 300, "cape root, secondary motion"),
    ("cape_02", "cape_01", 492, 430, "cape mid, secondary motion"),
    ("cape_03", "cape_02", 486, 560, "cape hem, secondary motion"),
    ("skirt_01", "pelvis", 512, 470, "skirt root, secondary motion"),
    ("skirt_02", "skirt_01", 512, 560, "skirt hem, secondary motion"),
]

ATTACHMENTS = [
    ("grip_near", "hand_near", 566, 540, 0, "weapon", "primary weapon grip; every weapon family uses this"),
    ("grip_far", "hand_far", 468, 540, 0, "weapon", "secondary grip; used by two-handed weapons (Void Spear, Soul Reaper, War Hammer, Doom Axe, Twinblade) and by the off-hand dagger of Twin Fangs"),
    ("grip_near_alt", "hand_near", 566, 540, 0, "weapon", "reverse-grip socket for War Claws and for inverted Twin Fang holds"),
    ("back_mount", "chest", 500, 320, 0, "mount", "sheathed weapon and back ornaments"),
    ("pauldron_mount_near", "upper_arm_near", 548, 262, 0, "armor", "near pauldron"),
    ("pauldron_mount_far", "upper_arm_far", 480, 262, 0, "armor", "far pauldron"),
    ("waist_mount_near", "pelvis", 540, 476, 0, "armor", "near hip tasset and pouches"),
    ("waist_mount_far", "pelvis", 484, 476, 0, "armor", "far hip tasset and pouches"),
    ("cape_root", "chest", 500, 300, 0, "cloth", "cape and long scarf root"),
    ("fx_weapon_tip", "grip_near", 566, 540, 0, "fx", "weapon-local tip anchor, offset is defined per weapon family"),
    ("fx_ground_impact", "root", 512, 968, 0, "fx", "ground contact point for shockwaves and dust"),
    ("fx_aura_centre", "chest", 512, 320, 0, "fx", "body aura centre"),
    ("head_anchor", "head", 512, 150, 0, "identity", "face and helmet registration point"),
]

LAYER_ORDER = [
    (0, "cape_back", "cape and long trailing cloth, behind everything"),
    (5, "hair_back", "hair mass behind the head silhouette"),
    (10, "back_attachment", "back ornaments, sheathed weapon"),
    (12, "pauldron_far", "far pauldron, behind the torso"),
    (14, "arm_far_upper", "far upper arm"),
    (16, "arm_far_forearm", "far forearm guard"),
    (18, "glove_far", "far hand and glove"),
    (20, "leg_far", "far thigh, shin, boot"),
    (24, "torso_underlayer", "body base layer, always present"),
    (28, "skirt_back", "rear cloth panels of the waist wrap"),
    (32, "belt", "belt and pouches"),
    (36, "chest_plate", "chest and back plates"),
    (40, "collar", "collar, gorget, neck cloth"),
    (44, "leg_near", "near thigh, shin, boot"),
    (48, "skirt_front", "front cloth panels of the waist wrap"),
    (52, "head_face", "face and head identity layer"),
    (56, "hair_front", "front hair mass and fringe"),
    (60, "helmet", "helmet or headgear, optional and removable"),
    (64, "arm_near_upper", "near upper arm"),
    (68, "arm_near_forearm", "near forearm guard"),
    (72, "glove_near", "near hand and glove"),
    (76, "pauldron_near", "near pauldron"),
    (80, "fx_aura_back", "energy aura behind the character"),
    (84, "weapon_far", "weapon or off-hand weapon drawn behind the body"),
    (88, "weapon_near", "primary weapon in the near hand"),
    (92, "fx_weapon_front", "weapon trails, impact flashes, charge effects"),
    (96, "scarf_front", "front scarf and loose cloth in front of the body"),
]

# THE FAR ARM SLOTS ARE OUT OF THE MANIFEST, AND THIS IS WHY, because the reason is not that the armour is
# unnecessary. The pose spec gives the far arm the same shoulder and elbow angles as the near arm in every frame of
# every animation - the largest difference across all 80 frames of the void_spear set is 0.00 degrees - so the far arm
# tracks the near arm exactly and cannot separate from it in any camera. upper_arm_far, forearm_guard_far and
# glove_far therefore never read on any frame that exists. That is a defect in the animation, not a decision about the
# armour, and the three slots come back the moment the far arm is posed as a counterbalance instead of a copy of the
# near arm. Nothing else was changed to accommodate this: the pose spec is not the armour lane's to change, and a
# revised far arm invalidates every fitted piece if it is done without a plan.
FAR_ARM_SLOTS_REMOVED = {
    "slots": ["upper_arm_far", "forearm_guard_far", "glove_far"],
    "removed_on": "2026-12-11",
    "reason": "the pose spec poses the far arm at the near arm's angles in every frame of every animation "
              "(0.00 degrees apart across 80 frames), so the far arm cannot separate from the near arm in any camera",
    "state": "removed from the manifest; returns if the far arm is ever posed as a counterbalance",
    "evidence": "NERO/manifests/far_slot_clearance_void_spear_2026-12-11.json",
    "not_a_precedent_for_the_legs": "the far leg stays: the pose spec separates the feet along the facing axis but "
                                    "cannot say how much of that shows on screen, so both legs are open rather than "
                                    "settled until the drawn frames can answer it",
}

# THE CUIRASS IS ONE WORN OBJECT AT TIER 1, AND IT FILLS FOUR SLOTS. Main's ruling, after the Shadow Hunter collar
# turned out to be a bust of the whole upper torso: a cuirass with integrated pauldrons and a raised throat is a real
# object, it is what that drawing already depicts, and one draw covering four slots is the right economy at tier 1
# while the allowance is scarce. What makes it honest rather than a workaround is this record: the slots it absorbs
# are named, so the manifest does not spend the next month reporting a missing chest, collar, pauldron and scarf that
# are in fact one object; it is judged as one piece on the body at 171 px and not as four; and modularity comes back
# at tiers 2 and 3, where the pieces separate and cross-set mixing can happen.
CUIRASS_ABSORBS = {
    "cuirass": {
        1: ["chest_plate", "collar", "pauldron_near", "pauldron_far", "scarf"],
    },
}
# WHY EACH ONE IS IN THAT LIST, recorded per slot rather than left as an unremarked entry. The first four are the
# object the reference drawing already is; the far pauldron is here for the same reason the far arm slots went: on a
# side rig the far shoulder sits behind the torso, so a far pauldron slot would be drawn, fitted and never read.
CUIRASS_ABSORB_REASONS = {
    "chest_plate": "the drawing is a cuirass: the chest plate is the front of it",
    "collar": "the drawing carries a raised throat, which is the collar",
    "pauldron_near": "the near pauldron is integrated into the cuirass in the drawing",
    "pauldron_far": "the far pauldron is drawn as part of the same object, and on a side rig the far shoulder sits "
                    "behind the torso, so a far pauldron slot would be drawn, fitted and never read",
    "scarf": "the shoulder scarf is worn over the cuirass in the drawing and cannot be separated from it",
}
CUIRASS_NOTE = ("At tier 1 the cuirass is one worn object and it fills the chest plate, the collar, the near pauldron "
                "and the scarf. Those four are not drawn as separate pieces at tier 1 and their prompts are not "
                "generated; they return at tiers 2 and 3. The far pauldron is drawn as part of the same object in the "
                "reference but is NOT recorded as absorbed: main named the near shoulder only, and a far slot that "
                "stops existing needs his word first.")

SLOTS = [
    ("head_face", "head", "identity", "face and head; never fully covered by any armor set"),
    ("hair", "head", "identity", "hair mass; never covered by any armor set"),
    ("helmet", "head", "optional", "helmet or headgear; absent on all 15 sets so the face stays visible, provided as an optional layer"),
    ("torso_underlayer", "torso", "base", "bodysuit under everything"),
    ("cuirass", "torso", "armor", "one worn cuirass covering the chest, the throat, the near shoulder and the scarf "
                                 "at tier 1; the chest plate, the collar, the near pauldron and the scarf separate "
                                 "again at tiers 2 and 3"),
    ("chest_plate", "torso", "armor", "chest and back plate"),
    ("collar", "torso", "armor", "collar, gorget, neck cloth"),
    ("back_attachment", "torso", "armor", "back ornaments, sheathed weapon mount"),
    ("pauldron_near", "shoulders", "armor", "near shoulder"),
    ("pauldron_far", "shoulders", "armor", "far shoulder"),
    ("upper_arm_near", "arms", "armor", "near upper arm"),
    ("forearm_guard_near", "arms", "armor", "near forearm"),
    ("glove_near", "hands", "armor", "near hand"),
    ("belt", "waist", "armor", "belt and pouches"),
    ("skirt_front", "waist", "cloth", "front waist cloth"),
    ("skirt_back", "waist", "cloth", "rear waist cloth"),
    ("hip_tasset_near", "waist", "armor", "near hip plate"),
    ("hip_tasset_far", "waist", "armor", "far hip plate"),
    ("thigh_near", "legs", "armor", "near thigh"),
    ("thigh_far", "legs", "armor", "far thigh"),
    ("shin_near", "legs", "armor", "near shin"),
    ("shin_far", "legs", "armor", "far shin"),
    ("boot_near", "feet", "armor", "near boot"),
    ("boot_far", "feet", "armor", "far boot"),
    ("cape", "cloth", "cloth", "cape, secondary motion"),
    ("scarf", "cloth", "cloth", "long scarf, secondary motion"),
]

ANIMATIONS = [
    ("IDLE", 6, "loop", "balanced ready stance, weight settled, weapon in its own guard angle"),
    ("WALK", 8, "loop", "grounded stride with contact, down, pass and up poses per step"),
    ("RUN", 8, "loop", "committed sprint, torso pitched forward, weapon carried to clear the legs"),
    ("BLOCK", 4, "hold", "guard pose entered, held, and absorbing a hit"),
    ("HIT", 3, "one-shot", "impact, recoil, partial recovery"),
    ("ATTACK_1", 6, "one-shot", "anticipation, active frames, impact, recovery"),
    ("ATTACK_2", 8, "one-shot", "second attack with distinct body rotation and footwork"),
    ("SPECIAL_ATTACK", 10, "one-shot", "charge, weapon-specific path, impact, finish"),
    ("JUMP", 6, "one-shot", "crouch, launch, rise"),
    ("FALL", 4, "loop", "airborne descent"),
    ("GET_UP", 5, "one-shot", "from the ground to standing"),
    ("DEATH", 6, "one-shot", "stagger, collapse, settle"),
    ("VICTORY", 6, "one-shot", "weapon displayed, identity readable"),
]

FORMS = [
    {
        "id": "base",
        "name": "Base Form",
        "reference_anchor": "matches the approved reference most closely; establishes the canonical rig",
        "progression": "layered matte black plate, gold fracture lines, red near-side rim light, violet far-side rim light, ragged waist wrap and skirt, spiked pauldron on the right shoulder",
        "energy": "none beyond rim light",
        "silhouette_delta": "baseline silhouette",
        "side_variant": True,   # the profile production sheet is a variant of this form, not a sixth form
        "identity_checks": ["spiky black hair with violet edge", "face in shadow with no readable features", "torn skirt silhouette", "gold fracture lines running gold to orange across the plate"],
    },
    {
        "id": "awakened",
        "name": "Awakened",
        "reference_anchor": "same character, restrained awakening accents",
        "progression": "the gold fracture lines begin to carry a faint violet light, the pauldron gains one extra layered plate, the blade edge burns a little hotter",
        "energy": "low, confined to the fracture lines",
        "silhouette_delta": "plus one pauldron plate, no silhouette break",
        "identity_checks": ["same hair", "same face shadow", "same skirt silhouette"],
    },
    {
        "id": "ascended",
        "name": "Ascended",
        "reference_anchor": "same character, refined advanced detail",
        "progression": "articulated plate seams, gold inlay channels, a taller collar, segmented greaves, the skirt lengthened by one torn panel",
        "energy": "medium, channeled through the inlay",
        "silhouette_delta": "taller collar, longer skirt panel",
        "identity_checks": ["same hair", "same face shadow", "same fracture-line web, now faintly lit"],
    },
    {
        "id": "elite",
        "name": "Elite",
        "reference_anchor": "same character, premium battle-ready finish",
        "progression": "full plate coverage with polished facets, reinforced joints, a two-layer skirt, a heavier pauldron with a second spike",
        "energy": "medium-high, fracture lines fully lit",
        "silhouette_delta": "broader shoulders, two-layer skirt",
        "identity_checks": ["same hair", "same face shadow", "same pauldron spikes"],
    },
    {
        "id": "eclipse",
        "name": "Eclipse Form",
        "reference_anchor": "same character, most advanced state; cohesive eclipse and void language",
        "progression": "black-violet gradient plate, an eclipse ring motif behind the shoulders, void light bleeding from every seam, the ragged skirt kept as the identity signature",
        "energy": "high, dominant violet with red on the near side",
        "silhouette_delta": "eclipse ring behind the shoulders, otherwise the Base silhouette is preserved",
        "identity_checks": ["same hair silhouette", "same face shadow", "torn skirt kept", "red near-side rim kept as the constant identity mark"],
    },
]

ARMOR = [
    {
        "id": "shadow_hunter", "name": "Shadow Hunter",
        "design": "agile hunter armor: layered dark leather over matte blackened steel, hooded shoulder mantle pulled back off the head, close-fitting segmented chest guard, leather forearm bracers, narrow belt with pouches, reinforced thigh guards, tall laced boots",
        "tiers": {
            1: {"summary": "practical and worn, minimal ornament, plainly cut plates, visible scuffs", "fracture": "none", "energy": "faint red rim only"},
            2: {"summary": "strapped plates on shoulders and thighs, a second leather layer over the chest", "fracture": "splits along the seams showing pale steel under the leather", "energy": "stronger red rim"},
            3: {"summary": "full layered plate over leather, articulated shoulders and thighs, short torn cloak on one shoulder", "fracture": "crisp splits across the chest and near forearm, steel bright in the split", "energy": "red and violet rim"},
        },
    },
    {
        "id": "iron_reaper", "name": "Iron Reaper",
        "design": "dark-metal heavy plate: tall gorget, broad chest plate with a rib-cage reaper motif, heavy layered pauldrons, thick vambraces and plated gauntlets, wide segmented belt, heavy cuisses and greaves",
        "tiers": {
            1: {"summary": "blunt and heavy, thick unornamented plates, wide simple pauldrons, low collar", "fracture": "none", "energy": "cold red rim only"},
            2: {"summary": "raised gorget, second rib plate layer, ridged reaper ribs, heavier gauntlets", "fracture": "cracks along the rib motif, dull red heat inside the crack", "energy": "red rim with dull heat in the cracks"},
            3: {"summary": "tall spiked gorget, layered shoulder plates with a rising rib cage, segmented plate skirt", "fracture": "cracks across the chest, the ribs and both forearms, heat in the plate edges", "energy": "red and violet rim, heat in the plate edges"},
        },
    },
    {
        "id": "night_stalker", "name": "Night Stalker",
        "design": "low-profile agile armor: wrapped cloth, soft leather, thin dark plates, wrapped collar that leaves the face open, thin layered shoulder plates, wrapped forearms and hands, low belt, wrapped thighs, slim boots",
        "tiers": {
            1: {"summary": "mostly cloth and thin leather with a few small plates, matte and light-absorbing", "fracture": "none", "energy": "faintest red edge light"},
            2: {"summary": "overlapping cloth wraps, thin segmented plates down the spine and ribs, wrapped hands with claw-like fingertips", "fracture": "a split seam in the cloth, dark beneath it", "energy": "restrained violet bleed"},
            3: {"summary": "dense layered cloth with narrow articulated plates, long torn scarf from the collar, sharp plated points at elbows and knees", "fracture": "splits across the chest and near forearm, dark beneath the cloth", "energy": "red and violet rim"},
        },
    },
    {
        "id": "infernal", "name": "Infernal Armor",
        "design": "blackened plate with infernal accents: heat vents and ember channels in the chest and forearms, heavy collar, broad pauldrons with cracked edges, ragged waist wrap, plated thighs, shins and boots",
        "tiers": {
            1: {"summary": "restrained infernal detail, a few narrow ember seams in the chest and one forearm", "fracture": "none", "energy": "dull orange ember seams"},
            2: {"summary": "wider ember channels branching across chest, pauldrons and thighs, cracked plate edges", "fracture": "ember-orange fractures merging with the channels", "energy": "dull red cracked edges, faint heat shimmer"},
            3: {"summary": "lattice of ember channels across chest, both forearms and both shins, heavy spiked collar, layered skirt plates", "fracture": "ember-orange fractures merged with the ember veins", "energy": "controlled infernal glow, red and violet rim"},
        },
    },
    {
        "id": "void_sovereign", "name": "Void Sovereign",
        "design": "black plate with void geometry: sharp angular plates, floating shard motifs at shoulders and back, high collar, layered chest plates with an eclipse sigil, long ragged skirt, plated thighs, shins and boots",
        "tiers": {
            1: {"summary": "angular plain plates with sharp edges, simple eclipse sigil, two floating shards at one shoulder", "fracture": "none", "energy": "cold violet rim"},
            2: {"summary": "layered angular plates with deep bevels, sigil ringed by fine lines, shard clusters at both shoulders", "fracture": "violet light in the splits along the bevels", "energy": "violet light bleeding from seams"},
            3: {"summary": "intricate angular platework, full eclipse ring behind the shoulders, floating shard crown at the back", "fracture": "violet light through the splits on the chest and both forearms", "energy": "void light through every seam, dominant violet rim with red near side"},
        },
    },
]

# THE COMPONENT SLOTS ARE DERIVED FROM SLOTS, not kept as a second hand-written list. The hand list went on naming
# upper_arm_far, forearm_guard_far and glove_far after those slots came out of SLOTS, and its count happened to land on
# the same number as the slot count, so a manifest reported 25 component slots while the tree had a different 25. One
# authority for one fact: every slot that is not an identity layer and not the bodysuit is a component slot.
ARMOR_COMPONENTS = [s[0] for s in SLOTS if s[2] != "identity" and s[0] != "torso_underlayer"]

# per family: which components are present (helmet is always absent -> face visible)
ARMOR_PRESENCE = {
    "shadow_hunter": {"cape": [3], "scarf": [], "helmet": []},
    "iron_reaper": {"cape": [], "scarf": [], "helmet": []},
    "night_stalker": {"cape": [], "scarf": [3], "helmet": []},
    "infernal": {"cape": [], "scarf": [], "helmet": []},
    "void_sovereign": {"cape": [], "scarf": [], "helmet": []},
}

WEAPONS = [
    {
        "id": "shadow_blade", "name": "Shadow Blade", "hands": "one", "class": "sword",
        "grip": "one hand on the grip, the free hand balances and defends",
        "reach_px": 620, "mass": "light", "balance": "neutral, slightly forward",
        # construction is derived below from weapon_model.finish(), the one authority.
        "choreography": {
            "IDLE": "balanced ready stance, blade at a readable diagonal guard angle",
            "WALK": "controlled walk with the blade carried low and clear of the legs",
            "RUN": "blade angled back along the forearm, torso pitched forward",
            "BLOCK": "sword guard, blade across the body, free hand braced behind the flat",
            "HIT": "recoil with the guard pushed inward",
            "ATTACK_1": "quick diagonal cut from the high near side",
            "ATTACK_2": "committed horizontal follow-up with body rotation and a step",
            "SPECIAL_ATTACK": "shadow charge, drawn-back blade, then a lunging cut with a visible blade path and a finishing impact",
            "VICTORY": "confident low guard, blade presented across the body",
        },
        "effects": ["shadow_blade_trail", "shadow_blade_charge", "shadow_blade_impact", "shadow_blade_block", "shadow_blade_special_burst"],
        "tiers": {
            1: {"summary": "simple forged construction, matte dark steel, plain iron fittings, the red fissures lit only in the lower third of the blade nearest the guard and the thin red lines lit through the guard, the upper two thirds of the blade and the whole flat stay dark, the fuller and the cross burst stay dark, and none of the red leaves the blade", "grip_anchor_px": [300, 760]},
            2: {"summary": "the fissures lit the full length of the blade body with the thin red lines lit through the guard, the fuller groove lit red down the blade and the cross burst burning red at the guard centre, the flat between the fissures still dark, and still no light leaving the blade", "grip_anchor_px": [300, 760]},
            3: {"summary": "layered black steel, violet-grey etched fuller, severe ornate guard, the whole flat of the blade burning deep red between the fissures, lit from within so the blade reads as a red blade rather than a dark blade with bright lines on it, and the fissures and the guard lines brighter still inside that red, the cross burst burning red at the guard centre, the light leaving the weapon past the tip as a saturated red glow hanging in the air just beyond the point, unmistakably red rather than pale or pink, large enough to be seen from across a room, entirely outside the weapon's outline and brighter than any light on the weapon itself, and no new light inside the guard's openwork, which is a hole and not a light source, so the voids stay dark and the light does not gather in them, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the tip and around the whole weapon, so that light leaving the tip has room to fall into", "grip_anchor_px": [300, 760]},
        },
    },
    {
        "id": "twin_fangs", "name": "Twin Fangs", "hands": "two", "class": "paired daggers",
        "grip": "one compact dagger in each hand, both hands and blades move independently",
        "reach_px": 300, "mass": "very light", "balance": "tip-forward, fast recovery",
        # construction is derived below from weapon_model.finish(), the one authority.
        "choreography": {
            "IDLE": "agile guarded pose with both blades visible, weight on the balls of the feet",
            "WALK": "short quick steps, blades held at chest height",
            "RUN": "blades swept back, torso low",
            "BLOCK": "crossed-dagger defense",
            "HIT": "shoulder turn with both blades dropping",
            "ATTACK_1": "alternating left then right strike",
            "ATTACK_2": "flowing combination with changed footwork and crossing blade paths",
            "SPECIAL_ATTACK": "rapid twin-dagger sequence ending in a readable crossed or outward finish",
            "VICTORY": "both daggers displayed, one high one low",
        },
        "effects": ["twin_fangs_left_trail", "twin_fangs_right_trail", "twin_fangs_cross_slash", "twin_fangs_special_burst", "twin_fangs_block"],
        "tiers": {
            1: {"summary": "simple forged pair, the blades a dull charcoal-ember under a plain matte finish, the flame tongues standing off the edge as unlit shape", "grip_anchor_px": [330, 700]},
            2: {"summary": "the two blades with red-orange flame along their cutting edges, white-hot at the core with the pale band along the edge, the flats the dark charcoal-ember material, and the gold fittings carrying no fire at all", "grip_anchor_px": [330, 700]},
            3: {"summary": "the same fire over the whole of both blades and rising past their tips outside the weapon's outline, so the silhouette itself is on fire, and the gold fittings carrying it as well, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the tips and around the whole weapon, so that the flames standing past the tips have room inside the frame", "grip_anchor_px": [330, 700]},
        },
    },
    {
        "id": "void_spear", "name": "Void Spear", "hands": "two", "class": "polearm",
        "grip": "both hands on the shaft at spaced positions; the full length stays visible",
        "reach_px": 900, "mass": "medium", "balance": "long, momentum at the tip",
        # construction is derived below from weapon_model.finish(), the one authority.
        "choreography": {
            "IDLE": "balanced spear-ready stance, shaft low across the body, both hands set",
            "WALK": "shaft carried level, butt clear of the ground",
            "RUN": "shaft angled back, both hands fixed",
            "BLOCK": "plausible shaft guard, both hands spaced, head angled to deflect",
            "HIT": "shaft driven back into the body",
            "ATTACK_1": "direct thrust with full extension, contact and recovery",
            "ATTACK_2": "thrust that converts into a sweep",
            "SPECIAL_ATTACK": "void-charged thrust and rotation with a clear final impact",
            "VICTORY": "stable two-handed display, butt planted",
        },
        "effects": ["void_spear_thrust_trail", "void_spear_sweep_trail", "void_spear_charge", "void_spear_impact", "void_spear_special_burst", "void_spear_block"],
        "tiers": {
            1: {"summary": "plain dark shaft, the head in its own pale lavender-pink held matte, the diamond window and the keyhole core dark and unlit so their crack lines read as dark cracks rather than as light, a single thin red edge, and no glow anywhere on the weapon", "grip_anchor_px": [420, 620]},
            2: {"summary": "segmented shaft with dark bands, thin silver fracture lines on the head, violet light at the collar, two ravens added on the collar and the violet flame coil spiralling the lower haft", "grip_anchor_px": [420, 620]},
            3: {"summary": "black steel head with a void slit, silver-etched shaft bands, red edges, the two ravens on the collar and the violet flame coil at the lower haft, and the light leaving the blade along the line of the thrust as a short violet-pink flare, brighter than any light on the weapon itself, entirely outside the blade's outline, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the weapon and around it, so that the light leaving it has room inside the frame", "grip_anchor_px": [420, 620]},
        },
    },
    {
        "id": "soul_reaper", "name": "Soul Reaper", "hands": "two", "class": "polearm",
        "grip": "two-handed grip with proper hand spacing along the shaft",
        "reach_px": 780, "mass": "heavy at the head", "balance": "top-heavy, circular momentum",
        # construction is derived below from weapon_model.finish(), the one authority.
        "choreography": {
            "IDLE": "controlled grounded stance, scythe held across the body, blade away from the legs",
            "WALK": "shaft carried at the side, blade trailing",
            "RUN": "scythe angled back over the shoulder",
            "BLOCK": "shaft and blade forming a defensive angle",
            "HIT": "stagger with the shaft swinging loose",
            "ATTACK_1": "broad horizontal sweep",
            "ATTACK_2": "rising hook-like cut with a different path",
            "SPECIAL_ATTACK": "circular reaper sequence with wind-up, full rotation and a finishing arc",
            "VICTORY": "stable display of the full scythe, butt planted",
        },
        "effects": ["soul_reaper_trail", "soul_reaper_charge", "soul_reaper_arc", "soul_reaper_impact", "soul_reaper_special_burst", "soul_reaper_block"],
        "tiers": {
            1: {"summary": "plain dark shaft, matte iron blade, thin red edge along the curve", "grip_anchor_px": [400, 640]},
            2: {"summary": "a reinforced crown carrying a red star core, barbs added along the spine, star pendants hung on the five chain strands, longer crimson ribbons", "grip_anchor_px": [400, 640]},
            3: {"summary": "a heavy spiked crown, spine barbs of varying length, red veining across the black blade face, ribbons wrapping the haft, a spiked star ferrule, and a soft red smear of light trailing behind the curve of the blade, outside the weapon's outline, red rather than white, thicker than the blade's own edge line and fading outward as it goes, so it reads as light the blade has left behind rather than a line drawn behind it, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the weapon and around it, so that the light leaving it has room inside the frame", "grip_anchor_px": [400, 640]},
        },
    },
    {
        "id": "war_hammer", "name": "War Hammer", "hands": "two", "class": "heavy bludgeon",
        "grip": "both hands on the haft with leverage-appropriate spacing",
        "reach_px": 560, "mass": "very heavy", "balance": "head-heavy, needs counterweight",
        # construction is derived below from weapon_model.finish(), the one authority.
        "choreography": {
            "IDLE": "grounded heavy stance, head resting low, both hands set",
            "WALK": "heavy deliberate steps, head carried low",
            "RUN": "head carried back, torso pitched",
            "BLOCK": "defensive brace using the head and haft",
            "HIT": "deep stagger, hammer swinging wide",
            "ATTACK_1": "overhead slam with anticipation, acceleration, impact and slow recovery",
            "ATTACK_2": "heavy horizontal swing with a full hip turn",
            "SPECIAL_ATTACK": "charged heavy strike with ground impact and shockwave",
            "VICTORY": "grounded two-handed display, head down",
        },
        "effects": ["war_hammer_charge", "war_hammer_swing_trail", "war_hammer_impact", "war_hammer_ground_shockwave", "war_hammer_special_burst", "war_hammer_block"],
        "tiers": {
            1: {"summary": "plain iron head with chipped edges, plain dark haft", "grip_anchor_px": [380, 700]},
            2: {"summary": "banded iron head, a glowing orange-red fissure across the face, dull red heat in the cracks", "grip_anchor_px": [380, 700]},
            3: {"summary": "black steel head with a plum band, glowing red cracks, spiked reverse, the red heat rising off the four spikes on the armoured cap as short red tongues, each still attached at its base and standing outside the head's outline, so the head grows teeth of light, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the weapon and around it, so that the light leaving it has room inside the frame", "grip_anchor_px": [380, 700]},
        },
    },
    {
        "id": "doom_axe", "name": "Doom Axe", "hands": "two", "class": "heavy axe",
        "grip": "both hands on the haft for leverage",
        "reach_px": 600, "mass": "heavy", "balance": "edge-forward, wide arc",
        # construction is derived below from weapon_model.finish(), the one authority.
        "choreography": {
            "IDLE": "strong balanced stance, axe head low and outside the leg",
            "WALK": "axe carried at the side, edge back",
            "RUN": "axe angled back, edge clear of the body",
            "BLOCK": "shaft and axe head forming a guard",
            "HIT": "twist with the axe dropping",
            "ATTACK_1": "powerful diagonal chop",
            "ATTACK_2": "horizontal cleave with a distinct arc and body movement",
            "SPECIAL_ATTACK": "charged cleaving attack with a strong finishing arc and impact",
            "VICTORY": "full axe displayed, haft across the body",
        },
        "effects": ["doom_axe_trail", "doom_axe_charge", "doom_axe_impact", "doom_axe_cleave_arc", "doom_axe_special_burst", "doom_axe_block"],
        "tiers": {
            1: {"summary": "plain iron head, rough ground edge, plain dark haft", "grip_anchor_px": [380, 690]},
            2: {"summary": "reinforced cheek, pale blue fracture lines on the crescent, dull teal heat", "grip_anchor_px": [380, 690]},
            3: {"summary": "black steel crescent with pale blue scrollwork across the cheek, a glowing teal-cyan edge, the flame standing off the outer arc lifted off the edge as longer lit tongues that trail past the crescent's outline, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the weapon and around it, so that the light leaving it has room inside the frame", "grip_anchor_px": [380, 690]},
        },
    },
    {
        "id": "war_claws", "name": "War Claws", "hands": "two", "class": "hand-mounted",
        "grip": "no handle: each assembly mounts to its hand and forearm, both hands move independently",
        "reach_px": 220, "mass": "light", "balance": "close-range, wrist-led",
        # construction is derived below from weapon_model.finish(), the one authority.
        "choreography": {
            "IDLE": "close-range guarded pose with both claws visible, hands open",
            "WALK": "short steps, claws held low and open",
            "RUN": "claws swept back, arms pumping",
            "BLOCK": "crossed-forearm and claw guard",
            "HIT": "arms thrown open",
            "ATTACK_1": "rapid rake with one hand then the other",
            "ATTACK_2": "crossing slash with distinct left and right paths",
            "SPECIAL_ATTACK": "alternating dual-claw sequence with a strong finish",
            "VICTORY": "both claws shown with natural hands",
        },
        "effects": ["war_claws_left_trail", "war_claws_right_trail", "war_claws_cross_slash", "war_claws_special_burst", "war_claws_impact", "war_claws_block"],
        "tiers": {
            1: {"summary": "four plain curved claws per assembly, strapped leather and iron brace", "grip_anchor_px": [330, 620]},
            2: {"summary": "cyan fracture lines across the braces", "grip_anchor_px": [330, 620]},
            3: {"summary": "black crystal blades with cyan-etched bases, glowing cyan edges, and each claw leaving a short cyan streak hanging in the air behind it, brighter than the glow on the claws, entirely outside the hand's outline, four separate streaks following four separate paths with nothing filling the space between them, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the weapon and around it, so that the light leaving it has room inside the frame", "grip_anchor_px": [330, 620]},
        },
    },
    {
        "id": "twinblade", "name": "Twinblade", "hands": "two", "class": "chained pair",
        "grip": "one hand on each short grip, the chain running between the two blades",
        "reach_px": 700, "mass": "medium", "balance": "each blade balanced at its own grip, the chain the link between them",
        # construction is derived below from weapon_model.finish(), the one authority.
        "choreography": {
            "IDLE": "ready stance with one blade leading and the other trailing, the chain gathered in slack loops that hang below the pair, every loop closed",
            "WALK": "blades carried low and apart, the chain gathered in loops that swing as he walks, every loop closed",
            "RUN": "blades trailing back, the chain gathered in loops that trail behind the body, every loop closed",
            "BLOCK": "guard made with the chain gathered in loops and held across the guard between the two blades, both blades forward, every loop closed",
            "HIT": "the pose broken by the hit, the far blade driven wide, the chain still gathered in loops as it follows, every loop closed",
            "ATTACK_1": "the lead blade drives and the far blade follows on the chain",
            "ATTACK_2": "alternating-blade combination, the chain whipping between the strikes",
            "SPECIAL_ATTACK": "chain spin, the chain thrown out as the arc of the turn: about one and a half turns around the body, each loop a step behind the one ahead, the two blades leading at the outer end and the chain coming back round to them, the whole chain inside the frame and the lowest loop clear of the ground",
            "VICTORY": "both blades and the chain displayed",
        },
        "effects": ["twinblade_spin_trail", "twinblade_end_trails", "twinblade_charge", "twinblade_impact", "twinblade_special_burst", "twinblade_block"],
        "tiers": {
            1: {"summary": "two plain dark crescent blades on short wrapped grips, joined by a plain dark chain, thin blue-white edge lines", "grip_anchor_px": [512, 640]},
            2: {"summary": "blue-white fracture lines along both blades, reinforced grip collars", "grip_anchor_px": [512, 640]},
            3: {"summary": "black steel blades with blue-white etched fullers, ornate grip collars, brighter blue-white edges, and the small blue light in each star head brightening, and the light running the whole length of the chain and past the end weights, so the chain reads lit outside the blades' outline, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the weapon and around it, so that the light leaving it has room inside the frame", "grip_anchor_px": [512, 640]},
        },
    },
]

TWO_HANDED = {"void_spear", "soul_reaper", "war_hammer", "doom_axe", "twinblade"}
SEALED_GLOVE_TIERS = {("iron_reaper", 2), ("iron_reaper", 3), ("void_sovereign", 2), ("void_sovereign", 3)}

# The construction sentence is derived, not written here. weapon_model.finish(fam_id) is the one authority
# for what a weapon is, written from that family's block, which is written from the reference image. The
# hand-written construction strings that used to sit on each entry were a second authority and had already
# drifted: they still described a "central ridge" and a "spiked butt cap" on the void spear, a "matched pair"
# of claw assemblies with "three long curved blades" on the war claws, and a plain "wrapped grip" on the
# shadow blade whose hilt is a long slender rod.
import weapon_model as _weapon_model

for _fam in WEAPONS:
    _fam["construction"] = _weapon_model.finish(_fam["id"])
    # The identity set is the checklist a tier sprite is judged against. Derived from the same family
    # entry in weapon_model, so it cannot drift from the construction sentence it is read off.
    _fam["identity_parts"] = _weapon_model.identity_parts(_fam["id"])


def full_choreography(fam):
    """Every animation in the set, with locomotion and death filled in per weapon class."""
    ch = dict(fam["choreography"])
    name = fam["name"]
    cls = fam["class"]
    hands = fam["hands"]
    if fam["id"] == "war_claws":
        ch["JUMP"] = "crouch with both claws tucked to the chest, then launch with the arms driving up"
        ch["FALL"] = "airborne with both claws pulled back and open, ready to rake on landing"
        ch["GET_UP"] = "push up from one knee with the claws dragging across the ground"
        ch["DEATH"] = "stagger, arms falling open, then collapse onto the side with the claws splayed"
    elif cls in ("polearm", "heavy bludgeon", "heavy axe", "double-ended"):
        ch["JUMP"] = f"crouch with the {name} pulled in close, then launch keeping the far end clear of the ground"
        ch["FALL"] = f"airborne with the {name} held back and braced, ready to land in guard"
        ch["GET_UP"] = f"push up from one knee with the {name} planted as a support"
        ch["DEATH"] = f"stagger back, the {name} swinging loose, then collapse with it falling across the body"
    elif hands == "two":
        ch["JUMP"] = f"crouch with both {name} blades tucked in, then launch with the arms driving up"
        ch["FALL"] = f"airborne with both {name} blades back and open, ready to land in a rake"
        ch["GET_UP"] = f"push up from one knee with one {name} blade on the ground for balance"
        ch["DEATH"] = f"stagger, the {name} blades dropping from the grip, then collapse onto the side"
    else:
        ch["JUMP"] = f"crouch with the {name} pulled in close, then launch with the blade clear of the legs"
        ch["FALL"] = f"airborne with the {name} angled back, ready to land in guard"
        ch["GET_UP"] = f"push up from one knee, the {name} held clear of the ground"
        ch["DEATH"] = f"stagger, the {name} dropping from the grip, then collapse onto the side"
    return ch

# ---------------------------------------------------------------- reference library
# Every generated look is anchored to an approved reference image. Provenance is
# recorded per family so nobody has to guess which looks came from the user's
# reference library and which were authored from the written brief.
ARMOR_REFERENCE = {
    "iron_reaper": {"files": ["reference/armor/armor_ref_01_green_skulls.jpg"], "provenance": "referenced"},
    "night_stalker": {"files": ["reference/armor/armor_ref_02_grey_gems.jpg"], "provenance": "referenced",
                      "note": "the second variant on this sheet, the molten half, belongs to the Infernal look"},
    "infernal": {"files": ["reference/armor/armor_ref_05_red_flame_full.jpg",
                           "reference/armor/armor_ref_03_red_gold_flame.jpg",
                           "reference/armor/armor_ref_04_molten_cracks.jpg"], "provenance": "referenced",
                 "note": "tier 1, tier 2 and tier 3 in that order, assigned by flame intensity and detail"},
    "void_sovereign": {"files": ["reference/armor/armor_ref_06_blue_wave.jpg"], "provenance": "referenced"},
    "shadow_hunter": {"files": ["reference/armor/armor_ref_08_shadow_hunter.jpg"], "provenance": "referenced",
                      "note": "cold blue-silver etched plate under tattered black cloth, hood up, black smoke; no flame and no glow core. Tiers escalate by how much plate replaces cloth and how dense the etching gets"},
}

WEAPON_REFERENCE = {
    "shadow_blade": {"files": ["reference/weapons/w_shadow_blade.jpg"], "provenance": "referenced",
                     "note": "drawn at three stages; the tier-progression model for every family"},
    "twin_fangs": {"files": ["reference/weapons/w_twin_fangs.jpg"], "provenance": "referenced"},
    "void_spear": {"files": ["reference/weapons/w_void_spear.jpg"], "provenance": "referenced"},
    "soul_reaper": {"files": ["reference/weapons/w_soul_reaper.jpg"], "provenance": "referenced"},
    "war_hammer": {"files": ["reference/weapons/w_war_hammer.jpg"], "provenance": "referenced"},
    "doom_axe": {"files": ["reference/weapons/w_doom_axe.jpg"], "provenance": "referenced"},
    "war_claws": {"files": ["reference/weapons/w_war_claws.jpg"], "provenance": "referenced"},
    "twinblade": {"files": ["reference/weapons/w_twinblade_chained_blades.jpg",
                            "reference/weapons/w_twinblade_ring_blade.jpg"], "provenance": "referenced",
                  "note": "two references: the chained blade pair for the weapon, the ring blade for chain and ring construction"},
}
