#!/usr/bin/env python3
"""Lean showcase prompts: the features that identify a weapon, stated as structure, and nothing else.

Ordered by main on 2026-12-09 after soul_reaper took twelve draws and closed at c6704d9d: the soul_reaper
showcase prompt had reached 11762 characters and every fix displaced another feature, so the next weapon is
written at about half that length, with only the identifying features, structural anchors only, and secondary
placement left free.

This is deliberately a separate generator rather than a mode inside build_prompts.py. The 44-master pipeline
keeps writing what it writes; this writes an experimental prompt beside it, so nothing that already has
lineage changes underneath it. If a lean prompt converges in one or two draws, the lean becomes the standard
and this file becomes the thing the pipeline calls.

What "lean" means here, concretely:
  - the weapon is described once, not three times (the long prompts state it in the body, again inside
    WEAPON IDENTITY LOCK, and a third time as an identity line)
  - the character is described once, in the clauses that are visible in a showcase pose
  - framing is stated once, not as a Framing paragraph and again as a Canvas paragraph
  - negatives appear once, in the sentence they belong to
  - no count is stated without a station it can be drawn at, and no station is stated where placement does
    not identify the weapon: an unfitted count is dropped rather than left standing (MASTER_METHOD.md, "a
    count that cannot fit is a count that will be dropped")
  - repetition is cut, prevention is not. The first lean version dropped the green-screen clause as a
    restatement of "white background" and the draw came back reaching for a keying green; it was the only
    sentence stopping that. See MASTER_METHOD.md, "a specific negative prevents and a vague one does not"
  - the margin is a number, not the phrase "clear margin". Both prompts of the void_spear comparison failed
    the frame gate with the phrase in them, one with the blade tip 3 px from the top edge and one clipping a
    tip and a foot

Usage:
  python3 NERO/tools/lean_prompt.py void_spear
  python3 NERO/tools/lean_prompt.py --all
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prompt_stamp as S

FAMILIES = {}

FAMILIES["void_spear"] = """NERO weapon showcase pose: Void Spear, tier 1.

Front-facing, full-body showcase pose of NERO holding the Void Spear, looking toward the viewer. The whole
figure from the crown to both soles, and the whole weapon including its outermost point, are inside the frame
together with at least 20 px of plain white below the top edge of the 1024 canvas, the soles at y=968, and a band of plain white about one twentieth of the canvas height above the content and again below the soles; nothing touches or crosses an edge. Both hands are on the haft
at spaced positions with the full length of the spear visible. This is a shop and upgrade screen pose.

The weapon: a long narrow closed spire blade, pale lavender-pink, about a quarter of the spear's height,
carrying a long diamond-shaped window down its centre filled with glowing red-pink lightning-crack lines; its
edges mostly smooth with a few small nicks of uneven size and spacing and never a repeating notch; two short
pointed flares where the blade meets the collar. Below the blade, a dark violet openwork filigree collar of
swirling vine-like curls with a glowing pink-red keyhole core at its centre and one curved claw hook at each
side. Two ravens perched on the collar, one each side, facing inward with their wings raised and spread,
purple-black with a violet sheen. A thin straight mauve haft, wrapped the whole way down in a thorned vine
carrying purple lotus-like blooms, a small ornate silver ring sleeve at its top and a small ornate spiked
ferrule low on it. Where the blooms sit along the vine is left free.

The weapon's own light is violet: red-pink inside the blade window and in the collar core, and a violet-pink
flame coil on the lower haft. No gold on the weapon, no orange, no teal, and only one weapon in the image.

The character, the same NERO in every row: a bare head, no hood, helm, horn, visor or mask, the face in
shadow with no readable features; spiky black hair with a violet underlayer that reads as spikes in
silhouette; a cap plate with a raised crest and four layered lames below it on each shoulder, four long spikes
along each pauldron's outer edge, the right pauldron larger; matte black plate with thin gold fracture lines
on the armour and never on the weapon; black plated gauntlets with no bare skin; a high dark collar with a red
lining on the near side and a violet lining on the far side; a ragged waist wrap and a torn skirt. Red rim
light on the near side and violet on the far side, and no other light on the figure. The hands stay closed on
the haft and the figure carries the weapon's weight.

Background and canvas: a plain pure white studio background, no gradient, no floor, no cast shadow, no
vignette, no grid, no text and no border. The subject is lit so its edges stay clean against white, ready for
a straight alpha key: no green screen and no dark backdrop, because green turns the black plate black-on-black
and a dark key eats the shadowed face and the torso. 1024x1024, one subject only.

Margin, stated as a number: at least 40 px of clear canvas on every side, measured to the outermost pixel of
the figure and of the weapon, which is the gate's own floor. The blade tip is the highest point in this pose,
so the headroom is set by the tip and not by the crown, and the soles are the lowest point.
"""


FAMILIES["war_claws"] = """NERO weapon showcase pose: War Claws, tier 1.

Front-facing, full-body showcase pose of NERO wearing the War Claws on one armoured forearm, looking
toward the viewer. The whole figure from the crown to both soles, and the whole weapon including the elbow
horns and the claw tips, are inside the frame together with at least 20 px of plain white below the top edge of the 1024 canvas, the soles at y=968, and a band of plain white about one twentieth of the canvas height above the content and again below the soles; nothing touches or
crosses an edge. The armoured forearm is held forward with the hand closed into a fist so the claws read in
silhouette. This is a shop and upgrade screen pose.

The weapon, one piece worn on one arm: an armoured forearm gauntlet running from the elbow to a closed
knuckled hand, dark navy-black plate with a cobalt-blue scale texture. Long angular hexagonal outlines of
glowing cyan seam run down the length of the shell, joined by thin branching cracks. At the elbow end two curved horns with glowing cyan edges. At its knuckle end four claws of glowing cyan-white crystal emerge: the three long claws occupy the left of the
claw row and the hooked claw the right, its tip curving back toward them, as the reference shows. The other hand wears the
same plain black plated gauntlet as the rest of the costume and carries no claw assembly.

Colour: deep cobalt and near-black navy plate, cyan to teal glow in the seams, in the horn edges and in the
claw crystal, the blue scale reading as surface colour and not as glow. No gold anywhere on the weapon, no red,
no violet, no white metal rim, no aura and no smoke.

The frame: the whole weapon inside the picture, with white showing on all four sides and nothing touching or
crossing an edge.

The character, the same NERO in every row: a bare head, no hood, helm, horn, visor or mask, the
face in shadow with no readable features; spiky black hair with a violet underlayer that reads as
spikes in silhouette; a cap plate with a raised crest and four layered lames below it on each
shoulder, four long spikes along the edge of each pauldron away from the head, the pauldron at the
left of the image the larger; matte black plate with thin gold fracture lines on the armour and
never on the weapon; black plated gauntlets with no bare skin; a high dark collar with a red lining
on the left and a violet lining on the right; a ragged waist wrap and a torn skirt. Red rim light
runs along the left edge of the armour and violet along the right edge, and the light stops at the
weapon: it lights the plate, the pauldron and the gauntlet cuff, and the weapon's own cyan runs
unbroken where it meets the arm. No other light on the figure.

Background and canvas: a plain pure white studio background, no gradient, no floor, no cast shadow, no
vignette, no grid, no text and no border. The subject is lit so its edges stay clean against white, ready for
a straight alpha key: no green screen and no dark backdrop, because green turns the black plate black-on-black
and a dark key eats the shadowed face and the torso. 1024x1024, one subject only.
"""

def out_path(fam):
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.abspath(os.path.join(here, "..", ".."))
    return os.path.join(root, "NERO", "prompts", "weapon_showcase_lean", "%s.txt" % fam)


def write(fam):
    text = FAMILIES[fam]
    path = out_path(fam)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # The text of these two lives in this file, so this file is the source a holder has to compare against.
    src = [("lean_prompt", "NERO/tools/lean_prompt.py",
            S.source_hash(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lean_prompt.py")))]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(S.render(text, src) + "\n")
    S.write_sidecar(path, text, src)
    return path, len(text)


def check(fams=None):
    """Builder output against the file on disk, family by family. Exit non-zero on any drift.

    Written after a rim-light edit aimed at war_claws landed in the void_spear spec instead, because both
    families carried the same character paragraph and the replace took the first match. void_spear's prompt
    file was the record of a drawn and accepted master, and regenerating it would have rewritten that record
    with a clause that had never been drawn. A builder and a file that disagree are a defect even when nothing
    has regenerated yet: the next regeneration is the one that does the damage.
    """
    import re
    fams = fams or sorted(FAMILIES)
    bad = 0
    for fam in fams:
        path = out_path(fam)
        if not os.path.exists(path):
            print("%-12s NO FILE at %s" % (fam, path)); bad += 1; continue
        on_disk = open(path, encoding="utf-8").read()
        built = FAMILIES[fam]
        if on_disk == built:
            print("%-12s in sync, %d characters" % (fam, len(on_disk)))
        else:
            a = re.sub(r"\s+", " ", on_disk); b = re.sub(r"\s+", " ", built)
            print("%-12s DRIFT: file %d chars, builder %d chars, text differs=%s"
                  % (fam, len(on_disk), len(built), a != b))
            bad += 1
    return bad


def main(argv):
    if "--check" in argv:
        return 1 if check([a for a in argv[1:] if not a.startswith("-")]) else 0
    fams = argv[1:] or ["void_spear"]
    if fams == ["--all"]:
        fams = sorted(FAMILIES)
    for fam in fams:
        if fam not in FAMILIES:
            raise SystemExit("no lean spec for %r; specs live in %s" % (fam, __file__))
        path, n = write(fam)
        print("%s: %d characters -> %s" % (fam, n, path))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
