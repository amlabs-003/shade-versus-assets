# Weapon library: modular breakdown

Eight families, three visual tiers each. Each family has its own grip, idle, block, attack
choreography, special and victory. Tiers change materials and finish, never construction, so the
animation set is authored once per family and reused across its three tiers.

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
- Construction: charcoal-violet and black steel with a black central fuller and glowing red through the blade body, a broad shield-shaped openwork guard with side wings in black with violet-grey highlights carrying above it two long horns curving up and inward with about four shorter spikes between them, a red cross-shaped burst at the guard centre, a long slender near-black textured hilt rod rising from the top of the guard, about a fifth of the sword's length, ending in a small spiked finial, and a straight blade with no teeth.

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

Tiers: T1 simple forged construction, matte dark steel, plain iron fittings; T2 fuller groove, gold fracture lines on the steel, longer crossguard with a ward spike; T3 layered black steel, gold-etched fuller, severe ornate guard, red glowing edge, violet mist.

Effects: `shadow_blade_trail`, `shadow_blade_charge`, `shadow_blade_impact`, `shadow_blade_block`, `shadow_blade_special_burst`.

## Twin Fangs (`twin_fangs`)

- Hands: two. Grip: one compact dagger in each hand, both hands and blades move independently.
- Class: paired daggers. Reach: 300 px. Mass: very light. Balance: tip-forward, fast recovery.
- Construction: two matched daggers, the same dagger twice with the second turned half a way round, each an S-shaped double-curved flame blade, white-hot with a pale core and an orange-yellow flame band along its edges, a round gold boss at the blade base holding one large swirled blue cabochon with a flared gold guard curl and one small gold spur, gold scroll engraving on the blade base, a crescent-curved gold filigree handle with about eight small blue enamel panels, and a gold beast or bird head with one blue eye at the handle end.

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

Tiers: T1 simple forged pair, matte dark steel, plain grips; T2 gold fracture lines, hooked tips, red edge glow; T3 black steel with gold-etched spines, sharp hooks, violet thread grips, bright red edges.

Effects: `twin_fangs_left_trail`, `twin_fangs_right_trail`, `twin_fangs_cross_slash`, `twin_fangs_special_burst`, `twin_fangs_block`.

## Void Spear (`void_spear`)

- Hands: two. Grip: both hands on the shaft at spaced positions; the full length stays visible.
- Class: polearm. Reach: 900 px. Mass: medium. Balance: long, momentum at the tip.
- Construction: a long narrow closed spire blade, pale lavender-pink, about a quarter of the spear's height, with a long diamond-shaped window down its centre filled with glowing red-pink lightning-crack lines, smooth edges with two small nicks on the upper left edge and two short pointed flares at the blade base; a dark violet openwork filigree collar of swirling vine-like curls below the blade with a glowing pink-red keyhole core at its upper centre and one curved claw hook at each lower side; two ravens perched on the collar one each side, facing inward, wings raised and spread, purple-black with a violet sheen; a thin straight mauve haft with a small ornate silver ring sleeve at its top, wrapped the whole way down in a thorned vine carrying five purple lotus-like blooms, three near the top, one in the middle and one low; a small ornate spiked ferrule low on the haft.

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

Tiers: T1 plain dark shaft, matte iron head, single thin red edge; T2 segmented shaft with dark bands, gold fracture lines on the head, violet socket light; T3 black steel head with a void slit, gold-etched shaft bands, red edges, drifting violet shards.

Effects: `void_spear_thrust_trail`, `void_spear_sweep_trail`, `void_spear_charge`, `void_spear_impact`, `void_spear_special_burst`, `void_spear_block`.

## Soul Reaper (`soul_reaper`)

- Hands: two. Grip: two-handed grip with proper hand spacing along the shaft.
- Class: polearm. Reach: 780 px. Mass: heavy at the head. Balance: top-heavy, circular momentum.
- Construction: a black scythe blade with red veining and a bright red cutting edge along the inner curve, a dense irregular row of small backward-swept teeth along the whole top edge, about eighteen to twenty of them, with three or four longer spikes near the blade root, the long ones at the root and the small teeth running on toward the tip, a four-pointed bright red star core at the blade root, the same star the pendants use, one very long thin spike sweeping up and away from it, several short spikes round the core, and two crescent counter-blades both on the left of the socket, one large hook below and one smaller hook above it, five thin dark chain strands hanging from the crown, every pendant the same object, a four-pointed spiked star in red and black with a ring link above it and one long tapering spike below, and no dagger and no cross anywhere: from left to right a short strand from the left horn ending in a small spiked star, two long strands, left and centre, each ending in the large pendant, a right-hand strand carrying two small star ornaments along its length and ending in a point, and a lower right strand ending in a small star, every chain attached to the weapon, torn crimson ribbons that begin at the crown and wrap the haft, torn and still, a dark haft carrying five spiked star clusters with glowing red cores spaced roughly a hand apart down its length, the lowest at the butt with a tapering point below it as the ferrule, the crimson ribbons wrapping the haft between them, with no gold, bronze or cream veining or etching on it.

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

Tiers: T1 plain dark shaft, matte iron blade, thin red edge along the curve; T2 reinforced socket, gold fracture lines along the curve, violet light in the beard; T3 black steel blade with gold-etched spine, violet void slit, red edge, drifting soul motes.

Effects: `soul_reaper_trail`, `soul_reaper_charge`, `soul_reaper_arc`, `soul_reaper_impact`, `soul_reaper_special_burst`, `soul_reaper_block`.

## War Hammer (`war_hammer`)

- Hands: two. Grip: both hands on the haft with leverage-appropriate spacing.
- Class: heavy bludgeon. Reach: 560 px. Mass: very heavy. Balance: head-heavy, needs counterweight.
- Construction: a heavy dark plum-charcoal head lying across the top of the haft with a red rim light on every edge, in three zones: at the outer end a stacked angular armoured cap carrying four spikes, one large pointing up and out, two small close together on top and one pointing outward at the lower end; in the centre a carved block of dark relief faces and filigree over a glowing red-orange panel with one small spike on top; at the other end a large flat striking plate with a curved notched flange standing behind it, a second flared flange below it and a large cone spike projecting from the end of the face; a haft with a wide flared disc collar at the head, a short dark band set with one red rectangular gem, a ring collar, one crimson cord-wrapped grip, a flared disc collar below it, a lower shaft in a dark diamond lattice with thin red lines, a ring collar and faceted conical block, and a faceted pommel carrying small spikes and one large arrowhead point at the very end.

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

Tiers: T1 plain iron head with chipped edges, plain dark haft; T2 banded iron head, gold fracture line across the face, dull red heat in the cracks; T3 black steel head with gold band, glowing red cracks, spiked reverse, violet embers.

Effects: `war_hammer_charge`, `war_hammer_swing_trail`, `war_hammer_impact`, `war_hammer_ground_shockwave`, `war_hammer_special_burst`, `war_hammer_block`.

## Doom Axe (`doom_axe`)

- Hands: two. Grip: both hands on the haft for leverage.
- Class: heavy axe. Reach: 600 px. Mass: heavy. Balance: edge-forward, wide arc.
- Construction: a very large deep blue crescent filled with pale blue scrollwork, opening to the right, its outer convex edge a broad glowing cream-white-cyan band with teal-cyan flame tongues standing off it and the upper tip running out into a long flame; the crescent set in a winged gothic dark blue head with one three-lobed cut-out on the blade side, one arched keyhole notch below the centre, and on the right a pointed back wing carrying a pedestal with one skull and one spiked finial on top, the back wing with its own teal flame curling off it; below the head a spiked collar boss holding a second skull, a long thin plain dark blue-black shaft with a section of spiral wire wrap and ribbed rings in its lower half, and a dark winged cap at the butt holding one diamond-shaped bright cyan gem pointing down like an arrowhead.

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

Tiers: T1 plain iron head, rough ground edge, plain dark haft; T2 reinforced cheek, gold fracture lines on the crescent, dull red heat; T3 black steel crescent with gold-etched cheek, glowing red edge, violet embers.

Effects: `doom_axe_trail`, `doom_axe_charge`, `doom_axe_impact`, `doom_axe_cleave_arc`, `doom_axe_special_burst`, `doom_axe_block`.

## War Claws (`war_claws`)

- Hands: two. Grip: no handle: each assembly mounts to its hand and forearm, both hands move independently.
- Class: hand-mounted. Reach: 220 px. Mass: light. Balance: close-range, wrist-led.
- Construction: one armoured forearm gauntlet from elbow to a closed knuckled hand, in dark navy-black plate with a cobalt-blue scale texture crossed by long angular hexagonal outlines of glowing cyan seam with thin branching cracks; two curved horns at the elbow end, a tall one at the upper right curving up and inward and a smaller one at the upper left, both with glowing cyan edges; and at the fingertips four claws of glowing cyan-white crystal, three sweeping down at different lengths and one hooked claw on the right curving up and inward like a thumb.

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

Tiers: T1 three plain curved blades per assembly, strapped leather and iron brace; T2 four blades per hand with a hooked outer blade, gold fracture lines on the braces; T3 black steel blades with gold-etched bases, a thumb blade, red edges, violet joint light.

Effects: `war_claws_left_trail`, `war_claws_right_trail`, `war_claws_cross_slash`, `war_claws_special_burst`, `war_claws_impact`, `war_claws_block`.

## Twinblade (`twinblade`)

- Hands: two. Grip: both hands on the central grip, both ends connected and visible.
- Class: double-ended. Reach: 700 px. Mass: medium. Balance: balanced at the centre, rotational.
- Construction: two black crescent kama blades with a bright blue-white inner edge, a hooked rear spur, a glowing blue rune on each flat, purple-wrapped grips over a violet-blue core, spiked star head end weights with blue tassels, and dark link chains between them.

| animation | choreography |
|---|---|
| `IDLE` | balanced two-handed ready stance, one end forward and low |
| `WALK` | weapon carried level across the body |
| `RUN` | weapon angled back, both ends clear of the ground |
| `BLOCK` | guard using the connected weapon, one end braced |
| `HIT` | rotation broken, weapon dipping |
| `ATTACK_1` | controlled rotation with one leading end |
| `ATTACK_2` | alternating-end combination |
| `SPECIAL_ATTACK` | signature spin sequence with readable acceleration and a final pose |
| `JUMP` | crouch with the Twinblade pulled in close, then launch keeping the far end clear of the ground |
| `FALL` | airborne with the Twinblade held back and braced, ready to land in guard |
| `GET_UP` | push up from one knee with the Twinblade planted as a support |
| `DEATH` | stagger back, the Twinblade swinging loose, then collapse with it falling across the body |
| `VICTORY` | both ends and the central grip displayed |

Tiers: T1 two plain dark blades joined at a plain central grip, thin red edge lines; T2 gold fracture lines on both blades, reinforced central collar, violet joint light; T3 black steel blades with gold-etched fullers, ornate central collar, red edges, violet mist.

Effects: `twinblade_spin_trail`, `twinblade_end_trails`, `twinblade_charge`, `twinblade_impact`, `twinblade_special_burst`, `twinblade_block`.

## What makes a set weapon-specific

- Grip count and spacing differ per family: one hand, two hands, one per hand, hand-mounted.
- Reach decides the attack path: a thrust family never uses a horizontal cleave, a heavy
  family always shows anticipation and recovery, a paired family never moves as one blade.
- Block pose is built from the weapon's own geometry: blade flat, crossed daggers, shaft angle,
  hammer brace, clawed forearms, connected-weapon guard.
- Victory displays the weapon the way the weapon wants to be held: planted butt for polearms,
  low guard for the sword, both ends for the twinblade.
