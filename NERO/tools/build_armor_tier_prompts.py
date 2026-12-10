#!/usr/bin/env python3
"""Build the fifteen armour tier prompts, one file per family per tier, and stamp them.

The structure is the weapon tier prompt's, because that structure is what survived tonight: what this file is and what
it is not, the character identity as a lock, the parts this tier must show, the construction verbatim from his brief, the
tier line that overrides any other material wording, the light paragraph or the sentence that says the armour carries
none, the negatives, the build ratios, and the framing. What is different is the subject: a full figure wearing the set,
not an object alone, so the framing clause is the figure's and the size fact is the body's ratios rather than an extent.

Nothing here reads a rule off prose. The tier a family's light arrives at is armor_model.LIGHT_FROM_TIER, the words that
name the top tier's large change are armor_model.LARGE_CHANGE_AT_3, and the rim light is the character's constant rather
than a tier step.
"""
import hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import armor_model as A
import prompt_stamp as S

OUT = os.path.join(ROOT, "NERO", "prompts", "armor_tiers")
MANIFEST = os.path.join(ROOT, "NERO", "manifests", "armor_tier_stamps_2026-12-10.json")
MANIFEST_REL = "NERO/manifests/armor_tier_stamps_2026-12-10.json"


def stamp_of(text):
    return S.sha(text)


def sources():
    """The files this text is generated from, hashed as they are now, so the prompt can name them in its own header."""
    return [("armour_model", "NERO/tools/armor_model.py", S.source_hash(os.path.join(HERE, "armor_model.py")))]


def body_for(fam_id, tier):
    fam = A.entry(fam_id)
    L = []
    a = L.append
    a("ACCEPTANCE IS NOT IN THIS FILE. A generated prompt means the tier is ready to draw, never that the tier is")
    a("accepted. The verdict lives in NERO/manifests/armor_manifest.json and its record beside it; draw from this")
    a("prompt and do not read it as a pass.")
    a("")
    a("NERO armour tier showcase: %s, tier %d." % (fam["name"], tier))
    a("")
    a("Full body, front-facing, from the top of the hair to the soles of the boots, standing in a neutral showcase")
    a("stance with the arms slightly away from the body and both feet planted shoulder width apart, looking toward")
    a("the viewer. He stands on nothing: no floor, no horizon, no line at the soles and no shadow under the feet, and")
    a("the figure floats on the white with air below the boots. Both hands are empty and plated: this sheet is the")
    a("character and the armour, and each family's weapon arrives with its own showcase. This is a selection and")
    a("inventory screen pose, not a gameplay frame. 1024x1024, one figure only, no text, no border.")
    a("")
    a("CHARACTER IDENTITY LOCK. It is the same character in every family and every tier: %s." % A.CHARACTER)
    a("")
    a("THE SET AT THIS TIER, and every part below is required in the drawing. A part that is missing, replaced or")
    a("substituted is a failure of the drawing, not a variation of the tier.")
    for i, p in enumerate(A.parts_for_tier(fam_id, tier), start=1):
        a("%2d. %s" % (i, p))
    a("")
    a("CONSTRUCTION, verbatim from his brief for this family. The list above says which parts are on the figure at")
    a("this tier; this says what the set is made of and how it is built. Both hold.")
    a("")
    a(fam["construction"] + ".")
    a("")
    a("TIER, and it overrides any other material wording: T%d %s." % (tier, fam["tiers"][tier]))
    a("The colour of this family's own light is the same at every tier it appears; what changes between tiers is how")
    a("much of the armour carries it. The red rim on the viewer's left and the violet rim on the viewer's right are")
    a("the character's own lighting and are the same at every tier: they are not this set's light and no tier adds to")
    a("them.")
    a("")
    a(A.BODY_RULE)
    a("")
    if A.light_from_tier(fam_id) is None:
        a("The armour carries no light of its own at this tier, and it never does: %s." % fam["glow"][tier])
        a("A glow, a flame or a light of this set's own anywhere on the plate is a failure of the drawing rather than a")
        a("choice of finish.")
    elif tier < A.light_from_tier(fam_id):
        a("The armour carries no light of its own at this tier. This family's light arrives with a part the ladder adds")
        a("above it, so the plate is cold and unlit: %s." % fam["glow"][tier])
    else:
        a("The armour's own light is %s." % fam["glow"][tier])
    a("")
    a("Not in the drawing: %s." % "; ".join(fam["negatives"]))
    a("")
    a("BUILD, as ratios of body height, measured on the approved war_hammer master with the instrument in")
    a("character_drift.py: %s." % A.RATIOS)
    a("")
    a("FRAMING IS NOT STATED AS A FIT NUMBER HERE. The whole figure inside the canvas, the clear margin above the")
    a("hair and below the boots, and the scale against the rig are set by the family's fit record and applied by the")
    a("fit step; this prompt states no framing number, because a sentence the model can ignore is not a fit.")
    a("")
    a("Background: a completely plain pure white studio background (#FFFFFF), no gradient, no floor, no horizon, no")
    a("cast shadow, no vignette, no grid, no text, no labels, no watermark, no border. The subject is lit so its")
    a("edges stay clean against white, ready for a straight alpha key.")
    return "\n".join(L)


def paths():
    return [(fam_id, tier, os.path.join(OUT, "%s_t%d.txt" % (fam_id, tier)))
            for fam_id in A.ORDER for tier in (1, 2, 3)]


def check():
    """Every file's header against its own body and against the sources it names, in both directions.

    A header that agrees with its body but names a source that has moved on is a stale prompt, and that is the failure
    the 640 stale frame prompts made: their text looked consistent and their own header named a weapon block that no
    longer existed. So both are checked, and neither is inferred from the other.
    """
    src = sources()
    problems = []
    for fam_id, tier, path in paths():
        if not os.path.exists(path):
            problems.append("%s: missing" % path)
            continue
        side = S.read_sidecar(path)
        if side is None:
            problems.append("%s: no stamp beside it, so whoever holds it cannot tell which text it is" % path)
            continue
        body = open(path).read().rstrip("\n")
        if S.sha(body) != side.get("stamp"):
            problems.append("%s: its sidecar says %s and the file hashes to %s - the file was edited by hand"
                            % (path, side.get("stamp"), S.sha(body)))
        for label, rel, h in src:
            said = (side.get("built_from") or {}).get(label, {}).get("hash")
            if said != h:
                problems.append("%s: built from %s %s, but that file is now %s - the text is stale"
                                % (path, label, said, h))
    for p in problems:
        print("FAIL " + p)
    print("\nheaders: %d files, %d problems" % (len(paths()), len(problems)))
    return 1 if problems else 0


def main():
    if "--check" in sys.argv:
        return check()
    os.makedirs(OUT, exist_ok=True)
    src = sources()
    rows, written, kept = [], 0, 0
    for fam_id, tier, path in paths():
            body = body_for(fam_id, tier)
            st = stamp_of(body)
            text = S.render(body, src, MANIFEST_REL)
            old = open(path).read() if os.path.exists(path) else None
            if old != text:
                open(path, "w").write(text)
                written += 1
            else:
                kept += 1
            # the provenance lives beside the prompt, never inside it: a prompt file is the thing a lane feeds to
            # the model, and a header in it goes to the model with the instructions
            S.write_sidecar(path, body, src, MANIFEST_REL,
                            prompt_rel="NERO/prompts/armor_tiers/%s_t%d.txt" % (fam_id, tier))
            rows.append({"family": fam_id, "tier": tier, "stamp": st,
                         "path": "NERO/prompts/armor_tiers/%s_t%d.txt" % (fam_id, tier),
                         "stamp_is": "sha256 of the prompt file's own text, first twelve characters, recorded "
                                     "beside the prompt in its .stamp.json",
                         "built_from": {label: h for label, _, h in src},
                         "light_from_tier": A.light_from_tier(fam_id), "hue": A.hue(fam_id),
                         "large_change_at_3": A.entry(fam_id)["large_change_at_3"]})
            print("%-15s t%d  stamp %s" % (fam_id, tier, st))
    print("\narmour tier prompts: wrote %d, kept %d" % (written, kept))
    problems = check()
    if problems:
        print("the files just written do not pass their own header check")
        return problems
    doc = {"_what": "The fifteen armour tier prompts, stamped, with the declarations each was built from.",
           "_rule": "His description is the authority and the ladder never overrides it. Tier 2 is contained; the top "
                    "tier changes a large part of the picture in a way that belongs to that armour. Colour is constant "
                    "between tiers. The rim light is the character's, not a tier step. A family with no light of its own "
                    "declares none.",
           "_superseded": "Motifs present in the earlier prompt build and absent from his description of these families, "
                          "dropped: " + "; ".join(A.SUPERSEDED) + ".",
           "sets": rows}
    json.dump(doc, open(MANIFEST, "w"), indent=1)
    print("manifest: " + MANIFEST_REL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
