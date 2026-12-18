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
body=bpy.data.objects["Body"]; me=body.data; kb=me.shape_keys.key_blocks; n=len(me.vertices)
mw=body.matrix_world; mi=mw.inverted()
basis=np.zeros(n*3,np.float32); kb["Basis"].data.foreach_get("co",basis); basis=basis.reshape(n,3)
fem=basis.copy()
for i in range(n):
    w=mw@Vector(basis[i]); x,y,z=w; nx=x
    if 0.84<z<1.12 and abs(x)<0.18: nx=x*0.88
    elif 0.55<z<=1.12 and abs(x)>=0.18: nx=x-0.025*np.sign(x)
    if 0.78<z<=0.86: nx=x*0.9
    if 0.45<z<=0.78 and abs(x)<0.2: nx=x*1.13
    fem[i]=mi@Vector((nx,y,z))
kb["female"].data.foreach_set("co",fem.ravel()); me.update()
d={}
for k in kb:
    a=np.zeros(n*3,np.float32); k.data.foreach_get("co",a); d[k.name]=float(np.abs(a.reshape(n,3)-basis).max())
kb["male"].value=1.0; kb["female"].value=0.0
save("/output/base_body_v2.blend")
# warrior outfit female key, saved as a new v2 part file (style-test file untouched)
def fem_default(g,x,y,z):
    s=1 if x>=0 else -1
    if g.startswith(('upper_arm','lower_arm','hand')): return x-0.05*s,y,z
    if g=='spine':
        if z>1.1 and abs(x)<0.11: return x,y,z   # neck items keep size
        if z>0.84: return x*0.8,y,z
        if z>0.78: return x*0.9,y,z
        return x*1.1,y,z
    if g=='hips' or g.startswith('upper_leg'):
        if z>0.78: return x*0.92,y,z
        if z>0.45: return x*1.13,y,z
        t=max(0,min(1,(z-0.36)/0.09)); return x*(1+0.13*t),y,z
    return x,y,z
arm=bpy.data.objects["Armature"]; BONES=set(b.name for b in arm.data.bones)
with bpy.data.libraries.load("/workspace/assets/generated/part_outfit_warrior.blend") as (src,dst): dst.objects=["outfit_warrior"]
o=dst.objects[0]; sc.collection.objects.link(o); o.parent=None
bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active=o
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
gi={g.index:g.name for g in o.vertex_groups}
o.shape_key_add(name="Basis"); kf=o.shape_key_add(name="female",from_mix=False)
for i,v in enumerate(o.data.vertices):
    bone=next(gi[g.group] for g in v.groups if gi[g.group] in BONES); kf.data[i].co=fem_default(bone,*v.co)
md=o.modifiers.get("Armature"); md.object=None; o["armature"]="Armature"
bpy.data.libraries.write("/output/part_outfit_warrior_v2.blend",{o,*[m for m in o.data.materials]},compress=True)
a=np.array([kf.data[i].co-v.co for i,v in enumerate(o.data.vertices)])
cam=sc.camera.data
print("META:"+json.dumps({"key_max_delta":d,"warrior_f_delta":float(np.abs(a).max()),"ortho":cam.ortho_scale,"shift":[cam.shift_x,cam.shift_y],"body_world_mtx_identity_rot":[round(c,3) for c in mw.to_euler()]+[round(c,3) for c in mw.to_scale()]}))
