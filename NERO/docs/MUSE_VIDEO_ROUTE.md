# Muse video route: how the motion clips were made, and what they cost

Written on 2026-12-10 by the lane that made the two rejected passes, for whoever picks this up next.
The motion spec itself is `MOTION_CLIP_PROMPTS.md` in this folder. This file is the route: the thread, the
steps, the byte pull, the references, the timings, and the failures.

## Read this before rendering anything

- **Nothing renders until the free weekly allowance resets on 2026-12-16 at 22:41 EET.** At close it stood
  at 98 per cent used. Additional tokens were untouched at 15 per cent used, 852M left. Those are his, and
  not one is spent without his word.
- **Both passes made on 2026-12-10 were rejected** at 02:26: "ولا واحده فيهم صح", neither one of them is
  right. The motion spec is now the reference clip he sent, not the 02:13 ask.
- **The fan whirl is withdrawn**, at 02:35: "لا هي دي بس الحركه", no, it is only this motion. It is not
  deferred. See the section at the end.

## The thread

- `https://muse.ai/thread/efda4daa-95cd-4232-a3d7-d6f5b0bdfb6c`, page title "Chat — Muse". The approved
  v3 clip, `nero-twinblade-swing-v3-5s.mp4`, was made there, and both rejected passes were made in the
  same thread. That continuity is what carried the character sheet, the twinblade and the grey background
  without a new attachment.
- Token balance lives in a side chat reached by clicking "Check Muse token balance" in the left rail:
  `https://muse.ai/thread/a8ae687f-dc29-4c9c-9bf4-915e789792a0`. It answers in one line, free weekly
  percentage used and additional tokens used and remaining.
- Muse reports its own frame checks in the assistant message that carries the clip, and it names the
  defects it knows about: armour missing, blades reading as axes, chain leaving the frame, and the token
  cost of that render. Read that message before judging the clip. It is faster than finding the same
  faults in the frames, and it is usually right.

## Making one clip: the steps that worked

1. Acquire the browser lease directly on the thread URL, so the page opens with the thread already
   mounted. `config-h` was the signed-in config every time.
2. Wait for the composer. It is a plain `<textarea>` at the bottom of the thread. **Do not fill in the
   first second after load**: a fill that lands before the app finishes mounting is silently discarded,
   and a discarded send reads exactly like a refusal. `generation_routes.md`, section "A dropped submit is
   not a refusal", has the three readings that tell them apart.
3. Write the prompt to a file, then fill the textarea with `form-input --mode=value --value-file`. Then
   click the textarea, then send with `form-input --mode=keystrokes --value $'\n'`. A 1,726-character
   prompt went in this way in one call, and the same shape worked for the 1,837-character pass 2 prompt.
4. Read the composer back. A value length of 0 means it sent. Then poll the thread log,
   `document.querySelector('[role=log]').innerText`, for the status strings; the ones seen were "Reading
   frame images", "Generating", "Checking final frames" and "Rendering". Poll every 25 to 30 seconds. A
   poll loop at 5 to 18 second spacing burned two bash calls on timeouts and told us nothing extra.
5. There is no mode switch to set. Nothing in the composer was toggled per render. A prompt that asks for
   a clip in words is what produced a video.

## What comes back

- 720x1280, 24 fps, 192 frames, 8.000 s, h264, and **no audio stream at all**. Muse strips audio; its own
  message on an earlier pass said "audio stripped".
- **Aspect is not guaranteed.** An earlier pass asked for vertical 9:16 and came back 960x960. Check every
  clip with ffprobe before believing the prompt was obeyed.
- Each 8-second render cost 2 to 3 percentage points of the free weekly limit by Muse's own accounting:
  58 per cent to 61 per cent for the first pass, 96 per cent to 98 per cent for the second.

## Pulling the finished bytes out of the page

The clip is a `<video>` inside `[data-hatch-video-wrapper]`, and `data-hatch-video-src` on that wrapper is
a `blob:` URL. Screen recording is never the route: it re-encodes, and the page's inline render is not the
delivered file.

In `execute-js`:

1. Collect the wrappers and pick the new one: filter on the video duration being about 8 seconds
   (`Math.abs(v.duration - 8) < 0.6`) and take `.pop()`, because older clips from earlier turns are still
   in the thread and would otherwise be picked first.
2. `fetch` the blob URL, read it through `FileReader` as a data URL, and keep the base64 payload in a page
   global (`window.__b64`). The call returns the base64 length and the blob size, which is the first check
   that the bytes are real.
3. Slice the payload out in 400,000-character chunks with further `execute-js` calls and decode outside
   the page. A 2.47 MB clip is about 3.3 million base64 characters, so it is nine chunks.
4. Verify before use: `ffprobe` on the decoded file. Pass 1 came out 2,469,958 bytes, 192 frames, 24 fps,
   720x1280.

## The references the character is held by

- Character: `NERO/reference/character/canonical_base_form.png`. It is the only canonical character image,
  a cutout of head, hair, both pauldrons and upper chest, cut from the approved war_hammer master. Attach
  this file, never a showcase render and never a master with a weapon in it. `NERO/reference/README.md`
  explains why in full.
- Weapon: `NERO/reference/weapons/w_twinblade_chained_blades.jpg` is the primary; `w_twinblade_ring_blade.jpg`
  is for chain and ring construction only.
- **Neither pass attached anything.** The prompt said "Same character, same sheet as the last clips" and
  the thread carried it. That held in pass 1, which kept the armour, the khopesh on short grips and the
  side view. It did not hold in pass 2, which lost the arm armour and turned the blades into crescent axes
  on long hafts. Thread continuity is a convenience, not a lock: check the character on the frames every
  time.

## The timing he asked for

**The 02:13 ask, withdrawn at 02:35.** Eight seconds, one continuous action, two beats: the chain whirled
like a fan from 0 to 4.5 seconds, and the strike that reaches distance from 4.5 to 8 seconds, with the chain
paid out to a stone pillar beyond arm's length and then pulled back to the start pose.

**The 02:31 reference clip, which is the spec now.** `NERO/reference/motion/video-9bc88b86.mp4`, his own
footage, sent on WhatsApp (message `wamid.HBgMMjAxMDMyNjUzMDkzFQIAEhggQUMwMEIxNzUzRTYzMDE0QzM3NDE1RjRDRTkyNEIzQjcA`).
1280x576, 3.5216 s of video in 169 frames at 47.99 fps, with an AAC track that is digital silence at -91 dB
running to 3.88 s. Six beats:

| beat | time | what the body does |
| --- | --- | --- |
| 1 load | 0.00 to 0.75 | crouches onto the back leg, hips turned away, chain trailing slack |
| 2 drive | 0.75 to 1.25 | rises off the back leg, steps forward, hips lead, weapon begins to extend |
| 3 lunge and strike | 1.25 to 1.50 | long forward travel, body dropping low, weapon fully extended, chain taut at the peak |
| 4 arrival, low | 1.50 to 2.00 | weight low over the front foot at the far end, chain still out, stays low |
| 5 rise | 2.00 to 2.75 | rises out of the lunge while the weapon swings back on the horizontal arc |
| 6 guard | 2.75 to 3.52 | standing, weapon gathered in, facing the way he struck, in a different place from where it began |

The per-beat prompt text and the assembled prompt are in `MOTION_CLIP_PROMPTS.md`. Do not retype them from
this file.

## What makes a fan read as a fan

Kept because it cost a pass to learn, and it stays true even though the beat is withdrawn.

- **A ring seen from the side is a sweep. A ring tilted toward the camera reads as a fan.** The words that
  carried it were "tilted toward the camera", "one wide ellipse around his body", "like a fan seen almost
  face on", plus the negative "not a flat line crossing the frame". Without them the model whirls a
  horizontal ring and the shot reads as arcs crossing the frame.
- **The camera sentence fights the ring sentence.** "Side view held" is what kept the character on model in
  pass 1, and it is also what flattened the ring. Pass 1 kept the character and lost the fan; pass 2 bought
  the fan and lost the character. If a fan is ever asked for again, the framing has to be settled before
  the prompt is written, not inside it.
- **Both blades have to stay legible at opposite ends of the ring**, and the ring has to stay inside the
  frame. In pass 1 the chain ran off both edges and the blades were mostly hidden or blurred; that is half
  of why it read as sweeping arcs rather than a disc.

## The failures, so they are not repeated

1. **Pass 1, the fan does not read.** The ring was horizontal and seen from the side; the chain ran off both
   frame edges; the blades were not legible; and the pull-back never happened, so the clip ended with three
   blades, two in his hands and one left in the pillar. Cost: 58 to 61 per cent of the free weekly limit.
2. **Pass 2, the fan reads and the character does not.** The ring read as an ellipse around him for about
   three seconds. But the upper arms came back bare instead of armoured, the blades became crescent axes on
   long hafts, the ring was cut by the frame edges, and the pull-back was still missing. Cost: 96 to 98 per
   cent. Nothing in the prompt had changed except the beat-one sentences.
3. **Both were rejected at 02:26.** The frames of both are committed under `NERO/reference/motion/` as the
   evidence for every line of the current spec.
4. **The shared root cause, and the one lesson worth carrying:** both prompts described an effect on a body
   and never described weight, stance or travel. What came back twice was a statue with a moving prop. A
   prompt that names a chain doing something is not a prompt that moves a character, and no amount of
   detail about the chain fixes that. The spec now describes the body first and the weapon second.
5. **The allowance went with them.** Two renders took the free weekly limit from 58 per cent to 98 per cent.
   Nothing was ever generated on the paid tokens.

## Reading these files from a script

`raw.githubusercontent.com/<owner>/<repo>/main/<path>` is cached and can lag the branch by minutes; pin the
commit hash when checking whether a commit landed, or read `git/ref/heads/main` and the commit's parents
from the API. The measurement behind that warning is recorded in `NERO/reference/motion/README.md`.

## Balance readings: what the account actually said, and when

Appended 2026-12-11 21:35 EET from a read-only visit to the account. The numbers in the section above are
kept as written; where these disagree with them, these are later and the earlier ones are the record of what
was known on 2026-12-10.

Read on the same signed-in browser, in the same side chat that has been used for every balance reading
(`https://muse.ai/thread/a8ae687f-dc29-4c9c-9bf4-915e789792a0`), and cross-checked against the account's own
usage panel at Settings > General > Usage. Nothing was generated and nothing was bought.

| When (EET) | Free weekly | Additional tokens | Source |
| --- | --- | --- | --- |
| 2026-12-10 close | 98% used | 15% used, 852M left | recorded in the section above |
| 2026-12-11 01:32 | 55% used | 15% used, 852M left | Muse, side chat |
| 2026-12-11 01:37 | 58% used (after one 5 s render) | untouched at 15%, 852M left | Muse, after the render |
| 2026-12-11 21:35 | 100% used | 7% used, 1.8B left, "Never expires" | Muse, side chat, and the usage panel |

- **The additional-token pool roughly doubled between the 01:37 and 21:35 readings while our spend did not
  move.** 852M left at 15% used is a 1.0B pool with about 148M spent. 1.8B left at 7% used is a pool of about
  1.93B with about the same 135-148M spent. The difference is one grant of about 1B, which is the size and the
  shape of Meta's invite promo: 1B to each side, shown as additional tokens that never expire.
- **The account shows no referral, invite, bonus or purchase entry.** Settings > General shows the Meta Account
  row and the Usage block and nothing else; there is no redeem-code or invite entry; Wallet has no payment
  method added; the plan still reads "Free plan" with an "Upgrade" button, so no subscription was started.
  The doubling is therefore read from the balance arithmetic, not from a ledger line, and which side of a
  referral produced it is not shown anywhere in the app.
- **Reset:** the usage panel says "Weekly limit resets on Dec 16"; Muse itself says "resets Dec 16 at 10:41 PM
  EET". Additional tokens never expire.
- **What one draw costs:** Muse states it has no per-generation token price and reports usage only against the
  allowance, so the account cannot show a per-draw token figure. The only per-draw readings are percentage
  deltas of the free weekly, and they are video: an 8-second render moved it 2-3 points (55 to 58, 58 to 61,
  96 to 98). No image draw's delta has ever been recorded, so the first image drawn from the additional pool
  is the first measurement of what an image costs there.
- **The free weekly is no longer the gate.** Muse's own answer: generations draw from the free weekly first,
  then from additional tokens once it is exhausted, so at 100% the next generation draws from the 1.8B pool.
  That does not make it free. Those tokens are the user's and are spent on his word only.

## One image draw, measured: what the account can and cannot say about it

First image drawn from the additional-token pool, 2026-12-11 21:41 EET, Shadow Hunter cuirass tier 1, approved as a
single draw. The reading below is the account's own.

| | free weekly | additional tokens |
| --- | --- | --- |
| before, 21:41 | 100% used | 7% used, 1.8B left, never expires |
| after, 21:44 | 100% used | 7% used, 1.8B left |

**Delta: zero percentage points shown, and the balance reads the same to the tenth of a billion it prints.** The free
weekly did not move, which is the useful part of the reading: at 100 per cent the draw came out of the additional
pool, exactly as Muse says it does. The cost itself is below the panel's resolution, so what the account establishes
is a ceiling and not a number: one image costs less than 1 per cent of the pool, about 19M tokens on a pool of
1.93B, and less than 0.05B on the printed balance.

The account has no finer display. Muse was asked directly for a per-generation token price and answered that it has
none to give: usage is reported against the allowance, not as a fixed cost per image or per clip. So the per-draw
cost of an image cannot be read off this account at any zoom, and the only route to an exact figure would be a
provider-side usage export that Muse does not expose.

Record for the draw itself: `NERO/manifests/cuirass_t1_draw01_2026-12-11.json`, verdict on the piece in
`NERO/docs/REDRAW_LIST_shadow_hunter_t1.md`.

## Two image draws: the first bracket on what one costs

Draw 01 on 2026-12-11 21:41 and draw 02 on 2026-12-12 02:41, both from the additional-token pool, with the usage panel
read before and after each.

| | free weekly | additional tokens |
| --- | --- | --- |
| before draw 01 | 100% used | 7% used, 1.8B left |
| after draw 01 | 100% used | 7% used, 1.8B left |
| before draw 02 | 100% used | 7% used, 1.8B left |
| after draw 02 | 100% used | 8% used, 1.8B left |

The free weekly never moved, so both draws came out of the additional pool. One draw stayed inside a single displayed
point; two draws crossed one. That brackets the cost instead of leaving it open: one image costs somewhere between a
quarter and one percentage point of the pool, about 5M to 19M tokens on a pool of 1.93B, and the panel cannot resolve
finer than a whole point. The printed balance rounds to 0.1B, so it cannot narrow this further.

This is the first per-draw figure in the record, and it is a bracket rather than a number because that is the finest the
account reports. Records: `NERO/manifests/cuirass_t1_draw01_2026-12-11.json` and
`NERO/manifests/cuirass_t1_draw02_2026-12-12.json`.

## Five cuirass draws: what the cost bracket settled at, and how an image gets into the composer

The balance readings across all five cuirass draws: 7 per cent before draw 01, 7 after it, 8 after draw 02, and 8 after draws
03, 04 and 05. Five images moved the displayed additional usage by one point in total. That puts one image at roughly 0.2 to
0.4 of a percentage point, about 4M to 8M tokens on a pool of 1.93B, and no single draw has ever moved the display by a full
point. The free weekly stayed at 100 per cent throughout, so every one of them came out of the additional pool.

**Attaching an image does not work through the file input.** `upload-file` stages the bytes and the page then reports
"Couldn't attach an empty file", for a 235 KB PNG and for a 17 KB JPEG alike. What does work: fetch the image inside the page
(the repo is public, so a raw.githubusercontent.com URL returns it) and dispatch a paste event on the composer with a File
built from those bytes. The app then renders a real thumbnail, which is the check that the attachment is good. The rig itself
was the reference: `NERO/base/body/nero_body_base_side_v01.png`.

**The reference route holds the view only when the figure is drawn.** With the side rig attached, the draw that rendered the
whole figure came back strictly side-on; every draw that produced an isolated garment came back three-quarter, including the
one made from a cropped side-on torso. Treat an isolated garment on this generator as a product shot and plan for it.
