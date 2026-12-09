# Prompt weight

Length, and how much of a prompt is words no drawing can satisfy. Ordered by main on 2026-12-09, after the
positional spine took the soul_reaper showcase prompt to 11762 characters: the length goes on the record
beside the outcome, and for the next few weapons so does the vague-size count, because if a shorter prompt
does the same job we want to see it and prefer it.

The instrument is `NERO/tools/prompt_weight.py`. It counts characters and words, then counts whole-word
occurrences of main's list of adjectives that describe a quantity a model can neither count nor place:

> sparse, long, thin, short, few, many, several, occasional

Whole words only, so "along" is not a "long" and "shorten" is not a "short". It is a count and not a verdict:
the tool never says a prompt is too long or too vague. Some of these words are doing structural work (a
pendant's "one long tapering spike" is a shape, not a quantity), so the number is read beside the text, not
instead of it.

## soul_reaper showcase, three versions

| commit | spine | characters | words | vague-size words | of which |
|---|---|---|---|---|---|
| bbddc888 | density: "a sparse fringe of short thin backward-swept teeth" | 10674 | 1952 | **27** | sparse 2, long 8, thin 9, short 6, several 2 |
| f560e3d2 | positions: bare stretches and five teeth at stated fractions | 11264 | 2094 | **23** | long 8, thin 7, short 6, several 2 |
| 3d2e54fe | same, plus the cluster and strand placements | 11762 | 2182 | **23** | long 8, thin 7, short 6, several 2 |

What the three columns say, with the caveat that it is one draw per version and therefore a correlation, not
a result: the version that drew 184 teeth was 1088 characters **shorter** and carried four **more**
vague-size words than the version that replaced it, including both uses of "sparse" and two of "thin". The
positional rewrite spent 590 characters to buy back four vague words, which is the trade main described from
the other end: a structure named is characters spent, and characters are not the thing that fails a draw.

The cluster and strand corrections added 498 characters and no vague words, because both were placements.

## The frame prompts are heavier than the showcase

`soul_reaper` gameplay frame prompts run 12010 to 12015 characters and 26 vague-size words, against 11762
and 23 for the showcase. The showcase is the one that has been drawn and measured; the frame prompts have
not been drawn yet. If the frame stage fails in the same way the showcase did, this is the first place to
look, and the compact set is the fallback that was already priced at 1652 characters median.

## void_spear, the next weapon, before it is drawn

`soul_reaper` gameplay frame prompts: 12010 to 12015 characters, 26 vague-size words.
`void_spear` gameplay frame prompts: 9918 to 9934 characters, 15 vague-size words.

So the next weapon starts 2100 characters and 11 vague-size words lighter than the one that just took four
draws. That is a baseline, not a prediction: no void_spear prompt has been drawn, and the count says nothing
about whether its block is right. When the showcase prompt is written and its draw comes back, both numbers
go beside the verdict.

## What to do with it

For the next few weapons: write the reference read and the block in full, then write the prompt, then run
this tool and report the length and the vague-size count with the outcome of the draw. For void_spear
specifically, main's test is this: if the vague count is near zero and the draw still fails, the problem is
somewhere other than the adjectives, and that is worth knowing on its own.

An outcome column is deliberately absent from the table above. Lengths and counts are measured; a draw's
verdict goes in `MASTER_READS.md` where every other verdict lives, with the commit it was drawn from.
