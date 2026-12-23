arm=bpy.data.objects["Armature"]; body=bpy.data.objects["Body"]; KN="female" if SX=="f" else "male"
def bind(o,arm_=None):
    o.parent=arm; m=next((m for m in o.modifiers if m.type=='ARMATURE'),None) or o.modifiers.new("Armature",'ARMATURE'); m.object=arm; return o
for f,n in ((FB,"outfit_mage"),(FB,"weapon_mage"),(FACESRC,FACE),(FB,HAIR)):
    o=bind(load(f+f"part_{n}.blend",n)); setk(o,male=float(SX=="m"),female=float(SX=="f"),under_hat=0.0)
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
# ---- staff: the part file is the back-carried one; the hand staff is a rigid copy on the weapon bone
wb=bpy.data.objects["weapon_mage"]; wb.name="weapon_mage_back"
wh=wb.copy(); wh.data=wb.data.copy(); wh.name="weapon_mage"; sc.collection.objects.link(wh)
K=getk(wh,KN); c0=K.mean(0); u_,s_,v_=np.linalg.svd(K-c0); A0=v_[0]; N0=v_[2]
gl=[i for i,m in enumerate(wh.data.materials) if "glow" in m.name][0]; gv=sorted({j for p in wh.data.polygons if p.material_index==gl for j in p.vertices})
if (K[gv].mean(0)-c0)@A0<0: A0=-A0
t=(K-c0)@A0; tmid=(t.min()+t.max())/2-.05; gk=c0+A0*tmid
R=np.array(frame(SW_A,SW_N))@np.array(frame(V(A0),V(N0))).T
keyall(wh,lambda a: (np.array(K)-gk)@R.T+np.array(GRIP))
regroup(wh,lambda i,c:{"weapon":1})
STAFF_TOP=float(t.max()-tmid); STAFF_BOT=float(t.min()-tmid); meta(staff=[round(STAFF_BOT,3),round(STAFF_TOP,3)])
# ---- outfit: orb out into its own object on a new bone; coat skirt follows the thighs
of=bpy.data.objects["outfit_mage"]; K=getk(of,KN); gi={g.index:g.name for g in of.vertex_groups}
grp=[max(((g.weight,gi[g.group]) for g in v.groups),default=(0,"hips"))[1] for v in of.data.vertices]
bm=bmesh.new(); bm.from_mesh(of.data); bm.verts.ensure_lookup_table(); seen=set(); orbv=set()
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; isl={v.index}
    while st:
        x=st.pop()
        for e in x.link_edges:
            y=e.other_vert(x)
            if y.index not in isl: isl.add(y.index); st.append(y)
    seen|=isl; cc=K[list(isl)].mean(0)
    if cc[0]>.25 and cc[2]>1.2 and grp[v.index]=="spine": orbv|=isl
bm.free(); OC=K[list(orbv)].mean(0)
orb=of.copy(); orb.data=of.data.copy(); orb.name=ORB; sc.collection.objects.link(orb)
def delv(o,keep):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep(v.index)],context='VERTS'); bm.to_mesh(o.data); bm.free()
delv(orb,lambda i:i in orbv); delv(of,lambda i:i not in orbv)
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT'); eb=arm.data.edit_bones.new("orb"); eb.head=V(map(float,OC)); eb.tail=eb.head+V((0,0,.1)); eb.parent=arm.data.edit_bones["spine"]; bpy.ops.object.mode_set(mode='OBJECT')
regroup(orb,lambda i,c:{"orb":1})
K=getk(of,KN); gi={g.index:g.name for g in of.vertex_groups}; old=[{gi[g.group]:g.weight for g in v.groups} for v in of.data.vertices]
def coat(i,c):
    w=old[i]
    if list(w)!=["hips"] and max(w,key=w.get)!="hips": return w
    x,y,z=map(float,c); wl=min(1,max(0,(.64-z)/.20))
    if wl==0: return w
    sl=ss((x+.05)/.10); k=min(.35,max(0,(.36-z)/.25))
    return {"hips":1-wl,"upper_leg.L":wl*sl*(1-k),"lower_leg.L":wl*sl*k,"upper_leg.R":wl*(1-sl)*(1-k),"lower_leg.R":wl*(1-sl)*k}
regroup(of,coat)
for o in (wh,orb,of): bind(o)
meta(orb_verts=len(orbv),orb_c=[round(float(x),3) for x in OC])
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
me=bpy.data.meshes.new("outfit_joints"); bm.to_mesh(me); bm.free(); me.materials.append(next(m for m in bpy.data.objects[OUTFIT].data.materials if "navy" in m.name or "gunmetal" in m.name)); oj=bpy.data.objects.new("outfit_joints",me); sc.collection.objects.link(oj)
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
        key(arm,solve(p),i+1); pb=arm.pose.bones["orb"]; o_=V(p.get("orb",(0,0,0)))+V((0,.10,.20)); pb.location=(o_[0],o_[2],-o_[1]); pb.keyframe_insert("location",frame=i+1)
    if not arm.animation_data.action_slot: arm.animation_data.action_slot=act.slots[0]
    act.use_frame_range=True; act.frame_start=1; act.frame_end=len(P[a]); act.use_cyclic=a in("idle","walk")
