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
    """The header block and the body as one file.

    sources is a list of (label, repo-relative path, hash). manifest_rel is where else the stamp is recorded, or None
    when the file is the only record of it.
    """
    body = body.rstrip("\n")
    lines = ["STAMP " + sha(body),
             "This is the sha256 of the text below this block, first twelve characters."]
    if manifest_rel:
        lines.append("The same number is recorded in " + manifest_rel + ".")
    lines.append("If it and the text below disagree, the file was edited by hand: rebuild it rather than drawing from it.")
    for label, rel, h in sources:
        lines.append("BUILT FROM %s %s (%s). If that is not the current hash of that file, this text came from an"
                     % (label, h, rel))
        lines.append("older source and is stale: rebuild it before drawing from it.")
    return "\n".join(lines) + HEADER_SEP + body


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
