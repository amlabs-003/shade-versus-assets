# Does the Muse route use an attached frame as a reference?

Test run 2026-12-09, after shadow_blade BLOCK v02 was rejected because the base changed across the row.

Same one-line request both times: one new frame of this exact figure, same armour, same sword, weapon braced
higher and torso loading, legs and base unchanged. A attached `cell1_reference.png` through the composer's
Add attachment dialog. B was sent with no attachment from a fresh page load.

- `A_with_attachment.png`: the base is held. Near leg forward at the same angle, far leg planted at the same
  angle, the same boots, the cloth falls the same way, the purple rim on the same shin. The weapon is braced
  higher across the chest and the torso loads forward, so the instruction was followed as well as the
  reference. Output 1600x1600, the attachment's canvas.
- `B_without_attachment.png`: the base drifts. Different build and pauldrons, different boots, feet closer
  together, no rim light on the near shin. Output 1120x2240, a tall portrait.

The same text produced two output shapes, and the one with the image matched the image. The attachment is
being used as a reference, not ignored.

Caveats: one pair on one row, and A is close to cell 1, so a row where the pose has to change a lot is the
next test. Drawing with a reference is also slower: every frame after the first needs the reference attached
before the send.
