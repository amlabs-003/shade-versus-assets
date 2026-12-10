# How a family master is drawn

## A false failure is as bad as a false pass

This is the reason every case below mattered, and it belongs above them.

A check that fails a good drawing does not stay in service as a check. It gets turned off, worked around, or read past,
and the cost is not one wrong verdict: it is that nobody believes the instrument afterwards, including on the day it is
right. So a false failure is not the safe direction to err in. It is the direction that destroys the instrument.

What that asks of a measure: it has to be proved to pass what is good before it is allowed to fail anything, and a
measure that fails a delivered row is evidence about the measure first and about the row second. Ten instances in one
night, and not one of them was a drawing problem.

## Two copies of the same mistake agree with each other

This sits above the cases, because it is the general form of most of them.

A measure is compared against something. If the thing it is compared against was produced by the same instrument, the
comparison cannot find an error in the instrument: it finds agreement, and that agreement is stable, reproducible and
internally consistent, because both numbers are wrong in the same way. This is worse than a noisy measure, because a
noisy measure at least looks like a problem.

The haft gate is the case that made it explicit. The per-frame thickness and the sprite reference it was judged against
were both produced by `head_box.haft`, the selector that was quietly keeping the largest piece of armour instead of the
haft. The ratio between them was stable across rows and frames, which read as an instrument that worked. What it
measured was the consistency of a mistake with itself. It is why the sprite ratio never landed near 1.0, and why the
master frame looked like an outlier: the master was the frame where the selector caught a different piece, so the one
honest number in the comparison was the one that looked wrong.

So name what a measure is compared against, and check that the reference was not made by the measure. A stable number
is not the finding; the finding is what it agrees with that it did not produce. The void_spear case below, "An
instrument that only agrees with itself certifies nothing", is the same shape one level down, inside a single
instrument's fixture.

## When two things are visible, pick the one the question names, not the one that stands out

At a single station across the haft, the cross-section crosses three solid runs: the haft, and a wing on each side, each
12 to 20 px wide and each at about 0.9 alpha. Two versions of the width measure picked the wrong one - the first kept the
largest run, the second kept the run containing the brightest pixel - and on some stations both were measuring a wing.
Neither was careless. Both asked which structure was most prominent, and the question was which structure the grip
passes through.

That is the same failure as the original one on this instrument, where a global thinness threshold followed by the
largest connected component kept the figure's armour instead of the haft. In both cases the answer was available from
the object's own construction - the grip axis, the hand point, the declared angle - and in both cases the measure
reached for prominence instead. Prominence is cheap to compute and almost never the thing the question names.

## Inventing a fixture to make a number look settled is the self-certifying mask, one level up

An instrument with no known answer is a report, and the honest thing to do with a report is to label it. What is not honest is to build a fixture whose answer you already know, run the instrument on it, and call the instrument validated: that is the mask that certified itself by agreeing with the frame it was cut from, moved up a level, where the agreement is with a test the author wrote.

The path to a known answer runs through the work, not around it. The first redrawn family gives frames whose grip can be inspected by eye, and one of those becomes the answer the instrument is checked against. Until then every number it produces is a report and says so. This is the first thing in this document because it is the failure that looks most like diligence.


## The ladder never overrides his description of the weapon

A weapon's construction is his description of the thing and it prints at every tier, which is correct: the weapon
is the same weapon at every tier. What the ladder varies is how much of its light the drawing carries and how far
that light reaches, so the quantity that changes belongs in the sentence that carries the quantity for that tier,
and nowhere else.

This replaced a broader rule of mine, "no field that prints at every tier may carry an amount", which as written
forbids describing the weapon at all. The precise version: no field that prints at every tier may carry the
quantity the ladder is varying. The construction may say the blade is white-hot with a pale core, because that is
what the weapon is; the tier line and the tier's own light sentence say how much of that fire shows and where it
reaches. Where the two appear to conflict, his sentence wins and the ladder earns its step somewhere that does not
cost us his sentence.

The failure this prevents is the worst kind to debug: a family that argues with his description fails his eye and
he cannot say why, so it reads as a taste problem. twin_fangs was built the other way for one round on a spec that
asked tier 2 for a single colour of fire with no white core, and it was rebuilt on his sentence with the tiers
separated on extent alone.

## At the top tier the silhouette changes

A ladder whose tiers all stay inside the weapon separates on how much of the weapon is covered, and at arm's length
that reads as the same picture. twin_fangs proved it with numbers that agreed with the eye: mean luminance 148.4 to
158.5 and bright fraction 0.447 to 0.502 between tiers 2 and 3, a real increase nobody could see, because the only
place that changed was the guard and the hilt, a small part of the picture. He said there was no difference, and he was
right.

The requirement was never the outline specifically. It is that a LARGE part of the picture changes at the top tier,
and that the change is readable without comparing details. Growing the outline is the strongest form of it: a pool past
the tip, flame past the blade tips, tongues off the spikes of a hammer's cap, four streaks behind four claws. A large
part of the weapon going from dark to lit is another, and twinblade's chain is exactly that, a big piece of the picture
going from unlit to lit that nobody can miss. What fails is a change confined to a small part, which is what twin_fangs
did with the guard and the hilt: a real increase in measured light, invisible in the picture. How the change is made
belongs to the weapon; that it is large is the rule. The middle tier stays contained, which is what makes the two
readable as different.

Two consequences, both of them written down here because they are the easy ones to undo by accident:

- **The top tier is free to grow past the object's own extent in the delivered file.** The fit sits slightly under the
  blade share rather than normalizing that growth away, and the prompt says so at the tier that declares it
  (`weapon_model.LIGHT_OUTSIDE_TIER`), because the only other size fact the prompt carries is the master's extent and
  the honest reading of that alone is that every tier comes out the same size.
- **A builder or fit step that assumes a fixed subject size at every tier is wrong.** Checked in this lane: the SIZE
  paragraph states the master's extent as a comparison and nothing computes a size from it, so the only change needed
  was the sentence above. The fit step is the draw lane's.

Two instruments, and they answer different halves.

`NERO/tools/light_step_check.py` reads the sentences: whether each step adds a lit place or says the same place carries
more, and whether the top tier's sentence puts light outside the outline. It reads a boundary phrase within four words
of "outline" (outside, past, beyond, clear of) rather than a list of the shapes built so far, because a literal list of
"past the tip" and "in a pool" answered no to every other way of crossing an outline, and it carries seven known
answers in both directions: a test that says yes to everything is no test.

**Which measure is the bar, and which is a diagnostic (main, 02:57).** Differing ink is the bar: `silhouette_step.py`
at 20 points is what a pair must clear. `tier_step_ink.py` is a diagnostic and not the
gate: its first threshold was a luminance of 160 read off twin_fangs' bright palette, which could not rule on a
dark-red family like shadow_blade, and a per-family threshold adjusted after the fact is an instrument that agrees
with whoever holds it. It is now hue-aware - the family's declared glow hue, colour as well as brightness, value
against the frame's own range - and it reproduces all three known answers, but the number still describes a step and
does not decide one.

**A passing number is not proof that a ladder reads (main, 02:57, on the draw lane's caveat).** Differing ink across
two separate generations includes redraw noise, not only change: the same pair that was judged unreadable has been
read at 31 percent on the draw lane's run and 18.95 percent on this lane's default thresholds. So the instrument
gates and the eye decides, in that order, and nobody quotes a passing number as proof a pair reads. The one-sided
calibration is worth stating beside the bar too: at 20 points the known answers are all failures - twin_fangs t2 to
t3 at 18.95 and shadow_blade t2 to t3 at 15.10 - and no top step has yet passed by eye, so the first one that does
becomes the pass-side known answer the bar is missing.

`NERO/tools/tier_step_ink.py` reads the delivered frames and asks the measurable question: what share of the weapon's
own ink changes state between two tiers. The bar is a fifth of the ink, 20 points. It carries three known answers, the
pair the user rejected and the pair he accepted, plus a check on its own threshold: at LIT_MIN 160 it reproduces the
recorded bright_fraction values 0.0647, 0.4472 and 0.5022 to four decimals, so the threshold is the draw lane's own and
not a number chosen here.

The definition `tier_step_ink` first had is recorded as rejected, because it did not reproduce the known answers and a
measure that scores the rejected pair above a pair that reads is not a measure. A pixelwise comparison of two tiers -
pixels whose luminance moved by a threshold, over the union of their ink - put twin_fangs tier 2 to tier 3 at 68.5% and
shadow_blade tier 1 to tier 2 at 53.9%, and a coarse-cell version inverted it the same way. Two tiers are independent
drawings, so a pixelwise difference mostly measures "this was drawn again". The share of ink carrying light, read inside
each frame and compared as a step, does reproduce them: twin_fangs 6.5 / 44.7 / 50.2 and shadow_blade 2.2 / 3.4 / 3.6.

## A family with no light of its own is a decision, not an omission

shadow_hunter's description carries no glow: its energy column is the character's rim light and nothing else. The ladder
is therefore construction and splits, and its top tier changes the silhouette the strongest way available - a short torn
cloak and full layered plate over the leather. Inventing a glow for it so that every family has one would be the gold
line again: a sentence about the other four families applied to a set whose language does not carry it. It is declared
as `light_from_tier = None` in `NERO/tools/armor_model.py` with the reason beside it, and the checker fails any family
that declares no light and then grows one.

## A tier that supersedes a part takes it out of the list as well as the sentence

The armour tier lines replace parts: a raised gorget replaces a low collar, a tall spiked gorget replaces the raised one,
layered shoulder plates rising into a rib cage replace the simple pauldrons. The required-parts list is what the drawing
is checked against, so a superseded part left in the list tells the model to draw two collars, and it will draw both or
pick one at random. `armor_model.parts_for_tier` applies the family's replacement map, and
`NERO/tools/armor_ladder_check.py` fails a list that names the same part twice.

## The earlier armour prompt build is superseded, and the divergence is named

`NERO/tools/build_armor_prompts.py` carries motifs that are in no description of these families: silver skulls on
iron_reaper with glowing green eyes and cold green flame, faceted amber gems on night_stalker, a glowing cyan wave crest
with cyan lightning cracks on void_sovereign, and a gold thread on a matte cloth seam. They are recorded in
`armor_model.SUPERSEDED` and in the armour stamp manifest as "present in the earlier prompt build, absent from his
description, dropped", so that if he says he wanted them, the record says exactly what came out.

## A hue belongs to the part that carries it

A white-hot core inside the family's own red flame is heat, not a second hue. A hue on a part that carries no light is a
second hue, and it fails. The question to ask first is which part carries the hue, and only then whether the family owns
it: war_hammer passes with white cores in its red cracks because the white is the middle of the heat, and a violet trim
on a part with no light on it fails however faint the violet is. Reading the colour alone gives both answers wrong.

## A growth change is checked on the delivered file, not on the prompt

Any change whose whole point is that the picture grows has to be measured on the delivered file. The prompt can ask for
light past the tip and the pad can scale the whole subject, pool included, into a larger margin and take the growth
back: that is what happened to shadow_blade's tier 3, 8.32 percent shorter on the long axis than the tier below it, and
to all six of the other top tiers by 11 px. A prompt that says the right thing and a delivery that undoes it look
identical in the text and opposite in the frame. The check is the envelope on the delivered file, before anything else
about the pair is read.

## A top tier that grows past the weapon needs room in the frame

A prompt that asks the light to grow past the weapon and says nothing about where the weapon sits asks the model to
run off the canvas. twin_fangs tier 3 clipped at the top of the frame on three consecutive draws and void_spear tier 3
on its first, and the fault was the text, not the draw. So every family whose top tier grows past the weapon carries
the room clause: the whole weapon at about four fifths of the canvas height, with clear white space above it and around
it, so that the light leaving it has room inside the frame. shadow_blade states it in its own words about the tip,
twin_fangs about the tips and the flames standing past them, and the rest in the neutral form. It is a composition
clause, not a fit number: the margin and the blade share stay in the family's fit record.

## A negative belongs to the thing it was written about

A negative is a claim about one object, and applying it to another category does not make it stricter: it makes it
destructive in exactly the direction where the other category's own material is the thing it forbids. Five weapon
light negatives would forbid the violet and the red that night_stalker, infernal and void_sovereign are made of, so
they are never pointed at a set. The gold defect ran the other way, one sentence about the character's armour turned
into a rule about every weapon.

So a negative is applied to the category it was written about. Pointing one at another category is a report about the
boundary, never a gate: the answer wanted is which negatives would have to be kept away and why, not a pass. A shared
noun is not a shared object either, since a plate and a guard are different parts on armour and on a weapon.

The instance lives in `NERO/docs/component_breakdown_armor.md` under "What the weapon negatives do to these sets", and
the instrument that produces it is `NERO/tools/armour_negative_check.py`.

## The one change that would have prevented most of tonight

Every generated line names the sentence it came from and the object it is about, and the build refuses a line
that names neither. That is the single change, and it is mechanical: a negative says which family and which
document forbid this, a tier clause says which identity part or which block sentence it changes, a number says
which instrument measured it and on what, and a prompt says which record owns the fact it is about to state.

Almost every defect of 2026-12-10 is a line that lost that provenance somewhere between a careful document and
a generated field. The gold negative was a paragraph about the armour turned into a rule about every weapon.
soul_reaper's tier summaries asked for a violet its own block says the weapon does not have. Three tier lines
called a part the family already carries a tier delta. A prompt stated a proportion nobody measured and framing
numbers the fit already owned. A status field meaning "a file exists" was read as a verdict. In each one, the
correct sentence existed somewhere in the tree and the generated line had no link back to it, so nothing could
notice the drift.

It would not have caught the `_unmap` bug, which was a measure that agreed with itself and needed a check
against the drawing instead. That is the other half, and it is already written above: an instrument has to be
checked at least once against the thing it claims to describe. Provenance stops a rule drifting; a check against
the object stops a measurement lying. Tonight needed both, and provenance is the one that was missing in eight
places out of nine.


### A prompt whose identity list drops a part and whose prose keeps it tells the model to draw it

void_spear tier 1 came back with the ravens because the identity list had dropped them and the construction
paragraph still described them. twin_fangs tier 1 came back lit because the identity list had moved the light onto
the ladder and the light line still said "the weapon's own light is orange flame", while the tier line said matte.

The same defect twice in two families is a rule, not two bugs. Every sentence in a prompt that describes the weapon
is filtered by that part's tier, and the build now refuses to emit a prompt whose prose still names a part the tier
does not have: the construction paragraph, the identity list and the light line are each checked against the ladder
keys, and a hit stops the build with the part named. The negatives are exempt, because a negative has to name the
thing it forbids.

Two things that only came out because the filter was pushed to the light line. A family's whole light can live on a
ladder part, and then the honest line below that tier is not a shorter light but no light: the blades are matte and
unlit. And a tier can end up with no legal material at all, which is a gap in the brief rather than a model failure:
with the light moved up and both dark steel and white metal banned, twin_fangs' tier 1 had nothing left, and the draw
filled the hole with the one metal the brief forbids. A banned material has to leave a material behind.


### The corrected ruling: the ladder wants a visible increase, not a dark tier 1

The first version of this rule, written by main on 2026-12-10, was "tier 1 is unlit in every family". That was too blunt and
it is recorded here as replaced, because a rule that gets sharper is worth more than a rule that gets followed.

The ladder requires that the light increase visibly from tier to tier. It does not require tier 1 to be black. What it forbids
is prose that lights a tier whose own tier line says plain, because then the two disagree and the prose wins by being longer.
The bug was never brightness. It was contradiction.

So soul_reaper's thin red edge and twinblade's thin blue-white edge stay at tier 1: their tier lines name those colours as that
tier's own, so prose and tier line agree. A thin edge at tier 1 growing to burning fissures at tier 2 and a glowing edge at
tier 3 is a visible step up, which is what the brief asks for when it says the difference has to be obvious at a glance. On
twinblade the two-tone blade is the family, and deleting its colour at tier 1 would delete identity to satisfy a rule that was
never about colour.

The test for any family, in place of "is tier 1 dark": does the light increase from tier to tier, and does every tier's prose
agree with that tier's own line.


### The tier line lost every time, because the prose is the longer sentence

Six of the eight families had a tier 1 line that was already plain and matte, and a prose that lit the weapon at every
tier. The tier line and the prose contradicted each other in six families at once, and the tier line lost every time,
because the prose is the longer sentence and the model follows the longer sentence.

That is the same failure three times in one night: the gold sentence, shadow_blade's red fissures, and this. The shape is
always the same. A claim about the weapon is written once, in a field that prints at every tier, and nothing in the build
compares it to the tier it lands on. The gold sentence was one family's sentence pasted across eight; the violet top tier
was one finish repeated across six; a light in the identity prose is the same thing with no sentence to notice.

So the class is: a per-weapon claim in a per-set field. The test for it is not "is this sentence right" but "which tier is
this sentence true on, and does anything check that".

### The anatomy read is a report, and its known answer comes from the first redraw

hand_locator.anatomy was fixed twice tonight for crashing rather than refusing on frames that are not 1024 wide, and it now
returns a Refuse with a code instead of an exception. What it has not done is reproduce a known answer, and the tree cannot
supply one: it holds six-frame strips and weapon-only masters, and no single gameplay frame with a grip anyone has checked
by eye.

So it stays a report, and the path to a reference answer is the work itself rather than a fixture invented to settle the
question: the first redrawn family gives frames whose grip can be inspected, and one of those becomes the answer the
instrument is checked against. Until then any number it produces is a report and is labelled one. Inventing a fixture to
make the instrument look validated would be the self-certifying mask again, one level up.


### A reader is only as wide as its vocabulary

The negative check reported nothing about "glowing red edge" against a negative forbidding red glow, and it was not
wrong about the sentence: it had no word for an edge. The light it knew was named "light" or "glow", so a colour on a
surface was a colour on a part, and doom_axe's red and twinblade's red sat in the tree through six passes of a check
that was reading them every time.

So the vocabulary was widened from the tier lines themselves rather than from imagination: the surfaces those 24 lines
name are band, blade, claws, collar, cracks, edge, face, ferrule, fuller, groove, slit and spine, and the words they use
for a lit surface are glow, glowing, heat and cracks. rim, seam and tip went in because the next line will use one.

Two things this cost and taught. A colour is lit only when it touches a surface or a light word, or violet thread grips
would answer a question about violet light. And widening the vocabulary found a real pair the ruling had not named:
doom_axe tier 2's dull red heat, in a family whose block bars red. A reader that cannot name the thing it is looking at
will pass it every time, and the fix is to ask what else the sentences can name, not to trust the list that already
agrees with you.


### The gold sentence came back twice more, and the second time it was a colour

The gold sentence was one family's sentence pasted across eight, and the weapon negatives caught it. It came back as the
2.88x spread, which was a ruler measuring nothing. It came back a third time as violet: six families ask for violet in
their top tier and five of them forbid violet in their own negatives. Nobody pasted a sentence this time; the ladder's
top finish was written once and carried down every family, and each family's negatives were written separately and never
read against it.

The lesson is not "check for violet". It is that a finish, a light or a colour spreads across families more easily than a
sentence does, because a sentence has to be typed and a colour only has to be repeated. A shared finish is a family claim
wearing a set-wide coat, and it is invisible until something reads the ladder against each family's own negatives.

What each family's answer turned out to be was decided by that family's block and not by the pattern: shadow_blade,
war_hammer, doom_axe, war_claws and twinblade all bar violet in their own colour lines and lost it, and twinblade's block
had already decided the case in its own words a day earlier. One ruling across six families would have been the gold
sentence a fourth time, in the shape of a fix.


### The other half of the instrument lesson: too strict is also wrong

An instrument can be wrong by being too loose or too strict, and only a measurement of the instrument itself
tells you which. The displaced mask was too loose: it agreed with itself and nobody asked what it agreed with.
The 2 px gate was too strict: the legs band reproduces to 4.2 to 8.7 px through the canonical round trip at
every scale except exactly 1.0, so a 2 px tolerance failed correct artwork at 16 of 17 scales, and the next
person would have tuned the tolerance instead of reading the number.

A tolerance below the instrument's floor does not make the instrument precise; it makes every correct frame a
failure. Before a gate is set, the instrument is run on something known-good and the numbers it produces there
are the floor. A gate tighter than that floor is not a stricter gate, it is a broken one.


## A rule written for a reason, then carried past the reason

The same night produced a second shape, and it is the more dangerous one because nothing in it looks wrong.

Each weapon block carries a paragraph titled "Why gold on the armour is not a contradiction". It says the
armour's identity in this set is thin glowing gold fracture veins, that they are not this weapon's language,
and it ends by saying both blocks state it in those terms so that nobody "fixes" one of them. Read in the
block, that paragraph is careful, correct, and written from the reference image.

Then it was turned into one generated field, a negative shared by all eight weapon families: "gold fracture
veins or gold etching anywhere on the weapon". The paragraph was about the ARMOUR. The field was about every
weapon. In twin_fangs, where gold is the entire identity, and in six families whose own tier lines ask for
gold, the field forbade the material the brief required. The negative won: on the first comparison run, two
of void_spear's three tier deltas came back missing because the prompt forbade the gold the tier line asked
for.

So the prose was careful and the field lost the care. That is the opposite of the usual failure and it is
the more interesting one, because it means the defect was introduced at the boundary between a well-written
document and a generated field, which is exactly the boundary this whole builder exists to police. A rule
that is right in one document is not a rule that is right everywhere a generator copies it to.

The precedent is already in the tree. `NERO/docs/weapon_blocks/twinblade.md` records that violet light had
previously contaminated the soul_reaper block. Same class, bitten once before, and the note that recorded it
was the only evidence left.

Two checks came out of it. A negative has to name the thing it was written against and the family it belongs
to, and the build now fails when a tier line asks for a material its own family's negatives forbid. And the
same question has to be asked of every sentence that appears in more than one family: not "is it identical",
but "was it about one family and did it look generic". The soul_reaper block is the second instance: it says
the reference has no violet and no gold on the weapon at all, and its own tier summaries went on asking for
a gold fracture line and a violet void slit for weeks after that sentence was written.


## An instrument that only agrees with itself certifies nothing

The night of 2026-12-10 produced the same shape three times, and the shape is worth more than any one fix.

A judging pass failed thirteen of thirteen void_spear rows, and every one of those failures came from a
weapon mask that was not touching the drawing. Nobody was careless. The mask came from the finder, the
finder's output was pinned as a fixture, and the fixture asked the mask only to agree with itself at
another scale. A mask displaced from the artwork agrees with itself at every scale, so the fixture was
blind to the error by construction: it certified 56,929 px of mask that sat 97 percent on transparent
canvas, and it did that for weeks. Earlier the same night, a status field meaning "a file exists" was
being read as a statement about quality, and a fixture's 0.5 px stability turned out to be stable only
because its mask never touched the body at all.

The lesson is not "we fixed `_unmap`". It is that every measure has to be checked at least once against
the thing it claims to describe, the artwork or the drawing or the external fact, and that check has to be
recorded beside the number. Self-consistency is the cheapest property to test and the only one a broken
instrument always passes. When a new instrument is built, the first question is not "does it give the same
answer twice"; it is "what does it agree with that is not itself". The second question is "what would this
number look like if it were measuring nothing", and the answer has to be something you would notice.


## Before you touch a side clause, read these two

1. **One decision moves every feature on that side, so read them together.** A flipped side takes the arm,
   the claw row, the hook and the horns with it. Three sentences chasing three symptoms is three chances to
   introduce a contradiction, and that is how the war_claws block came to say three things about one fact.
   One finding, one fix. (Section: "One decision moves every feature on that side".)
2. **Near and far are lighting terms, and this character's lighting is asymmetric.** A block that says "near
   hand" has already chosen the arm, and a later sentence about the side will lose to it, because the drawing
   follows the light. A block that states an arm's side must not use near or far for that arm anywhere.
   (Section: "Near and far are lighting terms".)

## The five rules of 2026-12-09, and the case that produced each

Each rule is stated once, in the section named after it. This is the index, with the case, because the case is what
makes the rule stick and the sections are long.

1. **A check that cannot run is not a check that passed.** The handedness verdict built its list from the MIRRORED
   rows and left UNTESTABLE out of the expression that decides pass or fail, so a family whose master could not be
   measured printed PASS while the line above it said UNTESTABLE. A wrong reading can be argued with; a silence
   cannot. (Section: "A declaration with no test behind it is a gap, and the gap has a name".)

2. **A declaration can be right about its citation and wrong about its meaning.** The doom_axe block quoted the
   reference phrase "opening to the right" and inferred "cutting edge faces right". The quote was true of the
   reference; the inference was not, and the band's centroid sits 209 px left of the haft. The inference, not the
   quote, is what has to be measured. (Section: "A declaration's provenance can be right while its meaning is
   inverted".)

3. **A measure can answer a question it was not asked.** The chord was asked which side of the haft the crescent's
   band lies on. On a haft 20.3 degrees off vertical it answered with a position and a confidence on an axis the
   question did not use: the reference reads 203.9 px left at 18.8 degrees, the draw 476.1 px right at 20.3. Past 25
   degrees it now refuses, because beyond that the chord's left and right stop meaning the reference's left and
   right. (Section: "A measure that answers a question it was not asked is indistinguishable from a measure that is
   right".)

4. **A requirement can be right and still belong to a different stage, or a different kind of sheet.** The 804 px
   body height is correct for a composed frame and has no referent on a weapon-alone master, where it produced 503 px,
   63 percent of the convention, on a sheet that was not asking for a figure. And a margin requirement belongs on the
   prepped frame, not the raw, because a raw with ink on row 0 is clipped and padding cannot restore pixels that were
   never drawn. (Sections: "A measure and a requirement can each be right and still contradict each other", "The
   margin floor is a property of the prepped frame, not the raw".)

5. **A rule that names its own exemptions, and prints them every run, cannot quietly grow a third one.** The master
   prompt read-back refuses a body word in a positive rendering clause, exempts the object description and the
   "Never:" lists as a class, and prints every exempt body word on every run, so the exemption list is visible at the
   moment it is used. (Section: "A rule that names its own exemptions and prints them every run cannot quietly grow a
   third one".)
6. **A record that names a source must also record whether that source is still the one in use.** A derived row
   pointed at `master_soul_reaper.png`, which was the figure portrait when the row was built and is the weapon-alone
   sheet now: the pointer was accurate about its own contents and wrong about the world, the same shape as the
   declaration whose citation was true and the crop named for the wrong state. (Section: "A record that names a
   source must record whether that source is still in use".)

## Read this first: a master is a transparent PNG, and measuring it flattened gives a wrong answer that looks like a number

Every master and every delivered row in this library carries an alpha channel, and every instrument that
measures one needs that channel. Flatten a master to RGB and the transparent background becomes ink: the
largest connected component turns into the whole frame, any band taken from the figure mask spans the full
width, and a body axis comes out on the frame centre. On soul_reaper's attachment pair this put the body
axis at x 511.5 on a 1024 px frame and every handedness read came back ambiguous, with nothing in the
output to say the input was wrong.

The tools now refuse an image with no alpha channel rather than measure it (`NERO/tools/imgload.py`, used
by `handedness_check.py`, `character_drift.py`, `haft_probe.py`, `grip_probe.py`, `hand_locator.py` and
`manual_drift.py`), and they warn when a sheet has an alpha channel with no transparent pixel, which is
what a flattened sheet looks like after conversion. If a tool refuses a file, re-save the source with its
alpha channel instead of working around the refusal: a measurement taken through a flattening is not a
measurement, and the number it produces is the one that gets pasted into a block.

A draw from this route comes back as a flattened white-ground PNG: the alpha channel is present and every
pixel is opaque, which is the state the warning above describes. That is the lane's normal input and not a
defect, because `prep_master.py` keys the white to alpha on a luminance ramp and the row it writes is
transparent. So the warning is not the stop, and the stop is a sheet with no alpha channel at all.

What the flattening does break is any instrument that masks on alpha alone: on an opaque sheet the figure
becomes the frame, and the body axis lands on the frame centre. `handedness_check.py` therefore masks a
flattened sheet on its white ground, the same mask the gate uses, and a transparent one on its alpha, and it
says which mask it used in its output (`mask`). On war_claws' draw of 0b4f8557 the white-ground mask puts
the body axis at x 746.1 and the lit claws at x 259-559, left; the alpha mask would have put the axis at the
frame centre, x 800, and called the same drawing something else.

A master is the full-body showcase drawing a family's hold classes derive from, so a defect on a
master is copied into every frame of every row derived from it.

## The reference is the authority, and it is never a row

Draw every master against its own family's weapon image under `NERO/reference/weapons/`, named in
`NERO/reference/README.md` as supplied by the user and authoritative for construction, plate
shapes, glow colour and ornament.

Never draw a master against an accepted row of the family. A row is downstream of the reference and
can itself be drifted, so a master drawn from a row copies whatever drift the row carries. This is
how soul_reaper's master inherited VICTORY's plain violet blade instead of the reference's barbed
red one: the reference was skipped in favour of a row that had passed its gates.

## What a reference gives, and what it does not

From the reference, into the master: construction, silhouette, plate shapes, ornament, and the
colour of the weapon's glow.

Not from the reference, never into the master: the aura. Flame, painted background and cast light
belong to the effects pass, which owns per-weapon trail, charge, arc, impact, special_burst and
block. Three reasons, in order of weight. A glow baked into the weapon in every frame leaves the
effects pass nothing to add. A flat sprite on a transparent ground cannot carry a painted aura: it
fights the keying and reads as a second component to the frame gate. And the aura in a painted
reference exists to make a still image read as alive, where in a game the weapon's glow comes from
the effects layer at runtime and can animate, pulse and switch off.

So a reference that is an illustration with a background and lighting is the weapon stripped of its
presentation: skull at the socket, scrollwork in the blade face, spiked collar, gem and pointed butt
all go in; flame, background and cast light do not. Reading that difference is the job.

The glow's colour is still identity even though the glow is not in the sprite. Record it per family
in `NERO/manifests/master_glow_colours.json`.

## Two clauses appended to the prompt at send time

- The head is bare, the face in deep shadow with no readable features: no eyes, no nose, no mouth.
- Any chain stays attached to the hand or the weapon. A chain resting beside the character reads as
  a separate component and fails the frame gate for a reason that has nothing to do with the drawing.

These are appended to the prompt text when it is sent, not written into the prompt files, which
belong to the writer that generates them. Each master's provenance records that they were appended
at send time and that the prompt file is unchanged.

## Procedure

1. Attach the family's weapon reference, send the tier-1 showcase prompt, one send per fresh page
   load, never a second send in the same page session.
2. Save the raw the moment it lands, under `NERO/raws/<family>/MASTER/`.
3. `python3 NERO/tools/prep_master.py <family> --raw <path to the drawing>`: key the ground, fit the
   body to 804 px, sole on the 968 baseline, centred at 512, write
   `NERO/weapons/<family>/master_<family>.png`. Without `--raw` it falls back to the convention path
   `NERO/raws/<family>/MASTER/01_raw.png`; pass `--raw` whenever the drawing lives anywhere else, which a
   test drawing does.
4. Read the placement line before any pixel work. An alpha box that starts at y 0, or comes within a few
   pixels of any canvas edge, means the weapon is clipped: that is a failed draw, and it is reported rather
   than prepared and pushed. The frame gate does not catch clipping, so this is a hand check every time.
5. Inspect at full size before anything else, then run
   `python3 NERO/tools/master_check.py --frame NERO/weapons/<family>/master_<family>.png`.
6. Write the provenance beside the master: method line, reference path, glow colour, appended
   clauses, check result, placement numbers.
7. Push each master as its own commit.
8. Where a master replaces one already on disk, put the new one beside the old at matched scale and
   report the comparison before anything is replaced.

## The gold-veins tell

A weapon that comes out carrying gold fracture veins is the model copying the armour's texture onto it. It happened on soul_reaper with a reference attached and without one, so it is a missing sentence in the prompt block rather than a bad drawing. Every master drawn for this set records in its provenance whether the weapon came back with gold veins, so the block can be fixed rather than the image redrawn.

`NERO/tools/prep_master.py` is the script that is actually run, kept in the repo rather than in a downloads
folder so a documented build step cannot go missing. It takes the drawing it prepares from `--raw`, and the
convention path is only the default, never an assumption about where a drawing was saved.

## Filling the composer on the Muse route

`form-input` with `mode=value` does not work on this editor. It reads back empty, falls back to its own
keystroke re-entry, and leaves a duplicated tail: on the fourth block test that put the opening
paragraph into the prompt twice and pushed the composer to 8118 characters against a 7248-character
file. It was recorded at the time as the page restoring a draft. It was not.

The supported way, found on the fifth block test:

- Type with `mode=keystrokes`, in chunks of about 430 characters.
- After every chunk, read the composer's innerText length and compare it to the expected cumulative
  length. Abort if it disagrees; a partial chunk is recoverable because the composer holds an exact
  prefix, so the next run continues from the length it actually reached.
- Keep each bash call to about five chunks. Typing runs at roughly ten seconds a chunk, so a 8500
  character prompt is two or three calls and one call of twenty will be killed at the time limit.
- Clear with an empty `mode=value` fill and confirm the length reads zero before the first chunk.
- A whole prompt of this size lands at exactly its file length. Anything else is a defect in the fill,
  not a rounding difference, and the draw must not be sent.

## Entry method, settled 2026-12-09: paste, not typing

Typing is dead on this route. A prompt goes in as a paste event, and that path is the one a person's Ctrl+V takes: the editor's own paste handler consumes the event and inserts the text.

Procedure, once per draw:

1. Flatten the generated prompt to one line (`' '.join(text.split())`) and record its character count and sha256.
2. On the page, focus the composer and dispatch a paste event carrying the text as `text/plain` (a `ClipboardEvent` with a `DataTransfer`). The handler consuming it shows as `dispatchEvent` returning `false`.
3. Read the composer's `innerText` back and compare it character for character against the source string. Report the count and the first differing index. Send only when they are identical end to end; a short or duplicated prompt is a wrong drawing and a wasted lease.
4. One send, fresh page load, no second attempt.

Evidence at master length: 9780 characters in, 9780 in the composer, identical, no repeated tail, send enabled, and the submit went through and produced the image (commit 8fdd2ff3). Entry cost fell from about five minutes of typing to about a second.

Limits worth knowing. A literal Ctrl+V keystroke is not available on this route: the keyboard action sends named keys only (enter, tab, backspace, escape, arrows, page up/down, home, end) with no modifier combinations. The paste event above is the same code path, not a substitute for it. And the programmatic `form-input --mode value` remains broken; do not go back to it.

## Rule: a tool that writes a master slot only ever sees a passed draw

`prep_master.py` writes into the family master slot (`NERO/weapons/<family>/master_<family>.png` and its `.fit.json`). Running it on a draw that has not passed the gate overwrites the tracked master with an unaccepted drawing. Run the gate first, and only point `prep_master.py` at a frame that has already passed. If it is run by mistake, `git checkout --` both tracked files and say so.

## A feature is measured in the frame at a station, and the gate owns the one verdict

A phrase check measures the sentence, not the frame. The war_claws eighth draw passed twelve requirements whose
words were right, and came back with the claw row mirrored, so from 2026-12-09 a feature that can be measured is
measured: `feature_check.py` takes a station in the frame, measures inside it, and returns a number against a
criterion that was written down before the measure was run on any draw.

Three rules hold it honest. The measure is defined on the reference first, so it cannot be tuned to a verdict we
already hold. A measure that cannot be separated on the reference is not a measure and goes back, which is what
happened to the hook's side, right on the reference by 4 px, and to the horn count, six cyan runs where the read
counts two horns. And the result goes into the same verdict as the geometry and the background rather than beside
it: a frame with clean margins and the wrong hook is a failing frame, and every failure names the station it was
measured in and the number it failed on, the way the margin failures already did.

## A record that names a source must record whether that source is still in use

The third instance in one afternoon of a record that was accurate about its own contents and wrong about the world,
after the declaration whose citation was true and the crop named for the wrong state. A derived row in
`manifests/drafts/derived_rows.json` names its source as `NERO/weapons/soul_reaper/master_soul_reaper.png`. When the
row was built that path was the figure portrait; when it was read, that path was the weapon-alone master. The pointer
was not wrong, it had stopped being true, and nothing in the record could say so.

`derived_from` is a bare path. Nothing in the row schema records whether that source is current, so a live path and a
superseded one look identical, and the only place the fact can sit is free text. The rule: a record that names a
source records its state as well, and the state is checked against the tree when the record is read rather than
trusted from when it was written. For a row that means the path, the source's state, and what superseded it if
anything did.

The concrete instance and the exact fields are in `MASTER_READS`, "A derived row that names a superseded master".
The general point is the one that keeps arriving: a record is evidence about the world, and a record that cannot say
"this has changed" is evidence about the past wearing the present's clothes.

Main's sentence, 2026-12-09, and the reason this rule is the one that matters most of the six: **a measurement that
lies is caught by another measurement eventually; a record that lies is caught by nobody, because the record is what
the next person checks.** Every other rule in this document is enforced by a tool. This one is enforced only by the
next reader, which is why the state has to be a required field with two values rather than a sentence somebody may
remember to write.

**Confirm the tool's commit before reporting its behaviour.** Two reports in one afternoon were accurate about a file
that no longer existed, and both causes were a fetch that predated the commit it needed: a lane reported the fit
refusing a clean raw on an old keying ramp, and a lane pasted a 1,487-character master prompt after the 1,718-character
version had replaced it. A finding is only about the tree the reader has, so the tree's commit goes with the finding.
The same rule covers a tool's own output: a length, a hash or a refusal is a fact about a version.

And a lesson from applying it: the fix is not "point the record at the nearest surviving sheet". The soul_reaper row
pinned its source by sha, the pinned sheet was four replacements old, and the sheet preserved in the tree was a later
one. A correct-looking pointer to the wrong sheet is the same failure as a stale pointer, one step harder to catch.

## A crop is named for the state it shows, because the name is read as evidence

Said once, 2026-12-09, after it nearly cost a delivery. Two crops went out supporting a removal: one of the prepped
frame with the debris still on it, and one of the raw. Both were named for the removal, so the reader saw a red shard
in a file whose name said the shard had gone and had no way to tell which state he was looking at. The delivered file
was clean, and the record was the thing that lied.

A crop that supports a change has to be named for the state it shows, not for the claim it supports: `_before_`,
`_delivered_`, `_on_raw_`. And the claim is measured on the delivered file rather than asserted from the before
state, in the same box, with the numbers written down. soul_reaper's box [364,270,383,290] held 158 ink px in two
components before the clean; the delivered frame is measured in that same box and holds 5 ink px, which are the
weapon's own edge crossing its corner, because the whole frame is a single component of 124,732 px.

The general shape, which is the afternoon's lesson one layer up: a record that says the work happened is not
evidence that it happened. The artefact is the evidence, and the record has to describe the artefact.

## A lane's verdict on a frame is a recommendation, and the close is the ruling

Said once, 2026-12-09, because it has now happened twice in one session that a lane's conclusion about a frame and
the close's pointed different ways. The lane owns the measurement: whether the light is on the wrong side, whether
the feature is there, what the numbers are. The close owns the decision: whether what the measurement found is
worth another draw, or is carried as a stated deviation.

So a lane writing "it is not a master" is writing a recommendation, and it is not the close. The instance is the
war_claws seventh draw: the lane was right that its rim light is mirrored and right that prep cannot fix it, and
main accepted the draw anyway, because the flip reads only beside another family at master size and is gone at pack
scale while the claw row is the weapon's own design. That is the same split as the field-owner rule: whoever holds
the pixels owns what the pixels say, and whoever holds the close owns what it is worth.

## Editing a prompt: removal works, addition does not

Rule, from the soul_reaper master draws of 2026-12-09. Prefer deleting the wrong word to adding a right one, and never state a limit twice, because the earlier statement is the one that wins.

What moved a drawing, every time:
- Deleting the count from the spine line. The 29-tooth even comb went and the sparse irregular edge came back.
- Deleting the phrase about barbs radiating around the specular flash. The detached hub went and the barbs came back continuous with the back edge.
- Deleting "long" is the pending case; it is the last word standing between the drawing and the reference proportion, and it is the word the sentence opens with.

What did nothing, every time:
- Adding "generous margin" and later a 102 px quantity: the third draw still came back clipped, the fourth tight at 13 px.
- Adding a bare count ("five spiked star clusters"): two draws in a row came back with four.
- Adding a cap ("none longer than the blade's width at the station it grows from") while the same sentence still opened with "sparse long thin backward-swept barbs": the barbs got longer, not shorter.

What did work, stated once: a plain fact in the drawing's own terms. "The blade lies to the right of the figure" held the side on three consecutive draws. "Every barb is continuous with the blade's back edge and grows out of it" held the continuity. Both are facts about the picture, not limits on it, and neither repeats anything said earlier in the prompt.

So: one statement per property, in the form of what the picture shows. If a property is wrong, find the word causing it and remove it. Do not cap it later, do not restate it, do not add a number where the feature is irregular.

## A check compares the drawing to the reference image, never to a ratio from another drawing

Ruled 2026-12-09, after one morning produced three artifacts and not one drifted drawing.

- The mask screen read the pauldron spikes as body, and reported body proportions from them.
- The head width mark landed on hair, because the skull is not drawn in these masters at all: the head is
  hair from the crown to the collar. A +21.6 percent reading was two different hairstyles.
- The waist compared an arms-included run against a torso-only run. In the war_hammer baseline the
  forearms cross in front of the waist, so the torso's own side edges do not exist anywhere in that band
  and no torso-only number can be taken from it. A 37.6 percent "drift" was a difference of pose and of
  what was measured.

Every check that caught a real defect in the same period measured the drawing against the reference
picture: barb proportion against the reference's third to a half of a blade width, the cluster count
against five, the handedness check against the declared side, the frame gate against alpha, framing and
specks. Every check that failed measured the body against a number derived from a different pose.

So the body-ratio drift test is retired. `manual_drift.py` survives as a measurement report: it prints the
proportions, the two waist columns and the overlay, it carries no verdict, nothing blocks on it, and no
master is ever called drifted or not-drifted from it. The baseline in `character_drift_baseline.json` keeps
its numbers as description; nothing derives drift from them.

The overlay is the part that earned its place. Both waist lines, the marks, the head rows labelled hair: it
is what let a person see the streamer barbs and count four clusters on a draw whose numbers all looked fine.

### A count needs a structure to hang on

Second clean case on a drawing, alongside the removal rule. The bare count of five failed twice: "five spiked star clusters on the haft" came back with four in two consecutive draws. What held it was not a stronger number but a structure the number could hang on: "one torn crimson ribbon running between each pair of clusters down the whole shaft, so the five clusters are strung on that one ribbon and it shows in every gap between them". With that sentence in, the ribbon appeared in every gap in the next draw.

So a count on a regular feature is worth stating once, and it needs a second, structural sentence that puts the feature in a relation the drawing has to satisfy. The count alone asks the model to keep a tally; the structure gives it something to build, and the tally follows. A negative ("five, not four") is the last resort, not the first.

(The count itself still came back short in the accepted master: four clusters. The structure held and the number did not. Recorded as a known deviation rather than drawn again. Measured against the reference afterwards, the number was unfitted rather than wrong: five clusters exist, but the first is inside the collar, so there were only four stations a drawing could find. See the rule below.)

### A prompt fails on the sentences it carries, not on the characters it carries

The first conclusion on this project that is about a whole prompt rather than about a sentence in it. Four
soul_reaper draws in order, as main read them: streamers coming off the blade; then a serration; then five
teeth in the wrong places with the haft intact; then five teeth in the wrong places with the haft gone.

Each draw satisfied a different subset. The first reading of that was capacity: the prompt carried more
structural constraints than a model can hold, so every fix displaced another feature, and the haft got worse
because the teeth clause got stronger rather than because the haft clause did. The star motif even survived
the loss, five clusters going off the shaft and nine pendants arriving on the chains.

**That reading was then tested and it was wrong, at least as a statement about length.** void_spear was drawn
twice from the same commit: the lean prompt at 2643 characters and the standard one at 8123, against
soul_reaper's 11762. Both draws produced the same eight features in one draw each. So soul_reaper's twelve
draws were about soul_reaper, and the number of characters was not what failed them.

What the comparison did show is the useful thing, and it came from the lean draw failing: it lost exactly one
sentence that mattered, and that sentence was a negative. So the rule is about which sentences a prompt
carries, not how many:

> Cut repetition, never cut prevention.

When a draw trades one feature for another, the move is still to cut the prompt back to the features that make
the weapon identifiable, state those as structure, and leave secondary placement free. But the cut is made
sentence by sentence, and a sentence that stops the model choosing a specific wrong thing is not repetition
however much it looks like it. See the next rule for how to tell the two apart.

**And even within prevention, some clauses are worth more than others.** The test is whether the failure the
clause prevents has actually happened. Green happened twice: two draws reached for a keying background once
the clause was cut. Clipping happened twice as well, and the margin clause stopped it, but only just, and the
number inside it was not what did the work: the pose set the frame. Both clauses are negatives and both earned
their characters, and the green one earned more, because the thing it prevents is a choice the model makes
freely while the thing the margin prevents is a consequence of the pose it was already given.

**When two rules compete, the character's wins: give the light a place to stop.** On the war_claws draw 2431
red pixels landed on the weapon, along the tall horn's outer edge and in patches down the shell. Nothing in the
prompt was wrong: the character block says the figure carries red rim light on the near side, the weapon block
says the weapon's colour is cobalt and cyan with no red, and the character rule won. The fix is not a third
prohibition, because a prohibition is what already lost. The fix is to say where the light goes and where it
stops: the rim light falls on the armour, it lights the plate and the pauldron and the gauntlet cuff, and the
weapon's own cyan runs unbroken where it meets the arm. That is the positive form again, applied to light
rather than to a shape, and it is the third feature the positive form has been asked to fix.

**A named prevention holds even when the reference contains the forbidden thing.** The war_claws reference
carries grey ink smoke and a ground shadow behind the weapon. The prompt forbids both by name, and the draw
came back on plain white. That is the first clean confirmation that a prevention naming a concrete thing works
against a reference that is itself showing the thing, which is a stronger test than the green clause got: green
was a choice the model made freely, this was a choice the reference was actively suggesting.

### A specific negative prevents and a vague one does not

Two cases, side by side, because they are the two ends of one rule and either alone will mislead the next
person.

**The specific negative, which was worth its characters.** From the standard showcase prompt: "no green screen
and no dark backdrop, because green turns the black plate black-on-black and a dark key eats the shadowed face
and the torso." The first lean void_spear prompt cut it, because it reads like a restatement of "plain white
background", and the draw came back reaching for a keying green. It was the only sentence in the prompt
stopping that choice. What makes it work: it names a concrete thing the model would otherwise pick (a green
screen), names the specific failure it causes on this subject (black plate on black, the shadowed face eaten),
and gives the reason in the same breath. A model choosing a background has to pass that sentence to get to
green.

**The vague negative, which was not.** "never a burst, a hub or a starburst" sat in the soul_reaper prompt
through every draw of the family, and the hub kept arriving at the star flash. It names qualities rather than
a choice: nothing in it tells the model what to draw instead, so it costs characters and changes nothing.

So a negative is worth its characters when it names a concrete alternative the model would otherwise choose,
and says why that alternative fails on this subject. It is worth nothing when it names a quality, forbids a
thing in the abstract, or restates a positive already in the prompt. Deleting the second kind is part of
cutting repetition. Deleting the first kind is how a lean prompt fails.

**Sharper edge, 2026-12-09, from void_spear.** Freeing a count is not neutral. The lean void_spear prompt
left the bloom count and its placement free on purpose, on the reasoning that placement does not identify the
weapon, and the drawing came back with **two blooms where the reference has five**. A count with no station is
not merely at risk of landing wrong: it gets dropped, and the drop is silent, because nothing in the prompt
was ever asking for five.

So for every weapon still to be written: **a count that matters keeps both the number and the station it hangs
on.** If the station is not known, the count is not known either, and the reference is read until it is. The
old sentence was about a count that cannot fit being satisfied at a lower number; this one is about a count
with nothing to fit to vanishing entirely, which is worse because a short count is visible and a vanished one
is not.

### A count that cannot fit is a count that will be dropped

General, and the third case of the same shape. Five clusters written down a haft that has four clear stations
between the collar and the butt is a number the drawing cannot satisfy, so the drawing satisfies four. The
reference itself has five, but the fifth sits inside the collar spikes at the socket, where a model counting
free-standing features will never see it. Name the placement and the count follows; name only the count and
the model finds a number it can fit. Two draws came back with four clusters and four chain strands against a
block asking five of each, and the chains were the block being wrong outright: the reference has four, at four
staggered depths.

The same fault, from the other side, in the teeth. The block said "each tooth a third to a half of the blade's
width", which was written from the two long teeth and applied to all five. A serration is exactly the figure
that satisfies that sentence, so two draws failed from opposite sides of the same error, one with streamers
and one with 184 teeth, before anyone measured the reference: five teeth at 0.06, 0.39, 0.49, 0.56 and 0.73 of
the edge, 8, 7, 25, 7 and 39 px proud, which is a tenth of the blade's width for most of them and a third to a
half for the two long ones. A count or a proportion that was written from the two examples that stood out is a
description of those two, not of the feature, and the model will generalise it to the whole feature and give
you the thing the sentence literally describes.

### A stated margin buys clearance from the floor, and does not compose

From the void_spear draws. Two prompts said "clear margin" and neither said how much; both draws failed the
frame gate, one with the blade tip 3 px from the top edge and one clipping a tip and a foot. So the lean prompt
was changed to name a number: at least 40 px of clear canvas on every side, the gate's own floor, with the
blade tip named as the highest point.

That draw passed the gate and delivered **13 px on the vertical axis**, with 511 and 474 px horizontally. The
clause did its job, which was to stop the clipping. It did not compose the picture, and the reason is worth
keeping: on the vertical axis the pose sets the frame, because an upright spear with the blade above the head
is the tallest thing in the image and it takes the frame with 13 px to spare, while horizontally there is no
such pressure and the margins came out an order of magnitude larger.

So a stated margin is a floor under the clearance, not a compositional instruction. Raising the number from 40
to 80 will not buy 80 px on the tight axis: the pose decides that, and the next person who raises it will be
disappointed and will not know why. If a draw needs more room on the tight axis, the pose or the frame has to
change.

**Third draw, same clause, worse result: 40 px asked and 0 to 1 px delivered on war_claws, with the near boot's
sole cut by the bottom edge.** That is three draws and one useful reading of them: the clause is satisfied and
then the pose overrides it, because the pose is a shape and a margin is a number, and a shape beats a number
every time the two have competed on this project. It is the same finding as a long feature beating a length cap,
with the same remedy: describe what occupies the space instead of setting a limit on it.

**So the margin sentence is superseded as a fix, not deleted as a fact.** The replacement is a composition
stated as a shape: the figure fills about four fifths of the canvas height and stands clear of the frame, with
an empty white band above the crown and the raised horn and another below the soles. No pixel number. If that
works, composition is the second feature the positive form has fixed and the method gets stronger; if it does
not, composition is not promptable on this route, and the answer is to crop and accept the pose, which is a
different decision and worth knowing either way.

**Composition is not promptable on this route, and six draws are the evidence.** Asked for a subject height of
85 percent of the canvas, the draws delivered 99.94, 98.2, 96.9, 98.4 and then one clipped at both ends; asked
for 65 percent on the sixth, it delivered 97.8. The offset grew when the number came down, which means the
clause is measuring something other than the number it states, and a clause that gets worse when you correct it
is not a lever.

So the fraction is out of the prompt. What stays is the one sentence that has ever corresponded to anything:
white showing on all four sides, nothing touching or crossing an edge, the whole weapon inside the picture. A
clipped draw is the gate's job to catch, and the gate does catch it. Composition is a decision for the crop, not
a sentence for the prompt, and this is the third feature after the margin and the shape where a limit set in
words lost to the pose.

### A proportion is a number or it is nothing

Two people looked at the 9b21ea3a blade at 2x and both said the barbs were in proportion. Measured on the masked back-edge crop they were 1.5, 1.9 and 2.1 blade widths against 0.33 to 0.55 in the reference. The eye reads a stout barb at low zoom because the crop scales the spike and the blade together and the mind compares the spike to the frame rather than to the blade.

So: before any claim about size or proportion, crop the region, take each feature's tip and root in pixels, measure the blade's width at that same station, and write the ratio down. The verdict follows the number. If there is no number, there is no verdict, and "in proportion" is not a thing anyone is allowed to write.

The measuring mask has to separate the feature from the body it sits on. A plain morphological opening is not enough on a scythe: the blade's own crescent is as thin as the barbs, so the opening eats the blade and the widths come back as 0 and 1 px. That is what happened when I tried to reproduce foundation's numbers with a quick script, and the honest outcome was to drop my number and keep theirs, not to publish a measure the mask could not support.

### Where the feature and its body are the same width, hand the body to the measure

A scythe's own crescent is as thin as its barbs, so no morphological opening can separate them: the opening eats the blade and the "blade width" comes back as 0 or 1 px. That is a fact about the subject, not a bug in a script. When the feature and the body it sits on are the same thickness, the body has to be handed to the measure, not derived from it.

Foundation's method needs no mask and is the one that works: tight crop of the region, crown excluded, tip and root of each feature in pixels, the body's width read at that same station, ratio written down, verdict after. Precision about five pixels, which is enough to tell a third to a half from two.

### Two reads of the same crop are not two pieces of evidence

On 9b21ea3a two people looked at the same 2x crop and both said the barbs were in proportion. They were 1.5, 1.9 and 2.1 blade widths. Agreement between two eyes on one image is one observation made twice, and it is worth nothing until a number exists.

### A side the reference cannot state is a side you invented

war_claws' arm clause was written, reworded and re-derived seven times across seven draws and lost six of them.
The eighth answer was to look at what could support it: `w_war_claws.jpg` is the gauntlet alone, ink x 173-557 by
y 16-1165, with no figure, no arm and no body on it, so the reference cannot state an arm at all; and the two
accepted masters disagree with each other, soul_reaper's blade right of its body axis and void_spear's blade left
of its. No reference and no convention means the fact was invented, and an invented fact does not become true by
being stated more precisely.

So a fact a block states about the image has to name what supports it: the reference, or a measured convention
across the delivered rows. Where neither exists, state the thing the reference does show. For a weapon on a sheet
with no body, that is the object's own geometry and the image's own sides: the three long claws occupy the left of
the claw row and the hooked claw the right, which is checkable in the frame and needs no body at all.

The corollary, learned on the same draw: before reasoning about what a mirror would fix, measure the light on the
draw you have. Draw seven's red was already on the right and its violet on the left, so it was mirrored in its
light as well as in its arm, and the mirror was never the one-operation fix it looked like.

### A field states what it is a fact about, and anything derived says from which field

Three defects in one afternoon, and they are one defect. The rim-light sentence was written for one family
and landed in another family's block. The block line "one hooked claw on the right curving up and inward like
a thumb" describes the hook's place in the claw row, and it was filed into `BLADE_SIDE`, whose slot the tool
reads as which arm carries the weapon. And "inward" was written as a fact about a gauntlet whose reference
sheet has no body in it, so there was nothing for it to be inward of.

Each time, words about one thing were read as words about another, and each time the reading looked correct
in isolation. Carefulness does not fix this, because there is nothing to be careful about at the moment of
writing: the sentence is true of what it was written about.

The rule: every field that carries a fact about the image states what that fact is about, and anything
derived from another field says which field it came from. `BLADE_SIDE` now says of its `war_claws` entry that
it is the side of the arm that wears the gauntlet, with the four measurements that establish it, and says
explicitly that it is not to be derived from the hook's row position. A field that cannot say what it is
about does not go in.

### A prep step that reads a hue has to prove the hue belongs to one thing

The war_claws prep swap was going to move the rim light from the wrong side to the right one by rotating the violet
family's hue on the untouched raw. It cannot be done on that frame. The violet light and the character's violet
shadow are the same colour: the light's own core runs to hue 245, below the family's 250 edge, so it stays
unrotated and lands as a navy blotch inside the new red rim, and widening the band to 235 catches 39,579 px of
armour shadow, taking the violet family from 58,584 to 98,163 px and gold from 1 to 267. No hue or saturation cut
separates the two, and the light's dim falloff cannot be told apart from shadow at all. The frame the swap produced
is committed as `_REJECTED` and is not a candidate.

This is the field-owner rule seen from the pixels rather than from the words: a field that assumes something about
the pixels it names has to prove the assumption, the same way a field that carries a fact has to say what the fact
is about. So before any prep step relies on a hue, it has to show that the hue belongs to one object and not to
two, and the proof is a measurement on the frame, not a threshold that looks right in a crop.

### A side the reference separates by less than the measurement error is not a side it states

The war_claws hook is the case that explains an afternoon. The reference does show which side of the claw row the
hooked claw is on, but only just: the hook bottoms at y 1143 against the three long claws at 1156, 1164 and 1165,
a separation of 4 px on a 1196 px sheet, which is inside the measurement error. So there was never a fact there to
be right about, and that is why eight draws and four rewordings never held: a requirement that looks measurable and
is not will be chased forever, and each chase looks like a wording problem.

So before a side clause is written, measure the separation it depends on, in the reference, and if it is inside the
error the clause does not go in. The hook's side stays a read, and a block that stated it would be stating a coin
flip as a fact.

### A side needs a body, and a weapon-only sheet refuses

`handedness_check.py` takes the body axis from the frame's figure, so on a sheet that is the weapon alone the
axis is the weapon's own mass: it judged the war_claws reference sheet on its claws and the draw on its hook,
one rule with two answers depending on how much body was in the frame. The caller now says what the sheet is
(`sheet="full-figure"` by default); a weapon-only sheet refuses with "no body axis", because a weapon's side
is only defined against a body. The refusal is the honest output, not a gap to work around.

The other half of that limit, measured 2026-12-09: because the tool needs a body axis and every reference sheet in
this library is the weapon alone, no declaration in the set had ever been checked against the reference that is its
authority. Both declared sides were checked by hand for the first time in the audit that day, against the weapon's
own haft fitted as the single narrow dark run per row and sanity-checked against the visible shaft. soul_reaper's
lit edge centroid is +142 px right of its haft (fit x = 0.3329y + 98, 373 rows, median run 9 px) and its declaration
is right, so it agrees. doom_axe's band centroid is 209 px left of its haft (fit x = -0.1056y + 481.7, 36 strict rows,
median run 12 px) and its declaration said right, so it was the opposite. Two measurements, one right and one wrong,
and nothing in the tool could have told them apart.

So a declaration is measured against its reference before any frame is judged by it, and the body-axis measure's
inability to read a weapon-only sheet is a stated limit of that measure, not a pass for the declaration. What can be
run on a reference is a measure that needs no figure: the haft fit used here, and for a hafted crescent the chord
measure below.

### A crescent's side is its own chord's

`handedness_check.py` read every weapon's side against the body axis, and for a crescent that measure cannot state
the fact it is asked for: a crescent's mass side and its opening side are opposite, so "the side the glow reaches
further on" is a statement about its opening, not about its mass. On 2026-12-09 it passed a doom_axe draw that was
the reference mirrored on the declared side, and it would have kept passing it, because in that pose the haft sits
near the body axis and the two measures agree by coincidence.

So a hafted crescent is measured against its own chord: the two tips of its pale band, and the bulge that is the
band's farthest point from the line between them, reported as left or right of the chord while the chord is upright.
It needs no figure and no body, so the same number means the same thing on the painted reference and on a
white-ground draw. The chord's left and right only mean the reference's left and right while the chord is upright,
so the tool measures the chord's angle and refuses past 45 degrees rather than answering where the answer has
stopped meaning anything. A band whose farthest point sits within 8 px of its own chord refuses too: a straight band
has no bulge, and a bulge that thin is noise.

`CRESCENT` in the tool names the families on this measure, and it is one family: doom_axe. soul_reaper is not on it
yet, and the reason is measured. Its lit family is the red blade mass rather than an arc, and on `w_soul_reaper.jpg`
that family is 3,552 px whose two extreme points coincide at x 728 with a bulge 5 px off the chord, so there is no
chord to take and the tool refuses it by the bulge floor. It stays on the body-axis measure until a mask for its arc
exists. A shape belongs on the chord measure when its lit family is an arc with two ends, and not before.

The chord measure cannot read doom_axe's accepted master either: `master_doom_axe.png`'s crescent is dark steel with
gold fracture lines and no pale band, and its largest pale component is 19 px, under the 200 px floor. So the family
line for doom_axe is read off the newest master the chord can read, and the unreadable one is named beside it rather
than counted as a pass.

Doom_axe's own numbers, 2026-12-09. Reference `w_doom_axe.jpg`: chord (420,170)-(262,635), 19 degrees off vertical,
bulge (155,316) 203.9 px left of the chord. Draw `paste_e3bd2682`: chord (655,83)-(1010,1043), 20 degrees off
vertical, bulge (1275,387) 476.1 px right of the chord. Reference left, draw right, against a declaration that says
left: the draw is the reference mirrored on the declared side.

### The family has no arm convention, and a block that states one is inventing it

Settled 2026-12-09, when the war_claws arm clause came out, because the next weapon will raise the same question
and the answer should not have to be worked out again.

`w_war_claws.jpg` is the gauntlet alone on white, with no figure anywhere in the image, so there was never an arm
for that block to match: "worn on the arm at the right of the image" was a fact we invented and then stated seven
times in seven forms across seven draws, losing six of them. The two accepted masters do not supply the missing
convention either. They disagree with each other, and neither block declares a side: soul_reaper's lit blade sits
at x 1204-1341 against a body axis of 807, right, and void_spear's pale blade mass is 11,298 px left of its axis
at 813.4 against 2,044 px right, left.

So the family has no arm convention. No block states an arm side unless its own reference shows a body, and a
weapon-only reference supports only the weapon's side against the sheet, which is what the block may say.
`handedness_check.py` refusing a weapon-only sheet with "no body axis" is the same rule seen from the tool side.

### One prompt speaks one language about sides

A block that states one side in the frame's terms and another in the body's is a prompt with two languages in it,
and the two will eventually fight: the war_claws arm clause said "the right of the image" while the light clause
said "near" and "far", and three side-facts pulled against each other until the arm clause came out.

So a side-fact is stated in the terms of the thing it is a fact about, and where the block has a frame to speak
about, it speaks in the frame's terms. The character paragraph was cleared in one pass after the war_claws master
was accepted: "the right pauldron larger" became "the pauldron at the left of the image the larger", because the
body's right is the image's left on a front-facing figure, and "each pauldron's outer edge" became "the edge of
each pauldron away from the head", because outer is a body term doing an image job. One pass and not a sentence at
a time, because the point is that the prompt ends up with one language in it, not that each sentence is defensible
on its own.

### A declaration with no test behind it is a gap, and the gap has a name

`doom_axe` declares its side right, and the tool refuses on its master because no lit edge reaches the 200 px
floor. Measured: the block asks for "its outer convex edge a broad glowing cream-white-cyan band with teal-cyan
flame tongues standing off it", and the master does not carry it. The head is dark steel with one short pale
highlight, the largest pale run 53 px long and desaturated, 711 pale px and 257 cyan-rule px on a 1024 px
sheet. So the threshold is not wrong for this weapon and the declaration is not wrong either: the master is
missing a named feature, and the tool's refusal is the feature's absence showing up as a measurement.

What the drawing does agree with, by mass rather than by glow: the head sits at x 530-605 with its centroid
60 px right of the body axis (506.6) and the haft 7 px left of it. That is the fallback measure for a weapon
whose edge is not lit, and it is recorded as UNMEASURED until a draw carries the edge band, rather than
passed on the strength of an eye read.

That gap had a second half, and it is the one that matters. Until 2026-12-09 the gate's verdict expression read
`mirrored = [... if status == "MIRRORED"]` and left UNTESTABLE out, so a declared family whose master could not be
measured contributed nothing to the verdict and the frame printed PASS. On the afternoon of the audit the doom_axe
master printed PASS while the stage line above it said UNTESTABLE. That is worse than a wrong reading, because a
wrong reading can be argued with; a silence cannot. The verdict now fails on UNTESTABLE as well, carrying the stage's
own sentence into the failure line, attributed to the frame by the frame's own family so that one family's untested
handedness does not fail another family's frame. Verified both ways: with the doom_axe stage stubbed to UNTESTABLE the
doom_axe frame fails with the message in the failure line and the soul_reaper frame still passes.

### Near and far are lighting terms, and this character's lighting is asymmetric

The war_claws block said three things about one fact. "Worn on the near hand and forearm" and "the far hand
wears the plain black plated gauntlet and carries no claw assembly" both put the weapon on the near side, and
in this character the near side is the image's left, because `canonical_base_form.png` carries red on the left
and violet on the right. The third sentence put the arm on the right. The drawing obeyed the two that agreed
with the character's own light: red 3634 px, centroid 664, left of the axis; violet 8707 px, centroid 989,
right; the weapon on the red-lit side and the far violet hand bare. Two of the three outvoted the third, and
the sentence that lost was the one that stated the side.

So near and far are not neutral words. They are lighting terms, this character's lighting is asymmetric by
measurement, and any block that says "near hand" has already chosen the arm: a later sentence about which side
the arm is on is arguing with it, and it will lose, because the drawing follows the light. A block that states
an arm's side must not use near or far for that arm anywhere. war_claws now reads "the gauntlet is worn on the
arm at the right of the image, and the other hand wears the plain black plated gauntlet and carries no claw
assembly", with nothing about near or far.

Checked across the weapon blocks the same day: soul_reaper and void_spear do not say near or far about the
weapon hand at all, both stating a two-handed hold on the haft, so nothing in either block assigns an arm and
their landing on the right comes from the side words rather than from the block. twinblade uses near and far
for its two blades in a frame spec, "the far blade trails the near one", which is the same class of word doing
the same job on a different object: a position in the light, correct there only because both blades are in the
same frame and nothing else is being declared about them.

### One decision moves every feature on that side, so read them together

On the same draw the arm moved to the left, and the claw row moved with it, the hook's side moved, and the
horns came back the same way round as the claws, taller on the outer side and smaller inner, against the
block's tall at upper right. Four features, one decision. Reading them one at a time finds three separate
defects where there is one cause, and each of the three then gets its own prompt sentence, which is how a
block ends up saying three things about one fact in the first place. When a side flips, read every feature on
that side as one finding and fix the cause.

## A declaration's provenance can be right while its meaning is inverted

Said once, 2026-12-09, because it is the sharpest form of the day's theme. doom_axe's declared blade side was
"right", cited to the block's "opening to the right", which traces to the region read of `w_doom_axe.jpg`. Every
link in that chain was correct and the value was the opposite of the reference: a crescent that opens to the right
carries its mass and its cutting edge on the LEFT of the haft, and the prompt turned the phrase into "the cutting
edge faces right" by way of a "so". The handedness check then passed a draw that was the reference mirrored,
because it measured the blade's mass against the body axis and the declaration had been stored on the other
meaning.

So checking where a declaration came from would not have caught this, and a citation is not a verification. What
catches it is measuring the declaration against the thing it describes: on the reference the band's outer extreme
is 293 px left of the haft at its own height and its centroid 207 px left, while on the draw the same measures put
it 513 px and 345 px right. One number per sheet, and the inversion is visible.

The rule: a declaration that names a side is checked against a measurement of the thing it describes, on the sheet
that is the authority for it, before any frame is judged by it. A phrase carried from a read into a sentence has to
keep the direction of the fact it came from, and "so" is where a fact about a shape turns into its opposite.


## A mirrored crescent is nearly mass-symmetric, so only orientation catches it

Measured on the doom_axe pair on 2026-12-09, and the reason a chord measure is the right instrument for this shape.

A crescent balances its blade against its back wing, and a mirror keeps the balance. The mass centroid stays close
to the haft on both sheets, so a mass-against-axis measure reports "at the axis" for a head that is the exact mirror
of the reference's. The reference's band centroid is 209 px off its haft, and the mirrored master's head reads as
centred on its own. Mass and position are mirror-invariant for a crescent; orientation is not. Which way the crescent
opens, and which arc carries the lit edge, are the only facts that flip.

So on a crescent a mass or position measure is a screen and never a verdict. It can say where a head sits; it cannot
say the head is the reference's head. What decides it is the chord across the arc, or the band's side against the
haft measured in the reference and in the frame by the same method and compared as a sign.

## A measure and a requirement can each be right and still contradict each other

2026-12-09, on `master_doom_axe.png`, and it is worth its own section because both halves were correct and nobody
had put them next to each other. The band measure asks the glowing edge band to run 19 percent of the frame height,
194 px on a 1024 sheet. That is right, measured on a reference where the band does run 36 percent of a 1308 px
sheet. The master was right about itself too: its head is 199 px on the frame. The two cannot both hold, because a
band that runs the head's whole outer arc cannot be longer than the head. The sheet failed three measures for three
different-looking reasons, and none of them said "this drawing is a portrait with a weapon in it".

So when a measure and a requirement disagree, check the sheet before checking either of them. The order that finds
this in one step is: what size is the object the requirement is about, on this sheet? Here it is 199 px, the
requirement needs 194 px of band inside it, and the argument is over before any colour is thresholded.

The fix is to derive the size requirement from the feature requirement and state it in the block, so a sheet that
cannot carry the feature is refused on composition with one number. The band runs the head's whole outer arc, so
the head must run at least 19 percent of the frame height. That line is in `weapon_blocks/doom_axe.md`.

## A measure that answers a question it was not asked is indistinguishable from a measure that is right

Two cases from 2026-12-09, both found by running the measure on the painted reference rather than on a draw.

The chord took a pale flame for a crescent. On a draw whose flame core is white-hot, the pale family swallowed the
flame, the chord's upper tip landed on the flame's tip at y 9 instead of on the crescent's, and the number came
back 160.1 px where the reference gives 203.9. The answer was still right by eye, which is exactly the danger: a
number that would have been trusted and should not have been. A band is a stroke and a mass is not, so the measure
now reports the shape it measured in the station line (thickness over chord length) and refuses past a ratio of
0.12, which is twice the reference's own 0.061. A number quoted without the shape it came from cannot be checked.

The second-object test was suspected of flagging the reference's scalloped band fringe as the weapon coming apart.
Run on the painted references it does not: `w_doom_axe.jpg` is one 962,659 px component covering the whole painted
sheet, and `w_war_claws.jpg` is one 295,444 px component plus a single 59 px speck at box (380,992)-(383,1007), both
under the 200 px floor. The fringe is connected by design. But the run also shows the test cannot judge a painted
sheet at all, because the ground and the weapon are one component there, so its silence on a reference is not a pass.

The rule both cases give: run the measure on the reference before it judges a draw, and make it say what it measured.
A measure answering a question nobody asked reads exactly like a measure that is right until the reference is put in
front of it.

## A band that accepts one form of a colour reports the other forms as absent

Two cases on 2026-12-10, and between them they cost a finding that had already been written down as a defect.

The gold fracture web was recorded as missing from soul_reaper BLOCK and VICTORY, which read 0.17 and 0.01 gold pixels
per 1000 figure pixels against ATTACK_1's 5.61. Both rows carry the web. BLOCK draws it in a cream-gold whose blue
channel is 112 where the band required below 95, and VICTORY draws it in a paler bone-gold still. The band knew one
saturation of gold and had no way to say so, so the paler rows came back as an absent feature. The row that finally
exposed it was one the eye could settle in a second and the table could not settle at all.

The same night, the weapon's no-gold band read 12.56 per 1000 on a shadow blade and 11.66 on a doom_axe, both of which
are the bright edge of the object rather than trim: a dashed line down the cutting edge, and the rim of a red-hot
crescent. Every IDLE row reads zero, so the band would have passed stills and failed every motion row, which is the
worst shape a check can have because it looks like it is catching something.

The rule: a colour band is a statement about one point in a colour space, and the thing it is asked to find varies around
that point by lighting, by saturation and by how the artist mixed the paint. When the band is the only evidence, a zero is
not evidence of absence, it is evidence that the band was narrow. The fix is never a wider band, because a wider band
takes in the neighbouring feature; it is a second axis that separates the feature from what it is being confused with.
Here that axis was distance from the silhouette: eroding the figure mask 12 px inward collapses the violet rim light from
32.94 to 1.40 while the gold web survives at 5.61 to 3.30, so "on the edge" and "on the body" became two populations
that a single count could not tell apart.

And the tell that a band has gone wrong is the shape of the distribution across poses: a count that falls to near zero on
the rows where the feature is most visible to the eye, while a neighbouring count rises, is a band reading the wrong
thing, not a drawing missing something.

## A weapon master is the weapon alone on white ground, composed like its reference sheet

Ruled 2026-12-09. Every weapon reference in the repo is the weapon alone on white, the band requirement and the
chord and the bulge were all written and measured against a weapon alone, and until this ruling the family had no
single target: war_claws' accepted master is a gauntlet alone, soul_reaper's is a figure holding the blade. That
inconsistency is why four doom_axe draws failed four different ways, every one of them where the weapon meets the
body.

So a weapon master is the weapon alone on a clean white ground, composed the way its reference sheet is composed.
No figure, no hands, no arm, no portrait with a weapon in it. A prompt that asks for a figure for a weapon master
is a prompt error, not a judgement call, and it is caught by reading the prompt back before the draw rather than by
judging the frame afterwards.

The fix is a split, not a strip. A showcase frame is a figure holding the weapon and those prompts keep describing a
figure, because that is what a showcase frame is for. What was wrong is that the showcase prompt also produced the
master, so the master inherited the figure. Same block, three renderings: `prompts/frames/` for the figure and the
weapon together, `prompts/weapon_showcase/` for the showcase pose, and `prompts/masters/master_<fam>.txt` for the
weapon by itself, which is the only one a master is drawn from. `build_master_prompts.py` writes the third and
refuses to write one whose rendering clauses name a body.

This also settles what a frame master is not. A gameplay frame carries the figure and the weapon together and is
judged against its weapon master for the weapon and against its row master for the figure; the two jobs were being
done by one sheet and neither was being done well.

## Worked example: measure against the reference, never against the previous draw

The colour comparison the draw lane ran on 2026-12-09 is the cleanest case in the library, and it is worth keeping
in full because the wrong conclusion was one tolerance away.

Band mean RGB, and the share of near-white pixels inside the band, on four sheets:

| sheet | band mean RGB | near-white inside the band |
| --- | --- | --- |
| reference `w_doom_axe.jpg` | (189, 240, 218) | 0.0 % |
| draw 2 | (220, 253, 234) | 0.3 % |
| draw 3 | (219, 244, 229) | 1.0 % |

And the gate's own pale predicate holds 91 percent of the reference's band in one piece against 57 percent of
draw 3's. The fringe looked like it was fragmenting, which reads as a drawing defect, and a tolerance on component
count would have excused it. The colour numbers say what is actually happening: the band is drifting pale and
toward white, so the predicate keeps less of it and the remainder breaks into pieces. It is colour drift, measured
against the reference, and a tolerance would have hidden it.

The rule is the one already in this document, applied to colour: a check compares the drawing to the reference
image, never to a ratio carried over from another drawing. A tolerance tuned to draw 2 would have made draw 3 pass
and told nobody that the band had stopped being the reference's band.

## A weapon master may be a dynamic pose, and the canvas follows the object's shape

A master composed like its reference means the whole object visible and readable, not motionless. Twinblade is the
case: it is a chained pair that strikes at a distance, so the user ruled on 2026-12-09 that its master reads as in
motion, chain extended, both blades out in the air, with the whole object inside the frame and nothing cut.

That makes it the first object in the pipeline wider than it is tall, which is fine because `prep_weapon_master.py`
takes the canvas from the object's own box and the scale from the margin floor, and nothing in it assumes a tall
sheet. Tested before the draw rather than after: a synthetic 1600 x 900 sheet of two blade masses joined by a
continuous chain preps to 1024 x 225 with 24 px margins on every side, one component, and passes the gate. The same
sheet with its chain links not touching fails on two components and a 12,000 px second object.

## A weapon-alone master is one connected object, and removing anything else is a named exception

On a weapon-alone master the weapon is one connected component. So a second component on the sheet is either debris
or a defect in the drawing, and the second-object floor does not settle which: soul_reaper's came back with a
detached 396 px shard of ribbon at box [786,412,817,445], above the 200 px floor, joined to nothing. `master_check`
was right to call it a second object and fail the sheet for it.

Main's ruling of 2026-12-09: remove every component other than the weapon's main one, list each removal with its box
and its size, and confirm the result by eye against the raw before delivering. On that sheet it was one component,
153 px on the prepped frame, and nothing inside the weapon's component changed.

This is a named exception, not the rule "keep the largest component". A design with an intentional floating element
would lose it silently under that rule, and nothing in the gate would say so. What makes the exception safe is the
printed list and the look, both of which are required every time it is used: `clean_master_specks.py
--weapon-alone` prints every removal, and its docstring says why it must not be generalised.

Related, because it bit the same sheet: a white-ground key has to agree with the gate's ink rule. The fit keyed from
luminance 250 and soul_reaper's border ring carries a pixel at 247, so a clean raw measured as clipped. The key now
starts at the gate's own rule, smallest channel under 245.

## A part that exists at both ends attaches at the same point on both

Main's ruling of 2026-12-09, after the twinblade master came back with its two star end weights at different
points on the weapon: the left one on the butt of its grip, the right one threaded out on the chain past the grip.
The weapon was attached, inside the frame and reading correctly, so it was taken as a stated deviation and not as
a redraw. The lesson is about the text, not about that draw.

The family's text already carried the rule for the defect it was most likely to have: "the chain touches both
blades in every frame and never trails into empty space". A pair joined by a chain fails by the chain stopping
short, so the text said where the chain has to be. Nothing said where the end weights go, and the two ends came
back different.

So the rule: where a weapon carries the same part at both ends, the block says the part attaches at the same point
on both, in the same words the chain rule uses. A part stated once with the pair implied is how the two ends drift
apart. The machine copy is `both_ends_rule` on the family's `weapon_model` entry, and `both_ends_clause()` carries
it into the grip sentence and the compact match clause, so it reaches the frame prompts. It does not reach the
master prompt, which carries no grip or mounting text at all, and that is why a delivered master can predate the
sentence and still be the master: it is the stated deviation from it, recorded in that family's record.

The pre-draw test for the next family: a family with a part one each side has to state both. void_spear's two
ravens, two claw hooks and two blade-base flares are each a pair, and each is named with a position on both or the
first draw invents one.

## A decorative count follows the drawing, and a structural count does not

Main's ruling of 2026-12-09, on the void_spear master: the block counted five lotus blooms on the haft's vine and
the delivered sheet carries four, distributed along the haft's length rather than clustered where the block asked
for three. The block was amended to four rather than the sheet being redrawn. The count is decorative, everything
else on an eleven-element spec was right, and a redraw would buy a number at the risk of eleven correct things.

That is not a licence to let any count drift. The test is whether the count is a structure or an ornament. A count
that carries the weapon's identity is structural and the drawing is wrong when it misses: two ravens, one claw hook
at each side, two flares, one grip per blade, five chain strands. A count of repeated decoration spread along a
form is ornamental, and when the drawing distributes it plausibly and reads correctly, the block is the document
that moves. The direction matters as much as the rule: the block follows the master and says so, in the same voice
as any other stated deviation, so a reader who counts four and finds the block saying four knows why, and a reader
who finds the block saying five knows something moved without being recorded.

Where it applies it is written where the count lives, in the block's own count list, not only here.

**When a stated deviation is available at all.** Main's ruling of 2026-12-09, on the shadow_blade crown: a stated
deviation is fine when the sheet is the only place the difference lives. It is not fine when the block goes on to
generate eighty frames and five effects from words the sheet contradicts, because then every prompt built from the
block fights the drawing for good. A difference that reaches generated prompts is a redraw, not a deviation: fix the
drawing, not the record.

## A sheet can pass every gate and still come back on a look

The twinblade master of 2026-12-09 passed the fit, the component count, the gate's margins and figure share, and
the prompt set, with the whole chain drawn continuous and inside the frame. The user looked at it and said the
chain was too long. So it is being redrawn, and the accepted sheet is superseded rather than final.

That is a different kind of entry from every other one in this tree, and it is worth being explicit about, because
the tools here measure what can be measured and a look is not one of them. A proportion that reads wrong to the
person the library is for is a real defect even when every number passes, and the record has to say so in those
terms: accepted, then superseded on the user's eye, not a defect list and not a failed master.

Two things follow. The record of the superseded sheet stays in the tree, because the acceptance and the look are
both part of what happened. And the thing the eye caught gets a clause with a number in it before the redraw, so
the next draw is not asked to guess a proportion: the twinblade block gains a chain length clause, and its number
comes from a measure defined on the reference rather than from an impression. An automatic chain-span measure that
returns 0.42 of the blade's column height while the eye says 1.7 blade lengths is not a measure yet; it is the
reason the clause's definition is written down before its number is used.

That clause is **held, not standing**, as of 2026-12-09 4:50 pm: the user called the chain too long, the reference
measures it long and slack, and main's reading is that a chain pulled tight reads long while a chain hanging in loops
reads short at the same length. He has asked the user which he means, so the direction is open and no number is in the
live block, the connector rule or the prompt. The rejected sheet's measurements stay in the block and the record as
evidence. A number is a direction, and writing one while the direction is being asked for is the same defect as the
stale prompts above, one step earlier.

## A sentence that is true of the sheet and false of the frames

Twice on 2026-12-09 a block sentence described the delivered sheet correctly and was wrong in every frame prompt that
carried it. The first was the twinblade's chain length, quoted off the sheet as a span the frames do not have. The
second was the shadow_blade hilt, written as "running straight down from the bottom of the guard": true of an upright
master, false of a sword held at every angle, and that one sentence sits in eighty frame prompts.

The rule that comes out of it is about what a part's position is stated against. A block sentence may name the page
only when the page is fixed, and for a weapon it is not: the same sentence goes to a master drawn upright and to
eighty frames where the weapon is overhead, across the body, or pointing down at the ground. So a part's position is
stated against another part of the object, never against the page: "set in the guard on the side away from the blade",
"the horns on the guard's hilt side with the hilt rod passing between them, the blade leaving on the opposite side".
Those are true in any pose and they still describe the master, which is the point.

Where the pose itself matters, it belongs in the master prompt's own composition clause, which is per family and is
read by one draw, not in the object's description, which is read by eighty frames and five effects.

## A ruling is not finished until the prompts built from it are rebuilt

The block and the builder can disagree, and nothing in the tree fails when they do. The block is a document a person
edits; the frame, effect and showcase prompts are files a builder writes from `weapon_model` and the manifests. A
ruling that changes one and not the other leaves the generated prompts stating the thing that was just overruled, in
the same voice, with no marker on them.

Two instances on 2026-12-09, both found only because a rebuild happened to run: the void_spear block moved to four
lotus blooms and the family's effects and showcase prompts went on saying five, because the earlier rebuild covered
the frames and stopped there; the twinblade colour clause settled the grip as lilac cord over a dark core and the
effects prompts went on saying "purple-wrapped grips over a violet-blue core". Both were live text a lane could have
drawn from, and neither was a defect in any one file: it is a property of having two places where one fact lives.

The same applies to the two generated documents, `NERO/manifests/weapon_manifest.json` and
`NERO/docs/component_breakdown_weapons.md`: their construction text is generated from `nero_data`, which reads
`weapon_model.finish`, so they cannot disagree with the model unless nobody ran `build_manifests.py` and `build_docs.py`
after the last change. On 2026-12-09 they had gone stale for three families at once: war_hammer's manifest still
described the stacked head, twinblade's still said "purple-wrapped grips over a violet-blue core" after the colour
clause settled it, and soul_reaper's still counted eighteen to twenty teeth where the model names five stations. A
generated file that is not regenerated is a hand-kept copy with extra steps.

So a ruling that changes a weapon's words is not closed until the rebuild has run and its own value check has passed,
and the commit says which files were rebuilt. The builder's final check (`check_prompt_numbers.check_all`) is what
makes that cheap: it refuses to finish while a frame prompt disagrees with its spec. It does not cover the effects and
showcase prompts, which is why those are the two that drifted.

**The limb stamp hashes the text a prompt carries, not the module's bytes.** Until 2026-12-10 it hashed
`limb_spec.py` itself plus the family's stance block, so any edit to the module, a comment included, made all 640
frame prompts, the 50 redraw prompts, the 160 weapon frame prompts and the two prompt sets built beside them stale at
once. That was the safe direction (a stale stamp refuses to be drawn from, a wrong-current stamp does not), but it
made the blast radius of a text change the whole library: the ceiling work touched three source files and moved 876
prompt files, and a lane could not correct a docstring without forcing every other lane to rebuild before it could
draw.

The stamp is now `fingerprint(family)`, a hash of what this module emits for that family over a fixed sample:
every animation in `SAMPLE_ANIMS` at three row lengths, the first and last frame of each, run through `frame_spec`,
`limb_line` and `framing_paragraph`, plus `camera_paragraph` and `band_clause` once. A row the family does not have is
recorded in the sample as its exception rather than skipped, so a family that gains or loses a row moves its stamp.
What that covers is every sentence the builders take from this module: the pose maths, the limb line, the camera
paragraph, the framing and the size paragraph, and the band clause. What it does not cover is a change to the module
that no prompt reads.

Proven in both directions on the day it landed: appending a comment to the module moved neither `void_spear` nor
`doom_axe`; changing `BAND_PX` by one pixel moved both. The re-stamp itself is one commit that moves only the
provenance line on each prompt (850 files, one line each, no prompt text touched), and the forced rebuild after it
changes no file.

Budget for the whole-library re-stamp when the emitted text changes, and say so in the commit rather than discovering
it in `git status`. When only the module's internals change, there is now nothing to budget.

## The class behind most redraws: a part the block states and the prompt never asks for

Main's count on 2026-12-09, after six of the eight families had a placed master: the four drawings that took two or
three tries are the four whose blocks had a sentence the prompt did not carry. Not four bad drawings. Four prompts that
asked for less than their block described, so the sheet came back correct for what it was asked and wrong for what the
family needed.

It hides because it only goes one way. A prompt that carries a clause the drawing misses produces a visible defect; a
prompt that drops a clause produces a confident sheet with no point, no tongues, no crest, and nobody looking at the
picture can tell that anything was left out. The block still says the part is there, the record says the sheet passes,
and the two are never compared.

The sweep is mechanical and it is run before a family is drawn, not after a sheet comes back wrong. Take the block's
construction sentence and check each noun a sheet can lose against that family's `finish` text in `weapon_model`:
point, taper, tip, finial, spike, barb, tongue, notch, hook, diamond, gem, cord, ribbon, chain, cluster, pendant, fuller,
window, collar, ferrule, pommel, grip, guard, blade, haft, hilt. Run it on all eight at once, because the same omission
lands in different families and a pass that stops at the family in hand is how twin_fangs kept its missing point for a
day while the same class was being fixed two files away.

Two passes over that list on 2026-12-09 found different halves of it: the lane found twin_fangs' point and flame
tongues, the foundation found twin_fangs' crest, war_claws' missing arm and its claw row's fingers, and war_hammer's
flange, which was ruled a stated deviation rather than a lost part.

The reason they found different halves is worth more than the five parts. The lane was asking whether a drawing was
wrong; the foundation was asking whether two documents disagreed. A drawing pass looks at the sheet and asks what is
missing from it, and it stops where the sheet looks right. A document pass reads the block against the model and asks
which sentence one has and the other does not, and it finds the omissions that produced no visible defect at all. One
pass cannot do both jobs at once, because the question you are holding decides what you can see. So the sweep is run
twice with the two questions kept apart, not once with a longer list.

## The tree equals what the builder produces, and that is one command

A rebuild report says what you ran. It does not say the tree now matches the builder, because a builder that skips a
file leaves the file behind and prints a line about a stamp while it does. `build_family_prompts.py` keeps a family's
frames when the limb stamp is unchanged, which is right for a pass over eight families and wrong as evidence that the
text is current.

The check is to rebuild everything whether or not it thinks it needs it, and diff:

```
cp -r NERO/prompts/frames /tmp/frames_before
python3 NERO/tools/build_family_prompts.py --rewrite
diff -rq /tmp/frames_before NERO/prompts/frames
```

No output is the result you want: 640 frame prompts, every one of them already exactly what the current
`weapon_model` produces. Run it before a row is drawn, and run it after any change to a family's words, because it is
the difference between "I rebuilt them" and "the tree equals what the builder produces", and only the second one is a
claim somebody else can re-run instead of trusting.

It proves equality with the model and nothing about whether the model is right. A tree that matches a wrong model
passes this check, so it goes with the parts sweep rather than instead of it.

## The generic part of a prompt is what is true of every family, and anything true of most is a variant with a list

Main's rule, 2026-12-09: the generic part of a prompt is what is true of every family; anything true of most is a
variant with a list; and a sentence that reads as a constant while being a majority is how a prompt silently instructs
against its own block.

Three instances in one day, each a sentence that was written for the set and was false for a member of it:

- **"and its flame"** in the composition clause. Four of the eight families have no flame, so five prompts asked a
  sword for a flame it does not have. Fixed with `FLAME = {"doom_axe", "twin_fangs", "void_spear"}`.
- **"one object" and "no second weapon, no duplicate head"** in the master canvas clause. True of the six one-object
  families and false for twin_fangs, which is two daggers, and for twinblade, which is two chained blades. Those
  sentences sit nearer the end of the prompt than the finish text, so the drawing obeyed them: the twin_fangs master
  came back as one fused mirror-symmetric ornament with a single beast head where each handle should end in its own.
- **the same clause in the builders' own docstring**, "a canvas clause written for one object rather than for a
  figure", which is right as a statement about figures and was read as a statement about the object count.

The fix has one shape. The count is declared once, in the family table, `weapon_model.FAMILIES[fam]["objects"]`, and
every tool that needs it reads it from there: the prompt builders, `prep_weapon_master.py` and `master_check.py`. A
second list is how the disagreement starts. The builder's variant list should be derived from that table rather than
typed, so `twinblade` cannot be left out of it the way it would be by a hand-written `{"twin_fangs"}`.

The reason this is worth a section rather than a fix: a sentence that is true of six of eight reads as a constant, so
nobody checks it against the family in hand. The failure is invisible in the prompt and obvious in the drawing, and it
costs a draw every time.

## The object count is a property of the family, and every gate reads it

A gate that hard-codes "one object" is a gate that punishes a two-object family for being drawn right. On 2026-12-09
`prep_weapon_master.py` refused any sheet whose largest component held under 90 percent of the ink, and `master_check.py`
failed any frame with a second component at or above 200 px. For twin_fangs both are correct behaviour for a fused
drawing and wrong behaviour for a correct one: a properly drawn pair arrives as two components of roughly half the ink
each, and would have been refused by the fit as fragmented and then failed by the gate as a second object.

Both now read the count from `weapon_model` and apply the same strictness to it: the N largest components must hold at
least 90 percent of the ink, every declared object must itself hold at least 5 percent of the ink, and a component
beyond the declared N is still the failure the rules were written for. What changed is the number of objects, not the
tolerance, so a pair drawn badly, with one dagger fused into the other or one missing, still fails.

The 5 percent object floor closes a hole the count rule opened. Taking the N largest components whatever their size
lets a fused pair pass by counting a speck as the second dagger, and twin_fangs draw 1 is exactly that sheet: one
ornament with a single shared head, whose second-largest component is 356 px, 0.07 percent of the ink. Without the
floor the sheet was fitted as a pair and the gate then accepted it, because the gate's own rule is that the N largest
hold 90 percent of the ink and one component holding almost all of it satisfies that too.

Two things this taught, both about where a threshold lives:

- **Inside the box is not outside it.** Components above the speck floor that sit inside the objects' own box are the
  object's interior, a highlight blown out of the body or a detail left floating, and the gate already reads those as
  holes. Applying the speck floor to every component regardless of position would have refused three sheets that pass
  today, including shadow_blade's delivered master, on a 5,334 px ground artefact that the resize and the clean path
  remove. The rule that means "another object" is the one measured outside the objects' box.
- **Why colour was considered and rejected.** The lane measured the five artefacts on shadow_blade draw 3 at mean
  RGB 242 to 243, which is the ink rule's own soft threshold on a near-white ground rather than a piece of anything, so
  colour is the property they actually share and position and size are both proxies for it. Colour cannot be the
  discriminator on its own, and the counterexample is the master placed on the same day: twin_fangs' blades are pale
  cream, so a rule that calls near-white pixels ground eats a legitimate blade and passes the sheet with one dagger
  missing. The explanation is recorded here so the next person does not have to find it again; the rule keeps position
  as its scoping, and the ink rule keeps its threshold.
- **The size is not load-bearing; the position is.** The two rules were live at once on 2026-12-09, one scoping the
  speck floor by position and one raising it to 6,000 px, and the coordinates settle it: on shadow_blade draw 3 the
  three artefacts measure 5,334 px at box x 240-352 y 1,001-1,231, 416 px and 380 px, against an objects' box of
  x 523-1075 y 39-1581, so all three are outside it, the fit crops them, and none of them is on the delivered frame.
  A size raised to 6,000 to admit them is a number that admits any second object under 6,000 px and sees nothing
  below it. So the floor stays at the gate's own 200 px, it refuses nothing in the fit, and position does the work: a
  component outside the box is cropped and reported, a component inside it is the object's own ink, and the object
  count is held by the 90 percent share and the 5 percent floor. The fit record carries the numbers and says
  `speck_size_is_load_bearing: false` in those words.
- **A gate is not tuned to let a row through.** The count is read from the family's own declaration, so the way to make
  a two-object family pass is to declare two objects and draw two, not to raise the threshold.

### A character sentence never names a weapon

Found on 2026-12-09 in the form prompts, before the first one was ever drawn. The Base Form's identity checks
included "long straight blade with a red edge", which is the shadow_blade, and three of the other four forms carried
variants of it: "same red blade edge", "same blade profile", "red blade edge kept as the constant identity mark". The
first character sheet would have established that NERO's identity is a blade he does not own, and the whole library
rests on weapons being swappable between forms and families. The checks now read person-true: the fracture web, the
pauldron spikes, the red near-side rim.

So a character sentence describes the person and nothing else. A weapon fact belongs in the weapon block, which is
where the family's construction, finish, colour and lock live and where it is rebuilt when the family changes. A
character sheet that needs to say what is in the hand says it as a family or says there is nothing in the hand; it
never says it as part of who the character is. The same rule covers the sentences that only make sense with a weapon
present: "the gold belongs to the armour and never to the weapon" and a canvas promising "the whole weapon including
its outermost point" are rules about an object that is not on a character sheet, and the person-only reading of the
identity paragraph and the lock exists for that case rather than a second copy of the text.

### The object count is a fragmentation test, not a construction test

Every count in the fit and the gate answers "how many objects are on this sheet", never "is this the right pair". A
tool that answers a question is not the same as the question being answered, and on a multi-object family the
difference is the whole weapon: twin_fangs draw 1 was two blades pointing the same way with one shared head where the
two should meet, and a sheet drawn like that can satisfy a count and still be the wrong object. So the count refuses
fragmentation and certifies nothing about the construction. What judges a pair is the read against the block, the same
way the read judges every other feature: the two heads, the direction each blade points, the shadow, the meeting point.
A multi-object family whose read has not been done has not been judged, however clean its components.

The counts and the read go in the record separately, never one standing in for the other: the numbers judge the ink
and the read judges the construction, and a record that says only "two objects, 99.4 percent" has said nothing about
whether the pair is the weapon.

**Clipped outranks every count.** A component that reaches the first or last row of the raw means the frame cut the
object rather than the object ending, so it is a failed draw whatever the components measure: there is no count of
what is on the sheet that can stand in for the part that is not on it. twin_fangs draw 2 shows the order. Its second
component is 2,144 px, 0.47 percent of the ink, which the object floor refuses as a fused pair, and its own component
also reaches the last row of a 1600 px raw, which is the harder verdict: the sheet could not have been placed even if
the pair had been perfect. This holds for every family and not only for pairs.

### A handback that deletes a check leaves the constant behind

The lane handed prep back on 2026-12-09 with `MIN_OBJECT_SHARE` and the check that used it both deleted. The merge
restored the constant and not the check, so the floor sat there defined and unused, and the next fit passed a fused
pair at 99.4 percent of the ink. A constant with no check reads as a rule still in force, which is worse than a
deleted file, because a deleted file is obviously missing. When a rule arrives as a constant, the test of whether it is
in force is a search for its name, not a read of the line that declares it.

## An edge that carries a feature and a statement about its smoothness: void_spear's sentence

The soul_reaper defect of 2026-12-09 was a sentence that gave one edge two jobs, "whose outer edge runs unbroken from
socket to tip, and along that edge ... five teeth", and the drawing resolved it by moving the teeth to the other edge.
void_spear had already solved the same problem in one sentence, and it is the form to copy:

> edges mostly smooth with a few small nicks on the upper left edge, uneven in size and spacing, never a regular saw
> edge and never a repeating notch

It does four things at once, and each one is load-bearing. It names **both** edges rather than one. It says which edge
carries the feature, "the upper left edge", in the weapon's own terms. It states the irregularity as a property of the
feature, "uneven in size and spacing". And it forbids the failure by name, "never a regular saw edge and never a
repeating notch", so the drawing cannot satisfy the smoothness clause by relocating the feature.

The test for the next library: read every edge sentence and ask whether a drawing could satisfy one clause by breaking
another. If it could, the sentence names one edge where it should name both.

## A rule that names its own exemptions and prints them every run cannot quietly grow a third one

The same idea arrived twice in one afternoon from two different problems, so it is written once here.

This morning the handedness verdict dropped UNTESTABLE out of the expression that decides pass or fail, so a check
that could not run counted as no defect and a mirrored master printed PASS. The fix was not a new check: it was to
make the silence an outcome with a name in the same line as the pass and the fail.

This evening the master-prompt read-back refuses a prompt whose rendering clauses name a figure, a hand, an arm or a
portrait. It has exactly two exemptions, the weapon's own description and the "Never:" prohibition lists, and it
prints the exempt body words it found every run ("war_claws: arm, forearm, hand, hands"). Nobody has to remember
them and nobody can add a third without it appearing in the output.

The pattern: a rule with a silent exception is a rule that will acquire exceptions nobody chose. Name the exemptions
where the rule lives, and print them where the rule runs.

## The margin floor is a property of the prepped frame, not the raw

`NERO/tools/prep_master.py` re-pads every drawing: it keys the white ground to alpha, recentres the subject
horizontally on its alpha columns, pastes it bottom-anchored at `968 - body_bottom` into a 1024x1024 transparent
canvas, then scales down in 1.5% steps until every side has at least `MARGIN = 24` px of clear canvas. So the
delivered margins are produced by the prep step, and the raw only has to contain the whole weapon.

That splits the two things the gate's margin check has been reporting as one:

- **tight** - the subject ends a few pixels inside the raw's edge with no ink on row 0 or the last row. The whole
  weapon is in the picture, so prep can pad it and there is no defect. Draw 5: 4 px top, 8 px bottom, subject box
  1587 px, nothing cut.
- **clipped** - ink sits on row 0 or the last row of the raw, so part of the weapon is outside the picture and no
  amount of padding brings it back. Draws 1 to 4: 0 px at the top with ink on row 0.

A margin requirement measured on the raw therefore fails sheets that would deliver correctly, and it passes a raw
that is clipped as long as the clip happens to leave a column of white somewhere else. It belongs on the prepped
frame.

The gate now carries the split, so a reader does not have to hold it: a frame whose ink reaches an edge fails as
**CLIPPED, not tight**, names the edge, and says that padding cannot restore pixels that were never drawn and no fit
will settle it; a frame with a margin between 1 and 7 px fails as **TIGHT on the prepped frame** and says the fit is
what settles it. Verified on the two real cases: draw 2's raw fails as CLIPPED on the top edge with margins
485/485/0/37, draw 5's raw fails as TIGHT on 4 px at the top with margins 229/222/4/8, and the delivered
`master_doom_axe.png` passes with 26/24/24/24.

Run on draw 5, `prep_master` pads and fits: prepped margins left 245, right 331, top 350, bottom 55, all above the
24 px floor. It gets there by scaling down from the 804 px body-height convention to a body height of **503 px**,
63% of the convention, because the weapon alone is tall and narrow against a square canvas. So the floor holds, and
the cost is body height: a weapon-alone master comes out at 503 px of body height unless the canvas or the
convention changes. That cost is foundation's call, not this lane's.

## The subject is a connected object, so the box is taken from its own component

The margin-floor rule above splits tight from clipped, and both of them need a subject to measure. On
2026-12-09 that subject was still "every pixel that passes the ink rule", and the twinblade's wide draw broke it:
one pixel at x = 0, y = 951, smallest channel 243, invisible to the eye, sat on the left border of a sheet whose
weapon starts at x = 30. The fit read the border pixel as the subject's corner, called a clean drawing CLIPPED, and
refused it. Narrowing the ramp would have moved the threshold that the gate also measures with, which is the same
fault one number further along.

The fix was the definition of the subject, not the threshold. `prep_weapon_master.py` now labels the ink mask, takes
the largest connected component as the weapon, and measures the box, the clipping and the raw margin on that
component alone. Clipped means **that component reaches an edge**. Tight means its box is inside but comes within
`MARGIN` of an edge, and it is reported and fitted rather than refused, because the fit builds a fresh canvas with
its own floor. Everything else on the sheet is debris: counted, printed, and left for the cleaning step, never
measured as the weapon.

One guard comes with it, because "largest component" alone would fit a fragment and call it a weapon: if the largest
component holds less than 90 percent of the sheet's ink, the fit refuses and says the sheet is fragmented. On a
weapon-alone master the weapon is one connected object, so a sheet split into pieces has nothing to fit. That is the
chain-drawn-in-links failure the wide canvas was tested against before the draw, arriving from the other side: there
the gate caught it, here the fit refuses before the gate is reached.

Checked against the two delivered sheets before it was used on a third: soul_reaper's component box is 240-1385,
17-1586, identical to the box the old rule gave it, so its delivered fit is unchanged. doom_axe's component box is
233-1377 where the old rule gave 229-1377: the four columns were a 196 px speck, one of the eight the cleaning step
removed from that master. Re-running the fit today would give doom_axe a 752 x 1024 canvas instead of the delivered
754 x 1024. The delivered row stands as delivered, because the master is right and no rule says a four-pixel box
improvement reopens a delivered sheet; what the numbers say is that the old box was measuring debris.

Negative tests, so the guard is a refusal and not a sentence: a synthetic sheet of two equal blobs fails as
fragmented at 50.0 percent of ink; a synthetic blob touching column 0 fails as CLIPPED on column 0; and a synthetic
sheet with one noise pixel on column 0 and the object at x 200-699 preps clean to 1024 x 829 with 24 px margins,
which is the twinblade case in miniature.

## Four measures for a chain, and the one that agrees with you is not evidence

The twinblade is the only chained part in these eight families and the next library will not be, so the measures are
written down here with the reference's own numbers attached. Taken 2026-12-09 on
`NERO/reference/weapons/w_twinblade_chained_blades.jpg` (736x873):

- **Blade length** is the kama's own longest extent, the diameter of the crescent blade mass: **299 px** on the
  reference, whose two blade masses are its two largest components at 3,991 and 3,895 px.
- **Chain path** is the arc length of the chain's centreline between the two grip attachment points, link to link:
  **at least 3,290 px** on the reference, from a nearest-neighbour walk over 243 of its 601 link-sized components
  (mean pitch 13.6 px) that ended at an 87 px gap. It is a floor: at that pitch the 601 links are about 8,200 px,
  or 27 blade lengths.
- **Sag** is the centreline's greatest departure from the straight chord between those endpoints, as a fraction of
  the chord: **332 px against a 268 px chord, so 1.24**. The chain hangs in loops.
- **Chord** is the straight distance between the two attachment points: **268 px, 0.90 blade lengths**.

The chord is the one to be careful with, and it is the reason this section exists. On the delivered sheet the chord
between the grips was the same order as the reference's, so a chord measure called two very different chains
similar: the reference hangs at least 11 blade lengths of chain with a sag greater than its own chord, and the sheet
pulled under one blade length almost straight (path 277 px, sag 0.28 of its chord). The chord is a property of the
composition rather than of the chain: lay the pair side by side instead of one above the other and the same chain
gives a different chord. Path and sag are properties of the chain and they are the two that separated these sheets.

So the rule, in the form this file keeps collecting: **a measure that agrees with the number you already have is
not evidence.** Agreement can mean the measure is blind to the thing that differs, and a number that confirms an
impression is the one nobody re-checks. The chord agreed with the impression that the two chains were comparable,
and the path and the sag disagreed with it; the two that disagreed are the ones that survived contact with the
picture. The full measurement, including what is not settled (the reference's total chain length, and whether it is
one strand wound round the pair or two), is `NERO/manifests/twinblade_chain_proportion_2026-12-09.json`.

## Capture is host-dependent on meta.ai

A drawing comes back as a DOM image on either `scontent.xx.fbcdn.net` or `cdn.fbsbx.com`. The second host refuses
`fetch` and XHR from the page ("TypeError: Failed to fetch") and taints the canvas, so its bytes cannot be read out
at all. The fix is to re-send the same prompt on a fresh page load until the URL is on scontent, which captures
cleanly; it is not a screenshot. A screenshot is not the served bytes, and a host that taints the canvas means the
capture failed, not that the draw is bad.

## The doom_axe reference is a cropped sheet, and the aspect comparison is unanswerable from these two files

`NERO/reference/weapons/w_doom_axe.jpg` is not on a white ground: its border median is RGB (58,81,132), a dark
blue gradient. The gate's white-ground path refuses it by design ("no silhouette and no white ground"), and the
fallbacks are degenerate rather than merely imprecise - background distance from the border colour flags 63% of the
frame at a 25-level tolerance and runs to the left and right edges, and a per-row median background with a distance
threshold still touches the right and the bottom edge at every tolerance from 20 to 60 (at 60 the box is 689 by 1244
with margins 47, 0, 64, 0). So the reference's subject touches at least two of its own frame edges and does not
contain the whole weapon.

Two consequences worth keeping:

- **The family's own reference is a cropped sheet.** The 24 px margin requirement prep_master enforces is already
  stricter than the sheet the family was derived from. That is worth knowing before anyone writes another
  requirement against the reference as if it were a composed master.
- **The weapon aspect ratio cannot be compared between the reference and draw 5.** The reference's box is a lower
  bound, at best 0.59 and meaning "as much of the weapon as fits the crop". Draw 5's 0.724 is the only aspect number
  anyone needs, because a canvas should be built from the weapon that will go on it.

Draw 5's box, taken on the gate's own ink rule (`min channel < 245`): 1149 by 1588 px, aspect 0.724, and it
reproduces the gate's margins exactly (229 left, 222 right, 4 top, 8 bottom). A measure reproduces a known answer
before its new number is quoted; that is what makes the 0.724 trustworthy and the reference's 0.59 not a number.

The 804 body-height convention is a figure-composition height: it has no referent on a sheet with no figure, so the
503 px it produced on draw 5 was correct output from the wrong convention. The fix is the canvas for weapon-only
masters, not the raw and not the step size.

## The frame's ceiling is one number in one place, and the prompt states it as a line and a band

Whether a row cleared the paste ceiling was a lottery for a night of draws. HIT came back at 954, 969 and 954 px
of content against a 949 px ceiling and the whole row was refused, and the prompts that produced it said only
"with margin" and left the number to whoever read them.

The number is not new. The paste puts the soles on the baseline at y=968 and allows 20 px of plain white above the
content box, so 948 px of content is the ceiling, and it was already recorded in
`NERO/manifests/raw_boxes_void_spear_VICTORY.json` under `placement` ("content heights 942 to 949 px, the ceiling
the builder allows above the 968 px baseline inside its 20 px margin"). It now lives once, in `NERO/tools/limb_spec.py`
as `SOLE_Y`, `TOP_MARGIN_PX` and `CONTENT_CEILING_PX`, with that record named as its provenance, and
`build_anim_sheets` reads those names instead of keeping its own `BASELINE` and `MARGIN`. A prompt and a paste that
disagree about the same number is the same class of defect as two cameras in one prompt, and the remedy is one copy
rather than two copies that agree today.

**A figure height in px does not bind the model, and the measurement says so.** void_spear HIT was asked for a
900 px figure; its worst frame measures 972 px of content in 1024 terms, and inside that frame the figure itself was
drawn at about 747 px. The model fits the content to the frame and gives the figure whatever is left, so a smaller
figure number does not shrink the content, it only shrinks the figure. What the model can honour is a line and a
share: the highest point of the whole content, weapon included, at least 20 px below the top edge of the 1024 canvas,
the soles at y=968, and a clear band of plain white about one twentieth of the canvas height, 51 px, running the full
width above the content and again below the soles. The px number stays and wins where the two disagree, because px is
what the paste measures.

So the figure height a prompt asks for is computed per row rather than fixed: `figure_height_px` lowers the standing
900 by whatever the row's own numbers put above the crown. On the 104 rows it comes to 900 everywhere, because the
worst row puts 28 px above the crown and 22 rows put anything above it at all. That is the honest result: the row's
own geometry does not put the content over the ceiling, the drawing does, and the ceiling line is the instruction
that binds it.

The rule is enforced on both sides, and a refusal that cannot fire is not an enforcement:

- `limb_spec.assert_fits` refuses to write a row whose figure plus its weapon above the crown plus the top margin
  cannot fit above the soles, with the numbers in the error.
- `build_anim_sheets.assert_content_fits` refuses to paste a drawn frame that measures over the ceiling and says by
  how much: "frame 2 measures 972 px of content at scale 0.812 and the ceiling is 948 px, 24 px over ... redraw the
  frame, do not paste it". Before this, the paste clamped the top into the margin and let the content hang below the
  ground line, which is how six delivered cells came to sit at 949 to 964 px with their tops pinned at row 21.

The bill this produced on the delivered library is recorded rather than remembered:
`NERO/manifests/content_ceiling_2026-12-10.json` carries every cell's box, its height, its verdict and the
instrument that measured it, so a disagreement is settled by rerunning the measurement rather than by quoting a
message. On the 44 delivered v01 sheets, 272 cells, four are over (void_spear FALL cells 2 and 3 at 964 and 960,
JUMP cell 1 at 955, HIT cell 3 at 950) and three sit at the line at 948 and 949. The instrument reads about a pixel
tighter than the raw records, so a 949 is at the line rather than over it and is not in the bill.

What it does not do: it bounds the content box, not the composition. A frame inside the ceiling can still be badly
composed, and the finding that a margin is a number while a pose is a shape still stands ("A stated margin buys
clearance from the floor, and does not compose"). The ceiling is the floor under the paste, and nothing more.

## A tier is a tier of the same weapon, and the identity set is how that is checked

The brief used to open with *tiers change materials and finish, never construction*. It was false against the
document it opened: every family's own tier line changes a part somewhere (War Claws three blades to four and then
a thumb blade, Twin Fangs hooked tips, Shadow Blade a longer crossguard with a ward spike, War Hammer a spiked
reverse, Twinblade reinforced grip collars, Doom Axe a reinforced cheek, Soul Reaper a reinforced socket, Void Spear
a void slit in the head). A rule the document breaks in every family judges nothing, and nothing enforced it: there
is no tier prompt builder, no gate that compares a tier sprite to its master, and no record that ever held a verdict
on one. All 24 tier sprites entered the tree in a single commit on 2026-12-08, a day before the masters and
`weapon_model.py`, so they were drawn from the family name and the materials ladder before the construction
authority existed.

The rule that replaced it lives in the brief, `component_breakdown_weapons.md`, section *Tiers: what is constant,
and what a tier may change*, because it is a brief rule and there is one copy of it. This file keeps only the method
that follows from it:

- **The identity set is constant and it is a checklist.** `weapon_model.identity_parts(family)` is the list, read
  off the same `finish` sentence, and a tier sprite is accepted part by part against it. A part the sprite drops or
  replaces is a defect whatever the tier line says.
- **A tier delta is bounded and named.** A tier may change a part only where its own tier line names that part.
- **The master is the reference.** A tier is drawn from the family's master with its delta applied, never from the
  family name plus the ladder.
- **The verdict is recorded with its scale.** `manifests/tier_identity_2026-12-10.json` holds the 2026-12-10 verdict
  on all 24 sprites: six families fail, two partly carry their identity, none passes. The record states the scale
  each verdict was taken at, because a contact-sheet read settles whether a raven is there and cannot settle a rim
  on a window. A 1:1 pass per sprite is owed before any redraw is ordered.
- **`status: delivered` means a file is there, not that it is the right weapon.** The weapon manifest now carries
  the identity verdict beside the status so the two can never again be read as the same statement.

The record names the model's parts by prefix rather than copying them, and the build fails if a prefix stops
resolving to exactly one part. A judgement attached to a part that moved is a judgement about nothing.

## Two statistics of the same centre are not two measurements until they agree

void_spear's grip was first declared at x=197.0, on "the shaft's own centre line", measured as the midpoint of the
median left edge and the median right edge over 121 rows. Re-measured as the median of the per-row run centres, the same
121 rows say 199.0, and the bare shaft, the blade and the whole weapon all say 198.5. Both statistics are defensible and
they disagree by 2 px, because the vine pulls the right edge out on some rows and the two statistics weight those rows
differently.

The lesson is not that one statistic is right. It is that a number that will become the pivot of a whole row has to be
reported with the disagreement visible: the windows, the statistic each one used, and the spread. Three windows agreeing
on 198.5 is evidence; a single statistic is a choice wearing a measurement's clothes. The uncertainty belongs beside the
number too: here +-1.5 px, because the ornament that makes the statistics disagree also sets the limit of what the
drawing can resolve.

## A measure anchored to the page stops measuring the part when the part turns

`haft_thickness` places its stations in a fixed vertical span below the grip. That is invisible on a family whose poses
are all near vertical and wrong on the first family that is not: on one rigid sprite, measured rigid to 0.77 px across
80 frames, the same measure read the haft at 0.53x to 1.95x of the master's width, purely as a function of the pose.
A measure of a part must be anchored to the part's own frame - its declared angle, its own axis - and never to the
page. The blade-length measure already had this fix; the haft measure has not had it yet, and it is recorded rather than
patched.

## A length in pixels is only a length of the drawing if it is in the drawing's own units

The grip window was 36 px. On the sprite at 1:1 that is 36 px of weapon; on a row composed at 1.415:1 it is 25.4 px of
weapon. The instrument asked "how wide is the grip" and answered "how wide is whatever 36 px of this image covers", and
on this family 36 px of row walked out of the shaft and into the winged collar. The number then moved with the pose, and
nothing was wrong with the drawing. Measured: the sprite's window runs 24.0 px at station 8, 34.0 at 12, 42.1 at 20 and
52.0 at 24, so the two windows take their medians over different structures; where the windows do correspond, the row and
the sprite agree to about one percent at the scale ratio.

Every span, window, band, offset or tolerance that is a fixed number of pixels is a different physical thing on every row
that has a different scale, and this library already has rows at 1:1, 1.415:1 and 1.25:1 (the showcase sprites). The rule:
a pixel length that describes the drawing is declared in master pixels and multiplied by the row's scale at the point of
use; a pixel length that describes the frame (the declared edge, a cell margin) stays in row pixels because the frame is
what it describes.

**Swept, 2026-12-10 05:02, for constants that are pixel lengths of a drawing rather than of a frame:**

| where | constant | what it is | verdict |
| --- | --- | --- | --- |
| `weapon_gate` | `GRIP_SPAN_PX` 36, `GRIP_STEP_PX` 4 | the grip window along the declared angle | **wrong units**, this is the fault above; span must be master px x scale |
| `head_box` | `grip_profile`/`grip_profile_alpha` `hi=160`, `step=4`, `half=80` | defaults for the same window | same fault, defaults only |
| `head_box` | `HAFT_HALF_MAX` 16 | a haft half-width threshold | **wrong units**: a real haft at 1.415:1 has a 19 px half-width and this would reject it |
| `head_box` | `HAFT_MIN_PX` 150 | minimum pixel count for a haft | **wrong units, and squared**: an area threshold scales as scale^2 |
| `haft_probe` | `THIN_HALF` 12, `MIN_SPAN` 120 | erosion half-thickness and minimum haft length | **wrong units**, same class |
| `finish_gate` | `MIN_MASK_PX` 200 | minimum mask area for "is a weapon" | **wrong units, squared** |
| `derive_held_row` | `HEAD_X_TRAVEL_PX` 6.0 | allowed head travel between frames | frame-relative, but applied to a row whose scale varies; check before reuse |
| `band_motion` | `MAX_ALIGN_PX` 160 | alignment allowance on the character sheets | character cell is fixed at 1536, so it is a frame length and is fine |
| `limb_spec` | `GAUNTLET_PX` 45, `HILT_GAUNTLET_PX` 15, `EDGE_PX` 40, `TOP_MARGIN_PX` 20 | character and cell geometry | frame lengths on a fixed cell, fine as they are |

Nothing in that table has been changed except the grip window, which is now measured by `haft_measure.py` with the span
passed in master pixels.

## A number that is right because two errors cancelled is not a number that is right

The trail was first reported at an eighth of the row rather than a quarter of the build: the reduced factor was drawn
inside a half-cell canvas, so the construction measured was not the construction that ships. Separately, the working set
was carried forward at the 1024 trail size instead of the 512 one, which understated the trail by four times. The two
mistakes ran in opposite directions and very nearly produced the correct total.

Neither could be caught by looking at the total, because the total looked right. It surfaced only when both figures were
re-derived from the tree instead of being trusted from the earlier message, and it was caught by the person who set the
shipping resolution noticing that the resolution of the proof and the resolution of the number were not the same.

Two rules follow, and they are the same rule twice. A measure states the build it was taken on, and a proof states the
resolution it covers, because a proof at 256 effective pixels says nothing about a number at 128. And a total is
re-derived from its parts when any part changes, rather than adjusted by the difference, because an adjustment keeps the
old error in place and a re-derivation does not.

## A rebuild adds to a row's history; it never replaces it

A generated row carries provenance, and some of that provenance cannot be produced again: which sheet it replaced, what
the cell used to be, which paths were checked against the tree and at which commit, and why each earlier rebuild
happened. A re-run of the composer writes a fresh sidecar and knows none of it.

So a rebuild merges. The old sidecar's history and its claims are carried into the new one, and the reason for the
rebuild is added as an entry rather than overwriting the record of the last one. A sidecar that only describes the
current build is a sidecar that has lost the evidence of every build before it, and the current build is the one thing
anyone can reproduce.

## A rebuild re-derives the cell from the rebuilt geometry; it does not reuse the previous one

A row's cell is sized to that row's ink plus the declared edge. When a rebuild moves the geometry - a changed angle
track, a different reach, a re-placed grip - the ink moves and the cell must be re-derived, because the previous cell was
sized for the previous ink. Reusing it produces a row whose tip is cut off by the cell edge while every measure of the
weapon's shape still passes, which is what happened to shadow_blade's IDLE row: the geometry moved 184 px down, the cell
stayed 1600, the tip sat 62 px below the bottom edge in all six frames, and the weapon gate reported 0 fails.

The check that catches it is not a measure of the weapon at all. `NERO/tools/cell_containment.py` asks two questions per
frame - does any ink touch a cell edge, and does every declared tip lie inside the cell - and it takes a second per row.
A row can pass every measure of the weapon's shape and still be clipped, and a gate that is never asked about the cell
cannot answer for it.

One further fact from fixing it, worth recording so it is not re-learned: growing the cell does NOT fix this class on
its own. The composer places the row from `ground_y = cell - 56`, so a larger cell moves the row down with it and the
tip's overhang stays constant at 62 px. The cell has to be sized from the ink the composition actually produces, or the
baseline has to move; inflating the canvas alone moves the problem rather than solving it.

## The carry is a property of the drawing, not of the family

Three of the four composed families are drawn with the weapon head up, so the row turns the sprite about the declared
grip with a 180 degree carry and reads correctly. shadow_blade's t3 sprite is drawn blade DOWN. Composing it with the
family's inherited carry of 180 flips every one of its thirteen rows end for end, and the result does not look like a
carry error: it looks like a pivot that is in the wrong place, so the first instinct is to move the grip point, which
moves a correct point to compensate for a wrong constant.

The carry is therefore read off the sprite, not inherited from the family, and it is declared per family beside the grip
point rather than being a default in the composer. shadow_blade's declaration records carry 0 with the reason, so the
next reader can check the reason instead of the number.

## A file named like the master is not evidence that it is the master

shadow_blade's rows were built from `t3/weapon_shadow_blade_t3_sprite_v09.png`. The family directory also holds
`master_shadow_blade.png`, which is named like a master, sits where a master sits, and is a different drawing at a
different size (343x1024). It was never the sprite any row came from. A record that points a reader at it would have sent
them to measure the wrong drawing and then wonder why the numbers did not reconcile.

So a sidecar's sprite reference carries a repository-relative path and a sha256, and the check that a row came from the
file it names is a hash comparison rather than a name comparison. Audited across the tree on Dec 10: doom_axe,
soul_reaper and void_spear each name `master_<family>.png` on all thirteen rows and every hash matches; shadow_blade is
the only family where the named sprite is not the file named `master_<family>.png`, and it is the only family whose
composer needed a per-family carry. The same audit found one older shadow_blade sidecar, superseded and generated by the
previous composer, whose sprite reference is a bare filename with no path, so the file it names cannot be resolved from
the record alone. A reference that does not say where the thing lives is the same defect in a smaller form.

## A memory number names its build

At the 512 shipping build one character frame is 512 x 512 x 4 bytes, so eighty frames is 83.9 MB and eighty-six is
90.2 MB. At the 1024 build, eighty-six frames is 90.2 megapixels. Those two 90.2s are the same number by arithmetic
accident - 1024 squared times one equals 512 squared times four - so a figure quoted without its build beside it is not
a measurement, it is a coincidence waiting to be read as agreement.

Every memory figure in these documents therefore carries its build in the same sentence, and a figure that cannot be
stated in one sentence with its build attached does not go into a message at all.

## A gate answers the questions it was built to ask, and no others

Every measure in the weapon gate asks about the shape of the weapon: its length, its width, its overlap with the master,
the drift of its haft. A twin_fangs row was composed with both daggers turning together about one declared grip, which is
two blades on one rigid handle, and the family's own contract says one dagger in each hand with both hands and both blades
moving independently. Every measure passed. Containment passed. The gate was green on a row that was wrong in the only
way that mattered, because none of its measures asked which hand was holding the weapon.

So a green gate is evidence about the questions that were asked and nothing more. When a row is wrong in a way no measure
covers, the answer is a new measure or a new shape for the row, never a lower voice in the report: the row that is wrong
and green is the one that ships.

## A sweep names what it searched and prints what it found

A measure is only as good as the input it found, and every sweep begins with a glob. A glob is a claim about a directory
layout, and a wrong claim does not make the sweep fail: it makes the sweep measure something else and print a number in
the same typeface as a measurement. So the rule is two lines, and it holds for every sweep in this tree, not only the
gate.

  Name every layout a path can take, rather than the one layout the first family happened to use.
  Print the count the sweep found next to the count it expected, so a short sweep reads as short.

The weapon gate broke the first line. Its row lookup globbed `weapons/<family>/*/rows`, which matches a tier directory
and nothing else: shadow_blade, with its rows in `t3/rows`, was found, while void_spear, soul_reaper and doom_axe, with
their rows in `weapons/<family>/rows`, were not, so for three of the four families the gate fell through to the draw
lane's 1024 anim sheet and reported on that instead. Measured on IDLE, the same gate otherwise: void_spear FAIL on
`anim_void_spear_IDLE_6x1024_v01.png` and PASS on `row_IDLE.png`; soul_reaper and doom_axe the same.

A frame-lane sweep broke the second line. It counted 39 rows where the tree holds 52, because the glob that found
shadow_blade's rows did not recurse and the three flat families were silently absent from the total. 39 of 39 identical
was about to be reported as a clean result.

Neither defect raised anything until the counts were printed next to each other. That is the argument for the second
line: a sweep that under-reports is worse than no sweep, because it looks finished.
