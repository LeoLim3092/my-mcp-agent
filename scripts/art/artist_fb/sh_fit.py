CH,CW=118,106; y0c=10; x0c=11; cv=np.tile(BG,((CH+14)*5,CW*10+10,1)); poke={}; HT={}
for si,sex in enumerate("mf"):
    for r,(nm,w,b,f,h,hat) in enumerate(SETS[sex]):
        text(cv,sex+" "+nm,si*(CW*5+10)+4,r*(CH+14)+2)
        for di,d in enumerate(DN):
            s=np.zeros((128,128,4),np.float32); back=d in("nw","n")
            if w and not back: over(s,get(sex,w,d))
            over(s,get(sex,"body_base",d))
            cov=np.zeros((128,128),bool)
            for x in b: a=get(sex,x,d); over(s,a); cov|=a[...,3]>.5
            raw=load_rgba(FB+f"raw_{sex}_body_base_idle_{d}_00.png"); bodyvis=(raw[...,3]>.5)&~cov; suit=bodyvis&(raw[...,0]<0.4)
            for x in (["hat_"+hat] if hat else [])+["hair_"+h]+([w] if w else []): suit&=~(get(sex,x,d)[...,3]>.5)
            if nm in("warrior","mage","ranger") or 1: poke.setdefault(f"{sex} {nm}",[]).append(int(suit.sum()))
            for x in ["face_"+f,"hair_"+h]+(["hat_"+hat] if hat else []): over(s,get(sex,x,d))
            if w and back: over(s,get(sex,w,d))
            rw=np.where((s[...,3]>.5).any(1))[0]; HT.setdefault(sex+" "+nm,[]).append(int(rw[-1]-rw[0]+1)) if d=="s" else 0
            y=r*(CH+14)+13; X=si*(CW*5+10)+di*CW; over(cv[y:y+CH,X:X+CW],s[y0c:y0c+CH,x0c:x0c+CW])
save_rgba(cv,OUT+"fit_check.png"); print("heights S",json.dumps(HT)); print("suit px visible S,SW,W,NW,N",json.dumps(poke))
meta(cols={k:len(v) for k,v in COL.items()},bad=BAD,secs=round(time.time()-t0,1))

cv=np.tile(BG,(276,512,1))
for i,sex in enumerate("mf"):
    for j,d in enumerate(("s","sw")):
        s=np.zeros((128,128,4),np.float32)
        for x in ("body_base","outfit_warrior","face_"+SETS[sex][0][3],"hair_"+SETS[sex][0][4],"hat_warrior_helmet","weapon_warrior"): over(s,get(sex,x,d))
        X=i*256+j*128; text(cv,f"{sex} {d}",X+4,1); over(cv[12:140,X:X+128],s)
        s=np.zeros((128,128,4),np.float32)
        for x in ("body_base","weapon_warrior"): over(s,get(sex,x,d))
        over(cv[146:274,X:X+128],s)
save_rgba(cv,OUT+"sword_hand_check.png"); print("after sword",BAD)
