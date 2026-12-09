import numpy as np, sys, os, json, hashlib
from PIL import Image
sys.path.insert(0,'NERO/tools')
import band_motion as BM
import argparse
_ap = argparse.ArgumentParser(
    description="Key a drawing and fit it to the master grid. The raw is whatever the drawing produced; "
                "it is not assumed to live at one path.")
_ap.add_argument("family", help="weapon family, e.g. soul_reaper")
_ap.add_argument("--raw", default=None,
                 help="path to the drawing to prepare. Defaults to the family's convention path "
                      "NERO/raws/<family>/MASTER/01_raw.png, which a test drawing kept in a "
                      "subdirectory will not be at, so pass it explicitly.")
_args = _ap.parse_args()
fam = _args.family
raw_path = _args.raw or ('NERO/raws/%s/MASTER/01_raw.png' % fam)
if not os.path.exists(raw_path):
    sys.exit("prep_master: no drawing at %s. Pass --raw <path>; the convention path is only a default."
             % raw_path)
print("raw:", raw_path)
raw=Image.open(raw_path).convert('RGB')
a=np.array(raw).astype(np.int16); L=a.mean(axis=2)
alpha=np.clip((250.0-L)/(250.0-238.0)*255.0,0,255).astype(np.uint8)
frame=np.dstack([np.array(raw),alpha])
base=Image.fromarray(frame,'RGBA'); w,h=base.size
def compose(s):
    im2=base.resize((int(round(w*s)),int(round(h*s))),Image.LANCZOS)
    a2=np.array(im2)
    cols=np.where((a2[:,:,3]>24).any(axis=0))[0]; cx=(cols.min()+cols.max())//2
    m2,_=BM.body_mask(a2,family=fam); bys=np.where(m2)[0]
    out=Image.new('RGBA',(1024,1024),(0,0,0,0))
    out.paste(im2,(512-cx, 968-bys.max()),im2)
    oa=np.array(out); mb,_=BM.body_mask(oa,family=fam); by=np.where(mb)[0]
    return out,(by.max()-by.min())
s=0.53
for i in range(6):
    out,bh=compose(s)
    if abs(bh-804)<=2: break
    s*=804.0/bh
os.makedirs('NERO/weapons/%s'%fam,exist_ok=True)
p='NERO/weapons/%s/master_%s.png'%(fam,fam)
out.save(p)
oa=np.array(out); ys,xs=np.where(oa[:,:,3]>24)
mb,_=BM.body_mask(oa,family=fam); by=np.where(mb)[0]; bx=np.where(mb)[1]
print(fam,'scale %.5f'%s,'body h',by.max()-by.min(),'body y',by.min(),by.max(),'alpha x',xs.min(),xs.max(),'y',ys.min(),ys.max())
print('wrote',p,out.size,out.mode,'sha256',hashlib.sha256(open(p,'rb').read()).hexdigest()[:16])
