# Ranger: attack (shoulder, aim, fire, recoil, recover) and skill (braced charged shot), one action per view.
# AY = aim yaw in degrees, + = towards the character's right. Rifle lengths along the barrel from the butt: RL total, RG grip, RF fore-end.
RL,RG,RF=.84,.21,.48
AY=dict(s=22,sw=0,w=-8,nw=-28,n=38); RB={}
def apose(yaw,pit=0.,back=0.,low=0.,lean=-6,pel=(0,.05,-2*PX),crouch=0):
    r=math.radians(yaw); cp=math.cos(pit); u=V((-math.sin(r)*cp,-math.cos(r)*cp,math.sin(pit))); up=(V((0,0,1))-u*u.z).normalized()
    p=dict(pel=pel,hipQ=(0,0,max(-25,-8-yaw*.4)),spineQ=(lean,0,max(-48,min(4,-26-yaw*.8))),epR=(-1,.5,-.5),epL=(.6,.2,-1),hsx=0,
        ftL=off(L0,.02+crouch*.6,crouch*.8),ftR=off(R0,-.05-crouch,.13),fqR=(8,0,-25))
    D=solve(p); sR=D["spine"]@J["shoR"]; sL=D["spine"]@J["shoL"]; side=V((math.cos(r),-math.sin(r),0))   # to the character's left of the barrel
    b=sR+side*.10+u*(.03-back-(.03 if yaw==AY["w"] else 0))+V((0,0,-.07-low)); g=b+u*RG-up*.02; f=b+u*RF-up*.03
    p["hR"]=tuple(g-(g-sR).normalized()*.055); p["hL"]=tuple(f-(f-sL).normalized()*.05); p["hsz"]=-DSH["R"].z
    p["sw"]=tuple(u); p["swn"]=tuple(up); return p
P["hurt"][1]["ftL"]=off(L0,.02,.02)   # sw foot clear of the cell edge
ACT=[a for a in ACT if a not in("attack","skill")]
for _d,_y in AY.items():
    P["attack_"+_d]=[apose(_y*.5,-.33 if _d in("s","sw") else -.55,0,.14,-2),apose(_y,.0,0,0,-8),apose(_y,.04,.02,0,-7),apose(_y,.22,.08,-.01,6,(0,.09,-2*PX)),apose(_y,.08,.04,0,-2,(0,.07,-2*PX)),apose(_y*.6,-.45,0,.12,-3)]
    c=dict(crouch=.05)
    P["skill_"+_d]=[apose(_y,-.12,0,.02,-6,(0,.05,-4*PX),**c),apose(_y,0,0,0,-12,(0,.05,-7*PX),**c),apose(_y,0,0,0,-12,(0,.05,-7*PX),**c),apose(_y,.02,.02,0,-11,(0,.055,-7*PX),**c)]
    ACT+=["attack_"+_d,"skill_"+_d]
