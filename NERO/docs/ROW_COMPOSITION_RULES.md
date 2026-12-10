# What a composed row can and cannot contain

Written 2026-12-11, after a twinblade ATTACK_1 frame was read as the chain swinging through one of its
own blades. The reading was wrong, and the reason it was wrong is a rule worth having in writing,
because it decides where a defect can be fixed and where it cannot.

## R-C1. A row cannot create or remove a self-intersection

Every row in this library is ONE drawing placed by rotation, uniform scale and translation about a
declared grip. Those three operations move every point of the drawing by the same rigid map, so every
distance between two pieces of ink is unchanged from frame to frame. A crossing seen in a frame is
therefore a property of the sprite: it is in the drawing, or it is not there at all. No angle in an arc
table can put it in, and no arc narrowed can take it out.

Measured, not argued. Frame 1's ink rotated by the angle difference and translated to that frame's hand,
against the frame actually delivered:

| row | IoU of frames 2..N against frame 1 rigidly moved |
| --- | --- |
| twinblade ATTACK_1 (6 frames) | 0.9918, 0.9843, 0.9754, 0.9486, 0.9743 |
| twin_fangs IDLE_left (12 frames) | 0.9748 to 0.9793 |
| twin_fangs IDLE_right (12 frames) | 0.9755 to 0.9816 |
| twin_fangs ATTACK_1_right (6 frames) | 0.9381 to 0.9785 |
| twin_fangs SPECIAL_ATTACK_left (10 frames) | 0.9083 to 0.9755 |

The residue is resampling, and it grows with the angle turned and with how small the cell is.

What follows, and it is the part that costs money if it is ignored:

* **Do not narrow an arc to fix a crossing.** Narrowing changes the swing and leaves the crossing exactly
  where it was, so it spends a rebuild and reports a fix that is not one.
* **Do not deform a part to clear another.** This lane composes; it does not draw. A chain bent to miss a
  blade is a new drawing with no declaration behind it.
* **If a crossing matters, the fix is the sprite.** That is a redraw, which is a different decision made by
  a different lane. Bring it back as a drawing problem, with the frame that shows it.

## R-C2. What a single silhouette can and cannot tell you

A master that is one connected object cannot be tested for self-overlap with pixels. On the twinblade the
chain, both hafts and both blades join at the star pommels, so any distance measured between "chain" and
"blade" on that sprite collapses to zero at the joint. A zero there is the drawing joining two parts on
purpose, not a collision, and a measure that reports it as a gap has told you nothing.

For a single-object master the check is a person looking at the frames at size, and R-C1 is what makes
that cheap: every frame is the same object at another angle, so one frame at the widest angle of the row
answers for the row, and one row answers for the family.

## R-C3. A row carries one object

On a master drawn with more than one object (twin_fangs draws one dagger twice), a row is composed for one
hand and must carry that hand's component only. Two cheap measurements hold it, and both are on the
delivered row rather than on the composer's intent:

* **ink per frame equals the declared `component_px` times the scale squared.** twin_fangs, all 26 rows:
  18,822 to 18,864 against 18,825 on the left hand, 18,781 to 18,835 against 18,794 on the right.
* **each frame's ink is one connected blob at alpha >= 24.** All 26 twin_fangs rows, every frame.

The two daggers in the twin_fangs master are separate components of 123,216 px and 123,172 px, 141.0 px
apart at the master's scale (about 55 px at the composed 0.3909), so a row that leaked the second object
shows up as two blobs or as doubled ink. It cannot show up as a crossing, because the drawing keeps them
apart and composition cannot close that gap.
