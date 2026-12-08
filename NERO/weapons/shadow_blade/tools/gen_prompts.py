import sys, os, json
sys.path.insert(0,'/downloads/work')
import rowspec as R, limbspec as L
REPO='/downloads/nero/shade-versus-assets/NERO/weapons'
TAG={"shadow_blade":"SB","twin_fangs":"TF"}
IDENT=("NERO identity and costume come from reference image 1: spiky black hair with a violet edge light, face held in shadow with "
 "no readable features, layered matte black plate with thin gold fracture lines, red rim light on the near side, violet rim light "
 "on the far side, ragged waist wrap and torn cloth skirt strips, spiked pauldron on the right shoulder, spiked shin plates, dark boots.")
WEAP={"shadow_blade":("The weapon is the single-handed sword from reference image 3, gripped in his right hand, the hand and the sword "
 "kept as separate shapes, never fused; his left hand is free."),
 "twin_fangs":("The weapons are the pair of compact curved daggers from reference image 3, one in each hand, both hands and both "
 "blades moving independently, both blades visible, never drawn as one sword, hands and daggers kept as separate shapes.")}
RULES=("RULES, read before generating:\n"
 "1. ONE POSE PER GENERATION. Never ask for a grid, a strip, a sheet or several frames in one image. One frame, one call.\n"
 "2. BACKGROUND IS FLAT PURE WHITE #FFFFFF. Green plate comes back black on these prompts, and a dark background cannot be keyed "
 "without eating his interior, because he is nearly as dark as the plate. Hand the render back unkeyed: no masking, no "
 "cut-out, no transparency, the white stays white. The matte is applied downstream, and a frame that keys itself punches "
 "holes in his own highlights.\n"
 "3. REFERENCE ORDER: image 1 = approved NERO reference (identity and costume), image 2 = the family master (scale, framing, "
 "camera, ground line), image 3 = the tier-1 weapon sprite (weapon construction).\n"
 "4. THE POSE COMES FROM THE LIMB SPEC NUMBERS BELOW, NOT FROM A MOOD WORD. If the generated body does not match the shoulder, "
 "elbow, wrist, hip, knee, foot and weapon head values, the frame is wrong even if it looks good.\n"
 "5. AFTER GENERATING, check the silhouette edge at 100 percent on a dark canvas, not on the plate colour. A halo shows there "
 "and nowhere else.\n")
BG=("BACKGROUND: flat solid pure white #FFFFFF, plain white studio backdrop filling the whole frame behind the character, no shadow, "
 "no floor, no glow, no text, no border, no other objects.")
n=0
for fam,spec in (("shadow_blade",R.SB),("twin_fangs",R.TF)):
    for d in (f'{REPO}/{fam}/prompts', '/downloads/work/prompts'):
        os.makedirs(d,exist_ok=True)
    for anim,poses in spec.items():
        total=L.FRAMES[anim]
        for i,pose in enumerate(poses,1):
            tag=f"{TAG[fam]}-{anim}-F{i:02d}"
            body=(f"[{tag}] NERO / {fam} / {anim} frame {i} of {total}\n{RULES}\n"
                  f"Single 2D fighting-game animation frame, side view, character facing the RIGHT edge of the image, same character, "
                  f"same costume, same scale and same framing as reference image 2.\n{IDENT} {WEAP[fam]}\n"
                  f"POSE: {pose}.\n{L.spec_line(fam,anim,i)}\n{BG}\nWhole figure inside the frame, feet on the same ground line as "
                  f"reference image 2, same character size as reference image 2.\n")
            for d in (f'{REPO}/{fam}/prompts', '/downloads/work/prompts'):
                open(f'{d}/{tag}.txt','w').write(body)
            n+=1
print('wrote',n,'prompt files in both places')
