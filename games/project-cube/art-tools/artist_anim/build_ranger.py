arm=bpy.data.objects["Armature"]; body=bpy.data.objects["Body"]; KN="female" if SX=="f" else "male"
def bind(o,arm_=None):
    o.parent=arm; m=next((m for m in o.modifiers if m.type=='ARMATURE'),None) or o.modifiers.new("Armature",'ARMATURE'); m.object=arm; return o
for f,n in ((FB,OUTFIT),(FB,WH),(FACESRC,FACE),(FB,HAIR),(FB,HAT)):
    o=bind(load(f+f"part_{n}.blend",n)); setk(o,male=float(SX=="m"),female=float(SX=="f"),under_hat=float(UH))
setk(body,male=float(SX=="m"),female=float(SX=="f"))
GRIP=V((-.3335,-.0187,.642)) if SX=="m" else V((-.2599,-.0187,.5857))
def keyall(o,fn):
    for kb in o.data.shape_keys.key_blocks:
        a=np.empty(len(kb.data)*3,np.float32); kb.data.foreach_get("co",a); a=fn(a.reshape(-1,3)); kb.data.foreach_set("co",a.ravel())
def regroup(o,wfun):
    """wfun(i,co)->{bone:w}"""
    K=getk(o,KN)
    for g in list(o.vertex_groups): o.vertex_groups.remove(g)
    gs={}
    for i,c in enumerate(K):
        for b,w in wfun(i,c).items():
            if w>1e-3:
                if b not in gs: gs[b]=o.vertex_groups.new(name=b)
                gs[b].add([i],float(w),'REPLACE')
# ---- rifle: the part file is the back-carried one; the hand rifle is a shorter copy (no strap, glow strip on top) on the weapon bone
wb=bpy.data.objects[WH]; wb.name=WB; wh=wb.copy(); wh.data=wb.data.copy(); wh.name=WH; sc.collection.objects.link(wh)
K=getk(wh,"male").copy(); dk=[m.name for m in wh.data.materials]; strap=set(np.where(K[:,1]<0)[0].tolist())
def isle(nm): return sorted({j for p in wh.data.polygons if dk[p.material_index].startswith(nm) for j in p.vertices}-strap)
gl=[i for i in isle("glow_lime") if K[i][1]<.141 and K[i][2]<1.66 and K[i][0]<.44]; st_c=K[isle("cl_brown.")].mean(0); bar=K[isle("cl_steel")].mean(0)
A0=(bar-st_c)*(1,0,1); A0/=np.linalg.norm(A0); N0=np.array((0,1.,0)); L0_=np.cross(N0,A0); o0=st_c.copy(); o0[1]=.17
keep=[i for i in range(len(K)) if i not in strap]; t=(K-o0)@A0; n_=(K-o0)@N0; l_=(K-o0)@L0_; t0_=t[keep].min(); kx=RL/(t[keep].max()-t0_); n_[gl]+=.075
meta(rifle=[round(float(t[keep].max()-t0_),3),round(float(kx),3),len(strap),len(gl)])
F=np.array(frame(SW_A,SW_N)); lf=float(np.sign(F[:,0]@np.cross(F[:,1],F[:,2])))
Fx=np.cross(F[:,1],F[:,2])
NEW=np.array(GRIP)+np.outer((t-t0_)*kx-RG,F[:,2])+np.outer(n_*.95+.02,F[:,1])+np.outer(l_*.9,Fx)
for kb in wh.data.shape_keys.key_blocks: kb.data.foreach_set("co",NEW.astype(np.float32).ravel())
wh.data.vertices.foreach_set("co",NEW.astype(np.float32).ravel())   # or to_mesh shifts the other keys by the old offset
bm=bmesh.new(); bm.from_mesh(wh.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in strap],context='VERTS'); bm.to_mesh(wh.data); bm.free()
regroup(wh,lambda i,c:{"weapon":1}); bind(wh)
# joint balls (suit colour), male only: kept out of Body so the female mesh is untouched
bm=bmesh.new(); own=[]
RB=.88 if SX=="f" else 1
def ball(c,r,b):
    n=len(bm.verts); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r*RB,matrix=Matrix.Translation(c)); own.extend([b]*(len(bm.verts)-n))
for k in "LR":
    ball(J["sho"+k],.062,"upper_arm."+k); ball(J["elb"+k],.056,"lower_arm."+k); ball(J["wri"+k],.050,"lower_arm."+k); ball(J["hip"+k],.085,"upper_leg."+k); ball(J["kne"+k],.072,"lower_leg."+k); ball(J["ank"+k],.066,"lower_leg."+k)
ball(V((0,0,.79)),.095,"hips")
me=bpy.data.meshes.new("body_joints"); bm.to_mesh(me); bm.free(); me.materials.append(body.data.materials["suit"]); jo=bpy.data.objects.new("body_joints",me); sc.collection.objects.link(jo)
for b in set(own): jo.vertex_groups.new(name=b).add([i for i,x in enumerate(own) if x==b],1,'REPLACE')
bind(jo)
bm=bmesh.new(); own=[]
RB=1
for k in "LR":
    ball(J["sho"+k],.072,"upper_arm."+k); ball(J["elb"+k],.066,"lower_arm."+k); ball(J["wri"+k],.060,"lower_arm."+k); ball(J["hip"+k],.097,"upper_leg."+k); ball(J["kne"+k],.082,"lower_leg."+k); ball(J["ank"+k],.074,"lower_leg."+k)
ball(V((0,0,.79)),.135,"hips")
me=bpy.data.meshes.new("outfit_joints"); bm.to_mesh(me); bm.free(); me.materials.append(next(m for m in bpy.data.objects[OUTFIT].data.materials if "olive" in m.name)); oj=bpy.data.objects.new("outfit_joints",me); sc.collection.objects.link(oj)
for b in set(own): oj.vertex_groups.new(name=b).add([i for i,x in enumerate(own) if x==b],1,'REPLACE')
bind(oj)
f=bpy.data.objects[FACE]; c=f.copy(); c.data=f.data.copy(); c.name=c.data.name=FACE+"_closed"; sc.collection.objects.link(c); bind(c)
mm=[m.name for m in c.data.materials]; kk=next(i for i,n in enumerate(mm) if n.startswith("face_flat_09")); ww=[i for i,n in enumerate(mm) if n[:12] in("face_flat_21","face_flat_04")]; B=getk(c,"Basis")
front=lambda p: all(np.linalg.norm(B[v]-np.array((0,0,1.36)))>.05 for v in p.vertices); eye=[p for p in c.data.polygons if (p.material_index==kk or p.material_index in ww) and front(p)]
zc={p.index:float(np.mean([B[v][2] for v in p.vertices])) for p in eye}; mid=(min(zc.values())+max(zc.values()))/2; drop={i for i,z in zc.items() if z>mid}
for p in eye: p.material_index=kk
bm=bmesh.new(); bm.from_mesh(c.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES_ONLY'); bm.to_mesh(c.data); bm.free(); print("closed",len(eye),len(drop))
# actions
arm.animation_data_create(); rep={}
for a in ACT:
    act=bpy.data.actions.new(a); act.use_fake_user=True; arm.animation_data.action=act
    for i,p in enumerate(P[a]):
        key(arm,solve(p),i+1)
    if not arm.animation_data.action_slot: arm.animation_data.action_slot=act.slots[0]
    act.use_frame_range=True; act.frame_start=1; act.frame_end=len(P[a]); act.use_cyclic=a in("idle","walk")
