# Motion reference for the chain-weapon attack

The evidence behind `NERO/docs/MOTION_CLIP_PROMPTS.md`. That document cites these files by name and
could not commit them: the lane that wrote it has no push credentials and its upload route refused the
binaries. They are added here from the attachments main delivered on 2026-12-10.

| File | What it is |
| --- | --- |
| `video-9bc88b86.mp4` | The reference clip the user sent on WhatsApp on 2026-12-10 at 02:31. 1280x576, 3.52 s of video, 169 frames at 47.99 fps, h264. It carries an AAC stereo track that is silent (mean and max volume -91 dB) and runs on to 3.88 s in the container, so the clip is motion only. This is the motion spec: a deep travelling lunge, the body driving forward and dropping low at the far end with the weapon extended and the chain taut, not a leap and not a stance held in place. |
| `reference_launch_frames-bae69abe.jpg` | That clip sampled every 0.1 s from 1.0 s to 2.1 s, twelve labelled tiles. This is the sheet the spec argues from: the stretch that shows the travel and the low body at the far end. |
| `motion_clip_pass1_frames_0-4s.jpg` | First rejected render, 0 to 4 s, sixteen labelled tiles. |
| `motion_clip_pass1_frames_4-8s.jpg` | First rejected render, 4 to 8 s, sixteen labelled tiles. |
| `motion_clip_pass2_frames_0-4s.jpg` | Second rejected render, 0 to 4 s, sixteen labelled tiles. |
| `motion_clip_pass2_frames_4-8s.jpg` | Second rejected render, 4 to 8 s, sixteen labelled tiles. |

The two rejected passes are kept on purpose. The spec argues from what they got wrong, the fan that
read as a sweep, the pull-back that never happened, the bare arms on the second pass, so these four
sheets are the evidence for those lines rather than leftovers.

`video-9bc88b86.mp4` is the user's own footage, sent by him on 2026-12-10. It is here as reference for
this project only.

## File names

The four pass sheets carry the names the document cites, so its references resolve. What each one
arrived with, kept as a record:

| File here | Name it arrived with |
| --- | --- |
| `motion_clip_pass1_frames_0-4s.jpg` | `pass1_frames_0-4s-2b0be140.jpg` |
| `motion_clip_pass1_frames_4-8s.jpg` | `pass1_frames_4-8s-9862734c.jpg` |
| `motion_clip_pass2_frames_0-4s.jpg` | `pass2_frames_0-4s-5d22362c.jpg` |
| `motion_clip_pass2_frames_4-8s.jpg` | `pass2_frames_4-8s-fbc956e3.jpg` |
| `video-9bc88b86.mp4` | `video-9bc88b86.mp4`, unchanged |

The launch sheet is not cited by filename in the document. It is the strip the reading at 0.1 s steps,
from 1.35 to 1.65, refers to.

## Reading these files from a script

`raw.githubusercontent.com/<owner>/<repo>/main/<path>` is served through a cache and can lag the branch.
Measured on 2026-12-10 at 00:41 UTC, after the motion doc was committed at 00:40:21 and this README was
rewritten a minute later: the `/main/` form of both files still returned the version from before those
commits, while `raw.githubusercontent.com/<owner>/<repo>/<commit-sha>/<path>` returned the current file
for each.

So a script checking whether something landed should pin the commit hash, or read `git/ref/heads/main` and
the commit's `parents` from the API. A stale `/main/` read is not evidence that the branch was rewritten.
The wrong answer to it is a force-push that restores a file which was never missing, and that push is the
only thing in this situation that can actually lose work.

To add a commit by hand: fetch main first, put the commit on top of what is there, push. A rejected push
means someone else got there first, so fetch, put your commit on top of theirs, push again.
