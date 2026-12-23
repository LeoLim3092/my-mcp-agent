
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
# <top>_over: sleeve pixels of the finished jacket sheet that lie in front of the belt
def em(c):
    m=bpy.data.materials.new("id"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); a=nt.nodes.new("ShaderNodeOutputMaterial"); e=nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value=(*c,1); nt.links.new(e.outputs[0],a.inputs[0]); return m
BL=("utility_belt","holster_belt","energy_cell_belt"); bo=[fresh("belt",b) for b in BL]; bs=[loadA(PI+f"sheet_{SX}_{CLS}_belt_{b}.png")[...,3]>.5 for b in BL]
DM=[]   # torso pixels count only where the belt is more than .07 behind them (belts are pulled that far to the camera)
for b in bo:
    for ax_,st in (("Y",-.07*C40),("Z",.07*S40)): m=b.modifiers.new("pull","DISPLACE"); m.direction=ax_; m.space="GLOBAL"; m.mid_level=0; m.strength=st; DM.append(m)
def pull(on):
    for m in DM: m.show_render=on; m.show_viewport=on
for item in ITEMS:
    n="top_"+item; o=fresh("top",item); ex=joints(n,o); src=loadA(PI+f"sheet_{SX}_{CLS}_{n}.png"); out=np.zeros_like(src); cut=0; hit={}
    gi={g.index for g in o.vertex_groups if "arm" in g.name or "hand" in g.name}
    w=np.array([sum(g.weight for g in v.groups if g.group in gi)/max(1e-6,sum(g.weight for g in v.groups)) for v in o.data.vertices]); Z_=getk(o,KN)[:,2]; zb=max(float(getk(b,KN)[:,2].max()) for b in bo); f=[int(w[list(p.vertices)].mean()>.5) for p in o.data.polygons]; f2=[int(a_ or Z_[list(p.vertices)].mean()>zb) for a_,p in zip(f,o.data.polygons)]   # sleeves, and the chest above the belt line: from W and N the far side of the belt shows up there
    o.data.materials.clear(); o.data.materials.append(em((0,0,0))); o.data.materials.append(em((1,1,1))); o.data.polygons.foreach_set("material_index",f)
    for x in ex:
        x.data.materials.clear(); x.data.materials.append(em((1,1,1))); x.data.polygons.foreach_set("material_index",[0]*len(x.data.polygons))
    for ai,a in enumerate(ACTS):
        for di,d in enumerate(DN):
            for i in range(NF[a]):
                if time.time()-t0>27.5: cut+=1; continue
                pose(a,d,i); raw=s=False
                for pl,f_ in ((False,f),(True,f2)):
                    pull(pl); o.data.polygons.foreach_set("material_index",f_); o.data.update(); r,_=trim(shoot([o]+ex,[body,jo]+bo)); al=r[...,3]>=.5; raw=raw|al; s=s|(al&(r[...,0]>.5))
                s=s&raw; y=(ai*5+di)*128; c=src[y:y+128,i*128:i*128+128]; al=c[...,3]>.5
                full=dil(raw,0); k=al&(s|(dil(s,1)&~raw&~dil(raw&~s,0)))
                # outline pixels only where the jacket itself has no inner pixel
                out[y:y+128,i*128:i*128+128]=c*k[...,None]; h=sum(int((b[y:y+128,i*128:i*128+128]&k).sum()) for b in bs); hit[d]=hit.get(d,0)+h; hit["max_"+d]=max(hit.get("max_"+d,0),h//3)
    if SAVE and not cut: saveA(out,PO+f"sheet_{SX}_{CLS}_{n}_over.png")
    print("OVER",SX,CLS,n,"cut",cut,"zbelt",round(zb,3),"z",round(float(Z_.min()),2),"over faces",sum(f),sum(f2),"of",len(f),"px",int((out[...,3]>.5).sum()),"belt px covered",hit,"secs",round(time.time()-t0,1))
