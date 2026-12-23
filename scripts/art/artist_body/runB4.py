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
FORCE={f'raw_f_{s}_idle_s_00.png' for s in ['outfit_mage','outfit_ranger','weapon_mage','weapon_ranger']+[k+'_'+i for k,its in (('top','crew_tee zip_jacket armored_vest'),('bottom','cargo_pants shorts_leggings utility_skirt'),('gloves','fingerless tactical tech_gauntlet'),('feet','sneakers combat_boots mag_boots'),('belt','utility_belt holster_belt energy_cell_belt'),('necklace','dog_tags data_chip_pendant glowing_collar')) for i in its.split()]}
import time, os
t0=time.time()
arm=bpy.data.objects["Armature"]; root=bpy.data.objects["Root"]; body=bpy.data.objects["Body"]
G="/workspace/assets/generated/"
ITEMS=[("outfit","warrior"),("outfit","mage"),("outfit","ranger"),("weapon","warrior"),("weapon","mage"),("weapon","ranger")]
for s,its in (("top","crew_tee zip_jacket armored_vest"),("bottom","cargo_pants shorts_leggings utility_skirt"),("gloves","fingerless tactical tech_gauntlet"),
              ("feet","sneakers combat_boots mag_boots"),("belt","utility_belt holster_belt energy_cell_belt"),("necklace","dog_tags data_chip_pendant glowing_collar")):
    ITEMS+=[(s,i) for i in its.split()]
parts={}
for slot,item in ITEMS:
    nm=f"{slot}_{item}"
    with bpy.data.libraries.load(G+f"part_{nm}.blend") as (src,dst): dst.objects=[nm]
    o=dst.objects[0]; sc.collection.objects.link(o); o.parent=arm
    md=o.modifiers.get("Armature") or o.modifiers.new("Armature",'ARMATURE'); md.object=arm; parts[nm]=o
root.rotation_euler.z=0; bpy.context.view_layer.update()
kb=body.data.shape_keys.key_blocks
done=[]; skipped=[]; left=[]
jobs=[(sx,"body_base",None) for sx in "mf"]+[(sx,nm,o) for sx in "mf" for nm,o in parts.items()]
for sx,nm,o in jobs:
    p=f"raw_{sx}_{nm}_idle_s_00.png"
    if os.path.exists(G+p) and p not in globals().get("FORCE",()): skipped.append(p); continue
    if time.time()-t0>21: left.append(p); continue
    kb["male"].value=1.0 if sx=="m" else 0.0; kb["female"].value=1.0 if sx=="f" else 0.0
    for q in parts.values():
        if q.data.shape_keys: q.data.shape_keys.key_blocks["female"].value=1.0 if sx=="f" else 0.0
    for ob in sc.objects:
        if ob.type=='MESH':
            if o is None: ob.hide_render= ob is not body; ob.is_holdout=False
            else: ob.hide_render= ob not in (o,body); ob.is_holdout= ob is body
    sc.render.filepath="/output/"+p; bpy.ops.render.render(write_still=True); done.append(p)
print("META:"+json.dumps({"done":len(done),"skipped":skipped,"left":len(left),"holdout":"Body only","secs":round(time.time()-t0,1)}))
