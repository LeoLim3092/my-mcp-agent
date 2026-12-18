setcls(CLS); ORG=master[29]; DIM=master[12]; FL[29]=21; FL[12]=23
for _n in (WH,WB): PF[_n]=["gun","steel","lime","brown","white"]
print("PF",{k:PF.get(k) for k in (OUTFIT,HAT,"hair_side_part","hair_pixie")})
VIS={}; FIRST=dict(s=0,sw=0,w=0,nw=1,n=1)   # hand rifle under (1) or over (0) the body, one value per view
PF["weapon_mage"]=["white","gun","cyan"]; PF["outfit_mage"]=["white","ice","cyan"]; PF["weapon_mage_orb"]=["white","cyan","gun"]
FB=AN; NF=dict(idle=4,walk=8,attack=6,skill=4,hurt=2,dead=1); T=[]; COL={}; BAD=[]; FOOT={}; 
PF[WB]=PF[WH]=PF.get(WH,PF.get("weapon_mage")); PF[ORB or "x"]=["white","cyan","gun"]
import re
ANCHORS={}
for ln in ANTXT.splitlines():
    if '"anchors"' in ln: ANCHORS.update(json.loads(ln[ln.index("META:")+5:])["anchors"])
OV={}; MEM={}; TAB={}; BOTH=[]; sfx=lambda nm,v: "_"+v if v and nm[:3] in("fac","hai","hat") else ""
ORD={}
for ln in ANTXT.splitlines():
    if "order_behind" in ln: ORD.update(json.loads(ln[ln.index("META:")+5:])["order_behind_front"])
def fin(nm,st,bodyst=None,var=""):
    if (nm,st,var) in MEM: return MEM[nm,st,var]
    t=time.time(); base=nm[:-3] if nm.endswith("_uh") else nm; fc=nm.startswith("face")
    pal=master if fc else master[sorted({i for q_ in PF[base] for i in FAM[q_]}|{9,30,31}|({14} if CLS=="mage" else set()))]
    a=pp(load_rgba(AN+f"raw_{SX}_{nm}_{st}.png"),pal,outline=not fc)
    if var=="pulse0" or var=="pulse1": a0=a; a=pulse(a,int(var[-1]))
    if var[:5]=="pulse" and nm==WB and st[5:-3] in("s","sw"):   # muzzle tip keeps a lime core
        l=eq(a0,ORG); k=l&sh(l,1,0)&sh(l,-1,0)&sh(l,0,1)&sh(l,0,-1); r_=np.where(l.any(1))[0]; k[r_.min()+7:]=False; a[k,:3]=ORG
    if var=="flash" and not fc: a=flash(a,load_rgba(AN+f"raw_{SX}_{nm}_{st}.png"))
    if "_attack_" in "_"+st and nm==WH and CLS=="warrior" and st[-2:] in("02","03"): a=trailmix(a,load_rgba(AN+f"raw_{SX}_fx_warrior_{st}.png"))
    if fc: a=a*(load_rgba(AN+f"raw_{SX}_body_base_{bodyst}.png")[...,3:]>.5)
    save_rgba(a,OUT+f"spr_{SX}_{nm}_{st}{sfx(nm,var)}.png"); T.append(time.time()-t); A=a[...,3]>.5; MEM[nm,st,var]=a
    if A[0].any() or A[-1].any() or A[:,0].any() or A[:,-1].any(): BAD.append(f"{nm}_{st}")
    c=set(map(tuple,np.round(a[A][:,:3]*255).astype(int).tolist())); COL[nm]=max(COL.get(nm,0),len(c)); return a
GREY=np.array([.55,.57,.60,1],np.float32); sheet=np.zeros((3840,1024,4),np.float32); row=0; ERR=0; HE={}; SUIT={}; GAP=[]
for a in DO:
    n=NF[a]; strip=np.tile(GREY,(128*5,128*n,1))
    for di,d in enumerate(DN):
        back=d in("nw","n"); oback=d=="n" or (d=="nw" and a=="dead"); hand=a in("attack","skill"); pose={"hurt":"hurt","dead":"lying"}.get(a,"upright"); bst={"upright":"idle","hurt":"hurt","lying":"dead"}[pose]+f"_{d}_00"
        for i in range(n):
            st=f"{a}_{d}_{i:02d}"; s=np.zeros((128,128,4),np.float32); wn=WH if hand else WB; VR=["pulse0","pulse1","","pulse1"][i] if a=="idle" else ("flash" if (a,i)==("hurt",0) else ""); w=fin(wn,st,None,VR); first=hand==back or a=="dead"
            if hand: be,fr=ORD[st]; first=be>2.5*fr if max(be,fr)>=3 else back; first = (first or st[:-3] in ("skill_w","skill_sw")) and st not in ("skill_sw_00","skill_w_00") if CLS=="warrior" else (first and st not in ("attack_s_02","attack_s_03","attack_s_04")); first=bool(FIRST[d]); TAB[st]="first" if first else "last"; BOTH.append([st,be,fr]) if min(be,fr)>=10 else None
            if first: over(s,w)
            b=fin("body_base",st,None,VR); o=fin(OUTFIT,st,None,VR); ob_=fin(ORB,st,None,VR) if ORB else None; over(s,b); over(s,o); ax,ay=ANCHORS[st]; rx,ry=ANCHORS[f"{pose}_{d}"]; dx,dy=round(ax-rx),round(ay-ry); e=max(abs(ax-rx-dx),abs(ay-ry-dy)); ERR=max(ERR,e)
            for h in [FACE+"_closed" if a=="dead" else FACE,HAIR+("_uh" if UH else "")]+([HAT] if HAT else []):
                q_=fin(h,f"{pose}_{d}",bst,VR if h[:3]=="hat" or VR=="flash" else ""); over(s,sh(q_,dy,dx))
            suit=(np.abs(s[...,:3]-master[8]).sum(-1)<.01)|(np.abs(s[...,:3]-master[7]).sum(-1)<.01); SUIT[st]=int((suit&(s[...,3]>.5)).sum())
            if ORB:
                if oback: m_=(ob_[...,3]>.5)&(s[...,3]<.5); s[m_]=ob_[m_];
                else: over(s,ob_)
            if not first: over(s,w)
            if d=="w" and wn==WB: VIS.setdefault(a,[]).append(int(((w[...,3]>.5)&(np.abs(s[...,:3]-w[...,:3]).sum(-1)<.01)).sum()))
            if ORB: OV.setdefault(f"{a}_{d}",[]).append(int(((ob_[...,3]>.5)&(np.abs(s[...,:3]-ob_[...,:3]).sum(-1)<.01)).sum()))
            A=s[...,3]>.5; ob=(b[...,3]>.5)|(o[...,3]>.5); FOOT.setdefault(f"{a}_{d}",[]).append(int(np.where(ob.any(1))[0].max())); 
            if A[0].any() or A[-1].any() or A[:,0].any() or A[:,-1].any(): BAD.append("stack_"+st)
            save_rgba(s,OUT+f"stack_{st}.png"); x0,y0=i*128,di*128; over(strip[y0:y0+128,x0:x0+128],s)
    save_rgba(strip,OUT+f"strip_{a}.png")
print("VIS rifle px w",VIS)
if TAB: meta(draw_order=TAB); print("EXC",[k for k,v in TAB.items() if (v=="first")!=(k.split("_")[1] in("nw","n"))],"BOTH",BOTH)
meta(orb_px={k:v for k,v in OV.items()}); meta(cols=COL,bad=BAD,head_err=round(ERR,2),foot=FOOT,suit_worst=sorted(((v,k) for k,v in SUIT.items()),reverse=True)[:4],n=len(T),mean=round(sum(T)/len(T),3),max=round(max(T),3),secs=round(time.time()-t0,1))
