for r in REST: PF.setdefault(r,list(FAM))
PF["gloves_tech_gauntlet"]=["white","gun","cyan"]; PF["hat_headset_band"]=["white","gun","lime"]
n=len(REST); cols=8; CH,CW=118,100; R=-(-n//cols); cv=np.tile(BG,(R*2*(CH+8),cols*2*CW//1,1))
for sx,sex in enumerate("mf"):
    for i,r in enumerate(REST):
        for j,d in enumerate(("s","sw")):
            s=np.zeros((128,128,4),np.float32); over(s,get(sex,"body_base",d))
            if r[:3] in("hat","hai","ear"): over(s,get(sex,"face_calm" if sex=="m" else "face_bright",d))
            over(s,get(sex,r,d)); y=(i//cols*2+sx)*(CH+8); x=(i%cols*2+j)*CW; over(cv[y+8:y+8+CH,x:x+CW],s[10:128,14:114])
        if not sx: text(cv,r,(i%cols)*2*CW+2,i//cols*2*(CH+8)+1,k=1)
save_rgba(cv,OUT+"refit_check_rest.png"); meta(bad=BAD,over12=[k for k,v in COL.items() if len(v)>12],n=n,secs=round(time.time()-t0,1))
from itertools import product
top={}
for sex in "mf":
    for r in REST+["hair_spiky","hair_undercut_uh","hair_twin_tails"]:
        if r[:3] not in("hai","hat"): continue
        try: a=get(sex,r,"s")
        except Exception: continue
        top[sex+" "+r]=int(np.where((a[...,3]>.5).any(1))[0][0])
fl=max(int(np.where((get("m",b,"s")[...,3]>.5).any(1))[0][-1]) for b in("outfit_warrior","outfit_mage","outfit_ranger","feet_sneakers","feet_combat_boots","feet_mag_boots"))
print("lowest boot row m",fl,"heights>102:",{k:fl-v+1 for k,v in top.items() if k[0]=="m" and fl-v+1>102},"sword m",fl-int(np.where((get("m","weapon_warrior","s")[...,3]>.5).any(1))[0][0])+1)
