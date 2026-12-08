# Row drafts

A draft is the drawing lane's own record of a row it has drawn: the frames, the sources, the rejects,
the output shapes, the head ratios, whatever that lane needs to keep. It is rich and free-form, and it
belongs to the lane that drew the row.

    NERO/manifests/drafts/<family>_<anim>.json

A draft is not a pack record. It never implies that a row is delivered, and nothing downstream reads it
as one.

`NERO/manifests/rows.jsonl` is the delivered pack: one record per delivered row, one shape, appended
only at delivery, and written by one hand. A record there means the same thing every time.

A row is delivered when all of these are true:

- its strip is committed under `NERO/anim/<family>/` in this repo. A path in a lane's own downloads is
  not a row and cannot be audited by anyone else; files cross lanes as an attachment or through the
  repo, nothing else
- the structural audit has run on the strip and its result is recorded
- the gate has run and its result is recorded, with any exception named and reasoned
- the matte has run
- the adjacent-frame step is measured and recorded

When a draft becomes a delivered row, its content is normalised into the pack schema in rows.jsonl and
the draft stays where it is as the audit trail. Two writers on one file is two records that can
disagree; that is the same failure as two copies of one prompt.
