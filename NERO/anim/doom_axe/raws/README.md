# doom_axe raws

The 1254 x 1254 renders each row was cut from, one file per frame, named `<ROW>_fNN.png`.

They are here because a row's numbers are worthless without the pixels they came from: a lane
workspace disappears when the lane ends, and a family whose raws are gone cannot be re-cut at
the family scale even though its strip and its box file survive.

Box files for these raws are `NERO/manifests/raw_boxes_doom_axe_<ROW>.json`, one per row, with
the rule that produced each box in the header and the lane path each raw came from kept as
`raw_lane_path`.

IDLE v01 has a strip in `NERO/anim/doom_axe/` but no raws here: they were drawn in a lane whose
workspace no longer holds them. The strip survives at 1024; the 1254 raws are lost.
