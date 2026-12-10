"""The fifteen armour sets as declared facts, so no builder reads a rule off prose.

Every family here carries: the parts his brief names for it, the three tier sentences main approved on 2026-12-10 03:09,
the light sentence for each tier, the tier its own light arrives at (or None when the family has none), the large change
its top tier makes and the words that name it, and its negatives.

Three decisions are declared here rather than inferred, because each was inferred wrongly once tonight:

* LIGHT_FROM_TIER. shadow_hunter is None on purpose: his description of that family carries no glow of its own, so its
  ladder is construction and splits, and its top tier changes the silhouette with the short torn cloak and the full
  layered plate. A family with no light is a decision with a reason, not a family someone forgot. If he wants a light on
  it when he wakes, that is one redraw and his call.
* LARGE_CHANGE_AT_3. The words that name each family's top-tier change. The checker asks whether those words are in the
  tier 3 sentence rather than guessing from adjectives, so the rule survives a rewording of the sentence.
* The rim light is the character's, not the family's. Red near side, violet far side, the same strength at every tier in
  every family, stated once in the identity block. It is never a tier step and no ladder uses it as one.
"""

# The character, verbatim from NERO/docs/character_block.md. Identical in every set and every tier: identity is not a
# progression variable.
CHARACTER = (
    "a bare head, no hood, no helm, no horn, no visor and no mask, with the face in deep shadow under the fringe and no "
    "readable features, no eyes, no mouth, no jaw line; spiky black hair with a violet underlayer along the fringe and the "
    "outer spikes, reading as spikes in silhouette and never as a smooth cap; a cap plate with a raised crest and four "
    "layered lames below it on each shoulder, each pauldron carrying four long spikes along its outer edge with the "
    "outermost pointing away from the body, the character's right shoulder carrying the larger pauldron, which is the left "
    "of the image on a front-facing figure; a high dark collar with a red inner lining on the viewer's left and a violet "
    "inner lining on the viewer's right; black plated gauntlets with fingers segmented in plate and no bare skin anywhere; "
    "a ragged waist wrap and a torn skirt whose tears read as tears and not as a hem; red rim light on the viewer's left "
    "and violet rim light on the viewer's right, and no other light on the figure"
)

# What a tier is allowed to do to the body, set-wide and not negotiable per family.
BODY_RULE = (
    "A tier never adds height and never moves the baseline. Shoulder width may grow by at most 6 percent from tier 1 to "
    "tier 3. The large change at the top tier is construction and cloth, never a bigger body."
)

RATIOS = (
    "body height 1.000, head width 0.134, head height 0.175, waist span 0.189, leg length 0.578, measured on the approved "
    "war_hammer master with character_drift.py, and held within 12 percent in every drawing: a drawing outside them is a "
    "different build, not a different pose"
)

# Motifs that are in the earlier prompt build and in none of his descriptions of these families. Named here so the
# record says what was dropped and why, and so a checker can prove they never came back.
SUPERSEDED = ("silver skulls on the chest, belt and pauldrons", "glowing green eyes", "cold green flame",
              "faceted amber diamond gems", "a glowing cyan wave crest", "cyan lightning cracks",
              "gold thread on a matte cloth seam")

FAMILIES = {
    "shadow_hunter": dict(
        name="Shadow Hunter",
        construction=("agile hunter armor: layered dark leather over matte blackened steel, a hooded shoulder mantle "
                      "pulled back off the head, a close-fitting segmented chest guard, leather forearm bracers, a "
                      "narrow belt with pouches, reinforced thigh guards and tall laced boots"),
        light_from_tier=None,
        hue=None,
        large_change_at_3="the short torn cloak on one shoulder and full layered plate over the leather",
        replaces={
            3: {"a close-fitting segmented chest guard in matte blackened steel": "full layered plate over the leather",
                "reinforced thigh guards": "articulated thigh plates",
                "strapped plates on the shoulders": "articulated shoulder plates",
                "strapped plates on the thighs": None},
        },
        parts={
            1: ["a close-fitting segmented chest guard in matte blackened steel",
                "dark layered leather over the chest under the plate",
                "a hooded shoulder mantle pulled back off the head",
                "leather forearm bracers", "a narrow belt with pouches",
                "reinforced thigh guards", "tall laced boots"],
            2: ["strapped plates on the shoulders", "strapped plates on the thighs",
                "a second leather layer over the chest",
                "the first splits along the leather seams, pale steel beneath"],
            3: ["full layered plate over the leather", "articulated shoulder plates", "articulated thigh plates",
                "a short torn cloak on one shoulder",
                "crisp splits across the chest and the near forearm, steel bright in the split"],
        },
        tiers={
            1: "practical and worn, dark leather over matte blackened steel, plainly cut plates with visible scuffs, a "
               "close segmented chest guard, a narrow belt with pouches, reinforced thigh guards and tall laced boots, "
               "the hooded shoulder mantle pulled back off the head, no splits and no light of its own",
            2: "strapped plates added on the shoulders and the thighs, a second leather layer over the chest, the mantle "
               "still pulled back off the head, the first splits along the leather seams showing pale steel beneath, the "
               "splits held to the shoulders and the chest, no light of its own",
            3: "full layered plate over the leather, articulated shoulders and thighs, a short torn cloak on one "
               "shoulder, crisp splits across the chest and the near forearm with the steel bright in the split, the "
               "mantle kept and the cloak adding the family's own silhouette, still no light of its own",
        },
        glow={
            1: "none", 2: "none",
            3: "none",
        },
        negatives=["gold of any kind anywhere on the armour",
                   "a glow, a flame or a light of the armour's own, beyond the character's rim",
                   "a helm, a hood over the head, a horn, a visor or a mask",
                   "a visible face, readable eyes, a mouth or a jaw line",
                   "bare hands or bare skin anywhere",
                   "a second character, a weapon in the hands, a floor, a cast shadow, a gradient background or text"],
    ),
    "iron_reaper": dict(
        name="Iron Reaper",
        construction=("dark-metal heavy plate: tall gorget, broad chest plate with a rib-cage reaper motif, heavy layered "
                      "pauldrons, thick vambraces and plated gauntlets, wide segmented belt, heavy cuisses and greaves"),
        light_from_tier=2,
        hue="red",
        large_change_at_3="layered shoulder plates rising into a rib cage, and the segmented plate skirt",
        replaces={
            2: {"a low collar": "a raised gorget"},
            3: {"a raised gorget": "a tall spiked gorget",
                "wide simple pauldrons": "layered shoulder plates rising into a rib cage over the shoulders",
                "the first cracks along the rib motif with dull red heat inside the crack":
                    "cracks across the chest, the ribs and both forearms"},
        },
        parts={
            1: ["thick unornamented blackened plate", "wide simple pauldrons", "a low collar",
                "a broad chest plate with the rib-cage reaper motif cut plain", "a wide segmented belt",
                "heavy cuisses and greaves"],
            2: ["a raised gorget", "a second rib plate layer", "the reaper ribs ridged and standing proud",
                "heavier gauntlets", "the first cracks along the rib motif with dull red heat inside the crack"],
            3: ["a tall spiked gorget", "layered shoulder plates rising into a rib cage over the shoulders",
                "a segmented plate skirt", "cracks across the chest, the ribs and both forearms",
                "the heat standing in the plate edges"],
        },
        tiers={
            1: "blunt and heavy, thick unornamented blackened plate, wide simple pauldrons, a low collar, a broad chest "
               "plate with the rib-cage reaper motif cut plain, a wide segmented belt, heavy cuisses and greaves, no "
               "cracks and no heat",
            2: "a raised gorget, a second rib plate layer, the reaper ribs ridged and standing proud, heavier gauntlets, "
               "the first cracks running along the rib motif with dull red heat inside the crack, the heat held inside "
               "the plate and nothing leaving the armour",
            3: "a tall spiked gorget, layered shoulder plates rising into a rib cage over the shoulders, a segmented "
               "plate skirt, cracks across the chest, the ribs and both forearms with the heat standing in the plate "
               "edges, the heat still inside the plate and nothing cast",
        },
        glow={
            1: "red, and at this tier the armour carries none of it: the plate is cold, the cracks are not there yet, and "
               "the only red on it is the character's own rim light",
            2: "red, and at this tier it is the cracks: the dull red heat sits inside the cracks along the rib motif, and "
               "none of it leaves the plate",
            3: "red, and at this tier it is every crack and the plate edges: the heat runs the chest, the ribs and both "
               "forearms and stands in the edges of the plate, brighter than below and still on the armour",
        },
        negatives=["gold of any kind anywhere on the armour", "violet, purple or teal light on the armour",
                   "silver skulls on the chest, the belt or the pauldrons", "glowing green eyes", "cold green flame",
                   "a helm, a hood, a horn, a visor or a mask", "a visible face, readable eyes, a mouth or a jaw line",
                   "bare hands or bare skin anywhere",
                   "a second character, a weapon in the hands, a floor, a cast shadow, a gradient background or text"],
    ),
    "night_stalker": dict(
        name="Night Stalker",
        construction=("low-profile agile armour: wrapped cloth, soft leather, thin dark plates, a wrapped collar that "
                      "leaves the face open, thin layered shoulder plates, wrapped forearms and hands, a low belt, "
                      "wrapped thighs and slim boots"),
        light_from_tier=2,
        hue="violet",
        large_change_at_3="the long torn scarf from the collar and the plated points at the elbows and knees",
        replaces={
            3: {"overlapping cloth wraps built up over the ribs and the spine":
                    "dense layered cloth with narrow articulated plates through it",
                "thin segmented plates down the spine and the ribs": None},
        },
        parts={
            1: ["wrapped cloth over the body", "thin dark plates", "a wrapped collar leaving the face open",
                "thin layered shoulder plates", "wrapped forearms and hands", "a low belt", "wrapped thighs",
                "slim boots"],
            2: ["overlapping cloth wraps built up over the ribs and the spine",
                "thin segmented plates down the spine and the ribs", "the hands wrapped with claw-like fingertips",
                "the first split seam in the cloth with something dark beneath it"],
            3: ["dense layered cloth with narrow articulated plates through it",
                "a long torn scarf falling from the collar", "sharp plated points at the elbows and the knees",
                "splits across the chest and the near forearm with something dark beneath the cloth"],
        },
        tiers={
            1: "mostly wrapped cloth and thin leather with a few small plates, matte and light-absorbing, a wrapped collar "
               "leaving the face open, thin layered shoulder plates, wrapped forearms and hands, a low belt, wrapped "
               "thighs and slim boots, no splits and no light of its own",
            2: "overlapping cloth wraps built up over the ribs and the spine, thin segmented plates down the spine and "
               "the ribs, the hands wrapped with claw-like fingertips, the first split seam in the cloth with something "
               "dark beneath it, the split held to one seam and no light leaving the cloth",
            3: "dense layered cloth with narrow articulated plates through it, a long torn scarf falling from the collar, "
               "sharp plated points at the elbows and the knees, splits across the chest and the near forearm with "
               "something dark beneath the cloth, the violet bleed held inside the split",
        },
        glow={
            1: "violet, and at this tier the armour carries none of it: the cloth is matte and absorbs light, and the "
               "only violet on it is the character's own rim light",
            2: "violet, and at this tier it is one seam: a restrained violet bleed inside the split seam in the cloth, "
               "and nothing outside it",
            3: "violet, and at this tier it is every split: the violet bleeds from the chest and the near forearm splits, "
               "still inside the cloth and never cast onto the air",
        },
        negatives=["gold of any kind anywhere on the armour", "red light of the armour's own",
                   "a helm, a hood over the head, a horn, a visor or a mask",
                   "a visible face, readable eyes, a mouth or a jaw line", "bare hands or bare skin anywhere",
                   "a second character, a weapon in the hands, a floor, a cast shadow, a gradient background or text"],
    ),
    "infernal": dict(
        name="Infernal Armor",
        construction=("blackened plate with infernal accents: heat vents and ember channels in the chest and forearms, a "
                      "heavy collar, broad pauldrons with cracked edges, a ragged waist wrap, plated thighs, shins and "
                      "boots"),
        light_from_tier=1,
        hue="orange",
        large_change_at_3="the ember lattice across the chest, both forearms and both shins",
        replaces={
            2: {"narrow ember seams in the chest and one forearm":
                    "wider ember channels branching across the chest, the pauldrons and the thighs"},
            3: {"a heavy collar": "a heavy spiked collar",
                "wider ember channels branching across the chest, the pauldrons and the thighs":
                    "a lattice of ember channels across the chest, both forearms and both shins",
                "ember-orange fractures merging with the channels": "ember fractures merged with the veins"},
        },
        parts={
            1: ["narrow ember seams in the chest and one forearm", "a heavy collar",
                "broad pauldrons with plain edges", "a ragged waist wrap", "plated thighs, shins and boots"],
            2: ["wider ember channels branching across the chest, the pauldrons and the thighs",
                "cracked plate edges", "ember-orange fractures merging with the channels"],
            3: ["a lattice of ember channels across the chest, both forearms and both shins",
                "a heavy spiked collar", "layered skirt plates",
                "ember fractures merged with the veins", "the light standing along the cracked edges"],
        },
        tiers={
            1: "blackened plate with a few narrow ember seams in the chest and one forearm, a heavy collar, broad "
               "pauldrons with plain edges, a ragged waist wrap, plated thighs, shins and boots, the ember seams dull "
               "and no fractures yet",
            2: "wider ember channels branching across the chest, the pauldrons and the thighs, the plate edges cracked, "
               "the ember-orange fractures merging with the channels, the heat held along the plate and nothing leaving it",
            3: "a lattice of ember channels across the chest, both forearms and both shins, a heavy spiked collar, "
               "layered skirt plates, the ember fractures merged with the veins and the light standing along the cracked "
               "edges, the glow controlled and still on the armour",
        },
        glow={
            1: "ember orange, and at this tier it is the seams: the narrow ember seams in the chest and one forearm carry "
               "a dull orange heat, and nothing else on the plate is lit",
            2: "ember orange, and at this tier it is the channels: the wider channels across the chest, the pauldrons and "
               "the thighs carry it, and the cracked plate edges glow with them, all of it inside the plate and nothing "
               "cast off it",
            3: "ember orange, and at this tier it is the lattice: the channels and the fractures are one web across the "
               "chest, both forearms and both shins, standing in the cracked edges of the plate and brighter than below",
        },
        negatives=["gold of any kind anywhere on the armour", "violet or teal light on the armour",
                   "a red diamond set into the chest", "flame licking off the shoulders or forearms",
                   "a helm, a hood, a horn, a visor or a mask", "a visible face, readable eyes, a mouth or a jaw line",
                   "bare hands or bare skin anywhere",
                   "a second character, a weapon in the hands, a floor, a cast shadow, a gradient background or text"],
    ),
    "void_sovereign": dict(
        name="Void Sovereign",
        construction=("black plate with void geometry: sharp angular plates, floating shard motifs at the shoulders and "
                      "the back, a high collar, layered chest plates with an eclipse sigil, a long ragged skirt, plated "
                      "thighs, shins and boots"),
        light_from_tier=2,
        hue="violet",
        large_change_at_3="the full eclipse ring behind the shoulders and the floating shard crown at the back",
        replaces={
            2: {"angular plain black plate with sharp edges": "layered angular plates with deep bevels",
                "two floating shards at one shoulder": "shard clusters at both shoulders"},
            3: {"layered angular plates with deep bevels": "intricate angular platework",
                "shard clusters at both shoulders": "a floating shard crown at the back"},
        },
        parts={
            1: ["angular plain black plate with sharp edges", "a simple eclipse sigil at the chest",
                "two floating shards at one shoulder", "a high collar", "a long ragged skirt",
                "plated thighs, shins and boots"],
            2: ["layered angular plates with deep bevels", "the sigil ringed by fine lines",
                "shard clusters at both shoulders", "the first violet light in the splits along the bevels"],
            3: ["intricate angular platework", "a full eclipse ring behind the shoulders",
                "a floating shard crown at the back", "violet light through the splits on the chest and both forearms",
                "the void light bleeding from the seams"],
        },
        tiers={
            1: "angular plain black plate with sharp edges, a simple eclipse sigil at the chest, two floating shards at "
               "one shoulder, a high collar, plated thighs, shins and boots, no splits and no void light yet",
            2: "layered angular plates with deep bevels, the sigil ringed by fine lines, shard clusters at both "
               "shoulders, the first violet light in the splits along the bevels, the splits held to the bevels and "
               "nothing leaving the plate",
            3: "intricate angular platework, a full eclipse ring behind the shoulders, a floating shard crown at the "
               "back, violet light through the splits on the chest and both forearms, the void light held in the splits "
               "and the seams",
        },
        glow={
            1: "violet, and at this tier the armour carries none of it: the plate is black and angular, and the only "
               "violet on it is the character's own rim light",
            2: "violet, and at this tier it is the bevels: the violet sits in the splits along the deep bevels of the "
               "layered plates, and none of it leaves the plate",
            3: "violet, and at this tier it is every seam: the void light runs the splits on the chest and both "
               "forearms and bleeds from the seams, dominant over the rim and still on the armour",
        },
        negatives=["gold of any kind anywhere on the armour", "a glowing cyan wave crest", "cyan lightning cracks",
                   "red light of the armour's own",
                   "a helm, a hood, a horn, a visor or a mask", "a visible face, readable eyes, a mouth or a jaw line",
                   "bare hands or bare skin anywhere",
                   "a second character, a weapon in the hands, a floor, a cast shadow, a gradient background or text"],
    ),
}

ORDER = ("shadow_hunter", "iron_reaper", "night_stalker", "infernal", "void_sovereign")


def entry(fam_id):
    try:
        return FAMILIES[fam_id]
    except KeyError:
        raise SystemExit("armor_model: no entry for %r. The armour library is five families and a sixth needs a "
                         "description from him, not a row here." % fam_id)


def light_from_tier(fam_id):
    """The tier this family's own light arrives at, or None when its description carries none."""
    return entry(fam_id)["light_from_tier"]


def hue(fam_id):
    return entry(fam_id)["hue"]


def parts_for_tier(fam_id, tier):
    """Every part of the set that is on the figure at this tier: the family's own parts, plus the ones the ladder has
    added by then, minus the ones a higher tier replaced.

    The replacement matters and it is not bookkeeping. A tier that raises the collar and a list that still carries the
    low collar beside it tells the model to draw two collars, and the model will draw both or pick one at random. The
    list is what the drawing is checked against, so a part the tier line supersedes has to leave the list at the same
    time as it leaves the sentence."""
    fam = entry(fam_id)
    out = []
    for t in (1, 2, 3):
        if t > tier:
            break
        out.extend(fam["parts"].get(t, []))
    # Replacements are applied after every part of every tier up to this one is in the list, and a replacement whose new
    # part the tier's own list already carries only removes the old one. Appending it here would list the same part
    # twice, which is the same contradiction as keeping the part it replaced.
    for t in (1, 2, 3):
        if t > tier:
            break
        for old, new in (fam.get("replaces", {}).get(t) or {}).items():
            if old in out:
                k = out.index(old)
                if new and new in out:
                    out.pop(k)
                elif new:
                    out[k] = new
                else:
                    out.pop(k)
    return out


def glow(fam_id, tier):
    return entry(fam_id)["glow"][tier]
