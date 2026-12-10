#!/usr/bin/env python3
"""Report which delivered tier 1 sprites were drawn from a prompt whose tier 1 was LIT.

Why this exists. The light rule changed during 2026-12-10: several families' tier 1 became an unlit tier, and
the sprites already in the tree were drawn before that. A delivered tier 1 that carries a light of its own is a
failure under the current text, and a family whose ladder starts lit is flat above the first tier for the same
reason shadow_blade's was.

This reads text and git history, not drawings: for each family it finds the delivered tier 1 sprite, the prompt
stamp recorded for it, and the light sentence that version of the prompt actually carried. Then it compares that
with the current prompt's tier 1 light.

IT IS A REPORT, NOT A GATE. Run from the repo root: python3 NERO/tools/tier1_light_audit.py
"""
import glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import nero_data as D
import build_tier_prompts as B

PROMPTS = "NERO/prompts/tier_sprites/%s_t1.txt"


def _git(*args):
    return subprocess.run(["git"] + list(args), cwd=ROOT, capture_output=True, text=True).stdout


def _light_of(text):
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith("The weapon's own light") or s.startswith("The weapon carries no light"):
            got = [s]
            j = i + 1
            while j < len(lines) and lines[j].strip() and not lines[j].strip().startswith(("The weapon", "A light", "A flame", "Not in")):
                got.append(lines[j].strip())
                j += 1
            return " ".join(got)
    return ""


def _stamp_of(text):
    m = re.search(r"Tier prompt ([0-9a-f]{12})", text)
    return m.group(1) if m else ""


def _history(fam):
    """stamp -> (commit, lit, light sentence) for every version of this family's tier 1 prompt."""
    path = PROMPTS % fam
    out = {}
    for c in _git("log", "--format=%h", "--follow", "--", path).split():
        t = _git("show", "%s:%s" % (c, path))
        if not t:
            continue
        st = _stamp_of(t)
        light = _light_of(t)
        if st and st not in out:
            out[st] = dict(commit=c, light=light, lit=not light.startswith("The weapon carries no light"))
    return out


def _delivered(fam):
    files = sorted(glob.glob(os.path.join(ROOT, "NERO", "weapons", fam, "t1", "*.png")))
    return files[-1] if files else None


def _recorded_stamp(fam, path):
    """The stamp a manifest records for this sprite, if one does."""
    base = os.path.basename(path)
    for m in glob.glob(os.path.join(ROOT, "NERO", "manifests", "*.json")):
        try:
            txt = open(m).read()
        except Exception:
            continue
        if base not in txt:
            continue
        try:
            d = json.loads(txt)
        except Exception:
            continue
        stack = [d]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                if cur.get("path", "").endswith(base):
                    for key in ("prompt_stamp", "stamp", "drawn_from_stamp"):
                        if cur.get(key):
                            return cur[key], os.path.basename(m)
                    dr = cur.get("drawn_from")
                    if isinstance(dr, dict) and dr.get("prompt_stamp"):
                        return dr["prompt_stamp"], os.path.basename(m)
                stack.extend(cur.values())
            elif isinstance(cur, list):
                stack.extend(cur)
    return None, None


def main():
    print("Delivered tier 1 sprites against the current tier 1 text.")
    print("A family whose delivered tier 1 was drawn lit, while the current text makes tier 1 unlit, needs a redraw.")
    print()
    print("%-13s %-9s %-14s %-7s %s" % ("family", "current", "drawn on", "was it", "reading"))
    print("-" * 96)
    need, unclear = [], []
    for fam in D.WEAPONS:
        fid = fam["id"]
        cur = _light_of(B.body_for(fam, 1))
        cur_lit = not cur.startswith("The weapon carries no light")
        path = _delivered(fid)
        if not path:
            print("%-13s %-9s %-14s %-7s no tier 1 sprite in the tree" % (fid, "LIT" if cur_lit else "unlit", "-", "-"))
            continue
        stamp, rec = _recorded_stamp(fid, path)
        hist = _history(fid)
        if stamp and stamp in hist:
            was = hist[stamp]["lit"]
            print("%-13s %-9s %-14s %-7s %s" % (fid, "LIT" if cur_lit else "unlit", stamp,
                                                "LIT" if was else "unlit", "REDRAW: lit then, unlit now" if (was and not cur_lit) else
                                                ("stands" if was == cur_lit else "was unlit, now lit: check it")))
            if was and not cur_lit:
                need.append((fid, os.path.relpath(path, ROOT), stamp))
            elif was != cur_lit:
                unclear.append((fid, os.path.relpath(path, ROOT), stamp))
        else:
            print("%-13s %-9s %-14s %-7s stamp not found in history or no manifest records it: %s"
                  % (fid, "LIT" if cur_lit else "unlit", stamp or "-", "?", rec or "no record"))
            unclear.append((fid, os.path.relpath(path, ROOT), stamp))
    print()
    print("redraw needed: %d" % len(need))
    for fid, p, st in need:
        print("  %-13s %s (drawn on %s)" % (fid, p, st))
    print()
    print("cannot be settled from the text: %d" % len(unclear))
    for fid, p, st in unclear:
        print("  %-13s %s (stamp %s)" % (fid, p, st or "-"))
    print()
    print("A family not listed as needing a redraw is not proven clean: this compares text versions, and a sprite")
    print("with no recorded stamp cannot be checked at all until one is written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
