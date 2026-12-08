import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0,'/downloads/work')
from build_skill_tree import load_keyed, vgrad, font, FONT_B, FONT_R

A="/downloads/shade-versus-assets/NERO"
OUT=os.path.join(A,"ability","previews"); os.makedirs(OUT,exist_ok=True)

SHEETS={"second_wind":[("SECOND_WIND_TRIGGER",4),("SECOND_WIND_SURVIVE",6),("SECOND_WIND_RECOVERY",5)],
        "afterimage":[("AFTERIMAGE_DODGE",8)]}

FX_MAP={"second_wind":{3:"second_wind_activation",4:"second_wind_activation",7:"second_wind_aura",
                       8:"second_wind_aura",9:"second_wind_aura",10:"second_wind_aura",
                       12:"second_wind_recovery",13:"second_wind_recovery",14:"second_wind_recovery",15:"second_wind_recovery"},
        "afterimage":{2:"afterimage_flash",3:"afterimage_flash",4:"afterimage_trail",5:"afterimage_trail",6:"afterimage_trail",7:"afterimage_trail"}}

def frames(ability):
    out=[]
    for anim,n in SHEETS[ability]:
        p=os.path.join(A,"ability","anim","anim_ability_%s_%dx1024_v01.png"%(anim,n))
        sh=Image.open(p).convert("RGBA")
        for i in range(n): out.append(sh.crop((i*1024,0,(i+1)*1024,1024)))
    return out

def fx(name):
    return Image.open(os.path.join(A,"ability","effects","fx_ability_%s_v01.png"%name)).convert("RGBA")

def strip(ability, with_weapon=False, weapon=None, wparams=None):
    fs=frames(ability); n=len(fs)
    cols=min(n,8); cell=210; pad=24
    W=pad*2+cols*cell; H=pad*3+cell+70
    img=vgrad((W,H),(20,21,27),(8,9,12)).convert("RGBA"); d=ImageDraw.Draw(img)
    title="SECOND WIND" if ability=="second_wind" else "AFTERIMAGE"
    d.text((pad,H-46),"%s  ·  assembled preview  ·  %s"%(title,"weapon attached as a separate layer" if with_weapon else "no weapon visible (character layer only)"),
           font=font(FONT_B,22),fill=(226,230,238))
    d.text((pad,H-22),"ability frames + effect layers, 1024x1024 each, shared NERO rig, facing right",font=font(FONT_R,18),fill=(140,148,164))
    for i,f in enumerate(fs):
        f=f.copy()
        e=FX_MAP[ability].get(i+1)
        if e:
            f=Image.alpha_composite(f,fx(e))
        if with_weapon and weapon is not None:
            wf=weapon.copy()
            f=Image.alpha_composite(f,wf)
        th=f.resize((cell-6,cell-6),Image.LANCZOS)
        x=pad+(i%cols)*cell; y=pad+(i//cols)*(cell)
        img.alpha_composite(th,(x,y))
        d.text((x+4,y+2),"%d"%(i+1),font=font(FONT_B,16),fill=(210,214,224))
    return img.convert("RGB")

def weapon_layer(frame, dx, dy, rot, scale):
    w=load_keyed(os.path.join(A,"weapons","shadow_blade","t1","weapon_shadow_blade_t1_sprite_v01.png"))
    w=w.resize((round(w.width*scale),round(w.height*scale)),Image.LANCZOS)
    w=w.rotate(rot,expand=True,resample=Image.BICUBIC)
    canvas=Image.new("RGBA",(1024,1024),(0,0,0,0))
    canvas.alpha_composite(w,(dx,dy))
    return canvas

if __name__=="__main__":
    for ab in ("second_wind","afterimage"):
        strip(ab).save(os.path.join(OUT,"%s_preview_no_weapon_v01.png"%ab))
        # weapon attached on the final frame only, shown next to the bare frame
        fs=frames(ab); last=fs[-1]
        wl=weapon_layer(last, 470, 180, 8, 0.62)
        comp=Image.alpha_composite(last,wl)
        W,H=2048,1024
        out=Image.new("RGB",(W,H),(10,11,14))
        bgL=Image.new("RGB",(1024,1024),(24,26,32)); bgR=Image.new("RGB",(1024,1024),(24,26,32))
        bgL.paste(last,(0,0),last); bgR.paste(comp,(0,0),comp)
        out.paste(bgL,(0,0)); out.paste(bgR,(1024,0))
        d=ImageDraw.Draw(out)
        d.text((24,26),"no weapon",font=font(FONT_B,28),fill=(230,234,242))
        d.text((1048,26),"weapon attached at the grip (separate layer)",font=font(FONT_B,28),fill=(230,234,242))
        out.save(os.path.join(OUT,"%s_preview_with_weapon_v01.png"%ab))
    print("done", os.listdir(OUT))
