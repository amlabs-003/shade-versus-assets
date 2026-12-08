# VOID ELITE working notes

## Blade length on the idle provenance redraws (recorded 2026-12-08)

Four of the five idle redraws measure a blade length of 423-435 px where the
originals measured 748-968 px. This is NOT the redraw losing half a blade: the
accent mask splits the blade at the leg, so it measures one fragment. The gate
that decided each replacement was axis angle (140.0-140.3 deg against the
master's 139.85, delta 0.18-0.44) and blade elongation (71-113), both in band on
every redraw; hue stayed at 273.5-274.9 at 100% in band. Do not read 423 as a
regression against 748. Originals kept as work/raw/idle/*_old.png.

## Canvas clause: there never was one

The prompts in this pack carry no canvas, aspect-ratio or "landscape" clause at
any point in their history. The landscape frame comes from the attached master
being 1024x640 (ground line 600), not from prompt text. A reviewer comparing
these prompts against another lane's must not read the missing clause as
something dropped here: it was never written.

## Prompt truncation audit (2026-12-08, all 14 accepted frames)

Every accepted frame's thread was read bubble-first through the DOM (the message
itself, never the page text). 12 of 14 sent bubbles match the typed prompt
character for character. walk/03 and walk/07 carry a LONGER body than the prompt
file records (619 vs 547, 597 vs 566) because the Carry clause was shortened in
the prompt file after those draws; the fuller text was what was sent. Zero
clauses lost on any accepted frame. Longest whole send: 720 characters.
The send path now asserts sent-bubble length equals typed length and refuses to
collect a frame that fails it (driver.py sent_bubble_len).

## Run row attitude tolerance (main's ruling, 2026-12-08)

For the run row only: blade direction (tip on the master's side, positive tip_dx)
stays a hard gate. Attitude is a warn at 20 degrees and a fail at 35, measured as
axis_delta against the master's 139.85. Reason: a run swings the arm, and the walk
row's own accepted spread was 1.4 to 10 degrees, so a 20 degree hard fail on run
was stricter than the pose can honour. A draw at 71.2 degrees with tip_dx -893 is
a direction failure and stays refused whatever the band.

## Run row draw log (2026-12-08, all numbers printed by the gate in the run that judged them)

run/01: 11 refusals before the fallback. Taken: 01f, axis 5.91, tip_dx +527, five
fragments recorded as a drift. Provenance by sha256 c1b4c63c... because the thread
URL was overwritten by later draws.

run/02: refused at axis 21.54 (tip_dx +756) and at 71.22 (tip_dx -893, direction
failure). Accepted on the third draw: axis 19.83, tip_dx +707, hue 273.5 at 99.9
percent, three fragments. Thread 403b428a-29a0-4756-94ae-883fd48aa030.

run/03: refused at axis 71.09 (tip_dx -986) and at 85.51 (tip_dx -699, tip 16 px
off the ground). Both refused frames carried the "tip behind him and low" sentence.

Master reference measured with the same instrument: tip_dx_torso +230.5,
tip_above_ground 144, blade angle 139.85. The master's tip is IN FRONT of the
torso, so any prompt that says "behind" fights the direction gate. Ruling pending
from main before the next run/03 draw.

## Blade wording correction (main's ruling, 2026-12-08, after the run/03 refusals)

"Trailed back" describes the grip, not the tip. The master's tip sits in FRONT:
tip_dx_torso +230.5, tip_above_ground 144, blade angle 139.85. A prompt that says
"the tip behind him" therefore fights the direction gate, and two run/03 draws
went to the wrong side because of it (tip_dx -986 and -699, both refused).

Corrected wording, now in run/02-08: "The sword hangs low with its tip in front of
him, pointing forward past his leading foot, the blade angled down and never
vertical."

The direction gate keeps reading the master's tip as the reference for run frames,
exactly as for walk. No run-specific direction tolerance: a blade pointing
backwards is a real failure, not a band question.

run/03 draw 3 with the corrected wording: direction fixed (tip_dx +571, axis
13.22), but the pose came back as a crouch/kneel rather than a run pass, and the
blade mask merged at the ground (thickness 15.57, elongation 35), so the blade
gate could not measure it. Refused on the pose by eye.

## Scale check across rows (2026-12-08)

Body extent is consistent everywhere: idle 423-424, walk 423-424, run 421-445.
What varies is the head. Crown width (median contiguous run over the top 14 rows):
idle 35, 35; walk 29, 32; run 34, 31, 31, 31. That measure is noisy: two idle frames
of the same character read 35 and 35, but two walk frames read 29 and 32, so the
detector itself moves by about 10 percent and cannot carry a 5 percent tolerance.

Head height (top of figure to the first width minimum) is worse: idle 12, 14;
walk 19, 16; run 12, 25, 24, 19. The neck detector lands somewhere else when the
head tilts, so it is not a unit.

Visual check on work/sheets/scale_check.png (idle/01, walk/01, run/01-04 at one
scale, one ground line): run/01 matches the references; run/02, 03 and 04 read
bigger because their heads are about 1.4 to 1.5 times the reference while their
body heights match. Those are also the frames where the head is turned toward
camera. Conclusion: the head is the defect, not the scale, and a rescale would
shrink run/02's body to about 300 px to fix a head.

The pack's scale rule (normalise on body extent to 422) is sound. The vertical
extent stays as a warning, not as a size unit, and neither head height nor helmet
width replaces it: both move with the view.

## Run row: enlarged head and torso, recorded as a known deviation (2026-12-08)

The run frames carry a head about 1.4 to 1.5 times the idle/walk reference and a
thicker torso, while the body extent matches (421-445 px on the same ground line).
Two redraws with an explicit clause - "the helmet stays small, about one seventh of
his standing height, in profile like the reference, and the torso stays as slim as
the reference - do not enlarge the head or thicken the body" - came back with the
same head and torso, so the prompt does not control this. Per main's instruction the
frames are accepted on the gates and the proportion is recorded here rather than
chased with more draws.

Redraws attempted and not kept:
- run/02: head-only clause, 833 chars, gate clean (axis 6.26, blade 5.41 px, tip 44
  px clear) but five fragments against the spec's three and the same enlarged head.
  The original run/02 (axis 19.83, three fragments) stays.
- run/03: head+torso clause, 945 chars, gate clean (axis 8.04, blade 5.66 px, tip 18
  px clear), four fragments, same enlarged head. The placed run/03 (axis 1.37) stays.
Both redraw files are kept as work/raw/run/02e.png and 03e.png.

## Run row, frames 05 to 08: draw log and two instrument notes (2026-12-08)

run/05: first draw, gate clean (axis 12.36, blade 4.56 px thick, tip 182 px clear),
three fragments. run/06: first draw, axis 13.41, blade 4.16 px thick, tip 52 px
clear, five fragments. run/07: first draw, axis 0.75, blade 3.42 px thick, tip 40
px clear, three fragments. run/08: first draw after a fresh tab, axis 10.33, blade
2.81 px thick, tip 16 px clear, three fragments.

Two instrument notes, so the numbers are read correctly:
- The blade length the gate prints is the longest single accent component, not the
  blade. Where the blade crosses a dark leg the component breaks: run/06 prints
  134 px for a blade that runs continuous from haft to tip, and run/06 is the one
  frame in the row whose ok_blade reads false. Blade existence and side stay an
  eyeball call, as the caveat above says.
- The tip clearance is measured on the raw, so 16 px on run/08 is about 6 px on
  the 422 px frame: the blade hangs clear of the ground but barely.

Send mechanics: run/08's first send on the long-lived tab was accepted by the
composer and produced no bubble and no image across three polls. A new tab fixed
it on the first try, the same way another lane lost a frame. From here a send that
returns no bubble on a tab older than about an hour gets a fresh tab before any
re-send.

## Attack rows: gate rule and a second send failure mode (2026-12-08)

Per main, the blade-mass gate is hard on attack_1 and attack_2: elongation and
thickness are judged as they normally are, and the run row's warn tolerance is
not carried over. Blade attitude against the master's diagonal is recorded but
not gated on these rows, because the swing itself moves the blade off that
diagonal: attack_1/01 reads 46.79 deg off with the blade drawn back, which is
the pose the spec asks for, not a defect.

Send failure mode, second kind: on attack_1/01 the composer accepted the prompt,
the send went through, a thread was created and an image was generated in it,
and the bubble poll still read "no bubble, no image" across three polls on two
different tabs. The image was sitting in the thread in the History sidebar.
Rule: when a poll comes back empty, open the newest matching sidebar thread and
look for the image before re-sending. Two sends of the same prompt leave two
threads; only one is accepted and the other is abandoned.

## The History sidebar is shared with other lanes (2026-12-08)

meta.ai's History sidebar lists threads from every lane working on this account, not
just mine. A fallback that grabs the newest thread can therefore take another lane's
image: on attack_1/04 the newest entry was a CHAOS REAPER thread and its image was one
click away from being filed as my frame. Rule: never grab by position. Open the
candidate thread, confirm the page carries my own prompt text (for example "frame 4
of 6"), and only then take its image. Thread titles are not reliable either: the same
prompt came back titled "VOID ELITE attack 1 frame 1", "Void Elite attack frame 2",
"VOID ELITE attack 1 prompt" and "Void Elite attack frame".

## Attack_1 row complete: six frames, six first draws (2026-12-08)

01 wind-up, 02 blade forward, 03 full extension, 04 follow-through, 05 recover,
06 ready after the thrust. Every frame came back on its first draw with three
fragments, right profile, purple hue at 99.6-100 percent in band, no strays.
Blade mass passes on the gate for 01 (len 292, elong 68) and 06 (len 697, elong
52); on 02 to 05 the gate's longest accent component is a vertical body accent,
not the blade, so the numbers there describe the suit, and blade mass on those
four was judged by eye on the picture-plane blade. That is an instrument limit,
not a pass: the blade on all six frames is long, level or angled as the pose
needs, and clear of the body.

Canvas sizes vary between draws on this row (1920x1280, 2000x1184); normalisation
on body extent handles it.

## The blade instrument, rebuilt to select by shape (2026-12-08)

Old behaviour: the blade was the longest thin accent component. On the attack
frames that is a torso accent line, 8 to 13 px thick and near vertical, which the
old thickness ceiling of 25 px accepted, so the gate reported the suit and passed
silently.

New behaviour, in gate.blade(): a component qualifies only if it is at least 120 px
long, at or under 8 px thick, elongated at 2 or more, and not within 25 degrees of
vertical. Among the qualifying components the longest wins. If none qualifies the
frame records blade as UNMEASURED and axis as UNMEASURED, and check() treats that
as a warning rather than a pass or a refusal: ok stays true only if hue passes and
there are no strays, and the record says unmeasured in work/accepted.json.

One deliberate deviation from the rule as it was given. The rule said "long axis
within about 25 degrees of horizontal". Applied literally it also excludes the
master's own blade, which sits 50 degrees off horizontal (139.85), so the exclusion
is applied against vertical instead. That removes the same suit lines, keeps the
reference measurable, and the master still reads 139.85 / 76.2 elongation / 5.12 px
thick under the new selection.

accept.py needed a guard at the same time: it indexed r["blade"] unconditionally and
crashed on the first unmeasured frame (attack_2/01), after run.py had already placed
the frame. The guard writes nulls and the blade_state string instead. attack_1 was
not re-gated: it stays closed on the by-eye note.

## attack_2 row note: what travels, and the pre-flight (2026-12-08)

Pre-flight before the first draw: the eight attack_2 prompts were rewritten from
poses.py at draw time rather than reused from the stored file, and each was checked
against its spec line - wind-up above the shoulder, top of arc vertical behind,
step in, downward cut at 45 degrees, impact low at the shins, settle, recover,
ready. They match, so no frame was drawn from attack_1's action.

The quantity that travels in this row is tip height: the cut starts with the blade
above the head and finishes with the tip near the floor. Threshold, stated before
frames 05 to 08 are drawn: frames 1 to 3 carry the tip above the shoulder, frames
4 and 5 below the knee, frames 6 to 8 settled low. Where the blade is unmeasured
by the shape gate the printed tip height is void, and the height is judged by eye
against that ladder. Blade thickness, hue and strays stay as they are.

## attack_2 row complete: eight frames, one redraw (2026-12-08)

01 wind-up, 02 top of arc, 03 step in, 04 downward cut, 05 impact, 06 blade low,
07 recover, 08 ready. Contact sheet built at one scale and one ground line and read
as one character: same helmet, armour pattern, build and accent density across all
eight. Tip-height ladder held: high on 01-03, dropping on 04, low on 05-06, mid on
07, low on 08.

Only 03 needed a second draw: the first came back as a squat with the blade held
vertical in front of the face rather than stepping in, and is kept as
work/raw/attack_2/03.png.

Blade numbers, from the shape gate: 02 len 584 thick 5.40 elong 108; 04 len 536
thick 4.53 elong 118; 06 len 627 thick 4.88 elong 128; 08 len 201 thick 3.21 elong
63. Frames 01, 03 and 05 read unmeasured or below the elongation threshold because
the glow splits where the blade crosses the hands or the leg; each is noted in
work/accepted.json with the by-eye judgement.

Identity measures: attempted per main and dropped. On rows already accepted the
head, shoulder and accent numbers spread by factors of two to six across poses
(shoulder 0.18 idle to 1.07 on an attack frame, accent 0.021 to 0.044), so they
describe the outfit and the pose, not the character. The control that stands is the
panel readback in the send path plus the by-eye contact sheet.

## hit row complete: three frames, one redraw (2026-12-08)

01 hit reaction, 02 stagger, 03 recover. Contact sheet read as one character at one
scale and one ground line. One redraw: 02's first draw had the blade crossing the
leg and reads hunched; the second keeps both feet shuffled back, arms loose and the
blade low behind.

Deviation recorded: on both draws of 02 the body folds forward rather than bending
back as the spec line says. Two draws agreed, so it stands with the note rather
than a third draw.

Head-height normalisation: dropped, with numbers. Measured on rows already accepted,
the head height in px ranged 84-90 on idle but 50-85 on walk and 34-79 on attack_2,
a spread that describes the pose and the armour collar rather than the character. It
failed calibration on known-good frames, so it is not used and not tuned. Scale
stays on the body extent, with the composer chip readback and the by-eye contact
sheet as the controls.

## block row complete: four frames, five draws (2026-12-08)

01 guard, 02 guard held with the flare, 03 guard lower, 04 guard with the tip up.
Contact sheet built at one scale and one ground line (work/sheets/block_strip4.png)
and read as one character: same helmet, armour pattern, build, accent density and
the same wide braced stance on 02-04. 01 sits lower than the rest, in a deep lunge
with the back leg long; it was drawn first, before the stance sentence existed, and
is kept because the guard reads as the same hold.

Draw log. 01: first draw, blade vertical in front of the chest, component split by
the hands so the printed blade length is short (167.8, elong 31.0) and the blade is
judged by eye. 02: three draws; the first two stood upright with the feet together
instead of holding 01's braced stance, so the stance was spelled out in the prompt
(front foot forward and planted flat, back foot flat, both knees bent, weight low)
and the third draw has it. 03: two draws, both with the braced stance. The first
came back with five components, the body plus four fragments, one over the brief;
the second, drawn with "exactly three fragments, no more than three" in the prompt,
counts four. 04: first draw, blade passing the shape gate (len 362.6, thick 4.32,
elong 83.9) and four components.

Deviation recorded: on 04 the blade is held at about 45 degrees across the body
rather than vertical like 02 and 03, and the axis measure reads 44.85 degrees off
the master (a warn on this row, not a hard gate). The guard still reads as held,
both hands on the grip and the tip above the head, so the frame stands with the note
rather than a second draw.

## The component count was reading the canvas, not the character (fixed 2026-12-08)

components_count() tested alpha > 40 on every frame. Every raw this lane downloads
is RGB on an opaque white ground, so alpha is 255 everywhere and the function
returned ONE component - the whole canvas - on every frame it was ever asked about.
That is the same class of failure as the blade measure that reported the suit: an
instrument that passes silently because it is measuring the wrong thing. It now uses
the alpha channel only when the file carries real transparency and a non-white mask
otherwise, and returns the component sizes so the number can be argued with.

Calibration on frames already judged by eye, which is the only reason to trust it:
block/01 four components (accepted), block/02c four (accepted), block/03 first draw
five (rejected), block/03b four (accepted), block/04 four (accepted). The legal
number is four for this brief - the body, with the blade in its hand, plus exactly
three fragments - and it is fixed by the brief text, not by what the drawings
happen to do.

## Wording that produces debris and welded geometry (main's rulings, 2026-12-08)

Two failures that look like gate problems are prompt problems.

Energy effects weld. Asking for an energy effect inside a character frame comes back
as geometry fused to the blade - a crescent, a ring, an arc - which then fails the
elongated-component test twice and reads as a two-bladed weapon. Energy, particles,
rings, waves and trails belong to the effects layer: the character frame draws the
body and the weapon only, and the effect sprite carries the wave. The effect prompts
in this pack keep their energy wording because that is the layer it belongs to.

Debris words multiply pieces. "Armour shards streaming", "fragments streaming" and
"energy flaring" each added loose pieces even with an explicit "exactly three
pieces and no other loose shards" in the same sentence. A count clause does not
cancel a debris phrase; removing the debris phrase does. No remaining prompt in this
pack carries streaming or flaring language on a character row.

Describe the accent by comparison, not by abstraction. "Keep the cracks thin and
contained" collapsed the accent to nothing on one draw and asking for glow inflated
it by 96 percent on another. The wording that holds is comparative: the purple
cracks look exactly as they do in the reference image.

## Scale anchor and ground line (2026-12-08, after main's cross-lane anchor audit)

Two placement faults, both of the same class as the component count: an instrument
measuring something other than the character and passing silently.

Anchor. dense_extent() decided a row was body once its alpha mass passed 2 percent
of the widest row. A 3-6 px blade shaft clears that on a 1088x2256 raw, so on a
frame whose blade rose above the head the anchor took the BLADE TIP and the frame
was scaled so that tip-to-feet equalled 422. Measured on the placed frames, the
character came out 19.7 percent small on attack_2/01, 11 percent on jump/01, 7 to
12 percent on attack_2/03 and 16 to 32 percent on jump/02, while every gate passed.
It now anchors on the crown: the largest connected component (so floating fragments
are excluded), the first row whose contiguous run reaches 6 percent of that
component's height, then a walk back up while the row above keeps 75 percent of that
width so the crown's taper is not lost. The threshold is relative on purpose: the
same frame is measured at raw scale and again after placement, and an absolute pixel
run found the crown lower on the smaller copy (a first attempt with 25 px absolute
put attack_2/01 at 481). After the fix every one of the 47 placed frames measures
421 to 424 head to foot.

Ground line. Placement put the frame on the mass-based bottom, which ignores the
last few rows of a boot toe, so frames sank up to 27 px below the line (run/08 was
the worst). It now puts the lowest drawn pixel on the line. Every planted frame
sits at exactly y 600; the only frames above it are the ones that should be
airborne (run/03 582, run/04 574, run/07 588, jump/02 590, jump/03 505, jump/04 540).

figure_sanity max height raised from 1000 to 1500 px. The crown anchor made the
normalised figure bigger, and a jump frame with a raised blade has a full silhouette
1.3 to 1.4 times its body height (jump/02: 1335 with a 967 body), so three jump
frames were refused as "not this character's figure". That check exists to catch
another chat's figure - the case it was written for was a 520 px figure - not to cap
a legitimately tall frame, and placement rescales to 422 regardless.

Lift ladder corrected for jump: frame 4 (descending) was 130, higher than frame 3's
apex at 95, and it clipped the canvas once the anchor was right; it is 60 now, and
frame 5 (landing contact, both feet planted) went from 60 to 0. The ladder is now
0, 10, 95, 60, 0, 0.

## jump row complete: six frames, six draws (2026-12-08)

01 crouch, 02 launch, 03 apex, 04 descending, 05 landing contact, 06 recover. Every
frame was a first draw except 01, which needed two sends because the first one
produced no image. Component count four on every frame (body plus three fragments,
the brief's legal number), hue 271.9 to 275.4 at 97.9 to 100 percent in band.

Blade numbers: 01 len 311 thick 5.16 elong 60.2 pass; 02 len 146 elong 27.4 below
the band because the hands split the component; 03 unmeasured, the mask splits along
the thin edge; 04 len 302 thick 4.83 elong 62.5 pass; 05 len 145.6 elong 37.9 below
the band with the blade pointing down; 06 len 221.3 thick 4.83 elong 45.8 pass with
one off-axis stray read as the thigh accent line. Frames 02, 03, 04 and 05 are
judged by eye on the 3x crop, as the shape gate cannot see a blade the hands or the
glow split.

Lift ladder used, now 0, 10, 95, 60, 0, 0 for frames 1 to 6, so the feet read 600,
600, 505, 540, 600, 600 with the two airborne frames where they should be.

jump/06 was redrawn on main's call. The first draw came back with a blade about a
third the length of the blade on frames 01 to 04, a dagger at the end of a jump in
which the character had been holding a long energy blade - a visible pop on the last
frame of a six-frame animation even though the frame passed every gate on its own.
The cause was in the prompt file, not in the model: the jump/06 entry in
prompts.json held only the spec line and had lost the whole character body ("Draw
ONE figure: tall slim black void warrior ... narrow purple-edge blade"), so the
frame was drawn with no blade description at all. The redraw used the full prompt
rebuilt from jump/05's template with the blade named as the same length as the
reference image and the hand placed so it can be carried long, and it holds a long
blade with the tip near the ground. Lesson: a prompts.json entry can be silently
SHORT, and a truncated prompt passes the length check as easily as a full one -
read the entry before blaming the draw. Draws for this frame: three.

## Scale anchor and ground line (2026-12-08, after main's cross-lane anchor audit)

Two placement faults, both of the same class as the component count: an instrument
measuring something other than the character and passing silently.

Anchor. dense_extent() decided a row was body once its alpha mass passed 2 percent
of the widest row. A 3-6 px blade shaft clears that on a 1088x2256 raw, so on a
frame whose blade rose above the head the anchor took the BLADE TIP and the frame
was scaled so that tip-to-feet equalled 422. Measured on the placed frames, the
character came out 19.7 percent small on attack_2/01, 11 percent on jump/01, 7 to
12 percent on attack_2/03 and 16 to 32 percent on jump/02, while every gate passed.
It now anchors on the crown: the largest connected component (so floating fragments
are excluded), the first row whose contiguous run reaches 6 percent of that
component's height, then a walk back up while the row above keeps 75 percent of that
width so the crown's taper is not lost. The threshold is relative on purpose: the
same frame is measured at raw scale and again after placement, and an absolute pixel
run found the crown lower on the smaller copy (a first attempt with 25 px absolute
put attack_2/01 at 481). After the fix every one of the 47 placed frames measures
421 to 424 head to foot.

Ground line. Placement put the frame on the mass-based bottom, which ignores the
last few rows of a boot toe, so frames sank up to 27 px below the line (run/08 was
the worst). It now puts the lowest drawn pixel on the line. Every planted frame
sits at exactly y 600; the only frames above it are the ones that should be
airborne (run/03 582, run/04 574, run/07 588, jump/02 590, jump/03 505, jump/04 540).

figure_sanity max height raised from 1000 to 1500 px. The crown anchor made the
normalised figure bigger, and a jump frame with a raised blade has a full silhouette
1.3 to 1.4 times its body height (jump/02: 1335 with a 967 body), so three jump
frames were refused as "not this character's figure". That check exists to catch
another chat's figure - the case it was written for was a 520 px figure - not to cap
a legitimately tall frame, and placement rescales to 422 regardless.

Lift ladder corrected for jump: frame 4 (descending) was 130, higher than frame 3's
apex at 95, and it clipped the canvas once the anchor was right; it is 60 now, and
frame 5 (landing contact, both feet planted) went from 60 to 0. The ladder is now
0, 10, 95, 60, 0, 0.

## jump row complete: six frames, six draws (2026-12-08)

01 crouch, 02 launch, 03 apex, 04 descending, 05 landing contact, 06 recover. Every
frame was a first draw except 01, which needed two sends because the first one
produced no image. Component count four on every frame (body plus three fragments,
the brief's legal number), hue 271.9 to 275.4 at 97.9 to 100 percent in band.

Blade numbers: 01 len 311 thick 5.16 elong 60.2 pass; 02 len 146 elong 27.4 below
the band because the hands split the component; 03 unmeasured, the mask splits along
the thin edge; 04 len 302 thick 4.83 elong 62.5 pass; 05 len 145.6 elong 37.9 below
the band with the blade pointing down; 06 len 221.3 thick 4.83 elong 45.8 pass with
one off-axis stray read as the thigh accent line. Frames 02, 03, 04 and 05 are
judged by eye on the 3x crop, as the shape gate cannot see a blade the hands or the
glow split.

Lift ladder used, now 0, 10, 95, 60, 0, 0 for frames 1 to 6, so the feet read 600,
600, 505, 540, 600, 600 with the two airborne frames where they should be.

Deviation recorded: jump/06's blade reads shorter and points down-forward from a low
hand, so the silhouette at that moment is a dagger rather than the long narrow blade
the rest of the pack shows. The spec line asks for the hand at the hip in the ready
stance and the drawing holds that; it is noted rather than redrawn.

## Open doubt: folded frames may be placed larger than standing ones (2026-12-08)

Recorded, not fixed. Main's ruling is to finish the pack first and run the scale pass
after it, because a complete pack with a recorded scale doubt beats an incomplete one
with perfect scale.

The concern: every frame is scaled so its crown-to-feet equals 422. A folded body -
a deep crouch, a kneeling or prone frame - is shorter than a standing one, so
matching that height makes the BODY larger than life, and an animation would show the
character growing as it crouched.

A first hood-width pass over the 56 frames placed at the time, measured as the widest
contiguous run in the 80 px below each frame's crown: idle 64-66 px, walk 65-92, run
78-105, attack_1 76-110, attack_2 56-176, block 88-106, jump 89-110, special_attack
71-120. The folded rows sit 35 to 60 percent above idle, which is the direction the
warning describes, but the measure is not trustworthy yet: the band catches shoulders
and arms on a compressed pose (attack_2/05 at 176 is a shoulder, not a hood).

Plan for the pass, after the pack is complete: build a real hood-width instrument
(the helmet's widest contiguous run within the first 60 px of the body component),
validate it on idle and walk - the rows already accepted, reading 64-66 and 65-92 -
and only then re-place the folded frames against each row's standing frame. Keep
before and after hood numbers here so the change is auditable.

## special_attack row (10 frames)

Wind-up, coil, launch, dash flight, rising slash, full extension, strike, recoil,
settle, ready. Every frame's first draw was used; no frame needed a redraw. Each
frame carries the body plus exactly three fragments, four components, and reads
270 to 275 degrees of hue at 99.7 to 100 percent in band.

Two instrument changes were needed for this row and only this row:

- special_attack/04 is a horizontal dash, so its body is measured on length, not
  height. It is listed in C.LYING and scaled on the long axis.
- 04's dense width includes the blade held out front, which made the height-style
  dense measure draw the figure about 30 percent small. C.SCALE_FIX carries
  {("special_attack", 4): 1.42} and run.py passes that factor as body_h at ingest.

Provenance note for 09 and 10: the History sidebar titles were generic ("Drawing
a void warrior") and the sidebar is shared with other lanes drawing void warrior
poses. Both frames were filed by reading the thread page and matching the exact
prompt body, including the fragment sentence and the no-text clause, not by title
or by recency.

Blade length across the row is not uniform in the drawing: 06 carries the blade
overhead at full stretch, while 09 lowers it to the hip and the blade points away
from the camera, measuring about 150 px against 06's far longer span. The shape
gate passes on every frame (thickness 2.8 to 5.6 px), and the sheet reads as the
blade moving with the arm rather than changing size, so the row stands with this
note.

## victory row (6 frames)

Chain of one held pose: 01 the blade goes up, 02 held with the arm straight, 03
settling with the shoulders back, 04 to 06 the held pose with the blade overhead.
Three of the six are first draws; 02, 05 and 06 each needed a second draw and the
reasons are worth keeping:

- victory/02's first draw came back with NO detached fragments (one component: the
  whole figure), and the second came back with a dagger-length blade. The pose line
  said "purple flaring along the edge" and "tip well inside the frame", and the
  blade was shortened to fit that instruction. Rewriting it as "the blade is the
  same length as the blade in the reference image: long and narrow, its tip reaching
  high above the hand and the whole blade inside the image" fixed it on the third
  draw, and the fragment clause was strengthened at the same time to "exactly 3
  armour fragments ... each fragment floating clear of the body with white space
  around it".
- victory/05 and 06 asked for a "chest glow", and the surface drew a bright glowing
  core set into the chest plate. That is design drift, not this character, and it
  also pushed 06 past the blade shape gate. Both pose lines now say "the purple
  lines across the chest look exactly as in the reference image with no glowing
  core", and both redraws came back clean.

Blade shape gate: victory/06 measures elong 27 to 33 against a 40 floor on both
draws, because the thin purple edge segment wins the shape test while the blade
body is thicker. The weapon was inspected at 3x on 01 and the row sheet shows a
long narrow blade on every frame, so 06 stands with that number recorded rather
than a third draw spent on the instrument.

Prompt wording change, applied to victory/02 to 06 and carried forward: energy and
flare words ("flaring", "chest glow") draw welded glow geometry. Describe the accent
against the reference image instead.

## fall row (4 frames)

01 knocked off the feet with both feet in the air and the blade in the hand, 02
inverted mid-fall with the legs up, 03 horizontal on the floor with both feet up,
04 flat on the back with the legs down and the blade in the hand resting beside him.
01 needed a second draw; the other three are first draws. Every frame carries the
body plus exactly three fragments.

- fall/01's first draw put the blade DETACHED on the ground, which is five
  components and not this character: the pose line said "blade loose" and the
  surface took that literally. The line now reads "the blade still in the front
  hand", and the redraw keeps it there. The same wording was fixed in advance on
  fall/04 ("blade on the ground beside the front hand" became "the blade still in
  the front hand, resting on the ground beside him") and on death/01, death/03,
  death/05 and death/06, which had the same ambiguity.
- The fall, get_up and death prompts were still on the short template: "3 fragments
  keep shape and place, off the body" with no blade-length clause. All fifteen
  entries were rebuilt to the standard body used by the rows that worked, adding
  "Exactly three armour fragments ... each floating clear of the body with white
  space around it - three shards and no fourth shard, no debris" and "the blade the
  same length as the blade in the reference image". prompt_audit.py still reports
  0 missing parts across the 80 entries after the rebuild.

fall/01 and fall/02 report the blade as unmeasured and fall/02 fails the shape gate
on elongation; both blades are long, narrow and clearly in the hand on the sheet,
so the frames stand with the numbers recorded.

## get_up row (5 frames)

01 flat on the floor with the back hand pushing, 02 pushing up onto one knee, 03 on
one knee with the blade planted, 04 rising with the legs straightening, 05 standing
ready. Every frame is a first draw and every frame carries four components.

- get_up/02 was listed in the lying set and came out CLIPPED: a kneeling figure's
  head-to-knee length is much longer than its height, so measuring it on length
  scaled it past the top of the canvas (body 556, bbox top -132). It is removed from
  that set and measured on height like the standing frames; the rebuild reports
  body 423, no clipping.
- The contact sheet shows the folded frames reading LARGER than the standing frame
  that follows them: on one scale and one ground line, 02 and 03 carry visibly
  bigger heads and torsos than 04 and 05. That is the open folded-frame scale doubt
  with a picture attached, and it stays queued for the pose-invariant pass.

## Provenance: capture the thread at send time

From this row on, the thread is not found by matching text after the fact. fastdraw
records the /prompt/ href that appears in the page after the send goes through, and
writes it to /tmp/ve/<anim><frame>_thread.txt. The prompt body is then confirmed
against three slices (head, middle, tail) as a second check, and the frame is filed
with that URL. This removes the near-duplicate failure mode where two prompts
differing by one clause match each other's threads: get_up/05 and special_attack/10
are the same pose line, and the send-time capture still bound the right thread.
The composer readback (typed text must equal the prompt exactly) remains the guard
before the send.

## Folded-frame scale: the hood instrument, first attempt (NOT yet trusted)

Order changed on 2026-12-08: the scale pass runs before the package, not after it,
and the get_up row may not ship with its folded frames reading larger than the
standing frame that follows.

tools/hood.py measures the helmet width on a PLACED pack frame (largest component,
then the widest contiguous run in a 55 px band starting at the first row at least
25 px wide, so a blade tip above the head is skipped). Three defects were found and
fixed while building it: it was reading the 1200x1400 normalised cutouts instead of
the 1024x640 pack frames, it masked transparent pixels as ink (every frame measured
the whole canvas), and its band started at the top of the component rather than at
the first helmet-wide row.

It is still NOT trustworthy, and nothing has been re-placed with it:
- idle, the tightest known-good row, reads 49 to 56 px, a 14 percent spread;
- walk, also known good, reads 54 to 80 px, a 40 percent spread on a row that holds
  one scale by eye. A measure with that spread would move frames that are fine,
  which is the failure the instrument is supposed to prevent;
- on lying frames it returns the body's horizontal extent (get_up/01 reads 307).

Next: anchor the head by shape rather than by a band - the helmet is the only part
of the body with the purple eye line, and it is separable from the shoulders - then
validate on idle and walk until the spread inside each row is a few percent before
any frame is re-placed.

## death row (6 frames)

01 stagger, 02 knees buckling, 03 down on both knees with the blade point on the
ground, 04 falling forward with the front hand on the floor, 05 face down prone,
06 face down and still. With this row every character frame in the pack is drawn:
80 of 80.

- death/02's first draw came back with FIVE components - an extra shard beside the
  three - and was refused. The redraw holds four.
- death/03 took two draws and one instrument finding. Its first draw carried a
  fragment large enough that ingest refused the frame as "2 figures", and that draw
  also clipped at the top of the normalised frame, which ingest reported as "border
  is not a screen". The prompt now caps each fragment at the reference size ("each a
  small plate no larger than the fragments in the reference image"), and the redraw
  places clean at four components.
- death/04 reads as a handstand-ish tumble rather than a plain fall forward. It is
  the pose the line asked for (front hand on the floor, back hand on the blade,
  knees off the floor) and the gates pass, so it stands as drawn.
- Lying-frame length is not one number yet: with the blade removed by a morphological
  opening, the placed prone frames measure 389 px (death/05), 358 (death/06), 422
  (fall/03), 420 (fall/04) and 323 (get_up/01, which is pushing up rather than flat).
  That 358 to 422 spread is part of the scale pass, not a per-frame fix.

## Effects (6 sprites, 6 frames each, 512x512, 12 fps)

Drawn as their own prompts ("2D game effect, one effect, frame N of 6"), no character
attached, and ingested with `run.py effects-dir --name <effect> --dir <frames> --bg
white`. All six are built: void_dash_afterimage, purple_blade_trail,
void_execution_slash, purple_impact_burst, void_block_effect, void_death_effect.

Every effect frame was a first draw. Two frames needed the thread grabbed from the
captured URL because the send-time bubble did not render, which is the known
send-failure mode and not a generation failure.

The image generator was reported capped for the account at 210 images a day during
this row. This lane kept generating through the end of the effects, so the cap did not
land here; every effect frame above was generated, not recovered.

## get_up scale fix (2026-12-08, no generation)

The row read uneven: 02 and 03 looked larger than the standing 05. Body-length and
hood-width medians both failed as instruments (walk, a known-good row, spread 25-40
percent), so the row was settled on a criterion pose cannot fake: in a rising
sequence the head top must rise monotonically on one ground line. Ignoring floating
fragments, the body component's top row read 406 (01), 153 (02), 177 (03), 67 (04),
177 (05) - 02 and 04 stood above the standing frame that follows them.

Matching every head top to the standing frame's height was the wrong target: a
kneeling figure with the same head height as a standing one is drawn too large, and
the strip still read bulky. The row is placed on a height LADDER instead - prone 406,
kneeling 315, one knee 249, rising 212, standing 177, every foot on the ground line -
which is the geometry of a rise and holds the head sizes together. Head-to-head comparison at 1:1 on the pack frames is the instrument that
settled this row, and it stays as the tool for any future row of this kind.

02 and 04 are listed in config as HEAD_SCALED and are exempt from the pack-wide body
height band for that stated reason: they were placed on head scale, not on height.
`run.py verify` reports 0 errors and 127 warnings after the fix.
