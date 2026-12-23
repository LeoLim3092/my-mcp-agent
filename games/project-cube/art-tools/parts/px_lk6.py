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
comp_over=1; OVER={"zip_jacket"}   # tops with a sleeves-only sheet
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
Z=np.full((4*100,10*84,4),(140,145,153,255),np.uint8); FC=sorted(os.path.basename(f)[len(f"sheet_{SX}_{CLS}_face_"):-4] for f in glob.glob(PI+f"sheet_{SX}_{CLS}_face_*.png"))
def pt(r,c,e,f): ov(Z[r*100:r*100+100,c*84:c*84+84],comp(e,*f)[20:120,22:106])
for j,x in enumerate(FC): pt(0,j,dict(face=x,hair="crew_cut",top="crew_tee",bottom=("shorts_leggings","utility_skirt")[j%2],feet="combat_boots"),("hurt","s",0)); pt(1,j,dict(face=x,hair="crew_cut",top="crew_tee",bottom=("shorts_leggings","utility_skirt","cargo_pants")[j%3],feet="combat_boots",belt="utility_belt"),("idle","s",2))
for j,x in enumerate(FC): pt(0,5+j,dict(face=x,hair="bob",top="crew_tee",bottom="cargo_pants",feet="combat_boots"),("hurt",("sw","w")[j%2],0))
for j,d in enumerate(DN): pt(1,5+j,dict(face=FC[0],hair="space_buns",top="zip_jacket",bottom="cargo_pants",feet="combat_boots",belt="holster_belt"),("dead",d,0))
# tee frames where a belt covers the most sleeve
for j,d in enumerate(DN): pt(2,j,dict(face=FC[0],hair="twin_tails_uh",hat="beanie",top="crew_tee",bottom="utility_skirt",feet="mag_boots",belt="utility_belt"),("idle",d,0)); pt(2,5+j,dict(face=FC[0],hair="twin_tails_uh",hat="ranger_hood" if not FEM else "warrior_helmet",top="crew_tee",bottom="cargo_pants",feet="combat_boots",belt="holster_belt"),("walk",d,3)); pt(3,j,dict(face=FC[0],hair="crew_cut",top="crew_tee",bottom="cargo_pants",feet="combat_boots",belt="energy_cell_belt"),("attack",d,3)); pt(3,5+j,dict(face=FC[0],hair="crew_cut",top="zip_jacket",bottom="cargo_pants",feet="combat_boots",belt="energy_cell_belt"),("attack",d,3))
saveU(Z.repeat(2,0).repeat(2,1),PO+f"chk_r2c_{CLS}_{SX}.png"); print("LK ok")
