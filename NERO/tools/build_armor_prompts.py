"""Rebuild the 15 armor showcase prompts with the shadowed faceless identity enforced
and the approved reference library folded into each look."""
import json, os, sys

OUT = "/downloads/nero_prompts"

IDENTITY = (
    "NERO, the SHADE VERSUS hero: lean athletic male fighter, spiky black hair with a violet edge light, "
    "the face held in deep shadow under the fringe so that no facial features are readable at all, "
    "no eyes, no nose, no mouth, no skin highlights on the face, only a faint red-violet rim on the jaw and cheekbone, "
    "red rim light on the near side and violet rim light on the far side"
)

COMPOSITION = (
    "Full body from the top of the hair to the soles of the boots, standing in a neutral confident showcase stance "
    "with the arms slightly away from the body and both feet planted shoulder width apart, the whole figure inside "
    "the frame with clear margin above the hair and below the boots, no cropping, no cut-off limbs. "
    "Front view, facing the viewer. Premium dark-fantasy 2D fighting-game production art, cel-shaded with crisp clean edges, "
    "readable silhouette, restrained rim lighting, consistent with a high-end fighting game roster. "
    "Background must be one single flat solid pure magenta #FF00FF, completely uniform, no gradient, no shadow, "
    "no ground plane, no floor line, no props, no text, no watermark, no border."
)

LOOKS = {
 "iron_reaper": dict(
   ref="armor_ref_01_green_skulls.jpg",
   look=("blackened steel heavy plate with a silver skull motif: four polished silver skulls with glowing green eyes set into "
         "the chest plate, the belt and both pauldrons, cold green flame wisps curling off the shoulders, hanging chains from the "
         "pauldrons and belt, a dark green cloth scarf wrapped at the collar with the hood down, a ribbed chest plate, heavy "
         "layered pauldrons, thick vambraces, plated gauntlets, a wide segmented belt, heavy cuisses and greaves"),
   tiers={1:"Tier 1: blunt and heavy, thick unornamented plates, wide simple pauldrons, low collar, cold red rim only.",
          2:"Tier 2: raised gorget, a second rib plate layer, ridged reaper ribs, heavier gauntlets, red rim with dull heat in the cracks.",
          3:"Tier 3: tall spiked gorget, layered shoulder plates rising into a rib cage, segmented plate skirt, gold fracture lines on chest, ribs and both forearms, red and violet rim with heat in the plate edges."}),
 "night_stalker": dict(
   ref="armor_ref_02_grey_gems.jpg",
   look=("close-fitting dark gunmetal plate, sleek and smooth, faceted amber diamond gems set into the chest, both pauldrons, "
         "the bracers and the belt, no flame and no glow beyond the gems, matte light-absorbing surface, wrapped collar, thin "
         "layered shoulder plates, wrapped forearms and hands, a low belt, wrapped thighs and slim boots"),
   tiers={1:"Tier 1: mostly cloth and thin leather with a few small plates, matte and light-absorbing, faintest red edge light.",
          2:"Tier 2: overlapping cloth wraps, thin segmented plates down the spine and ribs, wrapped hands with claw-like fingertips, one thin gold thread on a seam, restrained violet bleed.",
          3:"Tier 3: dense layered cloth with narrow articulated plates, a long torn scarf falling from the collar, sharp plated points at elbows and knees, gold fracture lines on the chest and near forearm, red and violet rim."}),
 "infernal": dict(
   ref="armor_ref_05_red_flame_full.jpg",
   look=("blackened plate armor built around a red flame core: a faceted red diamond set into the centre of the chest, "
         "red flame licking off the shoulders, forearms and the torn edges of a layered plate skirt, heavy spiked pauldrons, "
         "plated gauntlets and boots"),
   tiers={1:"Tier 1: black plate, a restrained red flame aura, the red diamond core clearly visible, a full body with a layered plate skirt, red rim only.",
          2:"Tier 2: black and red plate with bright orange-gold flame rising from the chest and pauldrons, heavy spiked pauldrons, a skirt of torn flame-edged plates, wider ember channels across chest, pauldrons and thighs.",
          3:"Tier 3: black plate split by bright orange lava cracks, molten glow through the chest and abdomen, spiked pauldrons, ragged torn lower edge with embers drifting below the plate, cracked edges glowing dull red, faint heat shimmer along the seams."}),
 "void_sovereign": dict(
   ref="armor_ref_06_blue_wave.jpg",
   look=("deep blue plate with a glowing cyan wave crest across the chest, cyan lightning cracks branching down the torso, "
         "arms and legs, jagged crest-like pauldrons, a layered blue plate skirt, plated gauntlets and boots"),
   tiers={1:"Tier 1: deep blue plate with a small wave crest, few cracks, restrained cyan glow.",
          2:"Tier 2: larger wave crest, cyan lightning cracks spreading across the torso and forearms, jagged pauldrons.",
          3:"Tier 3: full wave crest across the chest, dense cyan lightning cracks down arms and legs, layered blue plate skirt with torn glowing edges, cold cyan and violet rim."}),
 "shadow_hunter": dict(
   ref=None,
   look=("dark grey plate over layered black leather: a purple crescent emblem set in the chest, purple lightning cracks "
         "running along the arms and legs, a purple cape falling from the shoulders, a hooded shoulder mantle pulled back off "
         "the head, a close-fitting segmented chest guard, leather forearm bracers, a narrow belt with pouches, reinforced thigh "
         "guards and tall laced boots"),
   tiers={1:"Tier 1: practical and worn, minimal ornament, plainly cut plates, visible scuffs, faint red rim only.",
          2:"Tier 2: strapped plates on shoulders and thighs, a second leather layer over the chest, thin lines along the seams, stronger red rim.",
          3:"Tier 3: full layered plate over leather, articulated shoulders and thighs, a short torn purple cloak on one shoulder, crisp fracture lines across the chest and near forearm, red and violet rim."}),
}

def main():
    index = {}
    for fam, d in LOOKS.items():
        for tier in (1, 2, 3):
            key = f"armor_{fam}_t{tier}"
            parts = [
                "Showcase still of a single character, the armour set presented in full.",
                f"Character: {IDENTITY}.",
                f"He wears the {fam.replace('_',' ').title()} armour set. Construction: {d['look']}.",
                d["tiers"][tier] + ".",
                "The head is bare, no helmet, no visor, and the hair stays fully visible.",
                "The face stays in deep shadow with no readable features, exactly as in the reference character.",
                COMPOSITION,
            ]
            text = " ".join(parts)
            with open(os.path.join(OUT, key + ".txt"), "w") as f:
                f.write(text + "\n")
            index[key] = key + ".txt"
    # keep weapon/base entries in the index
    p = os.path.join(OUT, "_index.json")
    old = json.load(open(p))
    old.update(index)
    json.dump(old, open(p, "w"), indent=1)
    print("wrote", len(index), "armor prompts")

if __name__ == "__main__":
    main()
