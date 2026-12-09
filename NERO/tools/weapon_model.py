#!/usr/bin/env python3
"""One weapon description per family, in the shape a prompt can be built from.

Written because the prompt generator held the weapon in three places at once: a single global
`GLOW = "violet and purple"` that applied to every family, a grip line built as `{hands}-handed, {grip}`
that produced "two-handed, no handle" for a hand-mounted weapon, and a WEAPON_LOCK paragraph that said the
weapon was "dark metal and dark shaft with the thin bright edge the reference shows, and nothing else" while
the glow line above it asked for violet. Three statements about one object, none of them derived from the
reference, is how every weapon in the set came back in the armour's palette.

THE MODEL, which is main's ruling of 2026-12-09: a family carries a list of one or more weapon objects, each
with its own mount, plus an optional connector between objects.

  mount "haft"  a hafted object, gripped in one or two places along the haft
  mount "hand"  a hand-mounted object with no haft at all
  connector     a chain or similar between two objects, carrying per-frame slack

That one shape covers the six hafted families, War Claws' single hand mount, a future pair, and Twinblade's
chained pair. The prompt lines about grip, haft and hand count are derived from it here, and a family with no
haft gets no haft sentence rather than a defaulted one.

Every entry is written from that family's block in `NERO/docs/weapon_blocks/`, which is written from the
reference image in `NERO/reference/weapons/`. The block is the prose; this is the same read in the form the
generator needs. If they disagree, the block wins and this file is corrected.
"""

GOLD_VEIN = "gold fracture veins or gold etching anywhere on the weapon"

FAMILIES = {
    "shadow_blade": dict(
        objects=[dict(name="greatsword", mount="haft", hands=1)],
        connector=None,
        glow="red",
        grip="one hand on the short grip, the free hand balances and defends",
        finish=("charcoal and black steel, black ornament on the guard, red glowing fissures through the "
                "blade body, a red-glowing fuller, and a red core in the centre of the guard"),
        identity="one broad straight greatsword with a horned winged guard and red fissures",
        negatives=[GOLD_VEIN, "violet, purple or teal light", "a second glow colour besides red"],
    ),
    "twin_fangs": dict(
        objects=[dict(name="dagger", mount="haft", hands=1), dict(name="dagger", mount="haft", hands=1)],
        connector=None,
        glow="orange flame",
        grip="one dagger in each hand, each hand on its own grip",
        finish=("two mirrored single-edged flame blades, white-hot at the core with an orange flame edge, "
                "gilt scrollwork handles with a beast head at the top end, a deep blue cabochon in a round "
                "gold boss at the pommel"),
        identity="two mirrored flame daggers with gilt scrollwork and a blue cabochon",
        negatives=[GOLD_VEIN + " (this family's gold is built filigree metal, not a glowing vein)",
                   "red, violet or teal light", "a third blade", "wrapped cord grips"],
    ),
    "void_spear": dict(
        objects=[dict(name="spear", mount="haft", hands=2)],
        connector=None,
        glow="violet, with a glowing pink-red core in the socket",
        grip="both hands on the haft at spaced positions, the full length visible",
        finish=("pale lavender-violet blade with an openwork lattice, a dark violet filigree collar socket, "
                "two ravens perched on the collar, a thin dark violet haft wrapped in thorned vines with "
                "purple lotus-like blooms, and a violet flame coil at the butt"),
        identity="a violet spear with ravens on the collar and lotus blooms on a vine-wrapped haft",
        negatives=[GOLD_VEIN, "orange or red-orange flame", "teal light", "a metal butt cap"],
    ),
    "soul_reaper": dict(
        objects=[dict(name="scythe", mount="haft", hands=2)],
        connector=None,
        glow="red",
        grip="both hands on the haft, a forearm apart",
        finish=("a black scythe blade with red veining and a bright red cutting edge, about ten "
                "backward-swept barbs on the blade's outer spine and nowhere else, spaced along the whole "
                "spine from the crown to near the tip, "
                "longest near the crown and shortening toward it, the spine clean between them and "
                "never bare for half its length, a jagged spiked crown with a red core whose long thin "
                "spikes radiate past the spine with two crescent counter-blades, five thin dark chain strands "
                "hanging from the crown, every pendant the same object, a four-pointed spiked star in red and "
                "black with a ring link above it and one long tapering spike below, and no dagger and no "
                "cross anywhere: from left to right a short strand from the left horn ending in a small "
                "spiked star, two long strands, left and centre, each ending in the large four-pointed "
                "spiked star pendant, a right-hand strand carrying two small star ornaments along its "
                "length and ending in a point, and a lower right strand ending in a small star, every chain "
                "attached to the weapon, "
                "torn crimson ribbons that begin at "
                "the crown and wrap the haft, torn and still, a dark haft that carries spiked star clusters "
                "at intervals down its length, each a small knot of short thorn spikes round a glowing red "
                "centre, one at the crown, then four below the chains spaced unevenly down the haft: one a "
                "little below the chains, one near the middle, one in the lower third, and the last just above "
                "the spiked ferrule point at the butt, the crimson ribbons wrapping the haft between them, with "
                "no gold, bronze or cream veining or etching on it"),
        identity="one deep-curved scythe with a barbed spine, chains and crimson ribbons",
        negatives=[GOLD_VEIN, "violet or purple light", "a white metal rim", "a hooked or double-curved blade"],
    ),
    "war_hammer": dict(
        objects=[dict(name="hammer", mount="haft", hands=2)],
        connector=None,
        glow="red",
        grip="both hands on the haft with leverage-appropriate spacing",
        finish=("dark plum-charcoal head with a blunt octagonal striking face, a cluster of dark spikes "
                "crowning the poll, outward-flaring plated flanges on the cheek carrying their own spikes, "
                "a snarling beast motif with a red core behind filigree, a crimson cord-wrapped grip between "
                "collars, and a spiked faceted pommel"),
        identity="one heavy hammer with a blunt octagonal face, a spiked poll and a red core",
        negatives=[GOLD_VEIN, "violet or teal light", "a second striking face", "a plain cylindrical pommel"],
    ),
    "doom_axe": dict(
        objects=[dict(name="axe", mount="haft", hands=2)],
        connector=None,
        glow="teal-cyan",
        grip="both hands on the haft for leverage",
        finish=("a deep blue-steel single-bit crescent with pale teal-cyan filigree scrollwork and a pale "
                "cyan-white edge, teal-cyan flame licking off the outer edge, a skull collar with a spiked "
                "finial, a second skull boss at the haft top, a thin blue-black haft, and a faceted butt cap "
                "holding a diamond blue gem"),
        identity="one single-bit crescent axe with a skull collar and teal flame off the outer edge",
        negatives=[GOLD_VEIN, "red or violet glow", "a double-bit head", "a second blade"],
    ),
    "war_claws": dict(
        objects=[dict(name="forearm gauntlet", mount="hand", hands=1)],
        connector=None,
        glow="cyan to teal",
        grip="no handle: the gauntlet mounts over the near hand and forearm, and the far hand carries no "
             "claw assembly",
        finish=("cobalt-blue overlapping scale plates over forearm and hand, a pincer of two crystal claws "
                "at the fingertip end, a long sweeping upper claw and a shorter lower hook closing toward "
                "each other, one swept horn at the elbow end, and jagged branching cyan seams"),
        identity="one forearm gauntlet carrying a two-claw pincer with an elbow horn",
        negatives=[GOLD_VEIN, "red or violet light", "steel claws", "a row of three straight spikes",
                   "a matching second gauntlet", "a haft or handle of any kind"],
    ),
    "twinblade": dict(
        objects=[dict(name="crescent kama", mount="haft", hands=1),
                 dict(name="crescent kama", mount="haft", hands=1)],
        connector=dict(kind="chain", between=[0, 1],
                       rule="the chain touches both blades in every frame and never trails into empty space"),
        glow="blue-white, with a glowing blue rune on each blade",
        grip="one hand on each short grip, the chain running between the two blades",
        finish=("two black crescent kama blades with a bright blue-white inner edge, a hooked rear spur, a "
                "glowing blue rune on each flat, purple-wrapped grips over a violet-blue core, spiked star "
                "head end weights with blue tassels, and dark link chains between them"),
        identity="two black crescent kama joined by a chain",
        negatives=[GOLD_VEIN, "red or violet glow", "a straight blade", "a central grip or shaft",
                   "a detached blade", "a chain that trails into empty space"],
    ),
}


def entry(fam_id):
    """The model entry for one family, refusing by name rather than defaulting to a template."""
    try:
        return FAMILIES[fam_id]
    except KeyError:
        raise SystemExit("weapon_model: no entry for %r. A family without an entry has no weapon "
                         "description, and defaulting one to a template is how every weapon in the set "
                         "came back in the armour's palette." % fam_id)


def framing_clause(fam_id):
    """The framing sentence, shared by the frame and showcase generators.

    A weapon taller or wider than the figure holding it is the case the old sentence missed: it asked
    for the figure inside the frame, so a crown or a claw rig could leave the canvas and still satisfy
    the words. This asks for the weapon, with headroom on both ends of it.
    """
    return ("Framing: the figure and the weapon inside the frame together, the weapon held as the grip "
            "sentence says, the frame sized around the pair with clear space above the highest point of "
            "the weapon and below the lowest point of the figure. A scythe, an axe or a claw rig reaches "
            "higher or wider than the figure carrying it, so the pair fills the frame as one silhouette. "
            "Nothing is enlarged at the figure's expense: the figure keeps its build and its footing, and "
            "the weapon gets its headroom by the frame being sized around both.")


def glow(fam_id):
    return entry(fam_id)["glow"]


def finish(fam_id):
    return entry(fam_id)["finish"]


def negatives(fam_id):
    return entry(fam_id)["negatives"]


def identity(fam_id):
    return entry(fam_id)["identity"]


def has_haft(fam_id):
    return any(o["mount"] == "haft" for o in entry(fam_id)["objects"])


def connector(fam_id):
    return entry(fam_id)["connector"]


def grip_sentence(fam_id):
    """The grip or mount sentence, derived from the object list and never defaulted to a haft."""
    e = entry(fam_id)
    objs = e["objects"]
    if e["connector"]:
        return "%s. The %s connects them: %s." % (e["grip"], e["connector"]["kind"],
                                                  e["connector"]["rule"])
    if all(o["mount"] == "hand" for o in objs):
        return "%s. There is no haft and no grip section anywhere on it." % e["grip"]
    if len(objs) == 1 and objs[0]["hands"] == 1:
        return "%s. One hand only, not two." % e["grip"]
    return e["grip"] + "."


def hands_clause(fam_id, lead_x, lead_y, rear_x, rear_y):
    """The limb-spec clause for where the hands are, in the terms the weapon actually has.

    A hafted family keeps the forearm-apart-on-the-haft phrasing. A hand-mounted family has no haft, and a
    chained pair has two grips, so the clause changes rather than the family being described with a haft it
    does not own.
    """
    e = entry(fam_id)
    if e["connector"]:
        return (f"lead hand x={lead_x} y={lead_y} on the first grip, rear hand x={rear_x} y={rear_y} on the "
                f"second grip, the chain between the two blades")
    if not has_haft(fam_id):
        return (f"lead hand x={lead_x} y={lead_y} inside the gauntlet, rear hand x={rear_x} y={rear_y} "
                f"free at the side, and no haft anywhere in the frame")
    if rear_x is None:
        return f"lead hand x={lead_x} y={lead_y}, one hand only on the haft"
    return f"lead hand x={lead_x} y={lead_y}, rear hand x={rear_x} y={rear_y}, hands a forearm apart on the haft"


def stays_clause(fam_id):
    """How the weapon stays with the figure, which is not "in the hands" for every family."""
    e = entry(fam_id)
    if e["connector"]:
        return ("The two blades stay on the chain in this frame: the chain touches both of them, neither "
                "detaches, neither floats free, neither lies on the ground, and there is no third blade.")
    if not has_haft(fam_id):
        return ("The gauntlet stays on the near arm in this frame: it never detaches, never floats free, "
                "never lies on the ground, is never left standing beside him, and the far hand carries no "
                "second assembly.")
    return ("The weapon stays gripped in the hands in this frame: it never detaches, never floats free, "
            "never lies on the ground, is never left standing beside him, and there is only one weapon in "
            "the image.")


def lock_paragraph(fam_id):
    """The weapon identity lock, built from the model instead of asserting one finish for every family."""
    e = entry(fam_id)
    negs = "; ".join(e["negatives"])
    return (
        "WEAPON IDENTITY LOCK. The weapon is the one named above and it is the same object in every row of "
        f"this family. Its material, finish and colour are fixed by the reference: {e['finish']}. The family "
        f"is {e['identity']}. Nothing else appears on it. Never add {negs}. No frame may render it in a "
        "different material, finish or colour from any other row of this family, and the only light on it is "
        "its own, as named above. It is in the hands in every row of this family: never detached, "
        "never floating free, never lying on the ground, never standing beside him as a second object, "
        "and the hands are closed on it.")


if __name__ == "__main__":
    import sys
    fams = sys.argv[1:] or sorted(FAMILIES)
    for f in fams:
        print("==", f)
        print("  glow:", glow(f))
        print("  grip:", grip_sentence(f))
        print("  haft:", has_haft(f), " connector:", bool(connector(f)))
