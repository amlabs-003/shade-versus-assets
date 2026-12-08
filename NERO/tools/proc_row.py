import json, os, sys, hashlib
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import frameops as F, rowspec as R
import matte_sheet as MS, matte_gate as MG, blade_material as BM

# One shared harness, and it refuses rather than drifting. The lane working copy in /downloads/work
# ran a bare luminance ramp for hours while this directory held the settled matte, and the frames
# came out with the figure's own highlights punched out. So the import is checked, not assumed: if
# matte_sheet resolves anywhere but next to this file, the run stops and says where it looked.
_EXPECT = os.path.realpath(os.path.join(HERE, "matte_sheet.py"))
_GOT = os.path.realpath(MS.__file__)
if _GOT != _EXPECT:
    raise SystemExit(f"refusing to run: matte_sheet resolved to {_GOT}, not the committed {_EXPECT}")
print(f"matte: {_GOT}")

WORK='/downloads/work'
def run(fam, anim, master):
    n=R.FRAMES[anim]; frames=[]; nums=[]; ok=True
    for i in range(1,n+1):
        raw=f"{WORK}/raw/{fam}_{anim}_{i:02d}.png"
        if not os.path.exists(raw): nums.append({"frame":i,"error":"missing"}); ok=False; continue
        rep={}
        # a render that arrives with its own alpha keeps it: re-keying a white composite of it would
        # throw that alpha away and solve the edge a second time. Only an opaque frame is keyed.
        _src=Image.open(raw).convert('RGBA'); _a=np.asarray(_src)[...,3]
        if _a.min()<250 and (_a<255).mean()>0.02:
            img=_src; mode='source_alpha'
        else:
            img=Image.fromarray(MS.matte(MS.load_ground(raw), rep), 'RGBA'); mode='white_composited'
        # the raw is kept beside the processed frame from here on: without it a delivered sheet can
        # only be counted, never attributed, which is how a keying fault reached a delivered row
        os.makedirs(f"{WORK}/raws_kept", exist_ok=True)
        kept=f"{WORK}/raws_kept/{fam}_{anim}_{i:02d}.png"
        if not os.path.exists(kept):
            import shutil; shutil.copy2(raw, kept)
        m=np.asarray(img)[...,3]>24
        rows=np.where(m.any(axis=1))[0]
        if len(rows)==0: nums.append({"frame":i,"error":"empty"}); ok=False; continue
        top,bot=int(rows[0]),int(rows[-1]); H=bot-top
        s=900.0/H
        im=img.resize((max(1,int(round(img.width*s))),max(1,int(round(img.height*s)))),Image.LANCZOS)
        m2=np.asarray(im)[...,3]>24; r2=np.where(m2.any(axis=1))[0]; c2=np.where(m2.any(axis=0))[0]
        cx=int(round((c2[0]+c2[-1])/2)); dx=512-cx; dy=int(round(F.GROUND_Y-r2[-1]))
        out=Image.new('RGBA',(1024,1024),(0,0,0,0)); out.alpha_composite(im,(dx,dy))
        p=f"{WORK}/proc/{fam}_{anim}_{i:02d}.png"; out.save(p)
        mm=F.measure(out)
        mg=MG.check(kept, p, pockets_px=rep.get('pocket_px',0), route=mode)
        gates={"bottom_ok":abs(mm['bottom_y']-968)<=2,"coverage_ok":0.12<=mm['coverage']<=0.40,
               "inside_canvas":mm['bbox'][0]>=0 and mm['bbox'][2]<=1023 and mm['bbox'][1]>=0,
               "matte_ok":mg['ok']}
        passed=all(gates.values()); ok=ok and passed
        frames.append(out)
        nums.append({"frame":i,"tag":f"{'SB' if fam=='shadow_blade' else 'TF'}-{anim}-F{i:02d}","path":p,
                     "key_mode":mode,"route":mode,"raw":kept,
                     "raw_sha256":hashlib.sha256(open(kept,'rb').read()).hexdigest(),
                     "natural_h":round(900.0/s,1),"scale":round(s,4),
                     "coverage":mm['coverage'],"bbox":mm['bbox'],"matte":mg,
                     "bottom_y":mm['bottom_y'],"head_w_info":mm['head_w'],
                     "sha256":hashlib.sha256(open(p,'rb').read()).hexdigest(),
                     "gates":gates,"passed":passed})
    sheet=f"{WORK}/sheets/anim_{fam}_{anim}_{n}x1024_v01.png"
    os.makedirs(f"{WORK}/sheets",exist_ok=True)
    if len(frames)==n:
        F.sheet(frames,sheet); F.contact(frames,f"{WORK}/contact_{fam}_{anim}.png")
    sprite=f"{REPO}/NERO/weapons/{fam}/t1/weapon_{fam}_t1_sprite_v01.png"
    bm_ok,bm=BM.check(fam,[x['path'] for x in nums if 'path' in x],sprite,repo_root=REPO)
    ok=ok and bm_ok
    res={"family":fam,"animation":anim,"frames":n,"sheet":sheet,"all_passed":ok,
         "blade_material":bm,"per_frame":nums}
    json.dump(res,open(f"{WORK}/row_{fam}_{anim}.json",'w'),indent=1)
    print(MG.line([x['matte'] for x in nums if 'matte' in x]))
    print(BM.line(bm))
    return res
if __name__=='__main__':
    masters=json.load(open(f"{WORK}/masters.json"))
    for anim in sys.argv[2:]:
        r=run(sys.argv[1],anim,masters[sys.argv[1]])
        print(r['animation'],r['frames'],'all_passed',r['all_passed'],
              [(p['frame'],p['coverage'],p['bottom_y'],'PASS' if p['passed'] else 'FAIL') for p in r['per_frame']])
