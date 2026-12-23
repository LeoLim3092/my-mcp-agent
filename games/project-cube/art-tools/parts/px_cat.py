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
# catalog views: every item on a dressed body. CV="body" or "head"
import itertools
def lst(p): return sorted(os.path.basename(f)[len(f"sheet_{SX}_{CLS}_{p}_"):-4] for f in glob.glob(PI+f"sheet_{SX}_{CLS}_{p}_*.png"))
BASE=dict(face=APP["face"],hair="crew_cut",top="crew_tee",bottom="cargo_pants",feet="sneakers")
def tile(rows,cols,fn,x0=20,x1=108,y0=8,y1=128):
    w,h=x1-x0,y1-y0; Z=np.full((rows*h,cols*w,4),(140,145,153,255),np.uint8)
    for r in range(rows):
        for c in range(cols):
            s=fn(r,c)
            if s is not None: ov(Z[r*h:r*h+h,c*w:c*w+w],s[y0:y1,x0:x1])
    return Z
L=[(k,i) for k in BODYO for i in lst(k)]; F=[("idle","s",2),("walk","sw",2),("idle","w",2),("walk","nw",5),("idle","n",2),("skill","s",2)]
saveU(tile(6,18,lambda r,c:comp({**BASE,**({"top":None} if 0 else {}),L[r//1*3+c//6][0]:L[r*3+c//6][1]},*F[c%6])),PO+f"chk_body_{CLS}_{SX}.png")
HR=[h for h in lst("hair") if not h.endswith("_uh")]; B2=dict(face=APP["face"],top="armored_vest",bottom="cargo_pants")
def hf(r,c):
    h=HR[r*4+c//5%5] if 0 else HR[(r*18+c)//9*1] if 0 else None
VW=[("s",0),("sw",0),("w",0),("n",0),("s",1),("w",1),("nw",1)]   # 1 = under beanie
def hh(r,c):
    k=r*3+c//7
    if k>=len(HR): return None
    d,u=VW[c%7]; return comp({**B2,"hair":HR[k]+("_uh" if u else ""),"hat":"beanie" if u else None},"idle",d,2)
saveU(tile(7,21,hh,30,104,6,86),PO+f"chk_hair_{CLS}_{SX}.png")
HT=lst("hat"); ER=lst("earrings"); FC=lst("face"); V5=[("idle","s",2),("idle","sw",2),("idle","w",2),("idle","nw",2),("idle","n",2),("hurt","s",1),("dead","w",0)]
def h3(r,c):
    k=c//7; v=V5[c%7]
    if r<5: e=[dict(face=FC[r],hair="crew_cut"),dict(face=FC[0],hair=("pixie" if HT[r] not in COVERI else "messy_medium_uh"),hat=HT[r]),dict(face=FC[1],hair=("twin_tails" if HT[r] not in COVERI else "twin_tails_uh"),hat=HT[r])][k]
    else: e=dict(face=FC[2],hair="buzz_cut",earrings=ER[k])
    return comp({**B2,**e},*v)
saveU(tile(6,21,h3,20,108,6,106),PO+f"chk_head_{CLS}_{SX}.png")
print("CAT ok",round(time.time()-t0,1))
