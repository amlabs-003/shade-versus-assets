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

# Narrowed 2026-12-10: the sentence was written to stop a glowing gold vein reading as the weapon's light,
# and pasted into all eight families it also forbade gold as a built material, which six families' own tier
# lines ask for and which is twin_fangs' whole identity. A negative has to be about the thing it was written
# against; a blanket sentence copied into eight families forbids six families' own brief.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nero_cells as NERO_CELLS

GOLD_VEIN = ("gold fracture veins or gold etching anywhere on the weapon, and the armour's gold veins, which "
             "are the armour's identity and not this weapon's")

# twin_fangs' block allows gold filigree metal and forbids only the armour's gold veins, and main ruled the block
# line narrowed to say so (2026-12-10). Its negative is therefore not the shared sentence: the same words applied
# here would delete the gold scroll engraving and the gold filigree handle that block requires.
GOLD_VEINS_ONLY = ("gold fracture veins or gold etching anywhere on the weapon, but not gold filigree metal; the "
                   "armour's glowing gold veins are the armour's identity and not this weapon's")

FAMILIES = {
    "shadow_blade": dict(
        objects=[dict(name="greatsword", mount="haft", hands=1)],
        connector=None,
        glow="red",
        grip="one hand on the long slender hilt rod, the free hand balances and defends",
        finish=("charcoal-violet and black steel with a black central fuller and red fissures cracking through "
                "the blade body, a broad shield-shaped openwork guard with side wings in black with violet-grey "
                "highlights, pierced by openwork voids of irregular size and shape, carrying on its hilt "
                "side two long horns sweeping along the hilt rod and curving inward over it, with a dense crest "
                "of shorter curved spikes between them, "
                "those spikes of clearly varying length, unevenly spaced, larger ones with smaller ones "
                "between them, never a row of similar spikes and never a mirror-identical pair of crests, a cross-shaped burst at the guard centre, a long slender "
                "near-black textured hilt rod set in the guard on the side away from the blade and passing "
                "between the two horns, about a quarter of the sword's length, ending in a small spiked finial, and a "
                "straight blade with no teeth narrowing to a point at its end away from the guard, the fuller "
                "ending near that point in a small diamond shape, leaving the guard on the side opposite the hilt "
                "rod"),
        identity="one broad straight greatsword with a horned winged guard and red fissures",
        identity_parts=[
            'broad shield-shaped openwork guard with side wings, pierced by voids of irregular size and shape',
            'two long horns sweeping along the hilt rod and curving inward over it',
            'crest of shorter curved spikes between the horns, uneven in length and spacing',
            'cross-shaped burst at the guard centre',
            "long slender near-black hilt rod about a quarter of the sword's length, ending in a small spiked finial",
            'straight black blade with no teeth, narrowing to a point',
            'small diamond where the fuller ends near the point',
        ],
        # Tier 1 is unlit in every family: shape is identity, light is the ladder. The burst is identity as a
        # shape and its red is the ladder, the same move the fangs' white-hot core made. Main's ruling of
        # 2026-12-10, because shadow_blade was drawing a lit tier 1 while the fangs drew an unlit one.
        # Main's two-ended ladder, 2026-12-10 02:45: both ends move, because the shipped pair stopped at the blade at
        # both tiers and at arm's length read as the same picture. Tier 2 is now LOWER than what shipped (edge lines and
        # fuller only) and tier 3 is HIGHER (the whole flat, the fissures filled, and the light finally leaving the
        # weapon). The colour is constant across the three; the ladder is amount and extent.
        #
        # In this family's own carriers, on main's ruling 02:46: the ladder starts where his weapon already is. His
        # colour line names the red through the blade body, the cross burst and thin red lines through the guard, and
        # no lit edge, so tier 1 lights the fissures and the guard lines; tier 2 adds the fuller groove and the burst;
        # tier 3 adds the whole flat and lets the light leave the weapon. No place loses light going up, and the block
        # gains no line: the tier 1 lit edge the first build invented is gone.
        tier_parts={2: ["the fuller groove lit red down the blade",
                        "the cross-shaped burst at the guard centre burning red"],
                    3: ["the red light leaving the blade past the tip"]},
        negatives=[GOLD_VEIN, "violet, purple or teal light", "a second glow colour besides red",
                   "an even row of similar spikes on the crown", "a mirror-identical pair of crests",
                   "a crown with a fixed small number of identical spikes"],
    ),
    "twin_fangs": dict(
        objects=[dict(name="dagger", mount="haft", hands=1), dict(name="dagger", mount="haft", hands=1)],
        connector=None,
        glow="orange flame",
        grip="one dagger in each hand, each hand on its own grip",
        finish=("two matched daggers, the same dagger twice with the second turned half a way round, each an "
                "S-shaped double-curved flame blade, white-hot with a pale core and an orange-yellow flame "
                "band along its edges, narrowing to a sharp point at its end away from the handle with a few "
                "small flame tongues standing off the edge and off that point, every one of them continuous with "
                "the blade it comes off and none of them floating free of it, a round gold boss at the blade base holding one large swirled blue "
                "cabochon with a flared gold guard curl and one small gold spur, gold scroll engraving on "
                "the blade base, a crescent-curved gold filigree handle set with small blue enamel inlays "
                "of clearly varying size and shape scattered unevenly through the scrollwork with bare gold "
                "between them, never a regular row of identical panels, and a gold beast or bird head with a "
                "small crest and one blue eye at the handle end"),
        identity="two S-shaped flame daggers with gilt crescent handles and a blue cabochon at the blade base",
        identity_parts=[
            'two matched daggers, the second turned half a way round',
            "S-shaped double-curved blade in the family's flame silhouette",
            'a few small flame tongues standing off the blade edge and off its point, continuous with the blade',
            'round gold boss at the blade base holding one large swirled blue cabochon',
            'flared gold guard curl and one small gold spur at the blade base',
            'crescent-curved gold filigree handle with small blue enamel inlays of varying size',
            'gold beast or bird head with a small crest and one blue eye at the handle end',
        ],
        # Main's ruling of 2026-12-10, on the shape-and-light rule: shape is identity, finish and light are the
        # ladder. The fangs keep their shape, their gold and their blue at every tier; what moves up is the
        # blade's light and finish, so the white-hot core and the orange-yellow band start at tier 2 and tier 1
        # carries the blade's silhouette and its tongues without them.
        # Re-specced 2026-12-10 on main's order (NERO/docs/spec_twin_fangs_light_step_2026-12-10.md). The old
        # part read "white-hot blade with a pale core", which put an amount in the identity list, and an amount in
        # the identity list wins against a tier line that carries less - which is why tier 2 came back as bright as
        # tier 3. The amount now lives in the light sentence for each tier, and the ladder parts carry what each
        # tier adds: the whole-length fire at 2, the hotter core and the fire reaching off the blades at 3.
        # Main's ruling 02:43, correcting the 02:40 spec I had already built: his white-hot blade stands at every
        # lit tier, because our ladder never overrides his description of the weapon, and the two tiers separate on
        # EXTENT alone. So the parts say where the fire is and not how hot it is, and "burning" became "carrying red
        # light" on main's approval: an amount word in a per-set field is the same class as the gold sentence.
        # "carrying red light" rather than "burning", on main's approval: an amount word in a per-set field is the same
        # class as the gold sentence. Tier 1 stays unlit on the declared LIGHT_FROM_TIER, not on this wording.
        # Main's ruling 02:50, after he looked at the delivered pair and said tier 2 and tier 3 were the same picture.
        # The numbers agreed with him: mean luminance 148.4 to 158.5 and bright fraction 0.447 to 0.502 is a real
        # increase that nobody can see, because the only place that changed was the guard and the hilt, which are a
        # small part of the picture. So tier 2 comes DOWN to the cutting edge and tier 3 goes UP until the silhouette
        # itself is on fire: at tier 3 there is flame that is not on the weapon.
        tier_parts={2: ["the flame lit along the cutting edge of each blade"],
                    3: ["the fire over the whole blade and rising past the blade tips outside the weapon's outline"]},
        # One light sentence per tier, because a light sentence that does not change between tiers is a light that
        # does not change: light_step_audit.py reads the generated text and found all eight families giving their
        # lit tiers an identical sentence, which left the tier line as the only thing separating them.
        glow_tier={2: "orange flame, and at this tier it is the cutting edge only: each blade's edge carries it along "
                      "its length with the white-hot core and the pale band, the flats stay the dark charcoal-ember "
                      "material, and the gold fittings carry no fire at all",
                   3: "the same orange flame, and at this tier it covers the whole blade and rises past the tips: the "
                      "cutting edges and the white-hot core and the pale band are all still lit, the fire is on the "
                      "flats as well, flames stand above the blade tips outside the weapon's outline so the silhouette "
                      "itself is on fire, and the gold fittings carry it as well"},
        # "red, violet or teal light" was narrowed to the light source it was written against. Tiers 2 and 3
        # name a red edge, and under the ruling light is the ladder, so a negative banning red as a colour
        # forbids the ladder the family is supposed to climb. Violet and teal stay banned: nothing in this
        # family's identity or its ladder is either.
        # The gold sentence used to carry "(this family's gold is built filigree metal, not a vein)" - a second
        # exemption, in the same shape as the tier-line one, and removed for the same reason: the weapon's own
        # block forbids gold etching anywhere on the weapon, and a negative cannot widen itself. The gold filigree
        # this family's identity asks for is a conflict with the block, recorded in
        # manifests/tier_disagreements_2026-12-10.json under gold_filigree, not exempted here.
        negatives=[GOLD_VEINS_ONLY,
                   "violet or teal light",
                   # Narrowed 2026-12-10, the same way the gold sentence was. The intent is "this is not a
                   # steel weapon", and it was written as a ban on the material, which then forbade the only
                   # material available at the lowest tier: with the light moved onto the ladder, tier 1 has
                   # no legal metal at all. It now names what it was written against, and a dull unlit blade
                   # in a flame silhouette is not a steel weapon.
                   "a polished flat, a ground bevel or white metal highlights", "a third blade",
                   "wrapped cord grips", "a regular row of identical blue enamel panels",
                   "an unadorned gold handle"],
    ),
    "void_spear": dict(
        objects=[dict(name="spear", mount="haft", hands=2)],
        connector=None,
        glow="violet, with a red-pink glow in the blade window and the collar core, and a violet-pink flame coil on the lower haft",
        grip="both hands on the haft at spaced positions, the full length visible",
        finish=("a long narrow closed spire blade, pale lavender-pink, "
                "with a long diamond-shaped window down its centre filled with red-pink "
                "lightning-crack lines, edges mostly smooth with a few small nicks on the upper left edge, "
                "uneven in size and spacing, never a regular saw edge and never a repeating notch, and two "
                "short pointed flares at the blade base; a dark violet openwork filigree collar of "
                "swirling vine-like curls below the blade with a pink-red keyhole core at its "
                "upper centre and one curved claw hook at each lower side; two ravens perched on the "
                "collar one each side, facing inward, wings raised and spread, purple-black with a violet "
                "sheen; a thin straight mauve haft with a small ornate silver ring sleeve at its top, "
                "wrapped the whole way down in a thorned vine carrying four purple lotus-like blooms, "
                "two near the top, one at each side of the haft at the middle and one low above the flame; "
                "a small ornate spiked ferrule low on the haft"),
        identity="a violet spear with a lit diamond window in the blade, two ravens on a filigree collar and lotus blooms on a vine-wrapped haft",
        identity_parts=[
            "long narrow closed spire blade, pale lavender-pink",
            'long diamond-shaped window down the blade centre with red-pink lightning-crack lines',
            'two short pointed flares at the blade base',
            'dark violet openwork filigree collar with a pink-red keyhole core and one claw hook at each lower side',

            'thin straight mauve haft with a small ornate silver ring sleeve at its top',
            'thorned vine wrapped the whole way down the haft, carrying four purple lotus-like blooms',

            'small ornate spiked ferrule low on the haft',
        ],
        # A part that appears from a stated tier up belongs to the ladder, not to the identity set. It is a
        # delta by construction: named in a tier line at or above its tier it is legitimate, and named below
        # it the build fails. Main's ruling of 2026-12-10, on the brief's own change: the first tier has to
        # look visibly different from the second, so void_spear's ravens and its violet flame coil start at
        # tier 2 and tier 1 carries neither.
        tier_parts={2: ["two ravens on the collar, one each side, facing inward, wings raised and spread",
                        "a violet-pink flame coil of two or three loops spiralling round the lower third of the haft",
                        "the red-pink crack lines in the blade window glowing",
                        "the pink-red keyhole core in the collar glowing"]},
        negatives=[GOLD_VEIN, "orange or red-orange flame", "teal light", "a plain flat butt cap",
                   "an openwork lattice blade", "a winged spearhead", "a crossguard",
                   "a regular saw edge", "an evenly notched edge"],
    ),
    "soul_reaper": dict(
        objects=[dict(name="scythe", mount="haft", hands=2)],
        connector=None,
        glow="red",
        grip="both hands on the haft, a forearm apart",
        finish=("a black scythe blade with red veining, a solid crescent of black metal whose two edges are "
                "not the same edge and are stated apart: the outer edge carries the barbs, and the inner curve "
                "is the cutting edge, a bright red edge running clean from socket to tip with no barb, no tooth "
                "and no notch anywhere on it; along the outer edge in order from the socket, bare edge for the "
                "first third, one barb at a third of the way along standing no more than a tenth of the blade's "
                "width above it, bare edge again, a run of two barbs around the middle of the blade with the "
                "taller of them a third of a blade's width tall, bare edge for the next sixth, one barb at about two "
                "thirds of the way along, the longest on the blade at half its width, bare edge, and one more "
                "barb inside the final quarter standing about a tenth of the blade's width, so the point itself "
                "is bare, five barbs along the outer edge and no others, every one of them continuous with the "
                "outer edge and growing out of it, and none of them on the inner curve, with the "
                "white specular star flash lying on the blade surface "
                "as a highlight, never a burst, a hub or a starburst, and never separating any part of the "
                "blade from the blade, "
                "a four-pointed bright red star core at the blade root, the same star the pendants use, "
                "one very long thin spike sweeping up and away from it, several short spikes round the core, "
                "and two crescent counter-blades both on the left of the socket, one large hook below and "
                "one smaller hook above it, "
                "five thin dark chain strands hanging from the crown, at five different depths so they "
                "cascade rather than stand in a row, every pendant the same object, a four-pointed spiked "
                "star in red and black with a ring link above it and one long tapering spike below, and no "
                "dagger and no cross anywhere: reading left to right, a short strand from the left horn "
                "with its small spiked star highest, then two long strands hanging to mid-haft with their "
                "large pendants lower, then a strand carrying two small star ornaments along its length "
                "and ending in a point, then the longest strand at the right of the group with its small "
                "star lowest of the five, every chain attached to the weapon, five spiked star clusters "
                "down the haft, the first at the socket where the haft meets the blade in among the "
                "collar spikes and the four below it clear of the collar, unevenly spaced and tightening "
                "toward the butt, the lowest at the butt with a tapering point below it as the ferrule, "
                "red cores in each, torn crimson ribbons that begin at the crown and wrap the "
                "haft, torn and still,"
                "a dark haft under them, one torn crimson ribbon running between each pair of clusters "
                "from the collar down the whole shaft, so the five clusters are strung on that one ribbon "
                "and it shows in every gap between them, with no gold, bronze or cream veining or etching "
                "on it"),
        identity="one deep-curved scythe with a barbed spine, chains and crimson ribbons",
        identity_parts=[
            'solid black crescent blade with a bright red cutting edge on the inner curve only, no barb on it',
            'five barbs along the outer edge at the stated positions, the point itself bare',
            'four-pointed bright red star core at the blade root with one very long thin spike',
            'two crescent counter-blades and hooks on the left of the socket',
            'five thin dark chain strands hanging at five different depths, each ending in a four-pointed spiked star pendant',
            'five spiked star clusters down the haft with red cores, unevenly spaced',
            'one torn crimson ribbon running between the clusters down the whole shaft',
        ],
        # Tier 1 is unlit in every family: the clusters are identity as shapes, the light in their
        # cores is the ladder.
        tier_parts={2: ["the red cores in the five haft clusters glowing"]},
        negatives=[GOLD_VEIN, "violet or purple light", "a white metal rim", "a hooked or double-curved blade",
                   "an even comb of evenly spaced teeth of similar size", "a dense row of small teeth",
                   "a regular saw edge", "a starburst hub at the flash with barbs radiating out of it"],
    ),
    "war_hammer": dict(
        objects=[dict(name="hammer", mount="haft", hands=2)],
        connector=None,
        glow="red",
        grip="both hands on the haft with leverage-appropriate spacing",
        finish=("a heavy dark plum-charcoal head lying across the top of the haft, its long axis at right "
                "angles to the haft, the haft meeting the head at the centre block and the cap and the "
                "striking plate pointing to opposite sides with both of them horizontal, with a red rim "
                "light on every edge, in three zones: at the outer end a stacked angular armoured cap carrying four spikes, "
                "one large pointing up and out, two small close together on top and one pointing outward at "
                "the lower end; in the centre a carved block of dark relief faces and filigree over a "
                "red-orange panel with one small spike on top; at the other end a large flat "
                "striking plate with a curved flange standing behind it, its outer edge cut into visible "
                "notches rather than drawn as surface lines, its lower lobe flaring a little at the bottom edge "
                "and then ending, and a large "
                "cone spike projecting from the end of the face; a haft with a wide "
                "flared disc collar at the head, a short dark band set with one red rectangular gem, a ring "
                "collar, one crimson cord-wrapped grip, a flared disc collar below it, a lower shaft in a "
                "dark diamond lattice with thin red lines, a ring collar and faceted conical block, and a "
                "faceted pommel carrying small spikes and one large arrowhead point at the very end"),
        identity=("one heavy hammer whose head lies across the top of the haft, the cap at one end, the flat "
                  "striking plate at the other and a red-centre between them"),
        identity_parts=[
            'heavy dark plum-charcoal head lying across the top of the haft, both ends horizontal',
            'stacked angular armoured cap carrying four spikes at the outer end',
            'carved relief centre block over a red-orange panel with one small spike on top',
            'large flat striking plate with a curved flange, a notched outer edge and a large cone spike from its face',
            'haft with a wide flared disc collar at the head, a band set with one red rectangular gem, and a crimson cord-wrapped grip',
            'lower shaft in a dark diamond lattice with thin red lines',
            'faceted pommel with small spikes and one large arrowhead point',
        ],
        tier_parts={2: ["the red-orange panel in the centre block glowing",
                        "the red edge on every rim of the head glowing"]},
        negatives=[GOLD_VEIN, "violet or teal light", "a second striking face", "a plain cylindrical pommel",
                   "a head stacked in a column above the plate with the haft leaving from under the plate",
                   "a flange behind the plate with a smooth outer edge and no notches cut into it"],
    ),
    "doom_axe": dict(
        objects=[dict(name="axe", mount="haft", hands=2)],
        connector=None,
        glow="teal-cyan",
        grip="both hands on the haft for leverage",
        finish=("a very large deep blue crescent filled with pale blue scrollwork, opening to the right, its outer "
                "convex edge a cream-white-cyan band running the whole outer arc from the head's lower "
                "tip round the top to where the edge meets the winged head, and a single continuous sheet of "
                "teal-cyan flame standing off that band along the same arc, touching it and reaching out about "
                "half the head's height beyond it, the upper tip running out into a long flame; the crescent set in a winged gothic dark "
                "blue head with one three-lobed cut-out on the blade side, one arched keyhole notch below the "
                "centre, and on the right a pointed back wing carrying a pedestal with one skull and one "
                "spiked finial on top, the back wing with one continuous plume of teal flame curling off it and "
                "staying attached to the wing, with no free-floating wisp anywhere off the weapon; the flame off the "
                "back wing leaves the wing only where the wing itself ends, and no part of that flame is "
                "separated from the wing by white anywhere along its length; below the head "
                "a spiked collar boss holding a second skull, a long thin plain dark blue-black shaft with a "
                "section of spiral wire wrap and ribbed rings in its lower half, and a dark winged cap at "
                "the butt holding one diamond-shaped bright cyan gem pointing down like an arrowhead"),
        frame_note=("The flame stays inside the head's silhouette and does not rise above the crescent's "
                    "highest point."),
        identity="one large crescent axe in a winged gothic head with two skulls and teal flame off the outer edge and the right wing",
        identity_parts=[
            'very large deep blue crescent opening to the right, pale blue scrollwork inside',
            'cream-white-cyan band along the whole outer arc',
            'one continuous sheet of teal-cyan flame standing off that band, its upper tip running out into a long flame',
            'winged gothic dark blue head with a three-lobed cut-out and an arched keyhole notch',
            'pointed back wing carrying a pedestal with one skull and one spiked finial',
            'one continuous teal flame plume off the back wing, with no free-floating wisp',
            'spiked collar boss holding a second skull below the head',
            'long thin plain blue-black shaft with a spiral wire wrap and ribbed rings in its lower half',
            'winged butt cap holding one diamond-shaped bright cyan gem pointing down',
        ],
        tier_parts={2: ["the cream-white-cyan band along the outer arc glowing, in the family's teal-cyan"]},
        negatives=[GOLD_VEIN, "red or violet glow", "a double-bit head", "a second blade"],
    ),
    "war_claws": dict(
        objects=[dict(name="forearm gauntlet", mount="hand", hands=1)],
        connector=None,
        glow="cyan to teal",
        grip="no handle: the gauntlet mounts over the near hand and forearm, and the far hand carries no "
             "claw assembly",
        finish=("one armoured forearm gauntlet from elbow to a closed knuckled hand, worn on the arm at the "
                "right of the image, in dark navy-black plate "
                "with a cobalt-blue scale texture crossed by long angular hexagonal outlines of "
                "cyan seam with thin branching cracks; two curved horns at the elbow end, a tall one at "
                "the upper right curving up and inward and a smaller one at the upper left, both with "
                "cyan edges; and at the fingertips four claws of cyan-white crystal, "
                "three long ones sweeping down from the left and middle fingers at different lengths and one hooked claw on the right curving up "
                "and inward like a thumb"),
        identity="one forearm gauntlet carrying two elbow horns and four crystal claws, one hooked like a thumb",
        identity_parts=[
            'one armoured forearm gauntlet from elbow to a closed knuckled hand',
            'dark navy-black plate with a cobalt-blue scale texture and cyan hexagonal seams',
            'two curved horns at the elbow end, the taller one at the upper right',
            'four claws of cyan-white crystal at the fingertips, three long ones sweeping down',
            'the right claw hooked like a thumb, curving up and inward',
        ],
        tier_parts={2: ["the cyan to teal hexagonal seams glowing",
                        "the cyan edges of the two horns glowing",
                        "the cyan-white crystal of the four claws glowing"]},
        negatives=[GOLD_VEIN, "red or violet light", "steel claws", "a pincer of two claws",
                   "a row of three straight spikes", "a matching second gauntlet", "a haft or handle of any kind",
                   "ink smoke or ground shadow"],
    ),
    "twinblade": dict(
        objects=[dict(name="crescent kama", mount="haft", hands=1),
                 dict(name="crescent kama", mount="haft", hands=1)],
        connector=dict(kind="chain", between=[0, 1],
                       # No chain-length clause until the user answers which way "very long" runs: a chain
                       # pulled tight reads long and a chain hanging in loops reads short at the same length.
                       # A numeric clause was written here at 2026-12-09 16:39 (83c6b188) and taken back out the
                       # same afternoon, with the rejected sheet's numbers kept in the block and the record.
                       rule="the chain touches both blades in every frame and never trails into empty space"),
        # Main's ruling of 2026-12-09, after the delivered master came back with the right-hand star end
        # weight threaded on the chain past the grip while the left one sat on the butt: where a weapon
        # carries the same part at both ends, the text says it attaches at the same point on both, in the
        # same words the chain rule uses for the chain touching both blades. The chain rule caught the
        # defect this family was most likely to have; this is that shape of rule for the one it had. The
        # delivered master is the stated deviation, not a redraw.
        both_ends_rule=("the spiked star end weight with its blue tassel sits at the butt of the grip on both "
                        "blades, at the same point on each, so the two ends are mirror-identical and neither "
                        "end weight is threaded out on the chain"),
        # The star head's small blue light moved to the ladder on 2026-12-10; the blue-white inner edge stays,
        # because the two-tone blade is what the family is and its tier 1 line already names that colour unlit.
        glow=("blue-white on the inner cutting edge, blue on the engraving and the tassels; no violet and no "
              "red anywhere on the weapon"),
        grip="one hand on each short grip, the chain running between the two blades",
        finish=("two black crescent kama blades with a bright blue-white inner edge, a hooked rear spur, a faint "
                "blue floral engraving on each upper flat, a short grip of lilac cord, a pale pink-violet and never a "
                "blue-violet, wrapped over a dark core on each blade, spiked star head end weights with blue tassels, and dark link chains between them"),
        identity="two black crescent kama joined by a chain",
        identity_parts=[
            'two black crescent kama blades with a bright blue-white inner edge',
            'hooked rear spur on each blade',
            'faint blue floral engraving on each upper flat',
            'short grip of lilac cord, a pale pink-violet and never a blue-violet, wrapped over a dark core on '
            'each blade',
            'spiked star head end weights with blue tassels',
            'dark link chains between them',
        ],
        tier_parts={2: ["a small blue light in the centre of each star head"]},
        negatives=[GOLD_VEIN, "red or violet glow", "a straight blade", "a central grip or shaft",
                   "a detached blade", "a chain that trails into empty space",
                   # Added 2026-12-10 on the draw lane's report: two consecutive masters came back with a blue-violet
                   # cord. "lilac" is a pale purple the model resolves to the adjacent blue-violet when nothing stops
                   # it, so the neighbour is closed by name as well as described in the construction.
                   "blue-violet or periwinkle cord on the grips, which is the adjacent colour and not lilac"],
    ),
}


# Which side of the figure a family's weapon head belongs on, where the block fixes it. This is the one
# place handedness is recorded, so the prompt can pin it and handedness_check.py can test a drawing against
# it. None means the weapon is symmetric about the body's own axis and a mirrored draw is the same draw.
BLADE_SIDE = {
    "soul_reaper": "right",   # block: "a single deep curve sweeping right and down to a fine point"
    # doom_axe was "right" from 88a53e9 until 2026-12-09, cited to the block's "opening to the right".
    # That phrase is a true statement about the reference and the side was read off it backwards: a
    # crescent that opens to the right carries its mass and its cutting edge on the LEFT of the haft, and
    # the prompt sentence turned the phrase into "the cutting edge faces right" by way of a "so". Measured
    # on w_doom_axe.jpg: the band's outer extreme is 293 px left of the haft at its own height and its
    # centroid 207 px left, while its tips are at (420,170) and (262,635) with the bulge to x 135, so it
    # opens right. Mass and cutting edge left, opening right.
    "doom_axe": "left",
    # war_claws: no entry, and this one is a withdrawal rather than a gap. The entry used to declare the side
    # of the ARM that wears the gauntlet, on four draw measurements against one. That was a fact the reference
    # cannot state: w_war_claws.jpg is the gauntlet alone, ink x 173-557 y 16-1165, no figure, no arm, no body,
    # so there is no midline for an arm to have a side of. And the two accepted masters disagree with each other:
    # soul_reaper's lit blade sits at x 1204-1341 against a body axis of 807, right, while void_spear's pale blade
    # mass is 11,298 px left of its axis at 813.4 against 2,044 px right, left. So there is no family convention
    # either. Withdrawn 2026-12-09 at main's ruling, and the block now states the claw row image-relative
    # instead: the three long claws on the left of the row and the hooked claw on the right.
    #
    # The 182 against -88 that this comment used to give for void_spear was wrong. It was the raven and the
    # collar glow on the right of the chest, not the blade, because the measure was taken without cropping first.
}


def blade_side(fam_id):
    """The declared side for a family, or None when the weapon has no handedness."""
    return BLADE_SIDE.get(fam_id)


# How many separate objects a master sheet of each family draws. One unless a family says otherwise.
#
# This is not len(objects). Twinblade declares two crescent kama, but they are joined by a chain that touches both in
# every frame, so its sheet is one connected silhouette and one object as far as the sheet is concerned. Twin Fangs is
# the family whose two daggers stand apart, one turned half a way round, and it is the only one. Both the prompt
# builder and the prep tool read this table through sheet_objects(), so the two cannot disagree about how many objects
# a family's sheet carries, which is the disagreement that had a correct pair refused as a fragmented sheet.
SHEET_OBJECTS = {"twin_fangs": 2}


def sheet_objects(fam_id):
    """How many separate objects a master sheet of this family draws."""
    n = SHEET_OBJECTS.get(fam_id, 1)
    declared = len(entry(fam_id)["objects"])
    if n > declared:
        raise SystemExit("sheet_objects: %r says %d objects on its sheet but its model declares %d. A sheet cannot "
                         "carry more objects than the weapon has, and a count the model does not support is the "
                         "kind of quiet disagreement this table exists to stop." % (fam_id, n, declared))
    return n


def entry(fam_id):
    """The model entry for one family, refusing by name rather than defaulting to a template."""
    try:
        return FAMILIES[fam_id]
    except KeyError:
        raise SystemExit("weapon_model: no entry for %r. A family without an entry has no weapon "
                         "description, and defaulting one to a template is how every weapon in the set "
                         "came back in the armour's palette." % fam_id)


def canvas_clause(weapon=True, second_image=False, cell=None):
    """The canvas sentence, rendered from a cell rather than from a literal.

    The cell is a parameter because one renderer produces this sentence for two different cells: a gameplay frame is
    1536 px square with its ground at 1360, a showcase is 1024 with its ground at 968. A constant that means two things is
    the defect this sentence used to be.
    """
    """The canvas sentence, in one place, because two generators carried two copies and they drifted.

    Two versions were tried before this one and both are recorded here so nobody re-adds them. "Generous
    margin" was in the prompt for a draw that came back clipped at y 0 to y 1599 of 1600. A quantity
    ("inside the middle eighty percent, at least 102 px of white margin") was in the prompt for the next
    draw, which came back with margins of 18, 49, 13 and 16 px. Main's ruling: clipping is the only failure,
    because a clipped draw has lost pixels that no fit can restore, while a tight draw is rescaled to the
    body height and loses nothing. So this asks for nothing but the whole subject inside the frame and
    nothing touching an edge.
    """
    return _canvas(weapon=weapon, second_image=second_image, cell=cell)


def _canvas(weapon=True, second_image=False, cell=None):
    if weapon:
        subject = ("The whole figure from the crown to the soles of both feet, and the whole weapon including "
                   "its outermost point, are inside the frame")
    else:
        subject = "The whole figure from the crown to the soles of both feet is inside the frame"
    tail = ("One subject only, nothing from another pose or another variant anywhere in the image.")
    if second_image:
        # a sentence asking for a second image in the same request cannot be honoured: the image route returns one
        # image per creation. It is kept out of every prompt, and the flag is kept so a caller that passes it still
        # gets a sentence that is true.
        tail = ("One figure only in the image, nothing from another pose or another variant in it.")
    canvas = (cell or NERO_CELLS.CELL_SHOWCASE)["canvas"]
    return (f"Canvas: {canvas}x{canvas}. " + subject + ": no part of the subject touches or crosses an edge, because a "
            "draw clipped at an edge has lost pixels no fit can restore. " + tail)


def framing_clause(fam_id):
    """The framing sentence, shared by the frame and showcase generators.

    A weapon taller or wider than the figure holding it is the case the old sentence missed: it asked
    for the figure inside the frame, so a crown or a claw rig could leave the canvas and still satisfy
    the words. Three soul_reaper draws in a row then came back tight, at 4 px above the crown, 19 px
    above the crown, and the third touching the top and bottom edges at y 0 and y 1599. The fit rescues
    the first two and cannot rescue the third, because the pixels were never drawn. So this names the
    four margins, the crown, both soles and the weapon's outermost point, and says why a cropped draw
    is wrong rather than merely tight.
    """
    return ("Framing: the whole figure from the crown to the soles of both feet, and the whole weapon "
            "including its outermost point, inside the frame together, with clear margin on all four "
            "sides. Nothing touches or crosses an edge: no hair spike, no spike or claw, no blade tip, "
            "no chain pendant, no foot. The weapon is held as the grip sentence says. A scythe, an axe "
            "or a claw rig reaches higher or wider than the figure carrying it, so the frame is sized "
            "around the pair as one silhouette, not around the figure with the weapon overflowing it. "
            "Nothing is enlarged at the figure's expense: the figure keeps its build and its footing, "
            "and the weapon gets its headroom by the frame being sized around both. A drawing cropped "
            "at any edge has lost pixels that no fit can restore, so it is wrong however good the pose.")


# A per-family sentence about where the frame has to leave room, for a family whose weapon reaches in a
# direction the generic framing clause does not name. A place alone is not always enough: doom_axe drew
# at 7 px and then at 0 px above the flame tip with the place stated both times, because the subject was
# filling 97.7 % of the canvas at BOTH ends and the overflow simply moved. So the note may state the
# subject's share of the frame height as one number that fixes both ends, with the place as the reason
# underneath it. A bare size with no place in it is still not a note.
def frame_note(fam_id):
    """The family's own framing sentence, or an empty string when the generic clause covers it."""
    return FAMILIES[fam_id].get("frame_note", "")


# The sentence that carries each declared side into the prompt text. BLADE_SIDE is the machine copy that
# handedness_check.py tests against; these are the words, taken from the block line each side is read off,
# because a block that knows the answer and a prompt that does not ask is the one-authority leak.
BLADE_SIDE_WORDS = {
    # Weapon-relative, the same shape as doom_axe's, rewritten 2026-12-09 at main's ruling and on a measurement:
    # the reference's lit edge centroid is +142 px right of the haft at that height (haft fit x = 0.3329y + 98,
    # 373 rows, median dark run 9 px), which agrees with the declared side. The old sentence said "in the frame
    # the blade lies to the right of the figure", which is figure-relative and cannot go into a weapon-alone
    # master prompt, and it put the side in the frame's terms rather than the weapon's.
    "soul_reaper": ("with the haft upright and the head at the top, the blade lies to the right of the haft, and "
                    "its point ends low and to the right of the socket while the two crescent counter-blades both "
                    "sit on the left of the socket"),
    # Stated as a fact about the weapon, not as a consequence of the opening: the earlier sentence said
    # "opens to the right, so in the frame the cutting edge faces right", and the "so" is the whole defect.
    # This form also survives a change of pose, which "faces right in the frame" does not.
    "doom_axe": ("with the haft upright and the head at the top, the crescent's mass and its broad "
                 "cutting edge lie to the left of the haft and the crescent opens to the right"),
    # war_claws has no entry because it has no declaration. It kept one after the declaration was withdrawn
    # on 2026-12-09, and because handedness_clause looked this table up rather than BLADE_SIDE, a family the
    # gate skips went on shipping "handedness, fixed for this family ... a mirrored drawing is wrong" into 80
    # frame prompts. The claw row's own fact is in the block's finish line ("three sweeping down at different
    # lengths and one hooked claw on the right curving up and inward like a thumb") and reaches the prompt from
    # there, stated about the row rather than about the figure, so no true statement was lost with the sentence.
}


def handedness_clause(fam_id):
    """The declared side in words, or an empty string for a family whose weapon has no handedness.

    The gate is BLADE_SIDE, not BLADE_SIDE_WORDS. A withdrawn declaration must produce no sentence at all:
    reading the words table directly meant a family with no declaration still told the model its side was
    fixed and a mirrored drawing wrong, for a side the reference cannot state and the gate skips.

    Empty is the honest answer for a symmetric weapon: void_spear and war_hammer are symmetric about the
    body axis, twin_fangs is one dagger in each hand, twinblade's two heads are mirror images, and
    shadow_blade mirrors onto itself about its own axis at a score of 0.969, so a drawing of any of them
    cannot be mirrored.
    """
    if not BLADE_SIDE.get(fam_id):
        return ""
    words = BLADE_SIDE_WORDS.get(fam_id)
    if not words:
        raise SystemExit("handedness_clause: %r declares a side (%r) with no sentence in BLADE_SIDE_WORDS. "
                         "A declared side the prompt cannot state is the one-authority leak this table "
                         "exists to close." % (fam_id, BLADE_SIDE[fam_id]))
    return ("Handedness, fixed for this family: %s. Every drawing of this weapon has it on that side. "
            "The same weapon with it on the other side is a mirrored drawing and is wrong, so check the "
            "side before the pose." % words)


def glow(fam_id):
    return entry(fam_id)["glow"]


# The light sentence for each tier of the seven families that do not carry one inline, authored from each family's
# own ladder and reviewed by main on 2026-12-10. Each sentence says how much of the family's light the drawing
# carries and where it sits, and nothing about hue: the family's colour is fixed by its construction, so a tier that
# shifted the colour would be a change a player cannot rank. The step is extent or number of lit places, and the
# check that it is an increase rather than only a difference is light_step_audit.py's step report.
_GLOW_TIER = {
    "shadow_blade": {
        1: "red, and at this tier it is a small patch of the blade and the guard lines: the red runs only in the lower "
           "third of the blade nearest the guard and in thin lines through the guard, the upper two thirds of the blade "
           "and the whole flat stay dark, and nothing else on the weapon is lit",
        2: "red, and at this tier it is the full length of the blade: the fissures run the whole blade body, the fuller "
           "groove lights red down it and the cross burst burns at the guard centre, the flat between them stays dark, "
           "and still none of it leaves the blade",
        3: "red, and at this tier it fills the blade and leaves it: the whole flat burns deep red between the fissures, "
           "lit from within so the blade reads as a red blade rather than a dark blade with bright lines on it, the "
           "fissures, the guard lines and the fuller brighter still inside that red, the burst burns, and the light "
           "leaves the tip as a saturated red glow hanging in the air just beyond the point, unmistakably red and large "
           "enough to be seen from across a room, brighter than anything on the weapon",
    },
    "void_spear": {
        2: "violet, and at this tier it is three places: the red-pink crack lines in the blade window, the pink-red "
           "keyhole core in the collar, and the violet-pink flame coil on the lower third of the haft",
        3: "violet, and at this tier it comes off the blade: the window, the collar core and the coil are lit as "
           "below, and the light runs out along the line of the thrust as a short violet-pink flare, brighter than any "
           "light on the weapon itself, entirely outside the blade's outline",
    },
    "soul_reaper": {
        1: "red, and at this tier it is one line: the thin bright red edge running clean along the inner curve from "
           "socket to tip, and nothing else on the weapon is lit",
        2: "red, and at this tier it is four places: the edge line as before, the red star core in the crown, and the "
           "red cores in the five haft clusters",
        3: "red, and at this tier it is the whole blade face and the trail behind it: the veining runs red across the "
           "black blade, the edge keeps its line, and a soft red smear of light trails behind the curve of the blade, red "
           "rather than white and fading outward, outside the weapon's outline",
    },
    "war_hammer": {
        2: "red, and at this tier it is one fissure and a dull heat: a glowing red fissure across the face, and a dull "
           "red heat sitting in the cracks, going no further",
        3: "red, and at this tier it lifts off the spikes: every crack burns as it did below, and the red heat rises "
           "off the four spikes on the armoured cap as short red tongues, each still attached at its base and standing "
           "outside the head's outline, so the head grows teeth of light",
    },
    "doom_axe": {
        2: "teal-cyan, and at this tier it is the band only: a dull teal heat along the cream-white-cyan band on the "
           "outer arc, and nowhere else, with the fracture lines still pale blue and carrying no light of their own",
        3: "teal-cyan, and at this tier it comes off the arc: the band glows bright teal-cyan the whole way round, "
           "and the flame standing off it lifts off the edge as longer lit tongues that trail past the crescent's "
           "outline",
    },
    "war_claws": {
        2: "cyan, and at this tier it is the seams, the horns and the claws: the hexagonal seams across the braces, "
           "the cyan edges of the two horns, and the four cyan-white crystal claws",
        3: "cyan, and at this tier it stays behind them: the seams, the horns and the claws glow as below, and each "
           "claw leaves a short cyan streak hanging in the air behind it, brighter than the glow on the claws, "
           "entirely outside the hand's outline, four separate streaks on four separate paths with nothing filling the "
           "space between them",
    },
    "twinblade": {
        1: "blue-white, and at this tier it is two thin lines: the inner cutting edge of each blade, and nothing else",
        2: "blue-white, and at this tier it is three places: the two edge lines as before, fracture lines running "
           "along both blades, and a small blue light in the centre of each star head",
        3: "blue-white, and at this tier it reaches the chain: the edge lines brighten, the etched fullers and the "
           "fracture lines take the light with them, the small blue light in each star head brightens, and the glow "
           "runs the whole length of the chain and past the end weights, so the chain reads lit outside the blades' "
           "outline",
    },
}


# The tier at which each family's light arrives, declared rather than inferred. The builder used to decide this by
# asking whether every colour in the family's light belonged to a part the ladder adds above the tier, which meant the
# suppression rested on a colour word surviving an edit to prose: rewording twin_fangs' tier 2 part from "orange-yellow
# band" to "carrying red light" removed the word orange, the test stopped finding it, and tier 1 came back lit directly
# above a tier line that said the flame tongues were unlit shape. A boolean is not a guess; a test that infers a fact
# from the wording of prose breaks every time somebody improves the prose.
#
# shadow_blade moved from 2 to 1 on main's two-ended ladder of 02:45, which puts red light in the two edge lines at
# tier 1 and makes the shipped pair's fault explicit: the old ladder stopped at the blade at both tiers.
LIGHT_FROM_TIER = {"shadow_blade": 1, "twin_fangs": 2, "void_spear": 2, "soul_reaper": 1, "war_hammer": 2,
                   "doom_axe": 2, "war_claws": 2, "twinblade": 1}


# The tier at which the light stops being contained by the object and the silhouette changes. Declared, because the
# builder now says something about the drawn extent at that tier and a sentence that names a tier has to read the fact
# rather than a word in another sentence: main's ruling, 02:51, "the requirement is not that light physically leaves the
# object, the requirement is that the SILHOUETTE changes at the top tier", and with it the draw lane's ruling that the
# fit sits slightly under the blade share instead of normalizing the growth away. Every family's light crosses at tier 3
# today; a family whose top tier stayed contained would declare nothing here and its prompt would carry no growth clause.
LIGHT_OUTSIDE_TIER = {"shadow_blade": 3, "twin_fangs": 3, "void_spear": 3, "soul_reaper": 3, "war_hammer": 3,
                      "doom_axe": 3, "war_claws": 3, "twinblade": 3}


def light_outside_tier(fam_id):
    """The tier at which this family's light stands outside the weapon's outline, or None when it never does."""
    return LIGHT_OUTSIDE_TIER.get(fam_id)


# Families whose weapon carries a part shaped like flame. The builder tells the model that a flame-shaped part is shape
# and not light at the tiers below the one that lights it, and it used to decide that by looking for the word "flame"
# inside a ladder part: the same fault as the light suppression, a fact read off prose. Declared here instead.
#
# doom_axe is not in this set although its construction carries a flame plume, because adding it would change a tier 1
# prompt that already has delivered rows behind it. Whether it belongs is a decision, and it is in the report.
# doom_axe added on main's ruling 02:45: its construction carries a flame plume off the back wing, and a tier 1 that
# says nothing about it leaves the model free to light it. A delivered row that was told nothing is the defect, not a
# reason to keep the prompt silent.
FLAME_SHAPED = {"twin_fangs", "void_spear", "doom_axe"}


def flame_shaped(fam_id):
    return fam_id in FLAME_SHAPED


def light_from_tier(fam_id):
    """The first tier at which this family carries light. Refuses rather than defaulting: a family with no declared
    answer would silently be given the family sentence at every tier, which is the flat ladder again."""
    try:
        return LIGHT_FROM_TIER[fam_id]
    except KeyError:
        raise SystemExit("weapon_model: no LIGHT_FROM_TIER entry for %r. Declare the tier this family's light "
                         "arrives at; inferring it from the light sentence is how twin_fangs tier 1 came back lit."
                         % fam_id)


def glow_tier(fam_id, tier):
    """The light sentence for one tier, where the family's light changes amount tier to tier.

    A family that has not been re-specced returns None and the builder falls back to the single sentence, which
    light_step_audit.py then flags: one light sentence for two tiers is a light that does not step.
    """
    inline = (entry(fam_id).get("glow_tier") or {}).get(tier)
    return inline if inline is not None else _GLOW_TIER.get(fam_id, {}).get(tier)


def finish(fam_id):
    return entry(fam_id)["finish"]


def negatives(fam_id):
    return entry(fam_id)["negatives"]


def identity(fam_id):
    return entry(fam_id)["identity"]


def tier_parts(fam_id):
    """Parts that appear from a stated tier up, keyed by the tier they first appear at.

    A part here is a delta by construction: it belongs to the ladder, not to the family, so a tier line may
    name it at or above its tier and may not name it below. This is the mechanism, not a void_spear special
    case: any family can declare one, and the builder reads the same field for all of them.
    """
    return entry(fam_id).get("tier_parts") or {}


def identity_parts_for_tier(fam_id, tier):
    """The identity set a sprite at this tier is judged against: the family's parts plus the ones that have
    appeared by this tier, in the order they are declared."""
    parts = list(identity_parts(fam_id))
    tp = tier_parts(fam_id)
    for t in sorted(tp):
        if t <= tier:
            parts.extend(tp[t])
    return parts


def identity_parts(fam_id):
    """The parts that make this family that weapon, as a checklist a tier sprite is judged against.

    One authority: this list is read off the same `finish` sentence beside it, and it is what a tier
    may not drop or replace. A tier may change a part only where its own tier line names that part.
    """
    return entry(fam_id)["identity_parts"]


def has_haft(fam_id):
    return any(o["mount"] == "haft" for o in entry(fam_id)["objects"])


def both_ends_clause(fam_id):
    """The sentence for a part that exists at both ends, or an empty string for a family without one.

    It is appended to the grip sentence and to the compact match clause, so it reaches the frame prompts and
    not the master prompt, which carries no grip or mounting text at all.
    """
    rule = entry(fam_id).get("both_ends_rule")
    return ("Both ends alike: %s." % rule) if rule else ""


def connector(fam_id):
    return entry(fam_id)["connector"]


def grip_sentence(fam_id):
    """The grip or mount sentence, derived from the object list and never defaulted to a haft."""
    e = entry(fam_id)
    objs = e["objects"]
    if e["connector"]:
        base = "%s. The %s connects them: %s." % (e["grip"], e["connector"]["kind"],
                                                  e["connector"]["rule"])
        both = both_ends_clause(fam_id)
        return base + (" " + both if both else "")
    if all(o["mount"] == "hand" for o in objs):
        return "%s. There is no haft and no grip section anywhere on it." % e["grip"]
    if len(objs) == 1 and objs[0]["hands"] == 1:
        return "%s. One hand only, not two." % e["grip"]
    return e["grip"] + "."


def multi_grip(fam_id):
    """True when the two hands hold two objects, so "both hands on the haft" is false about the weapon.

    A chained pair has two grips, one per blade, and a paired-dagger family has a dagger in each hand. Both
    are two objects with a hand on each, and the shared per-animation stance, which is a two-handed carry on
    one haft, describes neither. The class is a hand sentence that names a grip the object does not have.
    """
    e = entry(fam_id)
    return bool(e["connector"]) or len(e["objects"]) > 1


def hands_clause(fam_id, lead_x, lead_y, rear_x, rear_y):
    """The limb-spec clause for where the hands are, in the terms the weapon actually has.

    A hafted family keeps the forearm-apart-on-the-haft phrasing. A hand-mounted family has no haft, a
    chained pair has two grips and a paired family a dagger in each hand, so the clause changes rather than
    the family being described with one haft it does not own.
    """
    e = entry(fam_id)
    if e["connector"]:
        return (f"lead hand x={lead_x} y={lead_y} on the first grip, rear hand x={rear_x} y={rear_y} on the "
                f"second grip, the chain between the two blades")
    if not has_haft(fam_id):
        return (f"lead hand x={lead_x} y={lead_y} inside the gauntlet, rear hand x={rear_x} y={rear_y} "
                f"free at the side, and no haft anywhere in the frame")
    if len(e["objects"]) > 1 and rear_x is not None:
        a, b = e["objects"][0]["name"], e["objects"][1]["name"]
        return (f"lead hand x={lead_x} y={lead_y} on the first {a}'s grip, rear hand x={rear_x} y={rear_y} "
                f"on the second {b}'s grip, one in each hand")
    if rear_x is None:
        return f"lead hand x={lead_x} y={lead_y}, one hand only on the haft"
    return f"lead hand x={lead_x} y={lead_y}, rear hand x={rear_x} y={rear_y}, hands a forearm apart on the haft"


def stays_clause(fam_id):
    """How the weapon stays with the figure, which is not "in the hands" for every family."""
    e = entry(fam_id)
    if e["connector"]:
        return ("The two blades stay on the chain in this frame: the chain touches both of them, neither "
                "detaches, neither floats free, neither lies on a surface, and there is no third blade.")
    if not has_haft(fam_id):
        return ("The gauntlet stays on the near arm in this frame: it never detaches, never floats free, "
                "never lies on a surface, is never left standing beside him, and the far hand carries no "
                "second assembly.")
    return ("The weapon stays gripped in the hands in this frame: it never detaches, never floats free, "
            "never lies on a surface, is never left standing beside him, and there is only one weapon in "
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


# ------------------------------------------------------------------ the compact channel
# The compact channel is a second place a weapon can be described, so it must not be a second description.
# Its weapon text is derived from finish() by dropping clauses, never written by hand: a hand-written line
# beside a generated one is two authorities and it drifts. The rule is main's: a clause that carries a
# count, a colour word or a structural noun is kept, because those are what the drawings are graded on, and
# what gets dropped is the adjectives, the comparisons and the scene-setting. A clause with a count or a
# colour is never dropped to save characters; if the text cannot fit without one, this raises and the
# caller reports the family rather than quietly losing the count.

COLOUR_WORDS = frozenset("""
red orange yellow green blue cyan teal violet purple lavender pink crimson gold golden silver white black
grey gray charcoal plum mauve navy cobalt ember amber cream bronze ivory
""".split())

NUMBER_WORDS = frozenset("""
one two three four five six seven eight nine ten eleven twelve about both pair
""".split())

STRUCTURAL_NOUNS = frozenset("""
blade edge tip flame flames head heads wing wings skull skulls spike spikes finial collar boss shaft wrap
ring rings cap gem plate flange cone grip pommel claw claws horn horns crystal chain chains rune tassel
tassels guard cabochon panel lattice notch cut-out keyhole pedestal arrowhead cord disc band block crescent
socket ferrule vine bloom blooms raven ravens thorn thorns gemstone haft handle blade-edge
""".split())


def _clause_words(clause):
    return [w.strip(".,;:()").lower() for w in clause.split()]


def clause_protected(clause):
    """True when a clause carries something the drawing is graded on: a count, a colour or a part name."""
    words = _clause_words(clause)
    for w in words:
        if any(ch.isdigit() for ch in w):
            return True
        if w in NUMBER_WORDS or w in COLOUR_WORDS or w in STRUCTURAL_NOUNS:
            return True
    return False


def _split_groups(text):
    return [[c.strip() for c in g.split(",") if c.strip()] for g in text.split(";") if g.strip()]


def _join_groups(groups):
    return "; ".join(", ".join(g) for g in groups if g)


def compact_finish(fam_id, max_chars):
    """finish(fam_id) reduced to at most max_chars by dropping clauses, never by rewording.

    Coordinate space: none, this is text. The clause order of finish() is preserved, so a shortened text
    still reads in the same order as the read it came from. Raises rather than losing a count.
    """
    full = finish(fam_id)
    if len(full) <= max_chars:
        return full
    groups = _split_groups(full)
    while len(_join_groups(groups)) > max_chars:
        cands = [(len(g[i]), gi, i) for gi, g in enumerate(groups) for i in range(len(g))
                 if not clause_protected(g[i])]
        if not cands:
            raise SystemExit(
                "weapon_model.compact_finish: %s cannot fit in %d characters without dropping a count, a "
                "colour or a part name (%d characters of protected text). Widen the limit or split the "
                "channel; do not drop the count." % (fam_id, max_chars, len(_join_groups(groups))))
        _, gi, i = max(cands)
        groups[gi].pop(i)
    return _join_groups(groups)


def compact_match_clause(fam_id):
    """The 'same weapon in every frame' sentence, derived from the model's object list.

    It replaces a hand-written sentence per family that carried counts of its own, so a family's counts
    lived in two places and only one of them was regenerated.
    """
    e = entry(fam_id)
    objs = e["objects"]
    if len(objs) == 1:
        what = "one %s only, no second %s" % (objs[0]["name"], objs[0]["name"])
    else:
        what = "%d %s only, no third" % (len(objs), objs[0]["name"])
    tail = ", no separate weapon."
    if e.get("connector"):
        tail = ", and " + e["connector"]["rule"] + tail
    both = both_ends_clause(fam_id)
    if both:
        tail = tail.rstrip(".") + "; " + both[0].lower() + both[1:].rstrip(".") + "."
    return "The same weapon in every frame of the row: " + what + tail
