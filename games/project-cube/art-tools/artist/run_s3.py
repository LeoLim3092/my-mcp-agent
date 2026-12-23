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
arm=bpy.data.objects["Armature"]
gm=toon("gunmetal",17); red=toon("darkred",25); stl=toon("steel",20); org=glow("glow_orange",27)
# helmet: open-face shell
bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=0.25,location=(0,0.02,1.39))
h=bpy.context.object; h.scale=(1.0,1.0,0.92); bpy.ops.object.transform_apply(scale=True)
bm=bmesh.new(); bm.from_mesh(h.data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().y<-0.06 and f.calc_center_median().z<1.47],context='FACES')
bm.to_mesh(h.data); bm.free()
sol=h.modifiers.new("s",'SOLIDIFY'); sol.thickness=0.03; bpy.ops.object.modifier_apply(modifier="s")
h.data.materials.append(gm); vg=h.vertex_groups.new(name="head"); vg.add(range(len(h.data.vertices)),1,'REPLACE')
P=[h, prim("cube",(0,0.02,1.62),(0.07,0.36,0.08),red,"head",bevel=0.015),          # crest
   prim("cube",(0,-0.215,1.47),(0.3,0.04,0.045),org,"head"),                        # brow visor strip
   prim("cube",(0,0,0.97),(0.44,0.3,0.36),gm,"spine",bevel=0.05),                    # chest plate
   prim("cube",(0,-0.155,1.0),(0.16,0.03,0.04),org,"spine"),                         # chest glow
   prim("cube",(0,0.22,1.0),(0.3,0.16,0.3),gm,"spine",bevel=0.03),                   # power pack
   prim("cube",(0.08,0.31,1.0),(0.05,0.03,0.2),org,"spine"),prim("cube",(-0.08,0.31,1.0),(0.05,0.03,0.2),org,"spine"),
   prim("cube",(0,0,0.73),(0.34,0.25,0.16),red,"hips",bevel=0.03)]                   # cloth faulds
for s,x in (("L",1),("R",-1)):
    P+=[prim("sphere",(0.3*x,0,1.1),(0.34,0.32,0.24),gm,"upper_arm."+s,seg=10,rings=6),   # pauldron
        prim("cube",(0.3*x,0,1.0),(0.3,0.28,0.05),red,"upper_arm."+s),                   # trim
        prim("cube",(0.27*x,0,0.74),(0.15,0.15,0.18),gm,"lower_arm."+s,bevel=0.02),       # gauntlet
        prim("cube",(0.285*x,0,0.61),(0.15,0.15,0.12),gm,"hand."+s,bevel=0.02),           # fist plate
        prim("cube",(0.1*x,-0.02,0.6),(0.15,0.2,0.18),gm,"hips",bevel=0.02),               # tasset
        prim("cube",(0.09*x,0,0.46),(0.17,0.18,0.16),gm,"upper_leg."+s,bevel=0.02),       # thigh
        prim("cube",(0.09*x,-0.03,0.16),(0.18,0.27,0.3),gm,"lower_leg."+s,bevel=0.03),    # boot
        prim("cube",(0.09*x,0,0.3),(0.19,0.21,0.05),red,"lower_leg."+s)]                  # boot cuff
out=join(P,"outfit_warrior"); rig(out,arm)
save("/output/part_outfit_warrior.blend"); t_out=tris(out)
bpy.data.objects.remove(out,do_unlink=True)
# plasma greatsword in right hand (-X), tip up and outward
W=[prim("cyl",(0,0,0),(0.05,0.05,0.2),red,"weapon"),
   prim("cube",(0,0,0.12),(0.26,0.07,0.05),gm,"weapon",bevel=0.01),
   prim("cube",(0,0,0.52),(0.14,0.035,0.76),stl,"weapon"),
   prim("cube",(0.085,0,0.52),(0.035,0.04,0.76),org,"weapon"),prim("cube",(-0.085,0,0.52),(0.035,0.04,0.76),org,"weapon"),
   prim("cube",(0,0,0.93),(0.1,0.04,0.08),org,"weapon",rot=(0,45,0))]
wp=join(W,"weapon_warrior")
wp.matrix_world=Matrix.Translation((-0.29,-0.02,0.6))@Matrix.Rotation(math.radians(-18),4,'Y')@Matrix.Rotation(math.radians(-10),4,'X')
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); rig(wp,arm)
save("/output/part_weapon_warrior.blend")
b=bpy.data.objects["Body"]
print("META:"+json.dumps({"tris_outfit":t_out,"tris_weapon":tris(wp),"tris_body":tris(b),"tris_total":t_out+tris(wp)+tris(b)}))
