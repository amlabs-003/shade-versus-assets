# Assembly lane notes

Operational notes for whoever builds a row from delivered raws. This lane assembles; it does not draw.

## Raws not to build

- **soul_reaper VICTORY, raw commit `c826e172`.** Rejected by main on 2026-12-09 before assembly, so it
  was never built and there is no strip to withdraw. Frame 4 drops into a wide low lunge and frames 5
  and 6 come back up, so the row reaches its low point in the middle instead of building to a peak and
  holding it. It is being redrawn with a stance clause added to its prompt. If these raws are on disk,
  skip them and say so in the report rather than building a row main has already rejected. Build the
  row only from a later commit.

## What new raws look like

The drawing method changed on 2026-12-09, at the drawing lane's hand and on main's word: every frame up
to then was drawn from text alone, and frames are now drawn with the row's own frame 1 attached as a
reference. That pins the character, the armour, the weapon material and the rim light, and brings every
frame back on the same 1600x1600 canvas. It does not pin the stance, so the stance still has to come
from the prompt.

Two consequences here:

- The canvas should stop wandering between rows, so a scale or clip failure that used to trace back to
  an odd canvas is now a real signal about the row rather than an artifact of the draw.
- The identity drift this lane has been flagging should disappear from new rows. Do not go back over
  accepted rows looking for it.
