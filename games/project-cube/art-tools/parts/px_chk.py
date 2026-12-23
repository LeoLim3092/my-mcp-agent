SH={}
def sheet(n,mask=False):
    k=(n,mask)
    if k not in SH: SH[k]=(loadA(PI+f"{'mask' if mask else 'sheet'}_{SX}_{CLS}_{n}.png")*255+.5).astype(np.uint8)
    return SH[k]
POSE={"hurt":"hurt","dead":"lying"}; FLK={"hurt":1,"lying":2,"upright":0}
def cell(n,a,d,i): y=(ACTS.index(a)*5+DN.index(d))*128; return sheet(n)[y:y+128,i*128:i*128+128]
def headcell(n,a,d,i,mask=False):
    ps=POSE.get(a,"upright"); dx,dy=AJ[f"{a}_{d}_{i:02d}"]["head_offset"]; x=DN.index(d)*128; row=FLK[ps]
    if not mask:
        if a=="hurt" and i==0: row=3
        if a=="idle" and i in(0,1,3) and sheet(n)[512:,:,3].any(): row=4 if i==0 else 5
    return sh(sheet(n,mask)[row*128:row*128+128,x:x+128],dy,dx)
def ov(s,a): m=a[...,3]>127; s[m]=a[m]
comp_over=1; OVER={"zip_jacket","crew_tee","armored_vest"}   # tops with a sleeves-only sheet
BODYO=["feet","bottom","top","belt","gloves","necklace"]
def wfirst(a,d,i):
    if CLS=="ranger" and a=="dead": return True   # approved stacks: rifle under the body (the JSON says last in nw and n)
    return AJ[f"{a}_{d}_{i:02d}"]["weapon_draw"]=="first"
def comp(eq,a,d,i,upto=None):
    """eq: slot -> item name (without slot); outfit hides top/bottom/gloves/feet"""
    s=np.zeros((128,128,4),np.uint8); w=cell("weapon_"+CLS,a,d,i); wf=wfirst(a,d,i)
    if wf: ov(s,w)
    ov(s,cell("body_base",a,d,i))
    if eq.get("outfit"): ov(s,cell("outfit_"+eq["outfit"],a,d,i))
    for k in BODYO:
        if eq.get(k) and not (eq.get("outfit") and k in("feet","bottom","top","gloves")): ov(s,cell(f"{k}_{eq[k]}",a,d,i))
        if k=="belt" and eq.get("belt") and comp_over and not eq.get("outfit") and eq.get("top") in OVER: ov(s,cell(f"top_{eq['top']}_over",a,d,i))
    if eq.get("face"): ov(s,headcell("face_"+eq["face"],a,d,i))
    if eq.get("hair"):
        h=headcell("hair_"+eq["hair"],a,d,i).copy()
        if eq.get("hat"): h[headcell("hat_"+eq["hat"],a,d,i,True)[...,3]>127]=0
        ov(s,h)
    for k in("earrings","hat"):
        if eq.get(k): ov(s,headcell(f"{k}_{eq[k]}",a,d,i))
    if CLS=="mage":
        o=cell("orb_mage",a,d,i)
        if d=="n" or (d=="nw" and a=="dead"): m=(o[...,3]>127)&(s[...,3]<127); s[m]=o[m]
        else: ov(s,o)
    if not wf: ov(s,w)
    return s
def saveU(a,p): saveA(a.astype(np.float32)/255,p)
COVERI={"cap_visor","beanie","warrior_helmet"}|({"ranger_hood"} if not FEM else set())
APP={("warrior","m"):dict(outfit="warrior",face="determined",hair="messy_medium_uh",hat="warrior_helmet"),("warrior","f"):dict(outfit="warrior",face="bright",hair="high_ponytail_uh",hat="warrior_helmet"),
 ("mage","m"):dict(outfit="mage",face="visor_eye",hair="slick_back"),("mage","f"):dict(outfit="mage",face="cool",hair="side_ponytail"),
 ("ranger","m"):dict(outfit="ranger",face="scarred",hair="side_part_uh",hat="ranger_hood"),("ranger","f"):dict(outfit="ranger",face="freckled",hair="pixie",hat="ranger_hood")}[CLS,SX]
# checks on every sheet of one set + random stacks
import random
PAL={tuple(x) for x in np.round(master*255).astype(int).tolist()}; fl=sorted(glob.glob(PI+f"*_{SX}_{CLS}_*.png")); bad=[]; emp={}; ns={}; cmax=0
def ncol(x): v=x[x[...,3]>127][:,:3]; return {tuple(c) for c in np.unique(v,axis=0).tolist()}
for f in fl:
    b=os.path.basename(f)[:-4]; mk=b.startswith("mask"); n=b.split(f"_{SX}_{CLS}_")[1]; slot=n.split("_")[0]; A=(loadA(f)*255+.5).astype(np.uint8); key=("mask" if mk else slot+("_uh" if n.endswith("_uh") else "")); ns[key]=ns.get(key,0)+1; hd=slot in("face","hair","hat","earrings")
    want=(384,640) if mk else (768,640) if hd else (3840,1024)
    if A.shape[:2]!=want: bad.append((b,"size",A.shape)); continue
    if not set(np.unique(A[...,3]))<={0,255}: bad.append((b,"alpha"))
    R,C=A.shape[0]//128,A.shape[1]//128; T_=A.reshape(R,128,C,128,4).transpose(0,2,1,3,4)
    if not mk:
        al=T_[...,3]>0; ed=al[:,:,0].any(-1)|al[:,:,-1].any(-1)|al[:,:,:,0].any(-1)|al[:,:,:,-1].any(-1)
        if ed.any(): bad.append((b,"edge",np.argwhere(ed).tolist()[:6]))
        if ncol(A)-PAL: bad.append((b,"palette",list(ncol(A)-PAL)[:3]))
        if hd: main,spec=A[:384],A[384:]
        else: sp=np.zeros((R,C),bool); sp[0:5]=1; sp[20:25,0]=1; main,spec=T_[~sp],T_[sp]
        c1,c2=len(ncol(main)),max(len(ncol(A[384:512])),len(ncol(A[512:]))) if hd else 0; cmax=max(cmax,c1)
        if c1>12: bad.append((b,"colours",c1))
        if c2>12 and hd: bad.append((b,"glow/flash colours",c2))
        ne=T_[...,3].any((2,3))
        if hd: e=[f"{'up hurt ly fl p0 p1'.split()[r]}_{DN[c]}" for r in range(4 if not ne[4:].any() else 6) for c in range(5) if not ne[r,c]]
        else: e=[f"{a}_{d}_{i}" for ai,a in enumerate(ACTS) for di,d in enumerate(DN) for i in range(NF[a]) if not ne[ai*5+di,i]]; ex=[1 for ai,a in enumerate(ACTS) for di in range(5) for i in range(NF[a],8) if ne[ai*5+di,i]]; bad+= [(b,"extra cells")] if ex else []
        if e: emp[n]=(len(e),sorted({x if hd else x.rsplit("_",1)[0] for x in e}))
print("CHK",SX,CLS,"files",len(fl),ns,"cmax",cmax); print("BAD",len(bad),bad[:25]); print("EMPTY",emp)
rnd=random.Random(CLS+SX); suit={tuple(x) for x in np.round(master[[7,8]]*255).astype(int).tolist()}
def ls(p): return [x for x in sorted(os.path.basename(f)[len(f"sheet_{SX}_{CLS}_{p}_"):-4] for f in glob.glob(PI+f"sheet_{SX}_{CLS}_{p}_*.png")) if not x.endswith("_over")]
L={k:ls(k) for k in("top","bottom","feet","belt","gloves","necklace","face","hair","hat","earrings")}; L["hair"]=[h for h in L["hair"] if not h.endswith("_uh")]; dec={k:rnd.sample(v*12,len(v)*12) for k,v in L.items()}
FR=[(a,d,i) for a in ACTS for d in DN for i in range(NF[a])]; W_,H_=80,108; Z=np.full((12*128,10*128,4),(140,145,153,255),np.uint8); rep=[]; wor=[]
def eqm(x,c): return (x[...,3]>127)&(x[...,:3]==np.array(c,np.uint8)).all(-1)
for k in range(12):
    e={s:dec[s][k] for s in L}; cov=e["hat"] in COVERI; e["hair"]+="_uh" if cov else ""; fr=[("idle","s",2),("walk","sw",rnd.randrange(8)),("walk","w",rnd.randrange(8)),("idle","nw",0),("walk","n",rnd.randrange(8))]+rnd.sample([x for x in FR if x[0] not in("idle","walk","dead")],4)+[("dead",rnd.choice(DN),0)]; su=[]; hp=0
    for j,(a,d,i) in enumerate(fr):
        s=comp(e,a,d,i); x0=24
        bb=cell("body_base",a,d,i); m=np.zeros((128,128),bool)
        for c in suit: m|=eqm(bb,c)
        o=np.zeros((128,128),bool)
        for sl in BODYO: o|=cell(f"{sl}_{e[sl]}",a,d,i)[...,3]>127
        wp=cell("weapon_"+CLS,a,d,i)[...,3]>127; v=m&~o; v=v if wfirst(a,d,i) else v&~wp; hd=np.zeros((128,128),bool)
        for q in("face","hair","hat"): hd|=headcell(q+"_"+e[q],a,d,i)[...,3]>127
        v&=~hd; su.append(int(v.sum()))
        if cov:   # hair showing above / outside the covering hat
            ht=headcell("hat_"+e["hat"],a,d,i)[...,3]>127; mk_=headcell("hat_"+e["hat"],a,d,i,True)[...,3]>127; h=headcell("hair_"+e["hair"],a,d,i)[...,3]>127; 
            if ht.any() and a!="dead": top=np.where(ht.any(1))[0].min(); hp+=int((h&~mk_&~ht)[:top+6].sum())
        ov(Z[k*128:k*128+128,j*128:j*128+128],s)
    rep.append((k,max(su),fr[int(np.argmax(su))],hp)); wor.append((max(su),k,e["top"],e["bottom"]))
saveU(Z,PO+f"cx_{CLS}_{SX}.png"); print("STACK suit max per combo",[(a,b,"%s_%s_%d"%c) for a,b,c,_ in rep],"hair over hat px",[r[3] for r in rep]); print("WORST",sorted(wor,reverse=True)[:4]); print("secs",round(time.time()-t0,1))
# fully covering clothes: any suit pixel is a gap. Per clothes pair, all 125 frames
sm=lambda x: sum(eqm(x,c) for c in suit)>0
for tp,bt,ft,gl in (("zip_jacket","cargo_pants","combat_boots","tactical"),("zip_jacket","shorts_leggings","mag_boots","tech_gauntlet"),("zip_jacket","cargo_pants","sneakers","fingerless")):
    G_=[]; tot=0
    for a,d,i in FR:
        v=sm(cell("body_base",a,d,i)); v[:]&=True
        for sl,it in (("top",tp),("bottom",bt),("feet",ft),("gloves",gl)): v&=~(cell(f"{sl}_{it}",a,d,i)[...,3]>127)
        G_.append((int(v.sum()),f"{a}_{d}_{i}"))
    G_.sort(reverse=True); print("GAP",bt,ft,gl,"mean",round(sum(x for x,_ in G_)/125,1),"worst",G_[:5])
