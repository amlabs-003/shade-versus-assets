"""Save a captured frame, refusing a capture whose bytes match another frame in the row.

A duplicate is the one defect that looks like success: it costs an image slot to discover and it shows
up as a zero adjacent step rather than as an error. Every frame's sha256 goes into the row's hash file
the moment it is saved, and a capture that matches any of them is refused before it reaches the row.
"""

def main():
    import hashlib, os, sys
    b64_path, row_dir, name = sys.argv[1], sys.argv[2], sys.argv[3]
    raw = open(b64_path, 'rb').read()
    import base64
    data = base64.b64decode(raw)
    h = hashlib.sha256(data).hexdigest()
    os.makedirs(row_dir, exist_ok=True)
    reg = os.path.join(row_dir, 'hashes.txt')
    seen = {}
    if os.path.exists(reg):
        for line in open(reg):
            k, _, v = line.strip().partition(' ')
            if k and v:
                seen[v] = k
    if h in seen and seen[h] != name:
        print(f"REFUSED {name}: identical to {seen[h]} ({h[:12]})")
        sys.exit(2)
    out = os.path.join(row_dir, name)
    open(out, 'wb').write(data)
    if h not in seen:
        with open(reg, 'a') as fh:
            fh.write(f"{name} {h}\n")
    print(f"saved {out} {len(data)} bytes sha256 {h[:12]}")


if __name__ == "__main__":
    main()
