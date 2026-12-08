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
