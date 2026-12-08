import math, rowspec as R

FRAMES = R.FRAMES

def prof(name, p):
    if name == 'IDLE': return 0.5*math.sin(2*math.pi*p)
    if name == 'WALK': return math.sin(2*math.pi*p)
    if name == 'RUN': return math.sin(2*math.pi*p)
    if name == 'BLOCK': return 0.35*math.sin(math.pi*p)
    if name == 'HIT':
        return -min(p/0.34,1.0) if p < 0.34 else -1.0+ (p-0.34)/0.66*1.3
    if name == 'ATTACK_1': return math.sin(math.pi*(p**0.65))
    if name == 'ATTACK_2': return math.sin(2*math.pi*p)*0.5 + 0.5*math.sin(math.pi*p)
    if name == 'SPECIAL_ATTACK': return math.sin(2*math.pi*p)
    if name == 'JUMP': return math.sin(math.pi*p)
    if name == 'FALL': return 1.0-p
    if name == 'GET_UP': return -1.0+2.0*p
    if name == 'DEATH': return p**0.8
    if name == 'VICTORY': return p**0.75
    raise KeyError(name)

G = {
 'IDLE':          ( 6, -5,  14,  4, -4,  10,  4,  5,  2,  4,  3,  -2),
 'WALK':          (14,-12,  30, 10,-10,  24, 12, 16,  3, 26, 15,  -6),
 'RUN':           (26,-22,  55, 20,-18,  44, 22, 30,  5, 48, 36, -12),
 'BLOCK':         ( 5, -6,  10,  4, -5,   8,  3,  4,  1,  3,  4,  -1),
 'HIT':           (-18, 20, -40,-14, 16, -30,-14, 10,-12,-10,-20,   8),
 'ATTACK_1':      (70,-40, 170, 45,-25, 120, 18, 12,  8, 40,120, -55),
 'ATTACK_2':      (78,-45, 190, 60,-35, 150, 26, 16,  9, 46,140, -60),
 'SPECIAL_ATTACK':(90,-55, 210, 70,-40, 170, 35, 22, 10, 55,160, -70),
 'JUMP':          (35,-30,  90, 25,-20,  70, 14, 55, -6, 12, 40, -25),
 'FALL':          (20,-15,  50, 15,-12,  40,-10, 40, -8, -6, 25,  20),
 'GET_UP':        (-25, 25, -80,-18, 20, -60,-55,-60, 10,-14, 18, -10),
 'DEATH':         (-60, 35,-120,-45, 30, -95,-70,-70, 14,-18,-30,  30),
 'VICTORY':       (85,-35, 200, 30,-20,  90,  8,  6,-10,  6, 60, -45),
}
OFFS = {n:i for i,n in enumerate(FRAMES)}

BASE = {
 'shadow_blade': dict(nsh=25, nel=55, nwr=430, fsh=10, fel=30, fwr=380, hip=8,  knee=18, head=4, ff=70, bf=-60, tip=(760,470)),
 'twin_fangs':   dict(nsh=30, nel=75, nwr=520, fsh=28, fel=70, fwr=510, hip=10, knee=22, head=3, ff=65, bf=-55, tip=(700,540)),
}

def frame_values(fam, anim, i):
    n = FRAMES[anim]; p = (i-1)/(n-1) if n > 1 else 0.0
    m = prof(anim, p); g = G[anim]; b = BASE[fam]; o = OFFS[anim]
    m2 = prof(anim, (p + 0.4) % 1.0) if fam == 'twin_fangs' else m
    v = {}
    v['nsh'] = round(b['nsh'] + g[0]*m + o*0.7, 1)
    v['nel'] = round(b['nel'] + g[1]*m + o*0.5, 1)
    v['nwr'] = round(b['nwr'] + g[2]*m + o*1.5)
    v['fsh'] = round(b['fsh'] + g[3]*m2 + o*0.5, 1)
    v['fel'] = round(b['fel'] + g[4]*m2 + o*0.4, 1)
    v['fwr'] = round(b['fwr'] + g[5]*m2 + o*1.2)
    v['hip']  = round(b['hip'] + g[6]*m + o*0.6, 1)
    v['knee'] = round(b['knee'] + g[7]*m + o*0.5, 1)
    v['head'] = round(b['head'] + g[8]*m, 1)
    v['ff']   = round(b['ff'] + g[9]*m*0.5)
    v['bf']   = round(b['bf'] - g[9]*m*0.5)
    v['tipx'] = round(b['tip'][0] + g[10]*m)
    v['tipy'] = round(b['tip'][1] + g[11]*m)
    return v

def travel(fam, anim, i):
    if i == 1: return None
    a = frame_values(fam, anim, i-1); b = frame_values(fam, anim, i)
    return (b['tipx']-a['tipx'], b['tipy']-a['tipy'])

def spec_line(fam, anim, i):
    v = frame_values(fam, anim, i); t = travel(fam, anim, i)
    wf = 'front' if v['ff'] >= BASE[fam]['ff'] else 'back'
    hands = ('near arm' if fam=='shadow_blade' else 'right-hand blade')
    farh  = ('free left arm' if fam=='shadow_blade' else 'left-hand blade')
    s = (f"LIMB SPEC, for this frame only, side view facing right, angles in degrees from the neutral joint: "
         f"{hands}: shoulder {v['nsh']:+.1f} raised forward, elbow {v['nel']:.1f} flexed, wrist {v['nwr']} px above the ground line; "
         f"{farh}: shoulder {v['fsh']:+.1f}, elbow {v['fel']:.1f}, wrist {v['fwr']} px above the ground line; "
         f"hip {v['hip']:.1f} flexed, knee {v['knee']:.1f} flexed, head pitched {v['head']:+.1f}; "
         f"front foot {v['ff']} px ahead of the body centre line, back foot {v['bf']} px behind it, weight over the {wf} foot; "
         f"weapon head at x={v['tipx']} px from the body centre line, y={v['tipy']} px above the ground line")
    if t: s += f", travelling {t[0]:+d} px horizontally and {t[1]:+d} px vertically from the previous frame"
    else: s += ", the first frame of the row, so it sets the weapon head position the rest of the row moves from"
    return s + "."

if __name__ == '__main__':
    for fam in ('shadow_blade','twin_fangs'):
        for anim in FRAMES:
            vals = [spec_line(fam,anim,i) for i in range(1,FRAMES[anim]+1)]
            assert len(set(vals)) == len(vals), (fam,anim,'duplicate frame spec')
        print(fam,'all rows have distinct per-frame specs')
    print(spec_line('shadow_blade','ATTACK_1',2))
    print(spec_line('twin_fangs','WALK',4))
