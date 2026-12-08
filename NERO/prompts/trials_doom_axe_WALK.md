# Prompt trials record, doom_axe

One line per trial: route, what was attached, what was asked, outcome, and why it ended that way.
Kept so tomorrow's first-time frame can be compared against a known result, and so the re-roll count per
delivered frame is visible rather than remembered.

| # | route | reference attached | ask | result | reason |
|---|-------|--------------------|-----|--------|--------|
| 1 | Muse | identity sheet only | IDLE f01-f06, 4 lanes each | 9 of 21 samples usable | weapon drifted per frame: three different axe silhouettes, so the row failed the weapon gate |
| 2 | Muse | landscape composite 820x676 | IDLE f02, 4 lanes | head shape held, aspect broke | output came back 1632x1344 landscape; the composite controls the output aspect |
| 3 | Muse | portrait template 900x1200 | IDLE f02-f06 | f02 lane 2 keeper, lane 3 pose reject | then the account stopped accepting: two images per window |
| 4 | Muse | portrait template | WALK f01 | rejected | axe floats: near arm swings free, no hand on the haft |
| 5 | Muse | portrait template | WALK f02, f03 | both keepers | near hand closed on the haft at chest height, walk reads, same axe |
| 6 | Kontext Space | IDLE master only | WALK f01-f03, one edit each | three frames, all edits | anonymous ZeroGPU quota is 4 images per IP per window, shared across every Space |
| 7 | Muse | 13 KB tiny reference, then full 75 KB template | short prompt, attachment test | both accepted | reference path was never closed; the refusals were the two-per-window throttle |

## What a first-time frame looks like
A frame lands usable on the first call when the instruction names the grip and the weapon, not just the pose:
trial 4 failed on a floating axe with the pose-only instruction, trial 5 held with the grip named.

## Where the re-rolls go
Weapon shape and weapon scale are the two recurring failures, and both are fixed by the master frame plus the
composite template rather than by re-rolling. Pose is the one thing that still costs calls.

## Attempt log, every call to the surface

| time | frame or probe | result | note |
|---|---|---|---|
| 17:29 | IDLE f02 lane 2 | accepted | keeper |
| 17:30 | IDLE f02 lane 3 | accepted | rejected on pose |
| 17:32-17:35 | IDLE f03 lanes 1-6 | refused | six instant resets |
| 18:05 | probe apple | accepted | text-only control |
| 18:06 | probe pear | accepted | text-only control |
| 18:07 | WALK f01 | refused | reference attached |
| 18:37 | WALK f01 | refused | reference attached |
| 18:38 | probe banana | accepted | text-only control |
| 18:54 | tiny reference test | accepted | 13 KB attachment |
| 18:55 | full template test | accepted | 75 KB attachment |
| 19:34 | WALK f01 grip | refused | instant: composer cleared and landing URL within 10s |

Pairs land together and then the door shuts: 17:29 with 17:30, 18:05 with 18:06, 18:54 with 18:55.
A refusal is instant, so an attempt costs a minute rather than a generation.
| 19:59 | WALK f01 grip | refused | instant reset again, 25 min after the previous refusal |
| 20:21 | WALK f01 grip | refused | instant reset, third in a row, 82 min after the last accepted image |
| 20:43 | WALK f01 grip | refused | instant reset, fourth in a row, 108 min after the last accepted image |
| 21:06 | WALK f01 grip | refused | instant reset, fifth in a row, 131 min after the last accepted image |
| 21:30 | WALK f01 grip (attempt 6) | accepted | image landed by 21:31, 1376x1824; both gauntleted hands closed on the haft at chest height, axe across the shoulder head up and behind; head-box ink ratio 0.959 of master (f02 0.853, f03 0.914); stance follows the spec's 18px step so it reads as the cycle's near-contact frame, not a stride |
| 21:33 | WALK f04 | accepted | second frame of the warm window; wide stride reads as a walk, both hands on the haft with the same ~200px spacing as f01; the axe head is up and forward here because f04's numbers put it at x=305 (f01 150, f08 156), so the carry clause and the derived travel disagree on this frame |
| 21:41 | WALK f05 | accepted | third in the warm window; both gauntlets on the haft, axe head up and forward consistent with f04's swing, stride reads with the back heel lifted; head ratio 1.001 against the master on the new figure anchor |
| 21:43 | WALK f06 | accepted | fourth in the run of accepted frames; both gauntlets on the haft, axe head up and forward, stride narrower than f05 as f06's 96px asks; head ratio 1.007 |
| 21:40 | WALK f05 (first send) | no attempt | composer cleared on a fresh tab before the click, so nothing was sent and no allowance was spent; re-filled after the page settled and it went |
| 21:44 | WALK f07 | rejected | one hand only: the lower gauntlet holds the haft and the other is an empty fist at the chest, off the weapon; the axe head came back low at thigh height though f07's numbers put it at y=703, so the carry inverted as well. Left in the folder, not re-drawn |

Correction, 21:45. The five entries above recorded as "refused" at 19:34, 19:59, 20:21, 20:43 and 21:06 were not refusals. In every one of them the tool output at +10s reads comp:1 with the URL still https://www.meta.ai/, no /prompt/ id, and no image at +52s. That is the same signature as the first f05 send tonight, which a plain re-fill sent successfully a minute later. They were lost submits: the click registered, the app discarded the message, and nothing reached the model. Muse has refused nothing today, and the allowance story (seven a day, a door that closed and reopened) was built on those five. The working pattern is: wait for the composer, let the page settle, fill, read the composer length back, then click.
| 21:46 | WALK f08 (landmark wording) | accepted | keeper: both gauntlets on the haft, axe head at shoulder height, edge away from the face, stride reads; head ratio 1.004. Output came back 1600x1600 square rather than 1376x1824 |
| 21:47 | WALK f07 re-roll (landmark wording) | accepted | keeper, replaces the rejected f07: both gauntlets on the haft, head up at shoulder height, no empty fist; head ratio 1.009. Row f01 to f08 now drawn |

## 2026-12-08 22:20 - capture, not generation, is what failed on f03 and f04

The wording change is committed (be144bd) and the prompts are rebuilt. f01 and f02 came back with it and
are on disk as WALK/f01_c.png and WALK/f02_c.png, 900x1200 each, hashes recorded in WALK/hashes.txt.

Then four images were spent without a usable frame, and the fault is the capture step, not the model:
meta.ai holds a fresh generation as a `blob:` image and swaps it to the CDN a few seconds later. Only the
blob can be read back through a canvas; once the swap lands, `toDataURL` throws "tainted canvases may not
be exported". Two capture rules made it worse before the cause was clear:

  - scanning every image and taking the last one takes the reference attachment (880x1168), not the frame;
  - filtering to fresh `blob:` sources takes a stale blob that was re-rendered after the baseline, which
    returned a byte-identical copy of f02 three times over.

That copy is the defect the hash check exists for: a duplicate looks exactly like a success. save_frame.py
now hashes every frame on save and refuses a capture that matches another frame in the row, so a repeat
cannot reach the sheet. The remaining fix is to identify the new frame by its message container rather
than by scanning the whole page, and to draw it in the same poll where it first appears as a blob.

Not a generation refusal: the prompt text for f3/8 and f4/8 is in the thread, the composer cleared, and
the page URL stayed on the conversation rather than a refusal. Muse accepted every submit tonight.

## 2026-12-08 22:48 - curl capture works, but only while the thread still renders the frame full size

The capture route is proved: read the frame's img src out of the DOM, curl it from the workspace, and the
CDN returns the original bytes, HTTP 200, image/webp, 230-254 KB, 1376x1824. f01 and f02 were drawn with
the landmark carry wording and captured that way, and both are new generations, not the old row's frames:
their bytes match nothing in hashes.txt and neither matches doom_axe_WALK_f01_grip.webp or f02_r2.webp.

What is unreliable is the DOM's rendering of the frame. Right after a generation the message holds the
1376x1824 image and its src can be curled. A minute later the same message holds a 900x1200 render whose
url is a different CDN path, and after a page reload the thread's images do not load at all (naturalWidth
0) even after scrolling. So the full-size url is available for a short while after the frame lands and not
afterwards, and f03 was drawn twice with only the 900 render ever visible to the DOM.

Two costs to note: f03 was drawn three times in total across the two runs, all of them unreadable at full
size, and the first attempt to capture by canvas produced byte-identical copies of f02 three times before
the hash guard was in.

Where the row stands: f01 and f02 at 1376x1824 with the new wording, f03 to f08 not captured.
