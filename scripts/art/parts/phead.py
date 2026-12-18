# HI: list of names: face_x, hair_x, hair_x_uh, hat_x, earrings_x
COVER={"hat_cap_visor","hat_beanie","hat_warrior_helmet"}|({"hat_ranger_hood"} if not FEM else set())
def closed(o):
    c=o.copy(); c.data=o.data.copy(); sc.collection.objects.link(c); bind(c)
    mm=[m.name for m in c.data.materials]; kk=next(i for i,n in enumerate(mm) if n.startswith("face_flat_09")); ww=[i for i,n in enumerate(mm) if n[:12] in("face_flat_21","face_flat_04")]; B=getk(c,"Basis")
    front=lambda p: all(np.linalg.norm(B[v]-np.array((0,0,1.36)))>.05 for v in p.vertices); eye=[p for p in c.data.polygons if (p.material_index==kk or p.material_index in ww) and front(p)]
    zc={p.index:float(np.mean([B[v][2] for v in p.vertices])) for p in eye}; mid=(min(zc.values())+max(zc.values()))/2; drop={i for i,z in zc.items() if z>mid}
    for p in eye: p.material_index=kk
    bm=bmesh.new(); bm.from_mesh(c.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES_ONLY'); bm.to_mesh(c.data); bm.free(); return c
def ponytail(h,uh):
    """high_ponytail: blonde; under a hat the tail leaves below the brim (same build as anim_warrior_f)"""
    for m in h.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type=="BSDF_TOON": nd.inputs["Color"].default_value=(*[(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in (0xE8/255,0xC8/255,0x72/255)],1)
    if not uh: return []
    TL=1.3; TW=.16; up=0 if FEM else HZ["m"]-HZ["f"]; B=getk(h,"Basis"); Fk=getk(h,KN); U=getk(h,"under_hat"); E_=Fk+U-B; P0=np.array((0,.24,1.27+up)); ang=math.radians(35); c,s_=math.cos(ang),math.sin(ang)
    for i,p in enumerate(E_):
        if p[2]<1.27+up and p[1]>.15:
            d=p-P0; d=np.array((d[0],d[1]*.8,d[2]*TL)); Fk[i]+=P0+np.array((d[0],d[1]*c-d[2]*s_,d[1]*s_+d[2]*c))-p
    h.data.shape_keys.key_blocks[KN].data.foreach_set("co",Fk.ravel())
    ax=V((0,math.sin(ang),-math.cos(ang))); PT=V(P0)+V((0,.01,-.03)); bm=bmesh.new()
    def tm(hx,toon=True):
        m=bpy.data.materials.new("hx"+hx); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new("ShaderNodeOutputMaterial"); col=(*[(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in (int(hx[k:k+2],16)/255 for k in(0,2,4))],1)
        t=nt.nodes.new("ShaderNodeBsdfToon" if toon else "ShaderNodeEmission"); t.inputs["Color"].default_value=col
        if toon: t.inputs["Size"].default_value=.6; t.inputs["Smooth"].default_value=0
        nt.links.new(t.outputs[0],o.inputs[0]); return m
    def frame(d,f):
        z=V(d).normalized(); x=V(f).cross(z); x=x.normalized() if x.length>1e-4 else z.orthogonal().normalized(); y=z.cross(x); return Matrix((x,y,z)).transposed()
    Rm=frame(ax,V((1,0,0))); bmesh.ops.create_cone(bm,cap_ends=True,segments=8,radius1=.085,radius2=.085,depth=.05,matrix=Matrix.Translation(PT+ax*.04)@Rm.to_4x4()); nt_=len(bm.faces)
    bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation(PT+ax*(.10+.22*TL))@Rm.to_4x4()@Matrix.Diagonal((TW,.022,.36*TL,1)))
    me=bpy.data.meshes.new("P_hx"); bm.to_mesh(me); bm.free(); me.materials.append(tm("862A30")); me.materials.append(tm("8E6A2E",False))
    for i,p in enumerate(me.polygons): p.material_index=0 if i<nt_ else 1
    x=O.new("P_hx",me); sc.collection.objects.link(x); x.vertex_groups.new(name="head").add(range(len(me.vertices)),1,'REPLACE'); return [bind(x)]
def mask_of(A,ax,cover):
    """hat alpha, head up axis on screen (x right, y down) -> where hair is erased"""
    if not cover or not A.any(): return A.copy()
    L=math.hypot(*ax)
    if L<.35: return dil(A,2)
    ux,uy=ax[0]/L,ax[1]/L; Y,X=np.mgrid[0:128,0:128]; u=X*ux+Y*uy; v=np.round(-X*uy+Y*ux).astype(int); lo={}
    for k in np.unique(v[A]):
        q_=np.sort(u[A&(v==k)])[::-1]; g_=np.where(-np.diff(q_)>2.2)[0]; lo[int(k)]=q_[g_[0]] if len(g_) else q_[-1]   # topmost run only: hair in the face opening stays
    ks=sorted(lo); k0,k1=ks[0],ks[-1]; e0=min(lo[k] for k in ks[:5]); e1=min(lo[k] for k in ks[-5:]); m=A.copy(); up_=.4*(u[A].max()-min(lo.values())); e0+=up_; e1+=up_   # beside the hat: only the upper part, so tails that leave at the back stay
    for k in np.unique(v):
        b=e0 if k<k0 else e1 if k>k1 else lo.get(int(k),e0); m|=(v==k)&(u>=b)
    return m
def soft(r):
    """round the flat cut that trim() leaves at the cell edge"""
    r=r.copy()
    for k in range(4):
        q_=np.rot90(r,k); al=q_[...,3]>=.5; j=np.where(al[:,2])[0]
        if len(j)<6: continue
        for c,t in ((2,3),(3,2),(4,1)): q_[:j[0]+t,c]=0; q_[j[-1]+1-t:,c]=0
    return r
objs={}; P3=[("upright","idle"),("hurt","hurt"),("lying","dead")]
for n in HI:
    b=n[:-3] if n.endswith("_uh") else n; slot,item=b.split("_",1); o=fresh(slot,item,G+"anim_warrior_m/" if slot=="face" and not FEM else None); ex=[]; c=None
    own=n!=b and os.path.exists(PSRC+f"part_{n}.blend")
    if own: o=fresh(slot,item+"_uh")
    if n!=b: setk(o,under_hat=1.0)
    if b=="hair_high_ponytail" and not own: ex=ponytail(o,n!=b)
    if slot=="face": c=closed(o)
    pal,f=palof(n if own else b,[o]); pal=master if slot=="face" else pal; f=fams([o]) if slot=="face" else f
    objs[n]=dict(o=o,ex=ex,c=c,pal=pal,f=f,slot=slot,sh=np.zeros((768,640,4),np.float32),m=np.zeros((384,640,4),np.float32),emp=[],edge=[])
left=0
for pi,(ps,a) in enumerate(P3):
    for di,d in enumerate(DN):
        pose(a,d,0); hb=None; pb=arm.pose.bones["head"]; R=(arm.matrix_world@pb.matrix).to_3x3()@arm.data.bones["head"].matrix_local.to_3x3().inverted(); up=R@V((0,0,1)); ax=(up.x,-(up.z*C40+up.y*S40))
        for n,e in objs.items():
            if time.time()-t0>27: left+=1; continue
            o=e["o"]; x0=di*128; face=e["slot"]=="face"
            if face:
                if hb is None: hb=shoot([body,jo],[])
                o=e["c"] if ps=="lying" else o; w=ps!="lying"; setk(o,profile=float(w and d=="w"),profile_sw=float(w and d=="sw"))
            r,tr_=trim(shoot([o]+e["ex"])); r=soft(r) if tr_ and "space_buns" in n else r; e["edge"]+=["trim "+ps+"_"+d] if tr_ else []
            p=pp(r,e["pal"],outline=not face)
            if face: p=p*(hb[...,3:]>.5)
            A=p[...,3]>.5; st=f"{ps}_{d}"
            if not A.any(): e["emp"].append(st)
            if A[0].any() or A[-1].any() or A[:,0].any() or A[:,-1].any(): e["edge"].append(st)
            def put(row,q_): e["sh"][row*128:row*128+128,x0:x0+128]=q_
            put(pi,p)
            if ps=="hurt": put(3,p if face else flash(p,r))
            if ps=="upright" and isglow(e["f"]): put(4,glowpulse(p,0,e["f"])); put(5,glowpulse(p,1,e["f"]))
            if e["slot"]=="hat": m=mask_of(A,ax,n in COVER); e["m"][pi*128:pi*128+128,x0:x0+128]=m[...,None]*np.ones(4,np.float32)
for n,e in objs.items():
    if not left:
        saveA(e["sh"],PO+f"sheet_{SX}_{CLS}_{n}.png")
        if e["slot"]=="hat": saveA(e["m"],PO+f"mask_{SX}_{CLS}_{n}.png")
    print("HEAD",SX,CLS,n,"left",left,"fam",e["f"],"edge",e["edge"],"empty",e["emp"])
print("secs",round(time.time()-t0,1))
