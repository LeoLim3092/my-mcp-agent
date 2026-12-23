arm=bpy.data.objects["Armature"]; body=bpy.data.objects["Body"]
def bind(o):
    o.parent=arm; m=next((m for m in o.modifiers if m.type=='ARMATURE'),None) or o.modifiers.new("Armature",'ARMATURE'); m.object=arm; return o
for f,n in ((FB,"outfit_warrior"),(FB,"weapon_warrior"),(FB,"weapon_warrior_back"),(FACESRC,FACE),(FB,HAIR),(FB,"hat_warrior_helmet")):
    o=bind(load(f+f"part_{n}.blend",n)); setk(o,male=float(SX=="m"),female=float(SX=="f"),under_hat=1.0)
setk(body,male=float(SX=="m"),female=float(SX=="f"))
_w=bpy.data.objects["weapon_warrior"]; _K=getk(_w,"female" if SX=="f" else "male"); SW_C=V(map(float,_K.mean(0))); GRIP=SW_C-SW_A*.27; meta(grip=[round(x,4) for x in GRIP],ext=[round(float(((_K-_K.mean(0))@np.array(SW_A)).min()),3),round(float(((_K-_K.mean(0))@np.array(SW_A)).max()),3)],han=[round(x,3) for x in J["hanR"]])
TA=35; TL=1.3; TW=.16
if SX=="f":
    h=bpy.data.objects[HAIR]; B=getk(h,"Basis"); Fk=getk(h,"female"); U=getk(h,"under_hat"); E_=Fk+U-B; P0=np.array((0,.24,1.27)); ang=math.radians(TA); c,s_=math.cos(ang),math.sin(ang); n=0
    for i,p in enumerate(E_):
        if p[2]<1.27 and p[1]>.15:
            d=p-P0; d=np.array((d[0],d[1]*.8,d[2]*TL)); r=np.array((d[0],d[1]*c-d[2]*s_,d[1]*s_+d[2]*c)); Fk[i]+=P0+r-p; n+=1
    h.data.shape_keys.key_blocks["female"].data.foreach_set("co",Fk.ravel())
    for m in h.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type=="BSDF_TOON": nd.inputs["Color"].default_value=(*[(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in (0xE8/255,0xC8/255,0x72/255)],1)
    ax=V((0,math.sin(ang),-math.cos(ang))); PT=V(P0)+V((0,.01,-.03)); bm=bmesh.new()
    def tm(hx,toon=True):
        m=bpy.data.materials.new("hx"+hx); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new("ShaderNodeOutputMaterial"); col=(*[(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in (int(hx[k:k+2],16)/255 for k in(0,2,4))],1)
        if toon:
            t=nt.nodes.new("ShaderNodeBsdfToon"); t.inputs["Color"].default_value=col; t.inputs["Size"].default_value=.6; t.inputs["Smooth"].default_value=0
        else:
            t=nt.nodes.new("ShaderNodeEmission"); t.inputs[0].default_value=col
        nt.links.new(t.outputs[0],o.inputs[0]); return m
    Rm=frame(ax,V((1,0,0)))
    bmesh.ops.create_cone(bm,cap_ends=True,segments=8,radius1=.085,radius2=.085,depth=.05,matrix=Matrix.Translation(PT+ax*.04)@Rm.to_4x4())
    nt_=len(bm.faces)
    bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation(PT+ax*(.10+.22*TL))@Rm.to_4x4()@Matrix.Diagonal((TW,.022,.36*TL,1)))
    me=bpy.data.meshes.new("hair_extra"); bm.to_mesh(me); bm.free(); me.materials.append(tm("862A30")); me.materials.append(tm("8E6A2E",False))
    for i,p in enumerate(me.polygons): p.material_index=0 if i<nt_ else 1
    hx=bpy.data.objects.new("hair_extra",me); sc.collection.objects.link(hx); hx.vertex_groups.new(name="head").add(range(len(me.vertices)),1,'REPLACE'); bind(hx)
    meta(ponytail_verts=n)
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
me=bpy.data.meshes.new("outfit_joints"); bm.to_mesh(me); bm.free(); me.materials.append(next(m for m in bpy.data.objects["outfit_warrior"].data.materials if "gunmetal" in m.name)); oj=bpy.data.objects.new("outfit_joints",me); sc.collection.objects.link(oj)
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
    for i,p in enumerate(P[a]): key(arm,solve(p),i+1)
    if not arm.animation_data.action_slot: arm.animation_data.action_slot=act.slots[0]
    act.use_frame_range=True; act.frame_start=1; act.frame_end=len(P[a]); act.use_cyclic=a in("idle","walk")
# ---- effects (weapon layer): emission orange + light steel, both already in the weapon palette
glow=next(m for m in bpy.data.objects["weapon_warrior"].data.materials if "glow" in m.name)
def flatm(n,hx):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new("ShaderNodeOutputMaterial"); e=nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value=(*[(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(hx[k:k+2],16)/255 for k in(0,2,4))],1); nt.links.new(e.outputs[0],o.inputs[0]); return m
STEEL=flatm("fx_steel","A9B3BE"); ORG=flatm("fx_orange","FF7A00")
HALO=flatm("fx_halo","FF7A00"); nt=HALO.node_tree; _g=nt.nodes.new("ShaderNodeNewGeometry"); _t=nt.nodes.new("ShaderNodeBsdfTransparent"); _m=nt.nodes.new("ShaderNodeMixShader"); _e=next(n for n in nt.nodes if n.type=="EMISSION"); _o=next(n for n in nt.nodes if n.type=="OUTPUT_MATERIAL"); nt.links.new(_g.outputs["Backfacing"],_m.inputs[0]); nt.links.new(_t.outputs[0],_m.inputs[1]); nt.links.new(_e.outputs[0],_m.inputs[2]); nt.links.new(_m.outputs[0],_o.inputs[0])
def fx(a,i,quads):
    me=bpy.data.meshes.new(f"fx_{a}_{i:02d}"); vs=[]; fs=[]; mi=[]
    for m,c in quads: fs.append(list(range(len(vs),len(vs)+len(c)))); vs+=[tuple(x) for x in c]; mi.append(m)
    me.from_pydata(vs,[],fs); me.materials.append(ORG); me.materials.append(STEEL); me.materials.append(HALO)
    for p,m in zip(me.polygons,mi): p.material_index=m
    o=bpy.data.objects.new(me.name,me); sc.collection.objects.link(o); o.parent=arm; o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; return o
def inb(c,m=3.0): return all(m<px(c,d)[0]<128-m and m<px(c,d)[1]<128-m for d in DN)
def trail(i,segs,r0=.60,r1=.97,tail=0.0):
    """crescent swept by the blade between poses; segs = list of pose indices"""
    S=[solve(P["attack"][j]) for j in segs]; G_=[d["weapon"]@GRIP for d in S]; U=[(d["weapon"].to_3x3()@SW_A).normalized() for d in S]; pts=[]; N=12
    for a in range(len(segs)-1):
        for t in range(N+(a==len(segs)-2)):
            w=t/N; q=U[a].rotation_difference(U[a+1]); from mathutils import Quaternion
            pts.append((G_[a].lerp(G_[a+1],w),Quaternion().slerp(q,w)@U[a]))
    q=[]; n=len(pts); ring=[]
    for k,(g,u) in enumerate(pts):
        w=k/(n-1)
        if w<tail: continue
        w2=(w-tail)/(1-tail); R=r1
        while R>.3 and not inb(g+u*R): R-=.02
        th=.32*math.sin(math.pi*min(1,w2*.92+.04))**.8*(.35+.65*w2); ring.append((g+u*R,g+u*(R-th)))
    for a,b in zip(ring,ring[1:]): q+=[(0,(a[0],a[1],b[1],b[0]))]
    return fx("attack",i,q)
trail(2,[1,2]); trail(3,[2,3],tail=.1)
def aura(i,w,extra):
    """flame-shaped plates round the blade, crossed so they read from every direction, plus floating shards"""
    D=solve(P["skill"][i]); M=D["weapon"]; Q=M.to_3x3(); g=M@GRIP; u=(Q@SW_A).normalized(); n=(Q@SW_N).normalized(); x=u.cross(n); q=[]
    st=[(.16,.2),(.24,.9),(.42,1.15 if i%2 else .8),(.60,.8 if i%2 else 1.2),(.78,1.1 if i%2 else .85),(.90,.6),(1.03,0)]; rs=[]
    for s_,k in st: rs.append([g+u*s_+x*math.cos(t*math.pi/4)*(.078+w*k if k else .004)+n*math.sin(t*math.pi/4)*(.02+w*k if k else .004) for t in range(8)])
    for A_,B_ in zip(rs,rs[1:]):
        for t in range(8): q.append((2,(B_[t],B_[(t+1)%8],A_[(t+1)%8],A_[t])))
    for (c,r) in extra:
        c=V(c)
        for d in DN[:4]:
            R=Matrix.Rotation(math.radians(-DIRS[d]),3,'Z'); X=R@V((1,0,0)); Y=V((0,0,1)); q.append((0,(c+X*r,c+Y*r*1.6,c-X*r,c-Y*r*1.6)))
    return fx("skill",i,q)
aura(0,.025,[((.42,-.1,.45),.05),((-.45,.05,.40),.05)]); aura(1,.045,[((.46,-.1,.70),.05),((-.50,.05,.62),.05)])
aura(2,.065,[((.48,.1,1.15),.055),((-.60,.1,.95),.055),((.35,-.25,.75),.05)]); aura(3,.085,[((.42,.15,1.45),.06),((-.64,.05,1.25),.06),((.50,-.15,1.05),.055)])
arm.animation_data.action=bpy.data.actions["idle"]; arm.animation_data.action_slot=bpy.data.actions["idle"].slots[0]; sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT+f"anim_warrior_{SX}.blend",compress=True)
# bounds check of the sword per frame
import itertools
o=bpy.data.objects["weapon_warrior"]; W=getk(o,"male")
for a in("attack","skill"):
    for i,p in enumerate(P[a]):
        M=solve(p)["weapon"]; b=[]
        for d in DN:
            q_=[px(M@V(map(float,c)),d) for c in W]; b.append(min(min(x for x,_ in q_),127-max(x for x,_ in q_),min(y for _,y in q_),127-max(y for _,y in q_)))
        print(a,i,"margin",[round(x) for x in b])
meta(saved=True,secs=round(time.time()-t0,1))
rep={}
for a in("idle","walk"):
    r=[]
    for i,p in enumerate(P[a]):
        D=solve(p); r.append([round(((D["foot."+k]@J["ank"+k]).z-.10)*PXU,2) for k in "LR"])
    rep[a]=r
meta(ankle_lift_px_LR=rep)
