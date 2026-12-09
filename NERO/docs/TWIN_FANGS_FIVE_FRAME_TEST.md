# Twin Fangs five-frame test: the plan, ready to run

Main's milestone of 2026-12-09: five frames of one weapon family, with the placed sheet as the character reference,
judged on whether they are the same person five times. That is the question that decides whether 744 frames are
possible on this route. This file is the plan written out so it can run the moment the image budget allows, and it
costs nothing to read.

Status: not started. Main's order of 2026-12-09 19:35 is that the rig lane gets first claim on the fresh budget at
00:03 for three test calls, so this waits for his word.

## What is being tested, and what is not

Tested: whether five independent sends, each with the same placed character sheet attached, return five drawings of
one character, so a row can be produced frame by frame rather than as one sheet.

Not tested: whether a row animates, whether the poses are right, whether the weapon reads correctly at gameplay size,
and whether a prepped frame is possible. Those come after, and none of them is a reason to spend a call here.

## Which row, and why

`twin_fangs` `ATTACK_1`, frames 1 to 5 of 6.

- The prompts exist and are current. `NERO/prompts/frames/twin_fangs/ATTACK_1_f01.txt` to `f05.txt`, 10,043 to 10,076
  characters each. The stamps in those files are the limb spec `a3dff2f9d7ac` and the weapon block `575dd51f0c0e`, and
  at `445bb497` both are what `limb_spec.fingerprint("twin_fangs")` and `build_family_prompts.weapon_stamp("twin_fangs")`
  return now, so nothing has to be rebuilt before the draw. `build_family_prompts.open_conflict("twin_fangs")` is None.
- It is the widest pose range in a row that is not airborne: anticipation, wind-up, contact, follow-through and the
  first recovery, five different stances rather than five variations on a guard. If the character survives that spread,
  it survives a row.
- The weapon is in both hands through the whole row, so the same five frames also answer whether the grip holds when
  the hands move.
- `f06` is left out. It is the recovery back to the guard and it duplicates `f01`'s stance, so it adds a call without
  adding a question.

## The character reference

The placed side sheet, `NERO/raws/forms/base_side/paste_e32e10b6/01_raw.png` (draw 2, placed 2026-12-09).

Not the front sheet. The frame prompts ask for "strict 2D side view, character facing RIGHT", and the side sheet is the
profile facing right; the front sheet is the wrong view and would be a second, competing composition instruction. The
front sheet is the character master for judging frames, which is a different job from being the reference a frame is
drawn from.

## Two images in one send: verified

The composer takes two images in one send and the model uses them as distinct references. Tested once on 2026-12-09 at
page `https://www.meta.ai/prompt/c8c98086-ebb2-4242-9fb2-7438ace01f70`: image 1 the placed side sheet, image 2 a
twin_fangs IDLE frame, prompt naming one as character and the other as pose. The result put the sheet's character in
the frame's exact crouched lunge, with the frame's weapons, and the model's own follow-up offered to "remove the spikes
from the leg armor to match the first reference". Raw kept at `/downloads/pf/twoimg.webp`, sha256 `4f05c6a6...`, not
committed because it is a route test.

That makes the reference scheme below possible.

## The five sends

- `f01`: prompt only, plus the side sheet as the character reference. One image attached.
- `f02` to `f05`: the prompt, plus the side sheet as the character reference and `f01` as the row anchor. Two images
  attached.

The second configuration follows the method already recorded in `DRAW_LOG.md` for rows: frame 1 is drawn prompt-only and
every frame after it attaches the row's frame 1, because the reference test of 2026-12-09 showed an attached frame
carried the legs, boots, cloth and rim that an unattached send lost. Here the sheet rides along with it, which the
two-image result above makes safe.

If `f01` itself comes back as a different person, stop and run the fallback instead of spending the other four: sheet
only, no row anchor, on all five. That measures pure sheet-conditioned consistency, which is the harsher test.

## Procedure per frame, as verified on this route today

1. Fresh page load before every send. One send per page session.
2. Wait for the composer: `document.querySelectorAll('[contenteditable="true"]').length > 0`. It does not exist about two
   seconds after the page loads.
3. Flatten the prompt with `" ".join(text.split())`. A paste containing a newline submits at the newline.
4. Paste through a `DataTransfer` and a `ClipboardEvent('paste')`, then read `innerText` back. With attachments present
   the composer's `innerText` begins with a space, a newline and a space, so strip leading whitespace before comparing;
   the text itself must match end to end.
5. Attach through the composer's Add attachment button, which opens the "Add media and files" dialog, and
   `tools cloud_browser upload-file` on the button "Click to browse, or drag & drop here". The hidden file input takes
   several files; two sequential uploads leave two attachments.
6. Send through the Send button, read fresh from the page.
7. Wait for a real image element: `[...document.images].filter(i => /fbcdn/.test(i.currentSrc||i.src) && i.naturalWidth >= 600)`.
   The URL switching to `/prompt/<uuid>` proves nothing and the page keeps saying "Thinking". About 70 seconds on the
   two-image send.
8. Capture the original whose path contains `t39.105495-1`, never the `t0.71334-21` in-thread render. Read it out in
   150,000-character chunks, decode on the workspace side, and keep the webp beside a png.

One number is unverified: every prompt drawn so far on this route has been at or under 9,780 characters, and these are
about 10,050. The read-back check is what catches a truncated paste, so it must be run before the send, not after.

## How the five are judged

Per frame, with instruments that already exist:

- `character_drift.py --frame twin_fangs:<raw>`: head width against 0.134, head height against 0.175, leg length
  against 0.578, inside the block's 12 percent. The waist row is not quoted; it is known not to be the thing it claims
  to be on these figures.
- `head_box.py`: the head box in pixels against figure height, so a head that grows or shrinks across the five is a
  number rather than an impression.
- Identity tokens, counted per frame: gold fracture web present (warm pixels above zero), violet hair underlayer,
  collar lining red on one side and violet on the other, no bare skin, both hands on a grip, one weapon and no second
  one, no ground line, no baked rim on the outer edge beyond the two rim colours.
- Rim consistency: the leftmost and rightmost ink edge colours of the figure, as row counts. All five must agree with
  each other. This is the measure that caught the mirrored rim between front draws 1 and 3.

Across the five: the spread of head width, head height and leg length is the answer to "the same person five times".
Five frames inside 12 percent of the block but with a head that varies 30 percent between frames is not the same person
five times, even though every frame passes alone.

The last call is not a number. Main takes the five to the user as a strip and his eye decides, because the question he
asked was whether it reads as one character.

## What each outcome means

- All five hold: the route can produce a row frame by frame, and 744 frames is a budget question, not a feasibility
  question. Next step is a full row of six, then a row that loops.
- Identity holds and the weapon drifts: a weapon lock question, not a character question, and it is answered in the
  block rather than by more draws.
- Identity drifts: the route cannot do rows by independent sends, and the answer is a single sheet per row (a strip
  drawn in one send) or the cut-out rig, which is Main's call.

## Cost

Five sends, about two minutes each including capture and decode, so roughly fifteen minutes of wall clock and five
generations. Nothing is committed as production art from this test; the raws go under `NERO/raws/twin_fangs/ATTACK_1/`
only if Main asks for them to be kept, and the read goes into `MASTER_READS.md` either way.
