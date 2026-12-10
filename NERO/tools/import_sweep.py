#!/usr/bin/env python3
"""Every module in NERO/tools imported by name, with the exception for any that will not import.

A module that does not import reports nothing, and nothing is indistinguishable from passing - the same failure as a
gate that finds no input, one level up. build_anim_sheets sat dead for three commits after a constant it read was
removed, and nothing noticed because nothing imported it.

    python3 NERO/tools/import_sweep.py          # one line per module, then the count

Each module is imported in its own subprocess, so a module that raises SystemExit at import (several run a self-test on
import) cannot stop the sweep, and side effects cannot leak between modules.
"""
import glob
import os
import subprocess
import sys

# Modules that cannot import in this tree for a reason that is a fact about the tree rather than a fault in the module.
# Listed with the reason and reported separately, never counted as a pass: a number is allowed to be "101 of 104 with
# three named" and must not be cleaned up to 104 by inventing the input.
KNOWN_EXCEPTIONS = {
    "validate_skill_tree": "needs NERO/skill_tree/skill_tree_manifest.json, which is not in this tree",
}

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(TOOLS))


def sweep():
    names = sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(TOOLS, "*.py")))
    names = [n for n in names if not n.startswith("_") and n != "import_sweep"]
    ok, bad, runs, known = [], [], [], []
    for n in names:
        code = ("import sys; sys.path.insert(0, %r); import %s" % (TOOLS, n))
        try:
            r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=60)
            if r.returncode == 0:
                ok.append(n)
            else:
                last = [l for l in r.stderr.strip().splitlines() if l.strip()]
                why = last[-1] if last else "exit %d with no message" % r.returncode
                # A module that parses argv or reads its input at import time is not dead, but nothing can import it
                # either. That is a separate class from a module that raises on import, and it is reported rather than
                # folded into the failures: the difference decides whether the fix is a constant or a __main__ guard.
                if n in KNOWN_EXCEPTIONS:
                    known.append((n, KNOWN_EXCEPTIONS[n]))
                elif "arguments are required" in why or "unrecognized arguments" in why or "usage:" in why:
                    runs.append((n, why))
                else:
                    bad.append((n, why))
        except subprocess.TimeoutExpired:
            bad.append((n, "import took longer than 60 s"))
    return ok, bad, runs, known


def main():
    ok, bad, runs, known = sweep()
    for n in ok:
        print("  ok             %s" % n)
    for n, why in runs:
        print("  runs at import %s: %s" % (n, why))
    for n, why in known:
        print("  known          %s: %s" % (n, why))
    for n, why in bad:
        print("  FAILED         %s: %s" % (n, why))
    total = len(ok) + len(bad) + len(runs) + len(known)
    print("\n%d of %d modules import cleanly, %d run their own CLI at import, %d raise, %d are known exceptions" %
          (len(ok), total, len(runs), len(bad), len(known)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
