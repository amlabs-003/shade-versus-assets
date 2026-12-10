#!/usr/bin/env python3
"""Find the fields that are neither derived from a declaration nor preserved as a record - the inferred ones.

The defect this exists for: build_manifests derived `state` and `do_not_measure` from whether a canonical path still
held a file, and neither was in RECORD_FIELDS, so every rebuild silently recomputed them from whatever the tree
happened to contain. twin_fangs IDLE flipped from a record to planned and measurable because its sheet had moved to
superseded/, and the warning that printed the disagreement was the same fact reported in a second place, which is why
it read like a hand edit.

A field on a node that carries a path is one of three things:
  derived     from a declaration in nero_data or in a tool (frame_count, expected_width, present, grip_anchor_px ...)
  record      the manifest's own memory of the tree (RECORD_FIELDS, preserved across rebuilds)
  inferred    recomputed from file existence or path validity, preserved by nothing. This is the shape that goes wrong.

The audit cannot tell derived from inferred by looking at a finished manifest, so it does not guess: it records the
non-record keys it finds per manifest as a known baseline, and fails when a new one appears, which is the moment
somebody should say whether it is declared or inferred. Run --record when a new declared field is added on purpose.

  python3 NERO/tools/manifest_field_audit.py --record
  python3 NERO/tools/manifest_field_audit.py --check
"""
import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
def _record_fields():
    """RECORD_FIELDS, read from build_manifests' source rather than by importing it.

    Importing that module rebuilds every manifest as a side effect, and an audit that rewrites the files it is
    auditing is a trap. The tuple is parsed from the one file that defines it, so there is still a single authority.
    """
    import re
    with open(os.path.join(HERE, "build_manifests.py")) as fh:
        src = fh.read()
    m = re.search(r"^RECORD_FIELDS = \((.*?)\)", src, re.S | re.M)
    if not m:
        raise SystemExit("RECORD_FIELDS not found in build_manifests.py")
    return tuple(x.strip().strip('"') for x in m.group(1).replace("\n", " ").split(",") if x.strip())


RECORD_FIELDS = _record_fields()

MANIFESTS = os.path.join(ROOT, "NERO", "manifests")
BASELINE = os.path.join(MANIFESTS, "manifest_field_audit.json")


def node_keys(manifest):
    """Every key that appears on a node carrying a path, across one manifest."""
    keys = set()

    def walk(o):
        if isinstance(o, dict):
            if "status" in o and ("path" in o or "showcase_path" in o):
                keys.update(o.keys())
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(manifest)
    return keys


def audit():
    out = {}
    for f in sorted(glob.glob(os.path.join(MANIFESTS, "*.json"))):
        name = os.path.basename(f)
        if name == os.path.basename(BASELINE):
            continue
        with open(f) as fh:
            m = json.load(fh)
        keys = node_keys(m)
        if not keys:
            continue
        out[name] = sorted(keys - set(RECORD_FIELDS))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    now = audit()
    if a.record or not os.path.exists(BASELINE):
        with open(BASELINE, "w") as fh:
            json.dump({"record_fields": list(RECORD_FIELDS),
                       "non_record_keys_per_manifest": now,
                       "rule": "every key listed here is on a node that carries a path and is NOT a record field, so "
                               "it is either declared in a tool or inferred from the tree. A new key is the moment to "
                               "say which. An inferred field must move into RECORD_FIELDS or become a declaration"},
                      fh, indent=1)
            fh.write("\n")
        print("recorded baseline in %s" % os.path.relpath(BASELINE, ROOT))
        for k, v in now.items():
            print("  %-28s %s" % (k, ", ".join(v)))
        return 0
    known = json.load(open(BASELINE))["non_record_keys_per_manifest"]
    bad = []
    for name in sorted(set(now) | set(known)):
        new = sorted(set(now.get(name, [])) - set(known.get(name, [])))
        gone = sorted(set(known.get(name, [])) - set(now.get(name, [])))
        if new:
            bad.append("%s: new non-record key(s) %s - say whether each is declared or inferred, and if inferred move "
                       "it into RECORD_FIELDS or declare it" % (name, ", ".join(new)))
        if gone:
            bad.append("%s: key(s) gone %s - re-record if that was meant" % (name, ", ".join(gone)))
    for b in bad:
        print("FAIL " + b)
    if not bad:
        print("no new inferred field: %d manifests, keys unchanged from the baseline" % len(now))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
