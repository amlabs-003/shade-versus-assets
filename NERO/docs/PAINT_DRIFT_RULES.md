# Rules for keeping a settled paint settled

Written 2026-12-16, after draw 06 (revision 7) proved that a small edit to one region can repaint the
whole figure.

## The shoulder is load-bearing for the whole paint

Draw 05 (revision 6) was a settled body: true profile, hip girdle, three leg pieces, bare hand, the
paint this lane would cut. Revision 7 changed one clause and added one detail to the near shoulder -
the guard's rivets, with a spike rising from each. The draw that came back was not draw 05 with a
different spike count:

- the bare hand became a black glove,
- the hair silhouette grew taller and spikier,
- the build came out slimmer,
- the near pauldron came out smaller and flatter,
- and the spike count moved from five to six.

Nothing else in the file changed: the camera block, the head sentences, the hip girdle, the leg
pieces, the style block and the negative were byte-identical to revision 6, verified block by block
before sending.

**Rule: on a settled body, never add a detail to the shoulder.** The shoulder sits at the top of the
figure's mass and the head, the collar, the near arm and the torso's whole value structure hang off
it. The model re-derives the region and takes the rest of the figure with it. Additions elsewhere -
the hip, the boot, a bracer - cost that region only.

**Rule: a count cannot be fixed by wording.** Three revisions wrote the near guard's spike count
three ways: a quantity ("exactly four ... not three, not five"), the same quantity restored word for
word from the revision that produced four, and a structure the model can count off (four rivets, a
spike from each). They drew five, five and six. Revision 4's four is variance, not a wording that
worked. A count that has to hold belongs in its own draw at full size on white, where it can be
counted and corrected, not in a full-body prompt.

## The noun rule: naming an object invites it, and a negative still names it

Four consecutive body prompts asked for a waist of "ragged cloth strips" and four consecutive draws
came back with a skirt to mid-thigh, whatever the length, the end point or the negative said. The
noun went, the waist became a plated hip girdle described in its own terms, and the first draw of the
new wording closed the waist correctly. Nothing else changed.

- **A strip is a thing with a free end.** No adjective and no negative beats a named object, because
the model draws the object and then treats the adjectives as style.
- **A negative is a mention.** "no strips", "no skirt", "not five", "not three" all put the word in
front of the model. The file is what gets sent, header notes and trade notes included.
- **What to do instead:** describe the structure you want, in words that do not contain the thing you
do not want, and give the unwanted thing no name anywhere in the file.
- **Removing the word is necessary and not sufficient.** Revision 7 removed "five" and "not three"
from every line and still drew six. A noun that is absent cannot be drawn; a number that is absent is
still not a number the model will hold (see the count rule above).

## The silhouette rule: describe the shape, never the instruction

Three prompts asked for the head to be level: "face level", "chin parallel to the ground", "eye line
horizontal". None of them moved it; the head stayed bowed for three draws. What worked first time was
describing the silhouette instead: the face's outline running against the flat background, the nose
and the chin breaking that outline, the ear centred in the head mass, the hair swept back so nothing
crosses the face. Draw 04 came back with a true profile.

The same holds for the camera. "Clear background between the legs" and "far arm away from the body"
rotated the body into three-quarter, because they are written as what the viewer should see. Written
as limb positions - the far leg stepped back along the same line, the far arm hanging in line behind
the near one - the stance held its profile. Instruction words describe a result the model cannot
measure; a shape describes what to draw.

**Rule: read the family reference before arguing about a feature.** The Shadow Hunter armour
reference had never been read at full size until the count was questioned six draws in. It shows no
pauldron spikes at all. See `ARMOUR_REFERENCE_READS.md`.
