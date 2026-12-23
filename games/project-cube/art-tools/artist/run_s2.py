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
# load studio.blend: finalize light, build base body + armature
sun=bpy.data.objects["Key"]; sun.data.energy=2.0
sc.world.node_tree.nodes["Background"].inputs[1].default_value=1.15
save("/output/studio.blend")
root=bpy.data.objects.new("Root",None); sc.collection.objects.link(root)
ad=bpy.data.armatures.new("Armature"); arm=bpy.data.objects.new("Armature",ad); sc.collection.objects.link(arm); arm.parent=root
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
def B(n,h,t,p=None):
    b=ad.edit_bones.new(n); b.head=h; b.tail=t
    if p: b.parent=ad.edit_bones[p]; b.use_connect=False
B("hips",(0,0,0.62),(0,0,0.8)); B("spine",(0,0,0.8),(0,0,1.12),"hips"); B("head",(0,0,1.12),(0,0,1.6),"spine")
B("head_anchor",(0,0,1.36),(0,0,1.46),"head")
for s,x in (("L",1),("R",-1)):
    B("upper_arm."+s,(0.2*x,0,1.06),(0.25*x,0,0.86),"spine"); B("lower_arm."+s,(0.25*x,0,0.86),(0.28*x,0,0.68),"upper_arm."+s)
    B("hand."+s,(0.28*x,0,0.68),(0.29*x,0,0.56),"lower_arm."+s)
    B("upper_leg."+s,(0.09*x,0,0.62),(0.09*x,0,0.36),"hips"); B("lower_leg."+s,(0.09*x,0,0.36),(0.09*x,0,0.1),"upper_leg."+s)
    B("foot."+s,(0.09*x,0,0.1),(0.09*x,-0.14,0.03),"lower_leg."+s)
B("weapon",(-0.29,0,0.6),(-0.29,0,0.75),"hand.R")
bpy.ops.object.mode_set(mode='OBJECT')
skin=toon("skin1",1); suit=toon("suit",8); eye=toon("eye",9)
P=[prim("sphere",(0,0,1.36),(0.42,0.4,0.44),skin,"head",seg=12,rings=8),
   prim("cube",(0.075,-0.19,1.33),(0.04,0.04,0.06),eye,"head"),prim("cube",(-0.075,-0.19,1.33),(0.04,0.04,0.06),eye,"head"),
   prim("cyl",(0,0,1.13),(0.12,0.12,0.06),skin,"spine"),
   prim("cube",(0,0,0.96),(0.32,0.2,0.32),suit,"spine",bevel=0.03),
   prim("cube",(0,0,0.72),(0.28,0.19,0.18),suit,"hips",bevel=0.03)]
for s,x in (("L",1),("R",-1)):
    P+= [prim("cyl",(0.225*x,0,0.96),(0.1,0.1,0.22),suit,"upper_arm."+s,rot=(0,-14*x,0)),
         prim("cyl",(0.265*x,0,0.77),(0.09,0.09,0.2),suit,"lower_arm."+s,rot=(0,-9*x,0)),
         prim("sphere",(0.285*x,0,0.62),(0.13,0.12,0.13),skin,"hand."+s,seg=8,rings=5),
         prim("cyl",(0.09*x,0,0.5),(0.14,0.14,0.28),suit,"upper_leg."+s),
         prim("cyl",(0.09*x,0,0.23),(0.12,0.12,0.28),suit,"lower_leg."+s),
         prim("cube",(0.09*x,-0.04,0.05),(0.13,0.24,0.1),suit,"foot."+s,bevel=0.02)]
body=join(P,"Body"); rig(body,arm)
body.shape_key_add(name="Basis"); km=body.shape_key_add(name="male",from_mix=False); kf=body.shape_key_add(name="female",from_mix=False)
for i,v in enumerate(body.data.vertices):
    x,y,z=v.co
    if 0.84<z<1.12 and abs(x)<0.18: km.data[i].co.x=x*1.12; kf.data[i].co.x=x*0.88       # chest/shoulder width
    elif 0.55<z<=1.12 and abs(x)>=0.18: km.data[i].co.x=x+0.025*np.sign(x); kf.data[i].co.x=x-0.025*np.sign(x)  # arms follow
    if 0.78<z<=0.86: kf.data[i].co.x=x*0.9                                                # waist
    if 0.45<z<=0.78 and abs(x)<0.2: kf.data[i].co.x=x*1.13                                 # hips
km.value=1.0
save("/output/base_body.blend")
top=max((body.matrix_world@v.co).z for v in body.data.vertices)
print("META:"+json.dumps({"tris_body":tris(body),"height":round(top,3),"head_ratio":round((top-1.14)/top,3),"bones":len(ad.bones),"shape_keys":[k.name for k in body.data.shape_keys.key_blocks]}))
