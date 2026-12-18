P={}; L0,R0=JM["ankL"],JM["ankR"]
def off(b,x=0,y=0,z=0): return (b[0]+x,b[1]+y,b[2]+z)
# ---- idle: breathing bob, 0 -1 -2 -1 px, feet fixed
P["idle"]=[]
for c,h in ((0,0),(-1,0),(-1,-1),(-1,0)):
    P["idle"].append(dict(pel=(0,0,h*PX),chest=(0,0,c*PX),ftL=off(L0,.005),ftR=off(R0,-.005),
        hL=(.355-.006*c,-.05,.725+(c+h)*PX*1.0),hR=(-.355+.006*c,-.05,.725+(c+h)*PX*1.0)))
# ---- walk: 0 contact, 1 down, 2 passing, 3 up, then mirrored
P["walk"]=[]
STR=.13; BY=.06
LEG=[(-STR,0,-14),(-STR/2,0,0),(0,0,0),(STR/2,0,0),(STR,.05,26),(.13,.15,45),(-.02,.18,12),(-.15,.08,-12)]   # y, lift, foot pitch
BOB=[-2,-3,-1,0]*2; ARM=[1,.8,.1,-.6,-1,-.8,-.1,.6]
for f in range(8):
    p=dict(pel=(0,.045,BOB[f]*PX)); t=ARM[f]
    p["hipQ"]=(0,0,-9*t); p["spineQ"]=(-5,0,12*t)
    for k,s,ph in (("L",1,0),("R",-1,4)):
        y,z,a=LEG[(f+ph)%8]; b=JM["ank"+k]; p["ft"+k]=(b[0]*.88,y+BY,b[2]+z); p["fq"+k]=(a,0,0); p["kp"+k]=(s*.1,-1,0)
        w=t*s                                              # L leg forward (t=1): L arm back, R arm forward
        p["h"+k]=(s*(.345-.05*max(0,-w)),.06+.24*w if w>0 else .04+.28*w,.74+BOB[f]*PX+(.02 if w>0 else .10)*abs(w)); p["ep"+k]=(s*.35,1,-.2)
    P["walk"].append(p)
# ---- attack: wind-up, full wind-up, swing, contact, follow-through, recovery
wide=dict(ftL=off(L0,.02,-.01),ftR=off(R0,-.08,.18),fqR=(0,0,-25))
lunge=dict(ftL=off(L0,.00,-.04),ftR=off(R0,-.06,.15),fqR=(22,0,-20))
P["attack"]=[
 dict(pel=(0,.09,-3*PX),hipQ=(0,0,-12),spineQ=(-4,0,-22),hR=(-.40,-.02,.84),epR=(-1,.6,-.4),sw=(-.06,.14,.98),swn=(-.3,-1,0),hL=(.24,-.20,.84),epL=(1,.3,-.5),**wide),
 dict(pel=(0,.13,-4*PX),hipQ=(0,0,-20),spineQ=(10,0,-42),hR=(-.32,-.03,.75),epR=(-1,.6,-.5),sw=(-.38,.30,.87),swn=(.6,-1,.6),hL=(.18,-.24,.95),epL=(1,.3,-.5),**wide),
 dict(pel=(0,.03,-4*PX),hipQ=(-5,0,10),spineQ=(-14,0,5),hR=(-.25,-.04,.83),epR=(-1,.6,-.2),sw=(-.42,-.56,.71),swn=(-.6,.4,-.3),hL=(.40,.04,.82),epL=(1,.6,-.3),**lunge),
 dict(pel=(0,.02,-5*PX),hipQ=(0,0,18),spineQ=(-18,0,35),hR=(-.15,-.27,.80),epR=(-1,-.2,-.3),sw=(.93,.06,-.10),swn=(0,-.5,1),hL=(.44,.16,.86),epL=(1,.6,-.3),**lunge),
 dict(pel=(0,.03,-5*PX),hipQ=(0,0,24),spineQ=(-12,0,48),hR=(.02,-.26,.90),epR=(-1,-.4,-.3),sw=(.72,.62,-.20),swn=(0,-.3,1),hL=(.42,.24,.88),epL=(1,.6,-.3),**lunge),
 dict(pel=(0,.07,-2*PX),hipQ=(0,0,0),spineQ=(-3,0,-6),hR=(-.40,-.10,.80),epR=(-1,.5,-.3),sw=(-.04,.10,.99),swn=(-.2,-1,0),hL=(.38,-.04,.78),**wide)]
# ---- skill: gather, raise, charge, charge peak
sk=dict(ftL=off(L0,-.005,.02),ftR=off(R0,-.08,.08),epR=(-1,.5,-.4),epL=(1,.4,-.4))
P["skill"]=[
 dict(pel=(0,0,-5*PX),spineQ=(-12,0,10),hR=(-.16,-.36,.70),sw=(.62,.22,.75),swn=(0,-1,.2),hL=(.10,-.36,.66),**sk),
 dict(pel=(0,0,-3*PX),spineQ=(-4,0,-8),hR=(-.32,-.28,.84),sw=(.12,.10,.98),swn=(0,-1,.1),hL=(.30,-.26,.84),**sk),
 dict(pel=(0,0,-1*PX),spineQ=(5,0,-16),hR=(-.40,-.18,.97),sw=(.20,.10,.97),swn=(0,-1,.1),hL=(.46,-.08,.92),**sk),
 dict(pel=(0,0,-2*PX),spineQ=(5,0,-16),hR=(-.40,-.18,.95),sw=(.20,.10,.97),swn=(0,-1,.1),hL=(.48,-.06,.90),**sk)]
# ---- hurt: fixed head tilt QH in both frames
QH=eul(-16,0,8)
P["hurt"]=[
 dict(pel=(0,.05,-2*PX),hipQ=(8,0,0),spineQ=(20,0,8),headQ=QH,ftL=off(L0,.02,-.04,.04),fqL=(-20,0,0),ftR=off(R0,-.05,.10),hL=(.46,-.16,.90),hR=(-.46,-.14,.94),epL=(1,.6,-.6),epR=(-1,.6,-.6)),
 dict(pel=(0,.03,-3*PX),hipQ=(4,0,0),spineQ=(-8,0,6),headQ=QH,ftL=off(L0,.02,-.02),ftR=off(R0,-.05,.10),hL=(.30,-.22,.80),hR=(-.34,-.18,.76),epL=(1,.6,-.4),epR=(-1,.6,-.4))]
# ---- dead: on the back, head away from the feet, chest propped on the power pack
QL=eul(-94,45,8)
P["dead"]=[dict(pel=(0,-.12,-.50),hipQ=(88,0,0),spineQ=(88,0,4),neck=(0,.02,-.03),headQ=QL,ftL=(.22,-.80,.12),ftR=(-.17,-.80,.12),fqL=(-75,0,28),fqR=(-75,0,-22),kpL=(.3,0,1),kpR=(-.3,0,1),hL=(.50,.22,.15),hR=(-.50,-.02,.15),epL=(1,0,.3),epR=(-1,0,.3))]
for _i,_p in enumerate(P["attack"]):
    if _i in(3,4): _p["hsx"]=.03; _p["hsz"]=(-.01,-.04)[_i-3]
ACT=["idle","walk","attack","skill","hurt","dead"]
