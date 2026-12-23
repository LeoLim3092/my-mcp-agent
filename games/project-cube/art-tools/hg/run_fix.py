import bpy, json, math, os, sys, time, numpy as np
t0=time.time(); sc=bpy.context.scene; bpy.context.preferences.filepaths.save_version=0
G="/workspace/assets/generated/"; OUT="/output/headgear_test/"; os.makedirs(OUT,exist_ok=True)
DIRS={"s":0,"sw":-45,"w":-90,"nw":-135,"n":180}
HAIR="buzz_cut crew_cut undercut mohawk spiky slick_back side_part messy_medium man_bun dreadlocks pixie bob long_straight high_ponytail side_ponytail twin_tails braid wavy_long space_buns half_shaved".split()
from mathutils import Vector, Matrix
arm=bpy.data.objects["Armature"]; root=bpy.data.objects["Root"]; body=bpy.data.objects["Body"]; T=G+"headgear_test/"
def q():
    sys.stdout.flush(); s,n=os.dup(1),os.open(os.devnull,os.O_WRONLY); os.dup2(n,1)
    try: bpy.ops.render.render(write_still=True)
    finally: os.dup2(s,1); os.close(n); os.close(s)
def load(f,nm):
    with bpy.data.libraries.load(f) as (s,d): d.objects=[nm]
    o=d.objects[0]; sc.collection.objects.link(o); o.parent=None; return o
def wr(o,f): bpy.data.libraries.write(OUT+f,{o,*[m for m in o.data.materials if m]},compress=True)
# --- ponytail: under_hat key re-routes the tail to the nape
o=load(G+"part_hair_high_ponytail.blend","hair_high_ponytail"); M=o.matrix_world.copy(); Mi=M.inverted()
old=[Vector(p) for p in ((0,0.14,1.56),(0.03,0.27,1.62),(0.09,0.38,1.54),(0.14,0.42,1.4),(0.15,0.4,1.24))]
new=[Vector(p) for p in ((0,0.17,1.30),(0.02,0.25,1.22),(0.04,0.28,1.10),(0.05,0.28,0.98),(0.05,0.26,0.86))]
kb=o.data.shape_keys.key_blocks; n=len(o.data.vertices); par=list(range(n))
def fi(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
for e in o.data.edges: par[fi(e.vertices[0])]=fi(e.vertices[1])
isl={}
for i in range(n): isl.setdefault(fi(i),[]).append(i)
capi=max(isl.values(),key=lambda v:max((M@kb[0].data[i].co).x for i in v)-min((M@kb[0].data[i].co).x for i in v))
moved=0
for g in isl.values():
    if g is capi: continue
    for i in g:
        c=M@kb[0].data[i].co; best=None
        for a in range(4):
            d=old[a+1]-old[a]; t=max(0,min(1,(c-old[a]).dot(d)/d.length_squared)); p=old[a]+d*t
            if best is None or (c-p).length<best[0]: best=((c-p).length,a,t,c-p)
        _,a,t,off=best; kb["under_hat"].data[i].co=Mi@(new[a].lerp(new[a+1],t)+off); moved+=1
wr(o,"part_hair_high_ponytail.blend"); pony=o
# --- greatsword on the back (hilt over the right shoulder, tip down left)
w=load(G+"part_weapon_warrior.blend","weapon_warrior"); bpy.context.view_layer.update()
P0=Matrix.Translation((-0.29,-0.02,0.6))@Matrix.Rotation(math.radians(-18),4,'Y')@Matrix.Rotation(math.radians(-10),4,'X')
w.data.transform(Matrix.Translation((-0.28,0.37,1.40))@Matrix.Rotation(math.radians(146),4,'Y')@P0.inverted()@w.matrix_world); w.matrix_world=Matrix()
for m in list(w.modifiers): w.modifiers.remove(m)
w.name=w.data.name="weapon_warrior_back"; w.vertex_groups.clear(); w.vertex_groups.new(name="spine").add(range(len(w.data.vertices)),1,'REPLACE')
w.modifiers.new("Armature",'ARMATURE'); wr(w,"part_weapon_warrior_back.blend")
w.modifiers[0].object=arm
hair={h:load(G+f"part_hair_{h}.blend","hair_"+h) for h in HAIR if h!="high_ponytail"}; hair["high_ponytail"]=pony
for x in list(hair.values())+[w]: x.parent=arm
def setk(o,k,v):
    if o.data.shape_keys and k in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks[k].value=v
cnt=0
for sex in "mf":
    for x in [body]+list(hair.values()): setk(x,"female",float(sex=="f"))
    setk(body,"male",float(sex=="m"))
    for d in DIRS:
        root.rotation_euler.z=math.radians(DIRS[d])
        jobs=[(w,f"weapon_warrior_back_idle_{d}_00",0),(pony,f"hair_high_ponytail_uh_upright_{d}",1)]
        if sex=="f": jobs+=[(hair[h],f"hair_{h}_upright_{d}",0) for h in HAIR]
        for x,st,uh in jobs:
            setk(x,"under_hat",float(uh))
            for ob in sc.objects:
                if ob.type=='MESH': ob.hide_render=ob is not body and ob is not x; ob.is_holdout=ob is body
            sc.render.filepath=OUT+f"raw_{sex}_{st}.png"; q(); cnt+=1
print("META:"+json.dumps({"rendered":cnt,"tail_verts_moved":moved,"of":n,"secs":round(time.time()-t0,1)}),flush=True)
