#!/usr/bin/env python3
"""Record every image call with its prompt and its outcome, so the failures can be compared.

The cap is not the thing to attack, the re-roll rate is: two to three calls per delivered frame is
where the images go. This keeps one line per call so that twenty calls later the reasons the frames
came back wrong can be counted instead of remembered.

usage:
  prompt_trials.py add --family doom_axe --anim IDLE --frame 1 --route platform --tool "image edit" --mode smart \
      --template /downloads/template_doom_axe_IDLE.jpg \
      --prompt-file NERO/prompts/frames/doom_axe/IDLE_f01.txt \
      --outcome rejected --reason black_background --file /downloads/probe_01.png
  prompt_trials.py summary

Outcomes are usable or rejected. Reasons are a closed list, because a free-text reason cannot be
counted: black_background, duplicate_pose, weapon_scale, weapon_missing, identity_drift,
template_ignored, framing, other. Anything that does not fit goes to other with the note field.
"""
import argparse, datetime, hashlib, json, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
LOG = os.path.join(ROOT, "NERO", "manifests", "prompt_trials.jsonl")
REASONS = ("black_background", "duplicate_pose", "weapon_scale", "weapon_missing",
           "identity_drift", "template_ignored", "framing", "other")


def read():
    if not os.path.exists(LOG):
        return []
    out = []
    with open(LOG) as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def add(a):
    prompt = ""
    if a.prompt_file:
        with open(os.path.join(ROOT, a.prompt_file) if not os.path.isabs(a.prompt_file)
                  else a.prompt_file) as f:
            prompt = f.read()
    if a.reason and a.reason not in REASONS:
        raise SystemExit("reason %r is not one of %s" % (a.reason, ", ".join(REASONS)))
    rec = dict(ts=datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
               family=a.family, anim=a.anim, frame=a.frame, route=a.route, tool=a.tool, mode=a.mode,
               template=a.template, prompt_file=a.prompt_file,
               prompt_sha1=hashlib.sha1(prompt.encode()).hexdigest()[:12] if prompt else None,
               prompt_chars=len(prompt) or None,
               outcome=a.outcome, reason=a.reason, file=a.file, note=a.note)
    with open(LOG, "a") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")
    print(json.dumps(rec, indent=1))


def summary(_a):
    rows = read()
    if not rows:
        print("no calls recorded yet")
        return
    calls = len(rows)
    usable = [r for r in rows if r.get("outcome") == "usable"]
    by_reason = collections.Counter(r.get("reason") for r in rows if r.get("outcome") == "rejected")
    by_route = collections.Counter(r.get("route") or "muse" for r in rows)
    usable_by_route = collections.Counter(r.get("route") or "muse" for r in usable)
    print("%d calls, %d usable, %d rejected" % (calls, len(usable), calls - len(usable)))
    if usable:
        print("calls per usable frame: %.2f" % (calls / float(len(usable))))
    for route, n in by_route.most_common():
        print("  route %-10s %2d calls, %2d usable, %.2f calls per usable"
              % (route, n, usable_by_route.get(route, 0),
                 (n / float(usable_by_route[route])) if usable_by_route.get(route) else float("nan")))
    for reason, n in by_reason.most_common():
        files = sorted({r.get("prompt_file") for r in rows if r.get("reason") == reason})
        print("  %-18s %2d   %s" % (reason, n, ", ".join(os.path.basename(f or "?") for f in files)))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    for k in ("family", "anim", "tool", "mode", "template", "prompt-file", "outcome",
              "reason", "file", "note"):
        a.add_argument("--" + k, required=k in ("family", "anim", "tool", "mode", "outcome"))
    a.add_argument("--route", default="muse", help="muse or platform; the route is half the answer")
    a.add_argument("--frame", type=int)
    a.set_defaults(fn=add)
    s = sub.add_parser("summary")
    s.set_defaults(fn=summary)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
