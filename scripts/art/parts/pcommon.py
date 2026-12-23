# parts renderer: shared part. Needs fb, fbx, sex_<class>_<sex>, pix, post, dead_r before it
import re
PO="/output/parts/"; PI=G+"parts/"; os.makedirs(PO,exist_ok=True); TMP="/tmp/rp.png"
arm=bpy.data.objects["Armature"]; root=bpy.data.objects["Root"]; body=bpy.data.objects["Body"]; jo=bpy.data.objects["body_joints"]; O=bpy.data.objects
NF=dict(idle=4,walk=8,attack=6,skill=4,hurt=2,dead=1); ACTS=list(NF); KN="female" if SX=="f" else "male"; FEM=SX=="f"; V=Vector
for k_,v_ in {12:23,15:23,29:21}.items(): FL[k_]=v_
GLOW={27:24,28:14,29:12}
PF.update({"gloves_tech_gauntlet":["white","gun","cyan"],"hat_headset_band":["white","gun","lime"]})
PF["hair_high_ponytail"]=["blonde","red","cyan"]
def trim(r):
    """keep raw pixels 2 px off the cell edge, so the outline never touches it"""
    b=r[...,3]>=.5
    if not (b[:2].any() or b[-2:].any() or b[:,:2].any() or b[:,-2:].any()): return r,False
    z=np.zeros_like(r); z[2:-2,2:-2]=r[2:-2,2:-2]; return z,True
if CLS=="ranger": sc.frame_set(1)
def saveA(a,p):
    h,w,_=a.shape; i=bpy.data.images.new("o",w,h,alpha=True); i.pixels.foreach_set(np.ascontiguousarray(np.flipud(a),dtype=np.float32).ravel()); i.filepath_raw=p; i.file_format='PNG'; i.save(); bpy.data.images.remove(i)
def loadA(p):
    i=bpy.data.images.load(p); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); return np.flipud(a.reshape(h,w,4)).copy()
def bind(o):
    o.parent=arm; m=next((m for m in o.modifiers if m.type=='ARMATURE'),None) or o.modifiers.new("Armature",'ARMATURE'); m.object=arm; return o
def mhex(m): return next((x.inputs["Color"].default_value[:3] for x in m.node_tree.nodes if x.type in("BSDF_TOON","EMISSION","BSDF_DIFFUSE")),(0,0,0))
def s2(c): return np.array([x*12.92 if x<=.0031308 else 1.055*x**(1/2.4)-.055 for x in c])
def fams(objs):
    r=set()
    for o in objs:
        used={p.material_index for p in o.data.polygons}
        for i,m in enumerate(o.data.materials):
            if m and i in used: k=int(((master-s2(mhex(m)))**2).sum(-1).argmin()); r|={f for f,v in FAM.items() if k in v}
    return sorted(r)
def palof(nm,objs):
    f=PF.get(nm) or fams(objs); return master[sorted({i for q_ in f for i in FAM[q_]}|{9,30,31})],f
ALLB=[]
PSRC=G+"parts_src/"   # newer models win over faces_bodies; "<name>_uh" may have its own file
def fresh(slot,item,src=None):
    n=f"{slot}_{item}"; o=bind(load((PSRC if os.path.exists(PSRC+f"part_{n}.blend") else src or FB)+f"part_{n}.blend",n)); setk(o,male=float(not FEM),female=float(FEM),under_hat=0.0); o.name="P_"+n; return o
def shoot(show,hold=None):
    hold=[body,jo] if hold is None else hold
    for ob in sc.objects:
        if ob.type=='MESH': ob.hide_render= ob not in show and ob not in hold; ob.is_holdout= ob in hold
    sc.render.filepath=TMP; q(); return load_rgba(TMP)
SLO=[body,*[O[n] for n in (OUTFIT,"outfit_joints",HAT,WB,ORB) if n]]
def pose(a,d,i):
    n=("attack_v" if CLS=="mage" and a=="attack" and d in("s","n") else f"{a}_{d}" if CLS=="ranger" and a in("attack","skill") else a)
    root.rotation_euler.z=math.radians(DIRS[d]); arm.animation_data.action=bpy.data.actions[n]; arm.animation_data.action_slot=bpy.data.actions[n].slots[0]; sc.frame_set(i+1)
    if a=="dead": deadyaw(d)
    slide(a,d,SLO)
def glowpulse(a,m,f):
    global ORG,DIM
    for k,g in (("orange",27),("cyan",28),("lime",29)):
        if k in f: ORG=master[g]; DIM=master[GLOW[g]]; a=pulse(a,m)
    return a
def isglow(f): return any(k in f for k in("orange","cyan","lime"))
