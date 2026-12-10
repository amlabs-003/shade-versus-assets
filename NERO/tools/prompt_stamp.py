#!/usr/bin/env python3
"""Put a prompt's own stamp in the file, so whoever holds it can tell which text it is.

A stamp that lives only in a manifest, or only in the message that announced it, cannot be checked by the person
holding the file. The draw lane went looking for the hashes inside the fifteen armour prompts, did not find them, and
worked from a chat message instead; a file that cannot say which text it is leaves the lane guessing and leaves the
next person unable to tell a current prompt from a stale one.

Two numbers go in the header, and they answer two different questions:

  STAMP       the sha256 of the body below the header, so a holder can tell whether the text was edited by hand after
              it was built. The manifest carries the same number, so the file and the manifest can be compared.
  BUILT FROM  the sha256 of each source the text was generated from, so a holder can tell whether the model moved on
              after this file was written. This is the number that would have caught the 640 stale frame prompts: their
              own header named a weapon block that was no longer the current one.

The stamp is taken over the body alone, never over the header, so a rebuild that changes nothing produces the same
stamp and adding the header to an existing prompt does not change the number a lane was already given.
"""
import hashlib
import os

HEADER_SEP = "\n\n"


def sha(text):
    """The stamp of a prompt body: the first twelve characters of its sha256."""
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def source_hash(path):
    """The hash of one source file, so a prompt can name the text it was built from."""
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:12]


def render(body, sources, manifest_rel=None):
    """The prompt body alone. The stamp lives beside the file, not in it.

    It used to come back as a header block glued to the body, and the file was the only record of its own provenance.
    That made the obvious thing unsafe: a lane holding a prompt and feeding it to the model sent "STAMP f0e17db3a66c,
    this is the sha256 of the text below" along with the drawing instructions. The provenance is real and it is worth
    keeping, so it moved rather than went: `write_sidecar` writes it to `<name>.stamp.json` next to the prompt, and
    the prompt file now contains nothing but the prompt.

    sources is a list of (label, repo-relative path, hash). manifest_rel is where else the stamp is recorded, or None.
    """
    return body.rstrip("\n")


def sidecar_path(path):
    """Where a prompt's provenance lives: beside it, same stem, .stamp.json."""
    base, _ = os.path.splitext(path)
    return base + ".stamp.json"


def sidecar(body, sources, manifest_rel=None, prompt_rel=None):
    """The provenance record for one prompt, as a dict a person can read."""
    return {"schema": "nero.prompt_stamp/v1",
            "stamp": sha(body.rstrip("\n")),
            "prompt": prompt_rel,
            "manifest": manifest_rel,
            "built_from": {label: {"path": rel, "hash": h} for label, rel, h in sources},
            "rule": "the stamp is the sha256 of the prompt file's own text, first twelve characters; a body that no "
                    "longer hashes to it was edited by hand, and a built_from hash that no longer matches its source "
                    "means this text came from an older source and is stale"}


def write_sidecar(path, body, sources, manifest_rel=None, prompt_rel=None):
    """Write the provenance beside the prompt and return its path."""
    import json
    p = sidecar_path(path)
    with open(p, "w") as fh:
        json.dump(sidecar(body, sources, manifest_rel, prompt_rel), fh, indent=1)
        fh.write("\n")
    return p


def read_sidecar(path):
    """The sidecar for a prompt path, or None when it has none."""
    import json
    p = sidecar_path(path)
    if not os.path.exists(p):
        return None
    with open(p) as fh:
        return json.load(fh)


def split(text):
    """(header, body). A file with no header comes back as ("", text)."""
    if not text.startswith("STAMP "):
        return "", text
    i = text.find(HEADER_SEP)
    if i < 0:
        return "", text
    return text[:i], text[i + len(HEADER_SEP):]


def read_stamp(text):
    """The stamp a file's header claims, or None."""
    header, _ = split(text)
    if not header:
        return None
    first = header.splitlines()[0]
    return first.split()[1] if len(first.split()) > 1 else None


def read_sources(text):
    """{label: hash} as the header claims them."""
    header, _ = split(text)
    out = {}
    for line in header.splitlines():
        if line.startswith("BUILT FROM "):
            parts = line.split()
            out[parts[2]] = parts[3]
    return out


def verify(path, sources=None):
    """Problems with one file, as a list of sentences. Empty means the header agrees with the body and the sources.

    sources is a list of (label, repo-relative path, hash) as it is today, or None to check the body only.
    """
    problems = []
    text = open(path).read()
    header, body = split(text)
    if not header:
        return ["%s carries no stamp block: whoever holds it cannot tell which text it is" % path]
    claimed = read_stamp(text)
    # A trailing newline at the end of the file is not a change to the text: the stamp is taken over the body with it
    # removed, which is how the body is built, so a file that ends with or without one hashes to the same stamp.
    actual = sha(body.rstrip("\n"))
    if claimed != actual:
        problems.append("%s: header says %s, the body below it hashes to %s - the file was edited by hand"
                        % (path, claimed, actual))
    if sources:
        said = read_sources(text)
        for label, rel, h in sources:
            if said.get(label) != h:
                problems.append("%s: built from %s %s, but that file is now %s - the text is stale"
                                % (path, label, said.get(label, "(unnamed)"), h))
    return problems


if __name__ == "__main__":
    import sys
    for p in sys.argv[1:]:
        print("%s  stamp %s" % (p, read_stamp(open(p).read())))
