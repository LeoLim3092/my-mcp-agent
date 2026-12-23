# round 2 models -> /output/parts_src/ . Coordinates are in "female" key space; every key keeps its own offset
PS="/output/parts_src/"; os.makedirs(PS,exist_ok=True)
def lin(h): return (*[(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in (int(h[k:k+2],16)/255 for k in(0,2,4))],1)
def emi(h):
    m=bpy.data.materials.new("strand_"+h); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); a=nt.nodes.new("ShaderNodeOutputMaterial"); e=nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value=lin(h); nt.links.new(e.outputs[0],a.inputs[0]); return m
def isl(me):
    par=list(range(len(me.vertices)))
    def fd(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for e in me.edges:
        a,b=map(fd,e.vertices)
        if a!=b: par[a]=b
    cc={}
    for i in range(len(par)): cc.setdefault(fd(i),[]).append(i)
    return sorted(cc.values(),key=lambda x:-len(x))
def write(o,n):
    o.name=n; o.parent=None
    for m in o.modifiers: m.object=None
    bpy.data.libraries.write(PS+f"part_{n}.blend",{o,*[m for m in o.data.materials]},compress=True); print("MK",n,"v",len(o.data.vertices),"tri",sum(len(p.vertices)-2 for p in o.data.polygons))
def edit(n,fn):
    o=fresh(*n.split("_",1)); F=getk(o,"female"); D=fn(F.copy())-F
    for k in o.data.shape_keys.key_blocks: k.data.foreach_set("co",(getk(o,k.name)+D).ravel())
    B=getk(o,"Basis"); o.data.vertices.foreach_set("co",B.ravel()); write(o,n)
def rebuild(src,out,keep,geo,mats=[],recol=None,mv=None,solid=False):
    """keep: island sizes kept; geo: list of (verts,faces,material index after the old ones)"""
    o=fresh(*src.split("_",1)); me=o.data; cc=isl(me); kv=[c for c in cc if len(c) in keep]; ids=sorted(i for c in kv for i in c); mp={j:i for i,j in enumerate(ids)}
    K={k.name:getk(o,k.name) for k in me.shape_keys.key_blocks}; off={k:(v[cc[0]].mean(0)-K["female"][cc[0]].mean(0)) for k,v in K.items()}; 
    if "under_hat" in off: off["under_hat"]=off["Basis"]
    if mv is not None:
        for c in kv[1:]:
            c=np.array(c); base=K["female"]+K["under_hat"]-K["Basis"]; s_=np.sign(base[c,0].mean()) if abs(base[c,0].mean())>.05 else 0; t=np.array(mv)*np.array((s_,1,1)); dl=t-base[c].mean(0)
            for k in K: K[k][c]+=dl
    fs=[[mp[v] for v in p.vertices] for p in me.polygons if p.vertices[0] in mp]; mi=[p.material_index for p in me.polygons if p.vertices[0] in mp]; sm=[p.use_smooth for p in me.polygons if p.vertices[0] in mp]
    ml=list(me.materials); nm=len(ml); ml+=[emi(h) for h in mats]; V_={k:[v[ids]] for k,v in K.items()}; b=len(ids)
    for v,f,m in geo:
        bm=bmesh.new(); vs=[bm.verts.new(x) for x in v]
        for q_,m_ in zip(f,m): bm.faces.new([vs[i] for i in q_]).material_index=m_
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.verts.index_update()
        for p in bm.faces: fs.append([b+x.index for x in p.verts]); mi.append(0 if p.material_index==0 else nm-1+p.material_index); sm.append(True)
        bm.free(); v=np.array(v,float); b+=len(v)
        for k in V_: V_[k].append(v+off[k])
    V_={k:np.concatenate(v).astype(np.float32) for k,v in V_.items()}
    m2=bpy.data.meshes.new(out); m2.from_pydata(V_["Basis"].tolist(),[],fs); x=O.new(out,m2); sc.collection.objects.link(x)
    for m in ml: m2.materials.append(m)
    m2.polygons.foreach_set("material_index",mi); m2.polygons.foreach_set("use_smooth",sm)
    if recol:
        for nd in ml[0].node_tree.nodes:
            if nd.type=="BSDF_TOON": nd.inputs["Color"].default_value=lin(recol)
    for k in V_:
        kb=x.shape_key_add(name=k,from_mix=False); kb.data.foreach_set("co",V_[k].ravel())
    x.vertex_groups.new(name="head").add(list(range(len(m2.vertices))),1,'REPLACE'); write(x,out)
def spl(P,n):
    P=np.array(P,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); r=[]
    for i in range(1,len(P)-2):
        for t in np.linspace(0,1,n,endpoint=False): a,b,c,d=P[i-1:i+3]; r.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    r.append(P[-2]); return np.array(r)
def tube(pr,angs,dark,n=4):
    """pr rows: x,y,z,half width across,half depth. dark: ring gaps that get the strand line"""
    S_=spl(pr,n); v=[]; f=[]; m=[]; na=len(angs)
    for i,s_ in enumerate(S_):
        t=V(S_[min(i+1,len(S_)-1)][:3]-S_[max(i-1,0)][:3]).normalized(); out=V((0,1,0)) if abs(pr[0][0])<.1 else V((math.copysign(1,pr[0][0]),0,0)); u=t.cross(out).normalized(); w=u.cross(t).normalized()
        if w.dot(out)<0: w=-w
        for a in angs: v.append(tuple(V(s_[:3])+u*(math.sin(a)*max(s_[3],.004))+w*(math.cos(a)*max(s_[4],.004))))
    for i in range(len(S_)-1):
        for j in range(na): k=(j+1)%na; f.append((i*na+j,i*na+k,i*na+na+k,i*na+na+j)); m.append(1 if j in dark and 2<i<len(S_)-4 else 0)
    f+= [tuple(range(na)),tuple(range(len(v)-na,len(v)))]; m+=[0,0]; return v,f,m
rad=lambda *a:[math.radians(x) for x in a]
def cap(F):
    b=(F[:,2]<1.54)&(F[:,1]<-.2)&(np.abs(np.abs(F[:,0])-.15)<.012)&((F[:,1]<-.3)|(F[:,1]>-.215)); print("brim verts",b.sum())
    F[b,1]=-.205+(F[b,1]+.205)*.5; F[b,2]+=.05
    c=~b&(F[:,2]<1.54)&(F[:,1]<-.05); F[c,2]+=.035*np.clip((-.05-F[c,1])/.1,0,1); return F
def bob(F):
    c=(F[:,1]<-.12)&(np.abs(F[:,2]-1.42)<.03); print("fringe verts",c.sum()); F[c,2]+=.07; F[c,1]*=.9; return F
def shell():
    A=[-118,-104,-92,-80,-74,-60,-46,-33,-27,-12,4,18,27,33,48,62,74,80,94,106,118]; dk=[i for i in range(len(A)-1) if A[i+1]-A[i]==6]
    tip=[.10,.03,-.01,.02,.02,-.04,.0,.045,.04,-.02,-.05,.0,.035,.04,-.03,.0,.03,.02,-.02,.03,.10]; rows=[(1.43,.90),(1.36,1.0),(1.26,1.04),(1.16,1.02),(1.07,.96),(None,.86)]; v=[]; f=[]; m=[]
    for z,r in rows:
        for a,tp in zip(A,tip):
            t=math.radians(a); zz=z if z else .965+tp; 
            if z==1.07: zz=max(1.07,.965+tp+.05)
            e=1-.10*max(0,(abs(a)-92)/26)*(0 if z and z>1.3 else 1); v.append((math.sin(t)*.25*r*e,.02+math.cos(t)*.225*r*e,zz))
    n=len(A)
    for i in range(len(rows)-1):
        for j in range(n-1): f.append((i*n+j,i*n+j+1,i*n+n+j+1,i*n+n+j)); m.append(1 if j in dk and 0<i<4 else 0)
    return v,f,m
edit("hat_cap_visor",cap); edit("hair_bob",bob)
PA=rad(-12,12,60,105,180,255,300); rebuild("hair_high_ponytail","hair_high_ponytail_uh",(76,),[tube([(0,.17,1.37,.05,.04),(0,.25,1.32,.07,.05),(.02,.29,1.2,.088,.055),(.04,.275,1.06,.082,.05),(.025,.24,.93,.055,.035),(-.015,.225,.83,.006,.006)],rad(-35,-23,0,23,35,80,130,180,230,280),(0,3))],["8E6A2E"],recol="E8C872")
tw=lambda s:tube([(s*.18,.05,1.45,.045,.04),(s*.225,.06,1.42,.055,.05),(s*.26,.055,1.34,.066,.055),(s*.285,.04,1.21,.066,.055),(s*.28,.02,1.08,.048,.04),(s*.25,0,.95,.005,.005)],rad(-30,-12,30,80,130,180,230,280),(0,))
rebuild("hair_twin_tails","hair_twin_tails_uh",(76,16),[tw(1),tw(-1)],["6A7488"],mv=(.262,.055,1.33))
rebuild("hair_long_straight","hair_long_straight",(85,),[shell()],["8E6A2E"])
print("MKDONE")
