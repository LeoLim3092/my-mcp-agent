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
from bpy_extras.object_utils import world_to_camera_view
def fixcam(scale):
    s=bpy.context.scene; cam=s.camera; cam.data.ortho_scale=scale; cam.data.shift_x=0; cam.data.shift_y=0
    bpy.context.view_layer.update()
    for _ in range(2):
        v=world_to_camera_view(s,cam,Vector((0,0,0))); px,py=v.x*128,(1-v.y)*128
        cam.data.shift_x+=(px-64)/128; cam.data.shift_y+=(116-py)/128; bpy.context.view_layer.update()
    v=world_to_camera_view(s,cam,Vector((0,0,0)))
    return {"ortho_scale":scale,"shift_x":round(cam.data.shift_x,5),"shift_y":round(cam.data.shift_y,5),"origin_px":[round(v.x*128,2),round((1-v.y)*128,2)]}
SCALE=1.92
m1=fixcam(SCALE); save("/output/studio.blend")
bpy.ops.wm.open_mainfile(filepath="/workspace/assets/generated/base_body.blend")
bpy.context.preferences.filepaths.save_version=0
m2=fixcam(SCALE); save("/output/base_body.blend"); sc=bpy.context.scene
print("META:"+json.dumps({"studio":m1,"base_body":m2}))
import time
from bpy_extras.object_utils import world_to_camera_view
t0=time.time()
sc=bpy.context.scene
arm=bpy.data.objects["Armature"]; root=bpy.data.objects["Root"]; body=bpy.data.objects["Body"]; cam=sc.camera
body.data.shape_keys.key_blocks["male"].value=1.0; body.data.shape_keys.key_blocks["female"].value=0.0
G="/workspace/assets/generated/"
parts={}
for slot,item in (("outfit","warrior"),("weapon","warrior")):
    nm=f"{slot}_{item}"
    with bpy.data.libraries.load(G+f"part_{nm}.blend") as (src,dst): dst.objects=[nm]
    o=dst.objects[0]; sc.collection.objects.link(o); o.parent=arm; o.modifiers["Armature"].object=arm; parts[nm]=o
DIRS={"s":0,"sw":-45,"w":-90,"nw":-135,"n":180}
layers=[("body_base",[body],[]),("outfit_warrior",[parts["outfit_warrior"]],[body]),
        ("weapon_warrior",[parts["weapon_warrior"]],[body,parts["outfit_warrior"]])]
anch={}
for dname,deg in DIRS.items():
    root.rotation_euler.z=math.radians(deg); bpy.context.view_layer.update()
    hp=arm.matrix_world@arm.pose.bones["head_anchor"].head
    v=world_to_camera_view(sc,cam,hp); anch[dname]=[round(v.x*128,2),round((1-v.y)*128,2)]
    for lname,show,hold in layers:
        for ob in sc.objects:
            if ob.type=='MESH': ob.hide_render=not(ob in show or ob in hold); ob.is_holdout=ob in hold
        sc.render.filepath=f"/output/raw_m_{lname}_idle_{dname}_00.png"; bpy.ops.render.render(write_still=True)
print("META:"+json.dumps({"head_anchor_px":anch,"renders":15,"secs":round(time.time()-t0,1)}))
