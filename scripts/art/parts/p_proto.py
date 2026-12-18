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
EQS=[dict(top="crew_tee",bottom="cargo_pants",face="determined",hair="mohawk_uh",hat="beanie"),APP]
F=[("idle",2),("walk",2),("attack",3),("skill",2),("hurt",1),("dead",0)]; Z=np.full((640,1536,4),(140,145,153,255),np.uint8)
for di,d in enumerate(DN):
    for j,(a,i) in enumerate(F):
        for e in(0,1): ov(Z[di*128:di*128+128,(j*2+e)*128:(j*2+e)*128+128],comp(EQS[e],a,d,i))
saveU(Z,PO+"chk_proto.png")
