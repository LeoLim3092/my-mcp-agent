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
G="/workspace/assets/generated/"
def load_rgba(p):
    img=bpy.data.images.load(p); w,h=img.size
    return np.flipud(np.array(img.pixels[:],dtype=np.float32).reshape(h,w,4))
def save_rgba(arr,p):
    h,w,_=arr.shape; img=bpy.data.images.new("o",w,h,alpha=True)
    img.pixels[:]=np.flipud(arr).ravel(); img.filepath_raw=p; img.file_format='PNG'; img.save()
master=load_rgba(G+"palette_master.png")[0,:,:3]
master=np.round(master*255)/255
CH=[0,1,2,7,8,9,16,17,18,19,20,24,25,26,27,30,31]; pal=master[CH]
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
L=["body_base","outfit_warrior","weapon_warrior"]; D=["s","sw","w","nw","n"]
strip=np.zeros((128,640,4),np.float32); meta={}; rawA=set()
for j,d in enumerate(D):
    lay={}
    for l in L:
        r=load_rgba(G+f"raw_m_{l}_idle_{d}_00.png"); rawA|=set(np.unique(np.round(r[...,3]*255)).astype(int).tolist())
        lay[l]=pixel_pass(r,pal); save_rgba(lay[l],f"/output/spr_m_{l}_idle_{d}_00.png")
    order=L if d in("s","sw","w") else [L[2],L[0],L[1]]
    st=np.zeros((128,128,4),np.float32)
    for l in order: m=lay[l][...,3]>0.5; st[m]=lay[l][m]
    strip[:,j*128:(j+1)*128]=st
    a=st[...,3]>0.5; rows=np.where(a.any(1))[0]; cols=np.where(a.any(0))[0]
    rawfoot=max(np.where((load_rgba(G+f"raw_m_{l}_idle_{d}_00.png")[...,3]>=0.5).any(1))[0].max() for l in L)
    meta[d]={"h":int(rows[-1]-rows[0]+1),"top":int(rows[0]),"foot":int(rows[-1]),"foot_raw":int(rawfoot),"x":[int(cols[0]),int(cols[-1])],
             "edge":bool(a[0].any() or a[-1].any() or a[:,0].any() or a[:,-1].any())}
save_rgba(strip,"/output/test_warrior_m_v1.png")
chk=load_rgba("/output/test_warrior_m_v1.png"); A=chk[...,3]; op=np.round(chk[A>0.5][:,:3]*255).astype(int)
cols=np.unique(op,axis=0); m255=np.round(master*255).astype(int)
inpal=all((m255==c).all(1).any() for c in cols)
hexes=["%02X%02X%02X"%tuple(c) for c in cols]
sat=[(h) for c,h in zip(cols,hexes) if c.max()-c.min()==c.max() and c.max()>0 and h!="FF7A00"]
cnt={h:int((op==c).all(1).sum()) for c,h in zip(cols,hexes)}
print("META:"+json.dumps({"dirs":meta,"raw_alpha":sorted(rawA),"final_alpha":sorted(set(np.round(A*255).astype(int).ravel().tolist())),
  "colors":len(cols),"in_master":inpal,"sat_non_accent":sat,"counts":cnt}))
