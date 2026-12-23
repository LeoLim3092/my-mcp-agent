# ITEMS: list of (slot,item)
JM_={}
for s,k in ((1,"L"),(-1,"R")):
    if FEM: J_=dict(hip=(.096,.63),kne=(.079,.356),ank=(.069,.10),sho=(.180,.995),elb=(.211,.843),wri=(.248,.657))
    else: J_=dict(hip=(.108,.64),kne=(.118,.366),ank=(.122,.10),sho=(.262,1.05),elb=(.290,.898),wri=(.318,.712))
    for n,(x,z) in J_.items(): JM_[n+k]=V((s*x,0,z))
RAD=dict(sho=.062,elb=.056,wri=.050,hip=.085,kne=.072,ank=.066); BON=dict(sho="upper_arm.",elb="lower_arm.",wri="lower_arm.",hip="upper_leg.",kne="lower_leg.",ank="lower_leg.")
# joint balls in the cloth colour: (joint, part of the material name)
JB={"bottom_cargo_pants":[("hip","brown"),("kne","brown"),("ank","brown")],"bottom_shorts_leggings":[("hip","red"),("kne","navy"),("ank","navy")],"top_crew_tee":[("sho","red")],"top_zip_jacket":[("sho","bluegrey"),("elb","bluegrey"),("wri","bluegrey")],
 "feet_combat_boots":[("ank","brown")],"feet_mag_boots":[("ank","gunmetal")],"gloves_tactical":[("wri","gunmetal")],"gloves_tech_gauntlet":[("wri","white")]}
GROW=.010
def joints(n,o):
    if n not in JB: return []
    bm=bmesh.new(); own=[]; mi=[]; mats=[]
    for j,mn in JB[n]:
        m=next(m for m in o.data.materials if mn in m.name)
        if m not in mats: mats.append(m)
        for k in "LR":
            a=len(bm.verts); f=len(bm.faces); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=RAD[j]*(.88 if FEM else 1)+GROW,matrix=Matrix.Translation(JM_[j+k])); own+= [BON[j]+k]*(len(bm.verts)-a); mi+=[mats.index(m)]*(len(bm.faces)-f)
    me=bpy.data.meshes.new("pj"); bm.to_mesh(me); bm.free(); x=O.new("PJ_"+n,me); sc.collection.objects.link(x)
    for m in mats: me.materials.append(m)
    for p,i in zip(me.polygons,mi): p.material_index=i
    for b in set(own): x.vertex_groups.new(name=b).add([i for i,y in enumerate(own) if y==b],1,'REPLACE')
    return [bind(x)]
def skirt(o):
    """utility skirt: hem follows the thighs"""
    K=getk(o,KN); z0,z1=K[:,2].min(),K[:,2].max(); gs={b:o.vertex_groups.get(b) or o.vertex_groups.new(name=b) for b in("hips","upper_leg.L","upper_leg.R")}
    for i,(x,y,z) in enumerate(K):
        wl=min(.8,max(0,(z1-.08-z)/(z1-.08-z0))*.8); sl=ss((x+.06)/.12)
        for b,w in (("hips",1-wl),("upper_leg.L",wl*sl),("upper_leg.R",wl*(1-sl))): gs[b].add([i],float(w),'REPLACE')
for slot,item in ITEMS:
    t1=time.time(); n=f"{slot}_{item}"; o=fresh(slot,item); ex=joints(n,o); pal,f=palof(n,[o])
    if n=="bottom_utility_skirt": skirt(o)
    sh_=np.zeros((3840,1024,4),np.float32); emp=[]; edge=[]; cut=0; trm=0
    for ai,a in enumerate(ACTS):
        for di,d in enumerate(DN):
            for i in range(NF[a]):
                if time.time()-t0>27.5: cut+=1; continue
                pose(a,d,i); r,tr_=trim(shoot([o]+ex)); trm+=tr_; p=pp(r,pal)
                if a=="idle" and isglow(f): p=glowpulse(p,[0,1,2,1][i],f)
                if a=="hurt" and i==0: p=flash(p,r)
                A=p[...,3]>.5; st=f"{a}_{d}_{i:02d}"
                if not A.any(): emp.append(st)
                if A[0].any() or A[-1].any() or A[:,0].any() or A[:,-1].any(): edge.append(st)
                y=(ai*5+di)*128; sh_[y:y+128,i*128:i*128+128]=p
    if not cut: saveA(sh_,PO+f"sheet_{SX}_{CLS}_{n}.png")
    print("BODY",SX,CLS,n,"cut",cut,"secs",round(time.time()-t1,1),"fam",f,"trim",trm,"edge",edge,"nempty",len(emp),sorted({e[:-3] for e in emp}))
