import bpy, bmesh, json, math, os, sys, time, glob, numpy as np
from mathutils import Vector, Matrix
t0=time.time(); sc=bpy.context.scene; bpy.context.preferences.filepaths.save_version=0
G="/workspace/assets/generated/"; FB=G+"faces_bodies/"; OUT="/output/faces_bodies/"; os.makedirs(OUT,exist_ok=True)
DIRS={"s":0,"sw":-45,"w":-90,"nw":-135,"n":180}; DN=list(DIRS)
PXU=128/1.92; C40,S40=math.cos(math.radians(40)),math.sin(math.radians(40))
# ---- the ONE deformation per sex -------------------------------------------
DZ={"m":2/(C40*PXU),"f":-1/(C40*PXU)}          # head offset: whole pixels on screen (+2 / -1 px)
Z =[0.00,0.36,0.50,0.62,0.72,0.80,0.86,0.95,1.04,1.12]
SX={"m":[1.16,1.12,1.08,1.04,1.04,1.06,1.10,1.18,1.24,1.24],"f":[1.10,1.15,1.22,1.28,1.20,0.82,0.74,0.80,0.80,0.80]}
SY={"m":[1.0,1.0,1.0,1.0,1.0,1.0,1.04,1.08,1.08,1.05],"f":[1.0,1.0,1.04,1.06,1.04,0.92,0.90,0.94,0.94,0.94]}
LZ=[0.0,0.10,0.23,0.36,0.50,0.64]
LC={"m":[0.122,0.123,0.121,0.118,0.110,0.103],"f":[0.068,0.069,0.073,0.079,0.088,0.096]}
LR={"m":[1.08,1.08,1.10,1.10,1.10,1.08],"f":[0.88,0.86,0.86,0.96,1.12,1.22]}
HZ={"m":4/(C40*PXU),"f":DZ["f"]}               # head parts: male head 2 px clear of the chest
CUTS=[0.23,0.36,0.50,0.62,0.72,0.80,0.86,0.95,1.04]
def ss(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def zs(sex,z): return DZ[sex]*ss((z-0.10)/1.02)
def deform(sex,g,c):
    x,y,z=c; s=1 if x>=0 else -1; a=abs(x)
    if g=="head":
        q=math.sqrt((x/.21)**2+(y/.20)**2+((z-1.36)/.22)**2)
        if q<1.12 and z<1.32:                 # jaw: square male, tapered female
            t=ss((1.32-z)/0.12); x*=1+t*(0.12 if sex=="m" else -0.12)
        return Vector((x,y,z+HZ[sex]))
    if g.startswith(("upper_arm","lower_arm","hand")):
        ax=0.225+(0.96-z)*0.2; r=1.14 if sex=="m" else 0.84
        if g.startswith("hand"): r=1.06 if sex=="m" else 0.90
        sh=0.17*(np.interp(1.06,Z,SX[sex])-1)
        dx=x-s*ax; cl=lambda q,m: q+max(-m,min(m,q))*(r-1)   # scale near the arm, only translate far from it (mage orb)
        if abs(dx)>0.11 and z>1.1: return Vector((x+s*sh, y, z+zs(sex,1.0)))
        return Vector((s*(ax+sh)+cl(dx,0.09), cl(y,0.09), z+zs(sex,1.0)))
    if g.startswith(("upper_leg","lower_leg","foot")):
        r=np.interp(z,LZ,LR[sex]); return Vector((s*np.interp(z,LZ,LC[sex])+(x-s*0.09)*r, y*(r if z>0.12 else (0.80 if sex=="m" else 0.84)), z+zs(sex,z)))
    k=np.interp(z,Z,SX[sex]); ky=np.interp(z,Z,SY[sex])
    if z>1.07 and g!="scarf":                                # neck keeps close to its size
        n=1.12 if sex=="m" else 0.88; k=n+(k-n)*max(ss((a-0.10)/0.05),1-ss((z-1.07)/0.03))
    up=(HZ[sex]-DZ[sex])*ss((z-1.10)/0.05) if a<0.10 and g!="scarf" else 0      # neck follows the head
    return Vector((x+s*min(a,0.17)*(k-1), y*ky, z+zs(sex,z)+up))
def fem_old(g,x,y,z):                         # key baked in the old part files
    s=1 if x>=0 else -1
    if g.startswith(('upper_arm','lower_arm','hand')): return x-0.05*s,y,z
    return x*fk(g,x,z),y,z
def fk(g,x,z):
    if g=='spine': return 1 if z>1.1 and abs(x)<0.11 else 0.8 if z>0.84 else 0.9 if z>0.78 else 1.1
    if g=='hips' or g.startswith('upper_leg'):
        if z>0.78: return 0.92
        if z>0.45: return 1.13
        return 1+0.13*max(0,min(1,(z-0.36)/0.09))
    return 1
BN={b.name for b in bpy.data.objects["Armature"].data.bones} if "Armature" in bpy.data.objects else set()
def groups(o):
    gi={g.index:g.name for g in o.vertex_groups}; r=[]
    for v in o.data.vertices:
        gs=[(g.weight,gi[g.group]) for g in v.groups if gi[g.group] in BN]; r.append(max(gs)[1] if gs else "head")
    return r
def getk(o,n):
    a=np.empty(len(o.data.vertices)*3,np.float32); o.data.shape_keys.key_blocks[n].data.foreach_get("co",a); return a.reshape(-1,3)
def cut(me,planes=CUTS):
    bm=bmesh.new(); bm.from_mesh(me)
    for z in planes: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1e-4,plane_co=(0,0,z),plane_no=(0,0,1))
    bm.to_mesh(me); bm.free(); me.update()
def prep(o):
    """undo the old female fit: female key becomes 'basis + sex-specific design change'. Run BEFORE cut()."""
    if not (o.data.shape_keys and "female" in o.data.shape_keys.key_blocks): return 0
    gr=groups(o); B=getk(o,"Basis"); F=getk(o,"female"); P=F.copy(); sp=0
    for i,g in enumerate(gr):
        b=tuple(map(float,B[i])); x,y,z=map(float,F[i])
        if max(abs(p-q) for p,q in zip((x,y,z),fem_old(g,*b)))<2e-3: P[i]=B[i]; continue
        if np.abs(F[i]-B[i]).max()<1e-5: P[i]=B[i]; continue      # rigid in the old file (orb, weapons)
        sp+=1; P[i][0]=x+0.05*(1 if x>=0 else -1) if g.startswith(('upper_arm','lower_arm','hand')) else x/fk(g,x,z)
    o.data.shape_keys.key_blocks["female"].data.foreach_set("co",P.ravel()); return sp
def rekey(o,rigid=None,floor=0.02):
    """build Basis/male/female(/under_hat) with deform(); female starts from the prep()ed key"""
    gr=groups(o); has=o.data.shape_keys; B=getk(o,"Basis") if has else np.array([v.co[:] for v in o.data.vertices],np.float32)
    F=getk(o,"female") if has and "female" in has.key_blocks else B; U=getk(o,"under_hat") if has and "under_hat" in has.key_blocks else None
    f=rigid or deform
    if o.name.startswith("hat_"): gr=["scarf" if g=="spine" else g for g in gr]   # scarf follows the shoulders, not the neck
    M=np.array([f("m",g,tuple(map(float,c))) for g,c in zip(gr,B)],np.float32); W=np.array([f("f",g,tuple(map(float,c))) for g,c in zip(gr,F)],np.float32)
    if has: o.shape_key_clear()
    o.data.vertices.foreach_set("co",B.ravel())
    o.shape_key_add(name="Basis"); d={}
    for n,a in (("male",M),("female",W))+((("under_hat",U),) if U is not None else ()):
        k=o.shape_key_add(name=n,from_mix=False); k.data.foreach_set("co",a.ravel()); k.value=0
        d[n]=round(float(np.linalg.norm(getk(o,n)-B,axis=1).max()),3)
    assert min(d["male"],d["female"])>floor,(o.name,d)
    return d
def bake(o):
    M=o.matrix_world.copy() if o.parent is None else o.matrix_basis.copy(); o.parent=None
    if M!=Matrix(): o.data.transform(M,shape_keys=True); o.matrix_world=Matrix()
def load(f,nm):
    with bpy.data.libraries.load(f) as (s,d): d.objects=[next(x for x in s.objects if x.split(".")[0]==nm)]
    o=d.objects[0]; sc.collection.objects.link(o); return o
def wr(o,f):
    o.parent=None
    for m in o.modifiers:
        if m.type=='ARMATURE': m.object=None
    bpy.data.libraries.write(OUT+f,{o,*[m for m in o.data.materials if m]},fake_user=True,compress=True)
def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
def q():
    sys.stdout.flush(); s,n=os.dup(1),os.open(os.devnull,os.O_WRONLY); os.dup2(n,1)
    try: bpy.ops.render.render(write_still=True)
    finally: os.dup2(s,1); os.close(n); os.close(s)
def setk(o,**k):
    if o.data.shape_keys:
        for n,v in k.items():
            if n in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks[n].value=v
def meta(**k): print("META:"+json.dumps(k),flush=True)
