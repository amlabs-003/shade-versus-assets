#!/usr/bin/env python3
"""Un-keyed white pocket detector.

RULE: a bare region count may never be reported. Every region carries a
`classification` field that starts as UNCLASSIFIED and must be set by a human
or an agent that has looked at the pixels. `report` refuses to print counts
while any region is UNCLASSIFIED.

usage:
  pocketscan.py scan   <root> [<root> ...]        -> writes <out>.json, prints nothing quotable
  pocketscan.py report <scan.json>                -> per-class table; exit 2 if any UNCLASSIFIED
"""
import sys, os, json, glob
import numpy as np
from PIL import Image
from scipy import ndimage

ST = np.array([[0,1,0],[1,1,1],[0,1,0]])
CLASSES = ('un-keyed-gap','white-costume','vfx-core','white-mask','UNCLASSIFIED')

def scan_file(p, floor=100):
    a = np.array(Image.open(p).convert('RGBA'))
    al = a[...,3]; mn = a[...,:3].min(2); mx = a[...,:3].max(2)
    m = (mn>=200)&(al==255)&((mx-mn)<=3)
    if not m.sum(): return []
    lab,_ = ndimage.label(m, structure=ST)
    sizes = np.bincount(lab.ravel())[1:]
    H,W = m.shape; out = []; objs = ndimage.find_objects(lab)
    for i in np.nonzero(sizes>=floor)[0]:
        sl = objs[i]; comp = (lab[sl]==i+1); size = int(sizes[i])
        y0,y1,x0,x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if y0==0 or x0==0 or y1==H or x1==W: continue
        pad = np.zeros((comp.shape[0]+2, comp.shape[1]+2), bool); pad[1:-1,1:-1] = comp
        ring = ndimage.binary_dilation(pad, np.ones((3,3),bool))[1:-1,1:-1] & ~comp
        ys,xs = np.nonzero(ring)
        if any(0<=y0+dy<H and 0<=x0+dx<W and al[y0+dy,x0+dx]<255 for dy,dx in zip(ys,xs)): continue
        out.append(dict(size=size, x=int(x0), y=int(y0), w=int(x1-x0), h=int(y1-y0),
                        classification='UNCLASSIFIED'))
    return sorted(out, key=lambda d:-d['size'])

def scan(roots):
    rows = []
    for root in roots:
        for p in sorted(glob.glob(f'{root}/**/*.png', recursive=True)):
            regs = scan_file(p)
            if regs: rows.append(dict(file=p, regions=regs))
    return rows

def report(path):
    rows = json.load(open(path))
    tally = {c:[0,0] for c in CLASSES}
    unclassified = 0
    for r in rows:
        for reg in r['regions']:
            c = reg.get('classification','UNCLASSIFIED')
            tally.setdefault(c,[0,0])
            tally[c][0] += 1; tally[c][1] += reg['size']
            if c == 'UNCLASSIFIED': unclassified += 1
    print(f"{'class':18s} {'regions':>8s} {'px':>9s}")
    for c,(n,px) in tally.items():
        if n: print(f"{c:18s} {n:8d} {px:9d}")
    if unclassified:
        print(f"\nHALT: {unclassified} region(s) UNCLASSIFIED. A region count may not be quoted until")
        print("every region has a class. Open the pixels and set classification in the JSON.")
        return 2
    print("\nAll regions classified. Counts above are quotable with their class, never bare.")
    return 0

if __name__ == '__main__':
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    mode = sys.argv[1]
    if mode == 'scan':
        rows = scan(sys.argv[2:])
        out = sys.argv[2].rstrip('/') + '_scan.json'
        json.dump(rows, open(out,'w'), indent=1)
        print(f"wrote {out}: {sum(len(r['regions']) for r in rows)} regions, all UNCLASSIFIED by default")
    elif mode == 'report':
        sys.exit(report(sys.argv[2]))
    else:
        print(__doc__); sys.exit(1)
