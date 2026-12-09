#!/usr/bin/env python3
"""Prompt weight: length, and how many words in a prompt no drawing can satisfy.

Reports, per prompt file:
  characters, words
  every occurrence of a word from the vague-size list, by word
  the total of those occurrences

The list is main's, ruled 2026-12-09: sparse, long, thin, short, few, many, several, occasional. These are
the adjectives that describe a quantity the model cannot count and cannot place, so they are the ones that
predict a failed draw. It is a count, not a verdict: this tool never says a prompt is too long or too vague.

Whole words only, case-insensitive, so "along" is not a "long" and "shorten" is not a "short".

Usage:
  python3 NERO/tools/prompt_weight.py NERO/prompts/weapon_showcase/soul_reaper_t1.txt
  python3 NERO/tools/prompt_weight.py --family soul_reaper
  python3 NERO/tools/prompt_weight.py --family soul_reaper --quiet     # totals only, no per-word lines
"""
import argparse
import glob
import os
import re
import sys

VAGUE = ("sparse", "long", "thin", "short", "few", "many", "several", "occasional")
PATTERNS = {w: re.compile(r"\b" + w + r"\b", re.IGNORECASE) for w in VAGUE}


def weight(text):
    counts = {w: len(PATTERNS[w].findall(text)) for w in VAGUE}
    return {
        "chars": len(text),
        "words": len(text.split()),
        "vague": counts,
        "vague_total": sum(counts.values()),
    }


def report(path, quiet=False):
    text = open(path, encoding="utf-8").read()
    w = weight(text)
    print(f"{path}")
    print(f"  {w['chars']} chars, {w['words']} words, {w['vague_total']} vague-size words")
    if not quiet:
        hits = ", ".join(f"{k} {v}" for k, v in w["vague"].items() if v)
        print(f"  {hits if hits else 'none'}")
    return w


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--family")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv[1:])

    paths = list(args.paths)
    if args.family:
        for pat in ("NERO/prompts/weapon_showcase", "NERO/prompts/frames", "NERO/prompts/compact"):
            paths += sorted(glob.glob(os.path.join(pat, args.family + "*")))
    if not paths:
        ap.error("give at least one path, or --family")

    total = 0
    for p in paths:
        if os.path.isdir(p):
            for f in sorted(glob.glob(os.path.join(p, "**", "*.txt"), recursive=True)):
                total += report(f, args.quiet)["vague_total"]
        else:
            total += report(p, args.quiet)["vague_total"]
    print(f"TOTAL vague-size words across {len(paths)} path(s): {total}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
