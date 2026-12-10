# Weapon library: modular breakdown

Eight families, three visual tiers each. Each family has its own grip, idle, block, attack
choreography, special and victory. The animation set is authored once per family and reused across
its three tiers, because the weapon is the same weapon in all three: the identity set printed under
each family below is constant in every tier, and a tier changes materials, finish, and only those
parts its own tier line names. See `## Tiers: what is constant, and what a tier may change`.

Frames per family: 80 across 13 sheets.
Gameplay frames for the whole weapon library: 640.

## Sheet contract

| animation | frames | type |
|---|---|---|
| `IDLE` | 6 | loop |
| `WALK` | 8 | loop |
| `RUN` | 8 | loop |
| `BLOCK` | 4 | hold |
| `HIT` | 3 | one-shot |
| `ATTACK_1` | 6 | one-shot |
| `ATTACK_2` | 8 | one-shot |
| `SPECIAL_ATTACK` | 10 | one-shot |
| `JUMP` | 6 | one-shot |
| `FALL` | 4 | loop |
| `GET_UP` | 5 | one-shot |
| `DEATH` | 6 | one-shot |
| `VICTORY` | 6 | one-shot |

One horizontal row per animation. Every frame exactly 1024x1024, so a sheet is
`frames x 1024` wide and 1024 tall. Genuine alpha, character facing +X, no duplicated filler
frames, no off-canvas weapon or effect.

## Shadow Blade (`shadow_blade`)

- Hands: one. Grip: one hand on the grip, the free hand balances and defends.
- Class: sword. Reach: 620 px. Mass: light. Balance: neutral, slightly forward.
- Construction: charcoal-violet and black steel with a black central fuller and red fissures cracking through the blade body, a broad shield-shaped openwork guard with side wings in black with violet-grey highlights, pierced by openwork voids of irregular size and shape, carrying on its hilt side two long horns sweeping along the hilt rod and curving inward over it, with a dense crest of shorter curved spikes between them, those spikes of clearly varying length, unevenly spaced, larger ones with smaller ones between them, never a row of similar spikes and never a mirror-identical pair of crests, a cross-shaped burst at the guard centre, a long slender near-black textured hilt rod set in the guard on the side away from the blade and passing between the two horns, about a quarter of the sword's length, ending in a small spiked finial, and a straight blade with no teeth narrowing to a point at its end away from the guard, the fuller ending near that point in a small diamond shape, leaving the guard on the side opposite the hilt rod.
- Appears at tier 2 and holds above it, so tier 1 does not carry it: the fuller groove lit red down the blade; the cross-shaped burst at the guard centre burning red.
- Appears at tier 3 and holds above it, so tier 1 does not carry it: the red light leaving the blade past the tip.

| animation | choreography |
|---|---|
| `IDLE` | balanced ready stance, blade at a readable diagonal guard angle |
| `WALK` | controlled walk with the blade carried low and clear of the legs |
| `RUN` | blade angled back along the forearm, torso pitched forward |
| `BLOCK` | sword guard, blade across the body, free hand braced behind the flat |
| `HIT` | recoil with the guard pushed inward |
| `ATTACK_1` | quick diagonal cut from the high near side |
| `ATTACK_2` | committed horizontal follow-up with body rotation and a step |
| `SPECIAL_ATTACK` | shadow charge, drawn-back blade, then a lunging cut with a visible blade path and a finishing impact |
| `JUMP` | crouch with the Shadow Blade pulled in close, then launch with the blade clear of the legs |
| `FALL` | airborne with the Shadow Blade angled back, ready to land in guard |
| `GET_UP` | push up from one knee, the Shadow Blade held clear of the ground |
| `DEATH` | stagger, the Shadow Blade dropping from the grip, then collapse onto the side |
| `VICTORY` | confident low guard, blade presented across the body |

Tiers: T1 simple forged construction, matte dark steel, plain iron fittings, the red fissures lit only in the lower third of the blade nearest the guard and the thin red lines lit through the guard, the upper two thirds of the blade and the whole flat stay dark, the fuller and the cross burst stay dark, and none of the red leaves the blade; T2 the fissures lit the full length of the blade body with the thin red lines lit through the guard, the fuller groove lit red down the blade and the cross burst burning red at the guard centre, the flat between the fissures still dark, and still no light leaving the blade; T3 layered black steel, violet-grey etched fuller, severe ornate guard, the whole flat of the blade burning deep red between the fissures, lit from within so the blade reads as a red blade rather than a dark blade with bright lines on it, and the fissures and the guard lines brighter still inside that red, the cross burst burning red at the guard centre, the light leaving the weapon past the tip as a saturated red glow hanging in the air just beyond the point, unmistakably red rather than pale or pink, large enough to be seen from across a room, entirely outside the weapon's outline and brighter than any light on the weapon itself, and no new light inside the guard's openwork, which is a hole and not a light source, so the voids stay dark and the light does not gather in them, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the tip and around the whole weapon, so that light leaving the tip has room to fall into.

Identity set, constant in every tier: broad shield-shaped openwork guard with side wings, pierced by voids of irregular size and shape; two long horns sweeping along the hilt rod and curving inward over it; crest of shorter curved spikes between the horns, uneven in length and spacing; cross-shaped burst at the guard centre; long slender near-black hilt rod about a quarter of the sword's length, ending in a small spiked finial; straight black blade with no teeth, narrowing to a point; small diamond where the fuller ends near the point.

Effects: `shadow_blade_trail`, `shadow_blade_charge`, `shadow_blade_impact`, `shadow_blade_block`, `shadow_blade_special_burst`.

## Twin Fangs (`twin_fangs`)

- Hands: two. Grip: one compact dagger in each hand, both hands and blades move independently.
- Class: paired daggers. Reach: 300 px. Mass: very light. Balance: tip-forward, fast recovery.
- Construction: two matched daggers, the same dagger twice with the second turned half a way round, each an S-shaped double-curved flame blade, white-hot with a pale core and an orange-yellow flame band along its edges, narrowing to a sharp point at its end away from the handle with a few small flame tongues standing off the edge and off that point, every one of them continuous with the blade it comes off and none of them floating free of it, a round gold boss at the blade base holding one large swirled blue cabochon with a flared gold guard curl and one small gold spur, gold scroll engraving on the blade base, a crescent-curved gold filigree handle set with small blue enamel inlays of clearly varying size and shape scattered unevenly through the scrollwork with bare gold between them, never a regular row of identical panels, and a gold beast or bird head with a small crest and one blue eye at the handle end.
- Appears at tier 2 and holds above it, so tier 1 does not carry it: the flame lit along the cutting edge of each blade.
- Appears at tier 3 and holds above it, so tier 1 does not carry it: the fire over the whole blade and rising past the blade tips outside the weapon's outline.

| animation | choreography |
|---|---|
| `IDLE` | agile guarded pose with both blades visible, weight on the balls of the feet |
| `WALK` | short quick steps, blades held at chest height |
| `RUN` | blades swept back, torso low |
| `BLOCK` | crossed-dagger defense |
| `HIT` | shoulder turn with both blades dropping |
| `ATTACK_1` | alternating left then right strike |
| `ATTACK_2` | flowing combination with changed footwork and crossing blade paths |
| `SPECIAL_ATTACK` | rapid twin-dagger sequence ending in a readable crossed or outward finish |
| `JUMP` | crouch with both Twin Fangs blades tucked in, then launch with the arms driving up |
| `FALL` | airborne with both Twin Fangs blades back and open, ready to land in a rake |
| `GET_UP` | push up from one knee with one Twin Fangs blade on the ground for balance |
| `DEATH` | stagger, the Twin Fangs blades dropping from the grip, then collapse onto the side |
| `VICTORY` | both daggers displayed, one high one low |

Tiers: T1 simple forged pair, the blades a dull charcoal-ember under a plain matte finish, the flame tongues standing off the edge as unlit shape; T2 the two blades with red-orange flame along their cutting edges, white-hot at the core with the pale band along the edge, the flats the dark charcoal-ember material, and the gold fittings carrying no fire at all; T3 the same fire over the whole of both blades and rising past their tips outside the weapon's outline, so the silhouette itself is on fire, and the gold fittings carrying it as well, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the tips and around the whole weapon, so that the flames standing past the tips have room inside the frame.

Identity set, constant in every tier: two matched daggers, the second turned half a way round; S-shaped double-curved blade in the family's flame silhouette; a few small flame tongues standing off the blade edge and off its point, continuous with the blade; round gold boss at the blade base holding one large swirled blue cabochon; flared gold guard curl and one small gold spur at the blade base; crescent-curved gold filigree handle with small blue enamel inlays of varying size; gold beast or bird head with a small crest and one blue eye at the handle end.

Effects: `twin_fangs_left_trail`, `twin_fangs_right_trail`, `twin_fangs_cross_slash`, `twin_fangs_special_burst`, `twin_fangs_block`.

## Void Spear (`void_spear`)

- Hands: two. Grip: both hands on the shaft at spaced positions; the full length stays visible.
- Class: polearm. Reach: 900 px. Mass: medium. Balance: long, momentum at the tip.
- Construction: a long narrow closed spire blade, pale lavender-pink, with a long diamond-shaped window down its centre filled with red-pink lightning-crack lines, edges mostly smooth with a few small nicks on the upper left edge, uneven in size and spacing, never a regular saw edge and never a repeating notch, and two short pointed flares at the blade base; a dark violet openwork filigree collar of swirling vine-like curls below the blade with a pink-red keyhole core at its upper centre and one curved claw hook at each lower side; two ravens perched on the collar one each side, facing inward, wings raised and spread, purple-black with a violet sheen; a thin straight mauve haft with a small ornate silver ring sleeve at its top, wrapped the whole way down in a thorned vine carrying four purple lotus-like blooms, two near the top, one at each side of the haft at the middle and one low above the flame; a small ornate spiked ferrule low on the haft.
- Appears at tier 2 and holds above it, so tier 1 does not carry it: two ravens on the collar, one each side, facing inward, wings raised and spread; a violet-pink flame coil of two or three loops spiralling round the lower third of the haft; the red-pink crack lines in the blade window glowing; the pink-red keyhole core in the collar glowing.

| animation | choreography |
|---|---|
| `IDLE` | balanced spear-ready stance, shaft low across the body, both hands set |
| `WALK` | shaft carried level, butt clear of the ground |
| `RUN` | shaft angled back, both hands fixed |
| `BLOCK` | plausible shaft guard, both hands spaced, head angled to deflect |
| `HIT` | shaft driven back into the body |
| `ATTACK_1` | direct thrust with full extension, contact and recovery |
| `ATTACK_2` | thrust that converts into a sweep |
| `SPECIAL_ATTACK` | void-charged thrust and rotation with a clear final impact |
| `JUMP` | crouch with the Void Spear pulled in close, then launch keeping the far end clear of the ground |
| `FALL` | airborne with the Void Spear held back and braced, ready to land in guard |
| `GET_UP` | push up from one knee with the Void Spear planted as a support |
| `DEATH` | stagger back, the Void Spear swinging loose, then collapse with it falling across the body |
| `VICTORY` | stable two-handed display, butt planted |

Tiers: T1 plain dark shaft, the head in its own pale lavender-pink held matte, the diamond window and the keyhole core dark and unlit so their crack lines read as dark cracks rather than as light, a single thin red edge, and no glow anywhere on the weapon; T2 segmented shaft with dark bands, thin silver fracture lines on the head, violet light at the collar, two ravens added on the collar and the violet flame coil spiralling the lower haft; T3 black steel head with a void slit, silver-etched shaft bands, red edges, the two ravens on the collar and the violet flame coil at the lower haft, and the light leaving the blade along the line of the thrust as a short violet-pink flare, brighter than any light on the weapon itself, entirely outside the blade's outline, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the weapon and around it, so that the light leaving it has room inside the frame.

Identity set, constant in every tier: long narrow closed spire blade, pale lavender-pink; long diamond-shaped window down the blade centre with red-pink lightning-crack lines; two short pointed flares at the blade base; dark violet openwork filigree collar with a pink-red keyhole core and one claw hook at each lower side; thin straight mauve haft with a small ornate silver ring sleeve at its top; thorned vine wrapped the whole way down the haft, carrying four purple lotus-like blooms; small ornate spiked ferrule low on the haft.

Effects: `void_spear_thrust_trail`, `void_spear_sweep_trail`, `void_spear_charge`, `void_spear_impact`, `void_spear_special_burst`, `void_spear_block`.

## Soul Reaper (`soul_reaper`)

- Hands: two. Grip: two-handed grip with proper hand spacing along the shaft.
- Class: polearm. Reach: 780 px. Mass: heavy at the head. Balance: top-heavy, circular momentum.
- Construction: a black scythe blade with red veining, a solid crescent of black metal whose two edges are not the same edge and are stated apart: the outer edge carries the barbs, and the inner curve is the cutting edge, a bright red edge running clean from socket to tip with no barb, no tooth and no notch anywhere on it; along the outer edge in order from the socket, bare edge for the first third, one barb at a third of the way along standing no more than a tenth of the blade's width above it, bare edge again, a run of two barbs around the middle of the blade with the taller of them a third of a blade's width tall, bare edge for the next sixth, one barb at about two thirds of the way along, the longest on the blade at half its width, bare edge, and one more barb inside the final quarter standing about a tenth of the blade's width, so the point itself is bare, five barbs along the outer edge and no others, every one of them continuous with the outer edge and growing out of it, and none of them on the inner curve, with the white specular star flash lying on the blade surface as a highlight, never a burst, a hub or a starburst, and never separating any part of the blade from the blade, a four-pointed bright red star core at the blade root, the same star the pendants use, one very long thin spike sweeping up and away from it, several short spikes round the core, and two crescent counter-blades both on the left of the socket, one large hook below and one smaller hook above it, five thin dark chain strands hanging from the crown, at five different depths so they cascade rather than stand in a row, every pendant the same object, a four-pointed spiked star in red and black with a ring link above it and one long tapering spike below, and no dagger and no cross anywhere: reading left to right, a short strand from the left horn with its small spiked star highest, then two long strands hanging to mid-haft with their large pendants lower, then a strand carrying two small star ornaments along its length and ending in a point, then the longest strand at the right of the group with its small star lowest of the five, every chain attached to the weapon, five spiked star clusters down the haft, the first at the socket where the haft meets the blade in among the collar spikes and the four below it clear of the collar, unevenly spaced and tightening toward the butt, the lowest at the butt with a tapering point below it as the ferrule, red cores in each, torn crimson ribbons that begin at the crown and wrap the haft, torn and still,a dark haft under them, one torn crimson ribbon running between each pair of clusters from the collar down the whole shaft, so the five clusters are strung on that one ribbon and it shows in every gap between them, with no gold, bronze or cream veining or etching on it.
- Appears at tier 2 and holds above it, so tier 1 does not carry it: the red cores in the five haft clusters glowing.

| animation | choreography |
|---|---|
| `IDLE` | controlled grounded stance, scythe held across the body, blade away from the legs |
| `WALK` | shaft carried at the side, blade trailing |
| `RUN` | scythe angled back over the shoulder |
| `BLOCK` | shaft and blade forming a defensive angle |
| `HIT` | stagger with the shaft swinging loose |
| `ATTACK_1` | broad horizontal sweep |
| `ATTACK_2` | rising hook-like cut with a different path |
| `SPECIAL_ATTACK` | circular reaper sequence with wind-up, full rotation and a finishing arc |
| `JUMP` | crouch with the Soul Reaper pulled in close, then launch keeping the far end clear of the ground |
| `FALL` | airborne with the Soul Reaper held back and braced, ready to land in guard |
| `GET_UP` | push up from one knee with the Soul Reaper planted as a support |
| `DEATH` | stagger back, the Soul Reaper swinging loose, then collapse with it falling across the body |
| `VICTORY` | stable display of the full scythe, butt planted |

Tiers: T1 plain dark shaft, matte iron blade, thin red edge along the curve; T2 a reinforced crown carrying a red star core, barbs added along the spine, star pendants hung on the five chain strands, longer crimson ribbons; T3 a heavy spiked crown, spine barbs of varying length, red veining across the black blade face, ribbons wrapping the haft, a spiked star ferrule, and a soft red smear of light trailing behind the curve of the blade, outside the weapon's outline, red rather than white, thicker than the blade's own edge line and fading outward as it goes, so it reads as light the blade has left behind rather than a line drawn behind it, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the weapon and around it, so that the light leaving it has room inside the frame.

Identity set, constant in every tier: solid black crescent blade with a bright red cutting edge on the inner curve only, no barb on it; five barbs along the outer edge at the stated positions, the point itself bare; four-pointed bright red star core at the blade root with one very long thin spike; two crescent counter-blades and hooks on the left of the socket; five thin dark chain strands hanging at five different depths, each ending in a four-pointed spiked star pendant; five spiked star clusters down the haft with red cores, unevenly spaced; one torn crimson ribbon running between the clusters down the whole shaft.

Effects: `soul_reaper_trail`, `soul_reaper_charge`, `soul_reaper_arc`, `soul_reaper_impact`, `soul_reaper_special_burst`, `soul_reaper_block`.

## War Hammer (`war_hammer`)

- Hands: two. Grip: both hands on the haft with leverage-appropriate spacing.
- Class: heavy bludgeon. Reach: 560 px. Mass: very heavy. Balance: head-heavy, needs counterweight.
- Construction: a heavy dark plum-charcoal head lying across the top of the haft, its long axis at right angles to the haft, the haft meeting the head at the centre block and the cap and the striking plate pointing to opposite sides with both of them horizontal, with a red rim light on every edge, in three zones: at the outer end a stacked angular armoured cap carrying four spikes, one large pointing up and out, two small close together on top and one pointing outward at the lower end; in the centre a carved block of dark relief faces and filigree over a red-orange panel with one small spike on top; at the other end a large flat striking plate with a curved flange standing behind it, its outer edge cut into visible notches rather than drawn as surface lines, its lower lobe flaring a little at the bottom edge and then ending, and a large cone spike projecting from the end of the face; a haft with a wide flared disc collar at the head, a short dark band set with one red rectangular gem, a ring collar, one crimson cord-wrapped grip, a flared disc collar below it, a lower shaft in a dark diamond lattice with thin red lines, a ring collar and faceted conical block, and a faceted pommel carrying small spikes and one large arrowhead point at the very end.
- Appears at tier 2 and holds above it, so tier 1 does not carry it: the red-orange panel in the centre block glowing; the red edge on every rim of the head glowing.

| animation | choreography |
|---|---|
| `IDLE` | grounded heavy stance, head resting low, both hands set |
| `WALK` | heavy deliberate steps, head carried low |
| `RUN` | head carried back, torso pitched |
| `BLOCK` | defensive brace using the head and haft |
| `HIT` | deep stagger, hammer swinging wide |
| `ATTACK_1` | overhead slam with anticipation, acceleration, impact and slow recovery |
| `ATTACK_2` | heavy horizontal swing with a full hip turn |
| `SPECIAL_ATTACK` | charged heavy strike with ground impact and shockwave |
| `JUMP` | crouch with the War Hammer pulled in close, then launch keeping the far end clear of the ground |
| `FALL` | airborne with the War Hammer held back and braced, ready to land in guard |
| `GET_UP` | push up from one knee with the War Hammer planted as a support |
| `DEATH` | stagger back, the War Hammer swinging loose, then collapse with it falling across the body |
| `VICTORY` | grounded two-handed display, head down |

Tiers: T1 plain iron head with chipped edges, plain dark haft; T2 banded iron head, a glowing orange-red fissure across the face, dull red heat in the cracks; T3 black steel head with a plum band, glowing red cracks, spiked reverse, the red heat rising off the four spikes on the armoured cap as short red tongues, each still attached at its base and standing outside the head's outline, so the head grows teeth of light, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the weapon and around it, so that the light leaving it has room inside the frame.

Identity set, constant in every tier: heavy dark plum-charcoal head lying across the top of the haft, both ends horizontal; stacked angular armoured cap carrying four spikes at the outer end; carved relief centre block over a red-orange panel with one small spike on top; large flat striking plate with a curved flange, a notched outer edge and a large cone spike from its face; haft with a wide flared disc collar at the head, a band set with one red rectangular gem, and a crimson cord-wrapped grip; lower shaft in a dark diamond lattice with thin red lines; faceted pommel with small spikes and one large arrowhead point.

Effects: `war_hammer_charge`, `war_hammer_swing_trail`, `war_hammer_impact`, `war_hammer_ground_shockwave`, `war_hammer_special_burst`, `war_hammer_block`.

## Doom Axe (`doom_axe`)

- Hands: two. Grip: both hands on the haft for leverage.
- Class: heavy axe. Reach: 600 px. Mass: heavy. Balance: edge-forward, wide arc.
- Construction: a very large deep blue crescent filled with pale blue scrollwork, opening to the right, its outer convex edge a cream-white-cyan band running the whole outer arc from the head's lower tip round the top to where the edge meets the winged head, and a single continuous sheet of teal-cyan flame standing off that band along the same arc, touching it and reaching out about half the head's height beyond it, the upper tip running out into a long flame; the crescent set in a winged gothic dark blue head with one three-lobed cut-out on the blade side, one arched keyhole notch below the centre, and on the right a pointed back wing carrying a pedestal with one skull and one spiked finial on top, the back wing with one continuous plume of teal flame curling off it and staying attached to the wing, with no free-floating wisp anywhere off the weapon; the flame off the back wing leaves the wing only where the wing itself ends, and no part of that flame is separated from the wing by white anywhere along its length; below the head a spiked collar boss holding a second skull, a long thin plain dark blue-black shaft with a section of spiral wire wrap and ribbed rings in its lower half, and a dark winged cap at the butt holding one diamond-shaped bright cyan gem pointing down like an arrowhead.
- Appears at tier 2 and holds above it, so tier 1 does not carry it: the cream-white-cyan band along the outer arc glowing, in the family's teal-cyan.

| animation | choreography |
|---|---|
| `IDLE` | strong balanced stance, axe head low and outside the leg |
| `WALK` | axe carried at the side, edge back |
| `RUN` | axe angled back, edge clear of the body |
| `BLOCK` | shaft and axe head forming a guard |
| `HIT` | twist with the axe dropping |
| `ATTACK_1` | powerful diagonal chop |
| `ATTACK_2` | horizontal cleave with a distinct arc and body movement |
| `SPECIAL_ATTACK` | charged cleaving attack with a strong finishing arc and impact |
| `JUMP` | crouch with the Doom Axe pulled in close, then launch keeping the far end clear of the ground |
| `FALL` | airborne with the Doom Axe held back and braced, ready to land in guard |
| `GET_UP` | push up from one knee with the Doom Axe planted as a support |
| `DEATH` | stagger back, the Doom Axe swinging loose, then collapse with it falling across the body |
| `VICTORY` | full axe displayed, haft across the body |

Tiers: T1 plain iron head, rough ground edge, plain dark haft; T2 reinforced cheek, pale blue fracture lines on the crescent, dull teal heat; T3 black steel crescent with pale blue scrollwork across the cheek, a glowing teal-cyan edge, the flame standing off the outer arc lifted off the edge as longer lit tongues that trail past the crescent's outline, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the weapon and around it, so that the light leaving it has room inside the frame.

Identity set, constant in every tier: very large deep blue crescent opening to the right, pale blue scrollwork inside; cream-white-cyan band along the whole outer arc; one continuous sheet of teal-cyan flame standing off that band, its upper tip running out into a long flame; winged gothic dark blue head with a three-lobed cut-out and an arched keyhole notch; pointed back wing carrying a pedestal with one skull and one spiked finial; one continuous teal flame plume off the back wing, with no free-floating wisp; spiked collar boss holding a second skull below the head; long thin plain blue-black shaft with a spiral wire wrap and ribbed rings in its lower half; winged butt cap holding one diamond-shaped bright cyan gem pointing down.

Effects: `doom_axe_trail`, `doom_axe_charge`, `doom_axe_impact`, `doom_axe_cleave_arc`, `doom_axe_special_burst`, `doom_axe_block`.

## War Claws (`war_claws`)

- Hands: two. Grip: no handle: each assembly mounts to its hand and forearm, both hands move independently.
- Class: hand-mounted. Reach: 220 px. Mass: light. Balance: close-range, wrist-led.
- Construction: one armoured forearm gauntlet from elbow to a closed knuckled hand, worn on the arm at the right of the image, in dark navy-black plate with a cobalt-blue scale texture crossed by long angular hexagonal outlines of cyan seam with thin branching cracks; two curved horns at the elbow end, a tall one at the upper right curving up and inward and a smaller one at the upper left, both with cyan edges; and at the fingertips four claws of cyan-white crystal, three long ones sweeping down from the left and middle fingers at different lengths and one hooked claw on the right curving up and inward like a thumb.
- Appears at tier 2 and holds above it, so tier 1 does not carry it: the cyan to teal hexagonal seams glowing; the cyan edges of the two horns glowing; the cyan-white crystal of the four claws glowing.

| animation | choreography |
|---|---|
| `IDLE` | close-range guarded pose with both claws visible, hands open |
| `WALK` | short steps, claws held low and open |
| `RUN` | claws swept back, arms pumping |
| `BLOCK` | crossed-forearm and claw guard |
| `HIT` | arms thrown open |
| `ATTACK_1` | rapid rake with one hand then the other |
| `ATTACK_2` | crossing slash with distinct left and right paths |
| `SPECIAL_ATTACK` | alternating dual-claw sequence with a strong finish |
| `JUMP` | crouch with both claws tucked to the chest, then launch with the arms driving up |
| `FALL` | airborne with both claws pulled back and open, ready to rake on landing |
| `GET_UP` | push up from one knee with the claws dragging across the ground |
| `DEATH` | stagger, arms falling open, then collapse onto the side with the claws splayed |
| `VICTORY` | both claws shown with natural hands |

Tiers: T1 four plain curved claws per assembly, strapped leather and iron brace; T2 cyan fracture lines across the braces; T3 black crystal blades with cyan-etched bases, glowing cyan edges, and each claw leaving a short cyan streak hanging in the air behind it, brighter than the glow on the claws, entirely outside the hand's outline, four separate streaks following four separate paths with nothing filling the space between them, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the weapon and around it, so that the light leaving it has room inside the frame.

Identity set, constant in every tier: one armoured forearm gauntlet from elbow to a closed knuckled hand; dark navy-black plate with a cobalt-blue scale texture and cyan hexagonal seams; two curved horns at the elbow end, the taller one at the upper right; four claws of cyan-white crystal at the fingertips, three long ones sweeping down; the right claw hooked like a thumb, curving up and inward.

Effects: `war_claws_left_trail`, `war_claws_right_trail`, `war_claws_cross_slash`, `war_claws_special_burst`, `war_claws_impact`, `war_claws_block`.

## Twinblade (`twinblade`)

- Hands: two. Grip: one hand on each short grip, the chain running between the two blades.
- Class: chained pair. Reach: 700 px. Mass: medium. Balance: each blade balanced at its own grip, the chain the link between them.
- Construction: two black crescent kama blades with a bright blue-white inner edge, a hooked rear spur, a faint blue floral engraving on each upper flat, a short grip of lilac cord, a pale pink-violet and never a blue-violet, wrapped over a dark core on each blade, spiked star head end weights with blue tassels, and dark link chains between them.
- Appears at tier 2 and holds above it, so tier 1 does not carry it: a small blue light in the centre of each star head.

| animation | choreography |
|---|---|
| `IDLE` | ready stance with one blade leading and the other trailing, the chain gathered in slack loops that hang below the pair, every loop closed |
| `WALK` | blades carried low and apart, the chain gathered in loops that swing as he walks, every loop closed |
| `RUN` | blades trailing back, the chain gathered in loops that trail behind the body, every loop closed |
| `BLOCK` | guard made with the chain gathered in loops and held across the guard between the two blades, both blades forward, every loop closed |
| `HIT` | the pose broken by the hit, the far blade driven wide, the chain still gathered in loops as it follows, every loop closed |
| `ATTACK_1` | the lead blade drives and the far blade follows on the chain |
| `ATTACK_2` | alternating-blade combination, the chain whipping between the strikes |
| `SPECIAL_ATTACK` | chain spin, the chain thrown out as the arc of the turn: about one and a half turns around the body, each loop a step behind the one ahead, the two blades leading at the outer end and the chain coming back round to them, the whole chain inside the frame and the lowest loop clear of the ground |
| `JUMP` | crouch with both Twinblade blades tucked in, then launch with the arms driving up |
| `FALL` | airborne with both Twinblade blades back and open, ready to land in a rake |
| `GET_UP` | push up from one knee with one Twinblade blade on the ground for balance |
| `DEATH` | stagger, the Twinblade blades dropping from the grip, then collapse onto the side |
| `VICTORY` | both blades and the chain displayed |

Tiers: T1 two plain dark crescent blades on short wrapped grips, joined by a plain dark chain, thin blue-white edge lines; T2 blue-white fracture lines along both blades, reinforced grip collars; T3 black steel blades with blue-white etched fullers, ornate grip collars, brighter blue-white edges, and the small blue light in each star head brightening, and the light running the whole length of the chain and past the end weights, so the chain reads lit outside the blades' outline, the whole weapon drawn at about four fifths of the canvas height, with clear white space above the weapon and around it, so that the light leaving it has room inside the frame.

Identity set, constant in every tier: two black crescent kama blades with a bright blue-white inner edge; hooked rear spur on each blade; faint blue floral engraving on each upper flat; short grip of lilac cord, a pale pink-violet and never a blue-violet, wrapped over a dark core on each blade; spiked star head end weights with blue tassels; dark link chains between them.

Effects: `twinblade_spin_trail`, `twinblade_end_trails`, `twinblade_charge`, `twinblade_impact`, `twinblade_special_burst`, `twinblade_block`.

## Tiers: what is constant, and what a tier may change

This section replaces one sentence that used to open this document: *tiers change materials and finish,
never construction*. That sentence was false against this same document, in every family. Read the tier
lines above against the construction paragraphs: War Claws go from three blades to four and then gain a
thumb blade, Twin Fangs grow hooked tips, Shadow Blade grows a longer crossguard with a ward spike, War
Hammer grows a spiked reverse, Twinblade gains reinforced grip collars, Doom Axe a reinforced cheek, Soul
Reaper a reinforced socket, Void Spear a void slit in the head. Eight of eight families change a part
somewhere in their tier line. A rule that the document breaks in every family cannot judge anything, and
it was never enforced by anything either: until 2026-12-10 no tier prompt, no gate and no record compared
a tier sprite to the weapon it belongs to.

The rule, corrected:

1. **The identity set is constant.** The parts listed under each family above are what make that family
   that weapon. No tier drops one, replaces one, or substitutes a different weapon's part for one.
2. **A tier delta is bounded and named.** A tier may change materials, finish, glow and colour freely. It
   may add or change a *part* only where its own tier line names that part. War Claws' fourth blade is
   allowed because the tier line says four blades; a leaf-shaped steel blade on the Void Spear is not,
   because no tier line says the spear's blade changes shape.
3. **The master is the reference, not the family name.** A tier sprite is drawn from the family's master
   as reference image, with its tier delta applied to it. A tier drawn from the family name plus the
   materials ladder comes back as a different weapon, which is what the 2026-12-08 tier sprites did.
4. **Acceptance is the identity set, part by part.** A tier sprite is accepted only when every identity
   part is present, each one judged and recorded. The records are `manifests/tier_identity_*.json` and
   each names the scale its verdict was taken at, because a contact-sheet read cannot see a diamond
   window's rim and a 1:1 read can. A 1:1 pass outranks a contact-sheet pass on the same family, and the
   build refuses to write a manifest at all for a family whose tier sprites have no recorded verdict.

The rule covers weapons. Armour tiers (`component_breakdown_armor.md`) are a separate progression and
are not governed by it.

## What makes a set weapon-specific

- Grip count and spacing differ per family: one hand, two hands, one per hand, hand-mounted.
- Reach decides the attack path: a thrust family never uses a horizontal cleave, a heavy
  family always shows anticipation and recovery, a paired family never moves as one blade.
- Block pose is built from the weapon's own geometry: blade flat, crossed daggers, shaft angle,
  hammer brace, clawed forearms, connected-weapon guard.
- Victory displays the weapon the way the weapon wants to be held: planted butt for polearms,
  low guard for the sword, both ends for the twinblade.
