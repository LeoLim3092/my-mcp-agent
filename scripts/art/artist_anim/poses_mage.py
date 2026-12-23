# Mage: new attack (cast a bolt) and skill (psionic charge). sw = staff direction, bottom to top.
st_=dict(ftL=off(JM["ankL"],.02,-.02),ftR=off(JM["ankR"],-.04,.10),epR=(-1,.5,-.4),epL=(1,.4,-.4))
lg=dict(ftL=off(JM["ankL"],.01,.05),ftR=off(JM["ankR"],-.05,.12),fqR=(15,0,-15),epR=(-1,.5,-.4),epL=(1,.4,-.4))
P["attack"]=[
 dict(pel=(0,.04,-2*PX),spineQ=(4,0,-14),hR=(-.30,.04,.80),sw=(0,.30,.95),swn=(-1,0,0),hL=(.30,-.18,.92),orb=(0,.04,PX*1),**st_),
 dict(pel=(0,.07,-3*PX),spineQ=(10,0,-24),hR=(-.28,.10,.84),sw=(.05,.50,.86),swn=(-1,0,0),hL=(.34,-.06,1.02),orb=(0,.08,PX*2),**st_),
 dict(pel=(0,.0,-2*PX),spineQ=(-12,0,10),hR=(-.24,-.16,1.00),sw=(.20,-.30,.93),swn=(-1,0,0),hL=(.32,.02,.86),orb=(0,-.05,-PX),**lg),
 dict(pel=(0,.0,-2*PX),spineQ=(-14,0,12),hR=(-.24,-.18,1.00),sw=(.22,-.33,.92),swn=(-1,0,0),hL=(.32,.04,.84),orb=(0,-.06,0),**lg),
 dict(pel=(0,-.02,-3*PX),spineQ=(-10,0,8),hR=(-.24,-.16,.98),sw=(.18,-.28,.94),swn=(-1,0,0),hL=(.32,.0,.82),orb=(0,-.03,PX),**lg),
 dict(pel=(0,.02,-1*PX),spineQ=(-2,0,0),hR=(-.32,-.06,.78),sw=(0,.05,1),swn=(-1,0,0),hL=(.34,-.04,.76),**st_)]
sk_=dict(ftL=off(JM["ankL"],.04,.0),ftR=off(JM["ankR"],-.06,.06),epR=(-1,.5,-.4),epL=(1,.4,-.4))
P["skill"]=[
 dict(pel=(0,0,-4*PX),spineQ=(-10,0,0),hR=(-.20,-.26,.80),sw=(0,-.05,1),swn=(-1,0,0),hL=(.18,-.28,.80),orb=(0,0,0),**sk_),
 dict(pel=(0,0,-2*PX),spineQ=(-2,0,0),hR=(-.26,-.16,.98),sw=(0,0,1),swn=(-1,0,0),hL=(.42,-.06,1.00),orb=(0,0,.06),**sk_),
 dict(pel=(0,0,0),spineQ=(4,0,0),hR=(-.28,-.10,1.10),sw=(.05,.02,1),swn=(-1,0,0),hL=(.20,-.14,1.36),orb=(0,0,.12),**sk_),
 dict(pel=(0,0,-PX),spineQ=(4,0,0),hR=(-.28,-.10,1.08),sw=(.05,.02,1),swn=(-1,0,0),hL=(.20,-.14,1.36),orb=(0,0,.14),**sk_)]
for _i,_p in enumerate(P["idle"]): _p["orb"]=(0,0,PX*[0,1,2,1][_i])
for _i,_p in enumerate(P["walk"]): _p["orb"]=(0,0,PX*[0,1,2,1][_i%4])
for _p in P["hurt"]: _p["orb"]=(0,-.04,-.03)
for _p in P["dead"]: _p["orb"]=(0,-.10,-.20)
for _p in P["attack"]+P["skill"]: _p["hsz"]=.03; _p["hsx"]=0

# S and N views: the staff leans outboard so the flash clears the face and the bolt has room
P["attack_v"]=[dict(_p) for _p in P["attack"]]
for _i,_s in ((2,(-.40,-.28,.87)),(3,(-.42,-.31,.85)),(4,(-.38,-.26,.89))): P["attack_v"][_i]["sw"]=_s
ACT=ACT+["attack_v"]
