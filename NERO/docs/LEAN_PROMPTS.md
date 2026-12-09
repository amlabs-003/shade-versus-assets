# Lean prompts

An experiment ordered by main on 2026-12-09, after soul_reaper closed at c6704d9d: twelve draws, a prompt that
grew to 11762 characters, and every fix displacing another feature. The next weapon is written at about half
that length, with only the features that identify it, structural anchors only, and secondary placement left
free. If a lean prompt converges in one or two draws where the long one took twelve, the lean becomes the
standard for the remaining weapons.

Generator: `NERO/tools/lean_prompt.py`. It writes beside the standard prompts, into
`NERO/prompts/weapon_showcase_lean/`, so nothing with existing lineage changes underneath it. The standard
pipeline still writes what it wrote.

## Numbers, measured before any draw

| prompt | characters | vague-size words |
| --- | --- | --- |
| soul_reaper showcase at 3d2e54fe (the one that took twelve draws) | 11762 | 23 |
| void_spear showcase, standard generator | 8123 | 16 |
| **void_spear showcase, lean** | **2643** | **7** |

2643 characters is 22 percent of the soul_reaper prompt, so the lean version is well under the half main
asked for. The vague-size count is 7, from long 3, thin 2, short 1, few 1, and each of those is doing
structural work in its sentence rather than standing as a size the model has to guess.

Main's test, in its own words: if the vague count is near zero and the draw still fails, the problem is
somewhere other than the adjectives. At 7 this is near zero but not zero, and the seven are named in the
report that carries this file so they can be looked at one by one.

## What was cut, and what each cut was

- **The weapon stated three times.** The long prompts describe the weapon in the body, again inside WEAPON
  IDENTITY LOCK, and a third time as an identity line. All three said the same thing in the same words. The
  lean version says it once.
- **The character stated twice.** Same duplication, same cut. The lean version keeps the clauses that are
  visible in a showcase pose: bare head, hair, pauldrons, black plate with gold fracture lines, gauntlets,
  collar linings, torn skirt, rim light.
- **Framing stated twice.** The long prompt has a Framing paragraph and a Canvas paragraph saying the same
  thing about edges and margin. The lean version states it once, in the first paragraph.
- **The build ratios.** Body height, head width, waist span and leg length are a frame-stage gate, not
  something the weapon's identity depends on. Left out deliberately: if the lean draw converges, they go back
  in and the draw is repeated to see whether they break it.
- **The tier sentence and the reach/mass line.** Reach and mass are for the frame stage, and tier 1 changes
  material only, which the reference already fixes.

## What was deliberately left free

- **Where the lotus blooms sit on the vine.** The standard prompt says "five purple lotus-like blooms, three
  near the top, one in the middle and one low". The reference shows five blooms spread down the vine, and the
  standard sentence is a placement. The lean prompt says "purple lotus-like blooms" and states in the prompt
  itself that where they sit is left free. The count is dropped rather than stated without a station, which is
  the rule in `MASTER_METHOD.md`: a count that cannot fit is a count that will be dropped. If the lean draw
  converges, the count goes back in with the vine as its anchor.
- **Bloom count, collar curl count, nick count.** All secondary. The nicks keep their structure ("uneven size
  and spacing, never a repeating notch") because that sentence is what stops a regular saw edge, which is the
  failure class this project has already paid for twice.

## Checked against the reference, not carried over from the block

`NERO/reference/weapons/w_void_spear.jpg`, 736x1308, read at 1:1 with a 50 px grid. The blade is a long
narrow closed spire, pale lavender-pink, roughly a quarter of the spear's height, with a long diamond window
down its centre carrying glowing pink-red lightning-crack lines and two short flares where it meets the
collar. Two ravens sit on the collar facing inward with their wings raised. The collar is dark violet
openwork filigree with a glowing pink-red core and curled ends at its lower sides. The haft is thin, straight,
mauve, wrapped the whole way down in a thorned vine with purple lotus blooms, and a violet-pink flame coil runs
on its lower half. Every feature in the lean prompt is one of those.

The reference sheet is itself clipped at the top: the blade's tip runs off the top edge of the image. That is
a fact about the reference, not about the draw, and it is why the blade's own length is stated as a fraction
of the spear's height rather than in pixels.

## Result of the comparison, 2026-12-09

Both prompts were drawn from c98e576b, one each, same weapon, same reference.

- **Features: a tie.** Lean produced the same eight identifying features in one draw as standard did. So the
  2643-character prompt carried as much content as the 8123-character one, and the reading that soul_reaper's
  twelve draws were caused by prompt length is wrong.
- **Framing: both failed, differently.** Lean put the blade tip 3 px from the top edge; standard clipped the
  tip and a foot. Both prompts said "clear margin" and neither said how much, so the phrase bought nothing.
  The lean prompt now states 40 px on every side, the gate's own floor, and names the blade tip as the highest
  point and the soles as the lowest.
- **One sentence mattered, and it was a negative.** The lean prompt cut "no green screen and no dark backdrop,
  because green turns the black plate black-on-black and a dark key eats the shadowed face and the torso",
  reading it as a restatement of white background. The draw came back reaching for a keying green. It was the
  only sentence stopping that, and it is now back in the lean prompt verbatim.

So the conclusion is not that a lean prompt works and not that it fails. It is that length was never the
variable: which sentences the prompt carries is. Cut repetition, never cut prevention, and see
`MASTER_METHOD.md` for the two negative cases side by side.

The lean prompt is now 3148 characters and 7 vague-size words, up from 2643 and unchanged in vague words,
because both sentences added were prevention and a margin rather than adjectives.

## Status

The two lean prompts now carry the frame ceiling as a number as well as a shape: at least 20 px of plain white below
the top edge of the 1024 canvas, the soles at y=968, and a band about one twentieth of the canvas height above the
content and again below the soles. They said "clear margin on all four sides" with no number behind it, which is the
sentence the frame prompts stopped using on 2026-12-10; the generator was the thing that had to change, because
editing a generated prompt by hand is how a rebuild loses the edit.

The first lean draw and the standard draw are read above. The current lean prompt, with the green clause and
the margin restored, has not been drawn yet. The outcome goes
in `MASTER_READS.md` beside the commit the draw comes from, and the question it answers is whether a 2643
character prompt converges in one or two draws where a 11762 character prompt took twelve.
