# doom_axe raws

The 1254 x 1254 renders each row was cut from, one file per frame, named `<ROW>_fNN.png`.

They are here because a row's numbers are worthless without the pixels they came from: a lane
workspace disappears when the lane ends, and a family whose raws are gone cannot be re-cut at
the family scale even though its strip and its box file survive.

Box files for these raws are `NERO/manifests/raw_boxes_doom_axe_<ROW>.json`, one per row, with
the rule that produced each box in the header and the lane path each raw came from kept as
`raw_lane_path`.

IDLE v01 has a strip in `NERO/anim/doom_axe/` but no raws here, and it is history rather than a
gap. It was superseded twice: v02 replaced it, and v03 replaced v02 because v02 drew one gauntlet
on the haft where the brief asks for two hands. v03 is itself waiting to be replaced by the
derived idle, so nothing is re-cut from v01.

Its raws were never recorded in the repo at all. `NERO/manifests/rows.jsonl` has carried the note
"not recorded in the repo: the raw take for this row was not listed in NERO/tools/anim_raws.json"
against that row since 2026-12-08, which is a day before this directory existed. So the loss is
older than tonight's restarts, and it is the reason every other row's raws are published in the
same call that draws them.
