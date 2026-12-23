import bpy, math, json, bmesh, numpy as np
from mathutils import Vector, Matrix
bpy.context.preferences.filepaths.save_version = 0
sc = bpy.context.scene
HEX="F6D3B3 E0A882 B97A5A 7E4A38 8A5A3A 6A4028 44281A 4A4552 2F2B36 1C1A22 E8C872 C49A48 8E6A2E C8D2E0 9AA6BA 6A7488 6E7480 4C525E 30343E A9B3BE 7C8794 F2F4F6 CDD3DA 9AA3AE B23A3A 862A30 561C24 FF7A00 00E5FF 8CFF00 2A1C20 1A2030".split()
def lin(c): return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
def hexlin(i): h=HEX[i]; return [lin(int(h[k:k+2],16)/255) for k in (0,2,4)]
def toon(name, idx):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new("ShaderNodeOutputMaterial"); mx=nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value=0.73
    for k,sz in ((1,0.25),(2,0.6)):
        t=nt.nodes.new("ShaderNodeBsdfToon"); t.component='DIFFUSE'
        t.inputs["Color"].default_value=(*hexlin(idx),1); t.inputs["Size"].default_value=sz; t.inputs["Smooth"].default_value=0
        nt.links.new(t.outputs[0],mx.inputs[k])
    nt.links.new(mx.outputs[0],out.inputs[0]); return m
def glow(name, idx):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new("ShaderNodeOutputMaterial"); e=nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value=(*hexlin(idx),1); e.inputs[1].default_value=1.0
    nt.links.new(e.outputs[0],out.inputs[0]); return m
def prim(kind, loc, scale, mat, group, rot=(0,0,0), bevel=0.0, **kw):
    f={"cube":bpy.ops.mesh.primitive_cube_add,"sphere":bpy.ops.mesh.primitive_uv_sphere_add,"cyl":bpy.ops.mesh.primitive_cylinder_add}[kind]
    if kind=="cube": f(size=1, location=loc)
    elif kind=="sphere": f(segments=kw.get("seg",10), ring_count=kw.get("rings",6), radius=0.5, location=loc)
    else: f(vertices=kw.get("seg",8), radius=0.5, depth=1, location=loc)
    o=bpy.context.object; o.scale=scale; o.rotation_euler=[math.radians(a) for a in rot]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if bevel:
        b=o.modifiers.new("b",'BEVEL'); b.width=bevel; b.segments=1; b.limit_method='ANGLE'
        bpy.ops.object.modifier_apply(modifier="b")
    o.data.materials.append(mat)
    vg=o.vertex_groups.new(name=group); vg.add(range(len(o.data.vertices)),1.0,'REPLACE')
    return o
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join()
    o=bpy.context.object; o.name=name; o.data.name=name; bpy.ops.object.shade_flat(); return o
def rig(o, arm):
    o.parent=arm; m=o.modifiers.new("Armature",'ARMATURE'); m.object=arm
def tris(o):
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); n=len(me.loop_triangles); e.to_mesh_clear(); return n
def save(p): bpy.ops.wm.save_as_mainfile(filepath=p, compress=True)
FORCE={"top_crew_tee","top_zip_jacket","top_armored_vest","outfit_mage","outfit_ranger"}
import os, time
t0=time.time()
G="/workspace/assets/generated/"
def load_rgba(p):
    img=bpy.data.images.load(p); w,h=img.size
    a=np.flipud(np.array(img.pixels[:],dtype=np.float32).reshape(h,w,4)); bpy.data.images.remove(img); return a
def save_rgba(arr,p):
    h,w,_=arr.shape; img=bpy.data.images.new("o",w,h,alpha=True)
    img.pixels[:]=np.flipud(arr).ravel(); img.filepath_raw=p; img.file_format='PNG'; img.save(); bpy.data.images.remove(img)
master=np.round(load_rgba(G+"palette_master.png")[0,:,:3]*255)/255
def snap(rgb,p): return p[((rgb[...,None,:]-p[None,None])**2).sum(-1).argmin(-1)]
def pixel_pass(arr0,palette,f=0.3):
    arr=np.pad(arr0,((1,1),(1,1),(0,0)))
    alpha=arr[...,3]>=0.5; rgb=arr[...,:3]
    out=np.zeros_like(arr); out[...,:3]=np.where(alpha[...,None],snap(rgb,palette),0); out[...,3]=alpha
    edge=np.zeros_like(alpha); src=np.zeros_like(rgb)
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
        nb=np.roll(np.roll(alpha,dy,0),dx,1); nbc=np.roll(np.roll(out[...,:3],dy,0),dx,1)
        new=nb&~alpha&~edge; src[new]=nbc[new]; edge|=new
    dk=snap(src*f,palette)
    out[...,:3]=np.where(edge[...,None],dk,out[...,:3]); out[...,3]=np.where(edge,1.0,out[...,3]); return out[1:-1,1:-1]
CH=[0,1,2,7,8,9,16,17,18,19,20,24,25,26,27,30,31]   # style-test set (body + warrior)
FAM={8:[7,8,9],25:[24,25,26],22:[21,22,23],17:[16,17,18],18:[16,17,18],20:[19,20,17],5:[4,5,6],6:[4,5,6],14:[13,14,15],
     15:[14,15,31],12:[11,12,6],10:[10,11,12],11:[10,11,12],28:[28],29:[29]}
MI={"top_crew_tee":[8,25,22],"top_zip_jacket":[20,14,17],"top_armored_vest":[20,17],"bottom_cargo_pants":[6,5],"bottom_shorts_leggings":[25,15],
    "bottom_utility_skirt":[5,25,17],"gloves_fingerless":[8,5],"gloves_tactical":[20,17],"gloves_tech_gauntlet":[22,28],"feet_sneakers":[22,25],
    "feet_combat_boots":[6,5,17],"feet_mag_boots":[28,17],"belt_utility_belt":[6,20,5],"belt_holster_belt":[6,18,20,17],"belt_energy_cell_belt":[22,28,17],
    "necklace_dog_tags":[22,20],"necklace_data_chip_pendant":[8,28,17],"necklace_glowing_collar":[28,17],"outfit_mage":[22,8,28,15],
    "outfit_ranger":[6,5,11,29,10,12,18],"weapon_mage":[22,28,17],"weapon_ranger":[6,5,29,17,18,20]}
def pal_for(nm):
    if nm not in MI: return CH
    s={9,30,31}
    for i in MI[nm]: s|=set(FAM[i])
    return sorted(s)
names=["body_base","outfit_warrior","weapon_warrior"]+list(MI)
m255=np.round(master*255).astype(int)
def hexes(a):
    op=np.round(a[a[...,3]>0.5][:,:3]*255).astype(int); u=np.unique(op,axis=0)
    return ["%02X%02X%02X"%tuple(c) for c in u], all((m255==c).all(1).any() for c in u)
meta={}; lay={}
for sx in "mf":
    for nm in names:
        sp=f"spr_{sx}_{nm}_idle_s_00.png"
        if os.path.exists(G+sp) and nm not in globals().get("FORCE",()): lay[sx,nm]=load_rgba(G+sp); st="kept"
        else:
            idx=pal_for(nm); out=pixel_pass(load_rgba(G+f"raw_{sx}_{nm}_idle_s_00.png"),master[idx]); save_rgba(out,"/output/"+sp)
            lay[sx,nm]=out; st="new"
        a=lay[sx,nm]; A=a[...,3]>0.5; hx,ok=hexes(a); rows=np.where(A.any(1))[0]; cols=np.where(A.any(0))[0]
        meta[f"{sx}_{nm}"]=[st,len(hx),ok,sorted(set(np.round(a[...,3]*255).astype(int).ravel().tolist())),
            bool(A[0].any() or A[-1].any() or A[:,0].any() or A[:,-1].any()),[int(rows[0]),int(rows[-1]),int(cols[0]),int(cols[-1])] if len(rows) else None]
# stacked checks
ORDER=["body","outfit","feet","bottom","top","belt","gloves","necklace","weapon"]
def stack(sx,ls):
    st=np.zeros((128,128,4),np.float32)
    for l in sorted(ls,key=lambda n:ORDER.index(n.split("_")[0]) if n!="body_base" else 0):
        a=lay[sx,l]; m=a[...,3]>0.5; st[m]=a[m]
    return st
combos={"warrior":["body_base","outfit_warrior","weapon_warrior"],"mage":["body_base","outfit_mage","weapon_mage"],"ranger":["body_base","outfit_ranger","weapon_ranger"],
        "casual1":["body_base","top_crew_tee","bottom_cargo_pants","feet_sneakers","gloves_fingerless","belt_utility_belt","necklace_dog_tags"],
        "casual2":["body_base","top_zip_jacket","bottom_utility_skirt","feet_mag_boots","gloves_tech_gauntlet","belt_energy_cell_belt","necklace_glowing_collar"],
        "casual3":["body_base","top_armored_vest","bottom_shorts_leggings","feet_combat_boots","gloves_tactical","belt_holster_belt","necklace_data_chip_pendant"]}
sm={}
for sx in "mf":
    for k,ls in combos.items():
        st=stack(sx,ls); A=st[...,3]>0.5; rows=np.where(A.any(1))[0]; cols=np.where(A.any(0))[0]; hx,ok=hexes(st)
        sm[f"{sx}_{k}"]={"colors":len(hx),"rows":[int(rows[0]),int(rows[-1])],"h":int(rows[-1]-rows[0]+1),"x":[int(cols[0]),int(cols[-1])],"inpal":ok}
        if k in ("ranger","mage","casual2"): save_rgba(st,f"/output/chk_{sx}_{k}_stack.png")
print("META:"+json.dumps({"layers":meta,"stacks":sm,"secs":round(time.time()-t0,1)}))
