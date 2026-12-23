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
# requires lib.py above. Opens base_body.blend. Models and writes body-region part files.
import time
t0=time.time()
arm=bpy.data.objects["Armature"]
SIDES=(("L",1),("R",-1))
def cone(loc,r1,r2,depth,sy,mat,group,seg=10):
    bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r1,radius2=r2,depth=depth,location=loc)
    o=bpy.context.object; o.scale=(1,sy,1); bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    o.data.materials.append(mat); vg=o.vertex_groups.new(name=group); vg.add(range(len(o.data.vertices)),1,'REPLACE'); return o
def torus(loc,R,r,rot,mat,group):
    bpy.ops.mesh.primitive_torus_add(major_segments=12,minor_segments=4,major_radius=R,minor_radius=r,location=loc,rotation=[math.radians(a) for a in rot])
    o=bpy.context.object; bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    o.data.materials.append(mat); vg=o.vertex_groups.new(name=group); vg.add(range(len(o.data.vertices)),1,'REPLACE'); return o
def tag(o,name):
    vg=o.vertex_groups.new(name=name); vg.add(range(len(o.data.vertices)),1,'REPLACE'); return o
def shell(loc,size,cut_y,cut_z,thick,mat,group):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=0.5,location=loc)
    h=bpy.context.object; h.scale=size; bpy.ops.object.transform_apply(scale=True)
    bm=bmesh.new(); bm.from_mesh(h.data)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().y<cut_y and f.calc_center_median().z<cut_z],context='FACES')
    bm.to_mesh(h.data); bm.free()
    s=h.modifiers.new("s",'SOLIDIFY'); s.thickness=thick; bpy.ops.object.modifier_apply(modifier="s")
    h.data.materials.append(mat); vg=h.vertex_groups.new(name=group); vg.add(range(len(h.data.vertices)),1,'REPLACE'); return h
# materials: toon(name, palette index of base tone)
M=dict(red=toon("cl_red",25),white=toon("cl_white",22),gm=toon("cl_gunmetal",17),gmd=toon("cl_gunmetal_dk",18),steel=toon("cl_steel",20),
       brown=toon("cl_brown",5),brownd=toon("cl_brown_dk",6),blue=toon("cl_bluegrey",14),dark=toon("cl_dark",8),
       navy=toon("mage_navy",15),olive=toon("ranger_olive",12),sand=toon("ranger_sand",10),sandd=toon("ranger_sand_dk",11),
       cyan=glow("glow_cyan",28),lime=glow("glow_lime",29))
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
def fem_none(g,x,y,z): return x,y,z
def sleeves(P,mat,full=True,r=0.13):
    for s,x in SIDES:
        P.append(prim("cyl",(0.25*x,0,0.99),(r,r,0.18 if not full else 0.24),mat,"upper_arm."+s,rot=(0,-14*x,0)))
        if full: P.append(prim("cyl",(0.29*x,0,0.77),(r-0.01,r-0.01,0.2),mat,"lower_arm."+s,rot=(0,-9*x,0)))
# ---------- builders (Basis fits the male body; female key from fem) ----------
def b_crew_tee():
    P=[prim("cube",(0,0,0.96),(0.4,0.25,0.34),M["red"],"spine",bevel=0.03),
       prim("cyl",(0,0,1.12),(0.17,0.17,0.04),M["dark"],"spine"),
       prim("cube",(0,-0.13,1.0),(0.1,0.02,0.08),M["white"],"spine")]
    for s,x in SIDES: P.append(prim("cyl",(0.25*x,0,1.0),(0.13,0.13,0.14),M["red"],"upper_arm."+s,rot=(0,-14*x,0)))
    return P
def b_zip_jacket():
    P=[prim("cube",(0,0,0.96),(0.42,0.27,0.36),M["blue"],"spine",bevel=0.03),
       prim("cube",(0,-0.14,0.96),(0.04,0.02,0.34),M["steel"],"spine"),
       prim("cyl",(0,0,1.13),(0.2,0.2,0.07),M["blue"],"spine"),
       prim("cube",(0,0,0.79),(0.43,0.28,0.05),M["gm"],"spine")]
    sleeves(P,M["blue"])
    for s,x in SIDES: P.append(prim("cyl",(0.3*x,0,0.68),(0.13,0.13,0.04),M["gm"],"lower_arm."+s))
    return P
def b_armored_vest():
    P=[prim("cube",(0,0,0.97),(0.44,0.3,0.32),M["gm"],"spine",bevel=0.04),
       prim("cube",(0,-0.155,0.98),(0.26,0.04,0.2),M["steel"],"spine",bevel=0.01)]
    for s,x in SIDES: P.append(prim("cube",(0.12*x,0,1.12),(0.09,0.3,0.05),M["gm"],"spine"))
    return P
def legs(P,mat,up=(0.17,0.3,0.5),low=(0.15,0.3,0.24)):
    for s,x in SIDES:
        if up: P.append(prim("cyl",(0.09*x,0,up[2]),(up[0],up[0],up[1]),mat,"upper_leg."+s))
        if low: P.append(prim("cyl",(0.09*x,0,low[2]),(low[0],low[0],low[1]),mat,"lower_leg."+s))
def b_cargo_pants():
    P=[prim("cube",(0,0,0.72),(0.32,0.22,0.2),M["brown"],"hips",bevel=0.02)]; legs(P,M["brown"])
    for s,x in SIDES: P.append(prim("cube",(0.175*x,-0.01,0.5),(0.05,0.12,0.12),M["brownd"],"upper_leg."+s))
    return P
def b_shorts_leggings():
    P=[prim("cube",(0,0,0.72),(0.32,0.22,0.2),M["red"],"hips",bevel=0.02)]
    for s,x in SIDES: P.append(prim("cyl",(0.09*x,0,0.56),(0.185,0.185,0.16),M["red"],"upper_leg."+s))
    legs(P,M["navy"],up=(0.155,0.2,0.42),low=(0.135,0.3,0.24)); return P
def b_utility_skirt():
    P=[prim("cube",(0,0,0.79),(0.31,0.22,0.06),M["gm"],"hips"),
       cone((0,0,0.64),0.23,0.16,0.26,0.75,M["red"],"hips")]
    for s,x in SIDES: P.append(prim("cube",(0.2*x,-0.03,0.69),(0.07,0.1,0.1),M["brown"],"hips"))
    return P
def b_fingerless():
    P=[]
    for s,x in SIDES: P+=[prim("cube",(0.31*x,0,0.64),(0.15,0.14,0.08),M["brown"],"hand."+s),
                         prim("cyl",(0.295*x,0,0.7),(0.12,0.12,0.04),M["dark"],"hand."+s)]
    return P
def b_tactical():
    P=[]
    for s,x in SIDES: P+=[prim("cube",(0.31*x,0,0.62),(0.155,0.145,0.15),M["gm"],"hand."+s,bevel=0.02),
                         prim("cube",(0.31*x,-0.075,0.6),(0.12,0.03,0.06),M["steel"],"hand."+s),
                         prim("cyl",(0.295*x,0,0.71),(0.12,0.12,0.06),M["gm"],"lower_arm."+s)]
    return P
def b_tech_gauntlet():
    P=[]
    for s,x in SIDES: P+=[prim("cube",(0.31*x,0,0.62),(0.16,0.15,0.15),M["white"],"hand."+s,bevel=0.02),
                         prim("cyl",(0.29*x,0,0.77),(0.13,0.13,0.18),M["white"],"lower_arm."+s,rot=(0,-9*x,0)),
                         prim("cube",(0.29*x,-0.066,0.77),(0.045,0.02,0.14),M["cyan"],"lower_arm."+s)]
    return P
def b_sneakers():
    P=[]
    for s,x in SIDES: P+=[prim("cube",(0.09*x,-0.04,0.075),(0.15,0.27,0.09),M["white"],"foot."+s,bevel=0.02),
                         prim("cube",(0.09*x,-0.04,0.0175),(0.155,0.275,0.035),M["red"],"foot."+s)]
    return P
def b_combat_boots():
    P=[]
    for s,x in SIDES: P+=[prim("cube",(0.09*x,-0.045,0.06),(0.155,0.28,0.12),M["brown"],"foot."+s,bevel=0.02),
                         prim("cyl",(0.09*x,0,0.2),(0.15,0.15,0.2),M["brown"],"lower_leg."+s),
                         prim("cyl",(0.09*x,0,0.29),(0.16,0.16,0.04),M["brownd"],"lower_leg."+s),
                         prim("cube",(0.09*x,-0.165,0.05),(0.14,0.05,0.08),M["gm"],"foot."+s)]
    return P
def b_mag_boots():
    P=[]
    for s,x in SIDES: P+=[prim("cube",(0.09*x,-0.045,0.065),(0.17,0.3,0.13),M["gm"],"foot."+s,bevel=0.03),
                         prim("cyl",(0.09*x,0,0.2),(0.16,0.16,0.22),M["gm"],"lower_leg."+s),
                         prim("cube",(0.09*x,-0.2,0.07),(0.1,0.02,0.05),M["cyan"],"foot."+s),
                         prim("cube",(0.09*x,-0.085,0.22),(0.05,0.02,0.12),M["cyan"],"lower_leg."+s)]
    return P
def b_utility_belt():
    P=[prim("cube",(0,0,0.8),(0.36,0.25,0.06),M["brown"],"hips"),prim("cube",(0,-0.128,0.8),(0.07,0.02,0.05),M["steel"],"hips")]
    for s,x in SIDES: P.append(prim("cube",(0.13*x,-0.13,0.78),(0.08,0.05,0.08),M["brownd"],"hips"))
    return P
def b_holster_belt():
    return [prim("cube",(0,0,0.8),(0.36,0.25,0.06),M["gm"],"hips"),prim("cube",(0,-0.128,0.8),(0.07,0.02,0.05),M["steel"],"hips"),
            prim("cube",(-0.195,0,0.6),(0.06,0.13,0.17),M["brownd"],"hips"),prim("cube",(-0.195,0.01,0.71),(0.05,0.06,0.08),M["gmd"],"hips"),
            prim("cyl",(-0.09,0,0.55),(0.17,0.17,0.035),M["brownd"],"upper_leg.R")]
def b_energy_cell_belt():
    P=[prim("cube",(0,0,0.8),(0.36,0.25,0.06),M["gm"],"hips"),prim("cube",(0,-0.128,0.8),(0.07,0.02,0.06),M["white"],"hips")]
    for x in (-0.13,-0.08,0.08,0.13): P.append(prim("cyl",(x,-0.13,0.8),(0.045,0.045,0.08),M["cyan"],"hips"))
    return P
def b_dog_tags():
    return [prim("cube",(0.045,-0.108,1.07),(0.03,0.02,0.1),M["steel"],"spine",rot=(0,-30,0)),
            prim("cube",(-0.045,-0.108,1.07),(0.03,0.02,0.1),M["steel"],"spine",rot=(0,30,0)),
            prim("cube",(0.02,-0.115,1.0),(0.05,0.02,0.07),M["white"],"spine"),
            prim("cube",(-0.025,-0.118,0.98),(0.05,0.02,0.07),M["white"],"spine",rot=(0,12,0))]
def b_data_chip_pendant():
    return [prim("cube",(0.045,-0.108,1.07),(0.03,0.02,0.1),M["dark"],"spine",rot=(0,-30,0)),
            prim("cube",(-0.045,-0.108,1.07),(0.03,0.02,0.1),M["dark"],"spine",rot=(0,30,0)),
            prim("cube",(0,-0.115,0.98),(0.09,0.025,0.1),M["gm"],"spine"),
            prim("cube",(0,-0.13,0.98),(0.05,0.01,0.05),M["cyan"],"spine")]
def b_glowing_collar():
    return [prim("cyl",(0,0,1.13),(0.2,0.2,0.07),M["gm"],"spine",seg=10),
            prim("cube",(0,-0.1,1.13),(0.09,0.02,0.045),M["cyan"],"spine"),
            prim("cube",(0.07,-0.07,1.13),(0.05,0.02,0.045),M["cyan"],"spine",rot=(0,0,-40)),
            prim("cube",(-0.07,-0.07,1.13),(0.05,0.02,0.045),M["cyan"],"spine",rot=(0,0,40))]
def b_outfit_mage():
    P=[prim("cube",(0,0,0.96),(0.42,0.28,0.36),M["navy"],"spine",bevel=0.03),
       prim("cube",(0,-0.145,1.0),(0.18,0.04,0.2),M["white"],"spine",bevel=0.01),
       cone((0,0.01,1.17),0.15,0.18,0.14,0.92,M["navy"],"spine"),
       prim("cube",(0,-0.155,1.17),(0.1,0.02,0.04),M["cyan"],"spine"),
       cone((0,0,0.47),0.27,0.17,0.72,0.8,M["navy"],"hips"),
       prim("cube",(0,-0.195,0.47),(0.05,0.03,0.7),M["dark"],"hips",rot=(-7,0,0)),
       prim("cube",(0.065,-0.15,0.96),(0.03,0.02,0.32),M["cyan"],"spine"),prim("cube",(-0.065,-0.15,0.96),(0.03,0.02,0.32),M["cyan"],"spine"),
       prim("sphere",(0.36,0.06,1.5),(0.16,0.16,0.16),M["white"],"spine",seg=8,rings=6),
       prim("cube",(0.36,-0.02,1.5),(0.06,0.02,0.05),M["cyan"],"spine")]
    sleeves(P,M["navy"])
    for s,x in SIDES: P+=[prim("cyl",(0.3*x,0,0.68),(0.15,0.15,0.05),M["white"],"lower_arm."+s),
                         prim("cube",(0.31*x,-0.062,0.63),(0.05,0.02,0.05),M["cyan"],"hand."+s),
                         prim("cube",(0.09*x,-0.04,0.06),(0.15,0.27,0.12),M["white"],"foot."+s,bevel=0.02)]
    P[8]["drone"]=1; P[9]["drone"]=1
    for o in P[8:10]: tag(o,"rigid")
    return P
def fem_mage(g,x,y,z,v):
    x,y,z=fem_default(g,x,y,z)
    if g=="hips" and z<0.3 and x>0.02: z=0.27   # asymmetric hem: left side cut to mid-calf
    return x,y,z
def b_outfit_ranger():
    P=[prim("cube",(0,0,0.96),(0.4,0.25,0.34),M["olive"],"spine",bevel=0.03),
       prim("cube",(0,0,0.72),(0.31,0.22,0.2),M["olive"],"hips",bevel=0.02),
       prim("cube",(0,0,0.98),(0.44,0.29,0.3),M["sand"],"spine",bevel=0.04),
       prim("cube",(0,0,0.95),(0.45,0.3,0.03),M["sandd"],"spine"),
       prim("cube",(0.07,-0.155,1.03),(0.04,0.02,0.16),M["lime"],"spine"),
       prim("cube",(0,0,0.8),(0.36,0.25,0.06),M["brown"],"hips"),
       prim("cube",(-0.195,0,0.58),(0.06,0.13,0.16),M["brownd"],"upper_leg.R")]
    sleeves(P,M["olive"],r=0.12); legs(P,M["olive"],up=(0.165,0.3,0.5),low=None)
    for s,x in SIDES: P+=[prim("cube",(0.31*x,0,0.625),(0.15,0.14,0.13),M["brownd"],"hand."+s),
                         prim("cube",(0.09*x,-0.045,0.06),(0.15,0.27,0.12),M["brown"],"foot."+s,bevel=0.02),
                         prim("cyl",(0.09*x,0,0.22),(0.15,0.15,0.26),M["brown"],"lower_leg."+s)]
    P+=[tag(shell((0,0.03,1.38),(0.5,0.48,0.5),-0.05,1.5,0.03,M["olive"],"head"),"m_only"),
        tag(prim("cube",(0,-0.155,1.25),(0.32,0.12,0.1),M["sandd"],"head",bevel=0.02),"m_only"),
        tag(prim("cyl",(0,0,1.43),(0.44,0.42,0.04),M["gmd"],"head"),"f_only"),
        tag(prim("cube",(0,-0.2,1.39),(0.26,0.03,0.045),M["lime"],"head"),"f_only")]
    return P
def b_weapon_mage():
    P=[prim("cyl",(0,0,0),(0.05,0.05,1.3),M["white"],"spine"),
       prim("cyl",(0,0,-0.62),(0.08,0.08,0.08),M["gm"],"spine"),
       prim("cyl",(0,0,0.5),(0.08,0.08,0.06),M["gm"],"spine"),
       torus((0,0,0.68),0.13,0.025,(90,0,0),M["cyan"],"spine"),
       prim("cube",(0,0,0.68),(0.07,0.07,0.07),M["cyan"],"spine",rot=(0,45,0))]
    w=join(P,"weapon_mage")
    w.matrix_world=Matrix.Translation((0,0.17,0.95))@Matrix.Rotation(math.radians(-25),4,'Y')
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); return w
def b_weapon_ranger():
    P=[prim("cube",(0,0,-0.12),(0.09,0.07,0.55),M["gm"],"spine",bevel=0.01),
       prim("cube",(0,0,0.42),(0.05,0.05,0.55),M["steel"],"spine"),
       prim("cube",(0,-0.035,0.42),(0.03,0.02,0.5),M["lime"],"spine"),
       prim("cube",(0,0,0.72),(0.07,0.07,0.06),M["lime"],"spine"),
       prim("cube",(0,0.06,0.0),(0.05,0.06,0.16),M["gmd"],"spine"),
       prim("cube",(0,0,-0.5),(0.1,0.07,0.22),M["brown"],"spine")]
    w=join(P,"weapon_ranger_gun")
    w.matrix_world=Matrix.Translation((0,0.17,0.92))@Matrix.Rotation(math.radians(32),4,'Y')
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    s=prim("cube",(0,-0.112,0.95),(0.05,0.02,0.52),M["brownd"],"spine",rot=(0,-34,0))
    return [w,s]
B=[("top","crew_tee",b_crew_tee,None),("top","zip_jacket",b_zip_jacket,None),("top","armored_vest",b_armored_vest,None),
   ("bottom","cargo_pants",b_cargo_pants,None),("bottom","shorts_leggings",b_shorts_leggings,None),("bottom","utility_skirt",b_utility_skirt,None),
   ("gloves","fingerless",b_fingerless,None),("gloves","tactical",b_tactical,None),("gloves","tech_gauntlet",b_tech_gauntlet,None),
   ("feet","sneakers",b_sneakers,None),("feet","combat_boots",b_combat_boots,None),("feet","mag_boots",b_mag_boots,None),
   ("belt","utility_belt",b_utility_belt,None),("belt","holster_belt",b_holster_belt,None),("belt","energy_cell_belt",b_energy_cell_belt,None),
   ("necklace","dog_tags",b_dog_tags,None),("necklace","data_chip_pendant",b_data_chip_pendant,None),("necklace","glowing_collar",b_glowing_collar,None),
   ("outfit","mage",b_outfit_mage,"mage"),("outfit","ranger",b_outfit_ranger,None),
   ("weapon","mage",b_weapon_mage,"none"),("weapon","ranger",b_weapon_ranger,"none")]
BONES=set(b.name for b in arm.data.bones)
meta={}
ONLY=globals().get("ONLY")
for slot,item,fn,fk in B:
    if ONLY and f"{slot}_{item}" not in ONLY: continue
    r=fn(); objs=r if isinstance(r,list) else [r]
    o=objs[0] if len(objs)==1 else join(objs,"tmp")
    if len(objs)==1 and o.type=='MESH': bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.shade_flat()
    o.name=o.data.name=f"{slot}_{item}"
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)   # origin at world origin so fem() z rules use world z
    gi={g.index:g.name for g in o.vertex_groups}
    mo=o.vertex_groups.get("m_only"); fo=o.vertex_groups.get("f_only"); rg=o.vertex_groups.get("rigid")
    o.shape_key_add(name="Basis"); kb=o.data.shape_keys.key_blocks; kf=o.shape_key_add(name="female",from_mix=False)
    def cen(gidx): 
        vs=[v.co for v in o.data.vertices if any(g.group==gidx for g in v.groups)]; return sum(vs,Vector())/len(vs)
    cm=cen(mo.index) if mo else None; cf=cen(fo.index) if fo else None
    for i,v in enumerate(o.data.vertices):
        gs=[gi[g.group] for g in v.groups]; bone=next(g for g in gs if g in BONES)
        x,y,z=v.co
        if fk=="none" or "rigid" in gs: nx,ny,nz=x,y,z
        elif fk=="mage": nx,ny,nz=fem_mage(bone,x,y,z,v)
        else: nx,ny,nz=fem_default(bone,x,y,z)
        kf.data[i].co=(nx,ny,nz)
        if "m_only" in gs: kf.data[i].co=cm
        if "f_only" in gs: kb["Basis"].data[i].co=cf; v.co=cf
    for gname in ("m_only","f_only","rigid"):
        g=o.vertex_groups.get(gname)
        if g: o.vertex_groups.remove(g)
    o.modifiers.new("Armature",'ARMATURE').object=None   # re-bound to Armature on append
    o["armature"]="Armature"
    mats={m for m in o.data.materials}
    last=f"/output/part_{slot}_{item}.blend"; bpy.data.libraries.write(last,{o,*mats},compress=True)
    meta[f"{slot}_{item}"]={"tris":tris(o),"verts":len(o.data.vertices),"mats":[m.name for m in mats]}
    o.hide_render=True; o.hide_set(True)
# verify one written file contains no camera/light/armature
with bpy.data.libraries.load(last) as (src,dst): pass
chk={"objects":list(src.objects),"cameras":len(src.cameras),"lights":len(src.lights),"armatures":len(src.armatures),"meshes":list(src.meshes),"keys":len(getattr(src,"shape_keys",[]))}
print("META:"+json.dumps({"parts":meta,"check_ranger":chk,"secs":round(time.time()-t0,1),"cam":[sc.camera.data.ortho_scale,sc.camera.data.shift_y]}))
