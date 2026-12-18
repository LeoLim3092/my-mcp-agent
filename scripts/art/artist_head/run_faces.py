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

# ---- head-part helpers (appended after artist/lib.py) ----
import time
from bpy_extras.object_utils import world_to_camera_view
T0=time.time()
HC=Vector((0,0,1.36)); HR=Vector((0.21,0.2,0.22))   # head ellipsoid of base Body
arm=bpy.data.objects["Armature"]; body=bpy.data.objects["Body"]; cam=sc.camera
def fy(x,z,out=0.0):
    q=1-(x/HR.x)**2-((z-HC.z)/HR.z)**2
    return -HR.y*math.sqrt(max(q,0))-out
def obj_from_op(mat):
    o=bpy.context.object; o.data.materials.append(mat); return o
def box(mat,loc,size,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object
    o.scale=size; o.rotation_euler=[math.radians(a) for a in rot]
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=True); return obj_from_op(mat)
def ball(mat,loc,size,seg=8,rings=6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,radius=0.5,location=loc); o=bpy.context.object
    o.scale=size; bpy.ops.object.transform_apply(location=False,scale=True); return obj_from_op(mat)
def seg(mat,p0,p1,r0,r1=None,n=6):
    """tapered rod from p0 to p1"""
    p0=Vector(p0); p1=Vector(p1); d=p1-p0
    bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r0,radius2=(r0 if r1 is None else r1),depth=d.length,location=(p0+p1)/2)
    o=bpy.context.object; o.rotation_euler=Vector((0,0,1)).rotation_difference(d.normalized()).to_euler()
    bpy.ops.object.transform_apply(location=False,rotation=True); return obj_from_op(mat)
def face_box(mat,x,z,w,h,d=0.024,tilt=0,out=0.004):
    """flat feature on the face surface; tilt rotates in the face plane (deg)"""
    return box(mat,(x,fy(x,z,out)+0.004,z),(w,d,h),rot=(0,tilt,0))
# hair helpers
def cap(mat,front,side,back,t=0.03,sx=1.0,sy=1.0,sz=1.0,cy=0.0,cz=0.0,seg_=16,rings=10,keep=None):
    """ellipsoid shell around the head, cut below a hairline that runs front->side->back"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg_,ring_count=rings,radius=1,location=(0,0,0)); o=bpy.context.object
    me=o.data
    for v in me.vertices:
        v.co=Vector((v.co.x*(HR.x+t)*sx, v.co.y*(HR.y+t)*sy+cy, v.co.z*(HR.z+t)*sz))+HC+Vector((0,0,cz))
    bm=bmesh.new(); bm.from_mesh(me)
    def line(c):
        h=Vector((c.x,c.y,0)); ny=(c.y-cy)/(h.length+1e-6)
        return side+(front-side)*(-ny) if ny<0 else side+(back-side)*ny
    dv=[v for v in bm.verts if v.co.z<line(v.co) or (keep and not keep(v.co))]
    bmesh.ops.delete(bm,geom=dv,context='VERTS'); bm.to_mesh(me); bm.free()
    return obj_from_op(mat)
def hpt(theta,phi,r=1.0):
    """point on head ellipsoid: theta=azimuth deg from front(-Y) toward +X, phi=elevation deg"""
    t=math.radians(theta); p=math.radians(phi)
    return Vector((math.sin(t)*math.cos(p)*HR.x*r, -math.cos(t)*math.cos(p)*HR.y*r, math.sin(p)*HR.z*r))+HC
def spikes(mat,lst,n=4):
    """lst of (theta,phi,length,base_radius[,lean_vec])"""
    out=[]
    for it in lst:
        th,ph,L,rb=it[:4]; base=hpt(th,ph,0.9); nrm=(base-HC); nrm=Vector((nrm.x/HR.x**2,nrm.y/HR.y**2,nrm.z/HR.z**2)).normalized()
        if len(it)>4: nrm=(nrm+Vector(it[4])).normalized()
        out.append(seg(mat,base,base+nrm*L,rb,0.0,n))
    return out
def tail(mat,pts,radii,n=6):
    out=[]
    for i in range(len(pts)-1):
        out.append(seg(mat,pts[i],pts[i+1],radii[i],radii[i+1],n)); out.append(ball(mat,pts[i+1],(2*radii[i+1],)*3,seg=n,rings=4))
    return out
def braid(mat,pts,r,beads=3):
    out=[]
    for i in range(len(pts)-1):
        a=Vector(pts[i]); b=Vector(pts[i+1])
        for k in range(beads):
            c=a.lerp(b,(k+0.5)/beads); out.append(ball(mat,c,(2*r*1.15,2*r*1.15,2*r*0.8),seg=6,rings=4))
    return out
def finish(objs,name,under_hat=False,fem=None):
    """join, parent to head bone, add Basis/female(/under_hat) keys"""
    o=join(objs,name)
    o.shape_key_add(name="Basis"); kf=o.shape_key_add(name="female",from_mix=False)
    for i,v in enumerate(o.data.vertices):
        if fem: kf.data[i].co=fem(v.co.copy())
    if under_hat:
        ku=o.shape_key_add(name="under_hat",from_mix=False)
        for i,v in enumerate(o.data.vertices):
            c=v.co; q=Vector(((c.x-HC.x)/HR.x,(c.y-HC.y)/HR.y,(c.z-HC.z)/HR.z)); r=q.length
            if c.z>1.40 and r>1.10:
                k=1.10/r; nz=q.z*k
                ku.data[i].co=Vector((q.x*k*HR.x,q.y*k*HR.y,min(nz,0.98)*HR.z))+HC
    M=o.matrix_world.copy(); o.parent=arm; o.parent_type='BONE'; o.parent_bone="head"
    bpy.context.view_layer.update(); o.matrix_world=M
    for vg in list(o.vertex_groups): o.vertex_groups.remove(vg)
    return o
def fem_hair(c):
    # female head is the same mesh; fit long hair to the narrower female shoulders and add a little crown volume
    if c.z<1.16: c.x*=0.9
    if c.z>1.45: c.z+=0.01
    return c
def write_part(o,slot,item):
    # libraries.write follows Object.parent and would pull in Armature + Root, so write the
    # part unparented (rest pose: head bone is identity, world matrix kept) and record the
    # parent in custom properties; the render/loader re-parents it to Armature/head.
    mats={m for m in o.data.materials if m}
    M=o.matrix_world.copy(); o.parent=None; o.matrix_world=M
    o["rig_parent"]="Armature"; o["rig_bone"]=o.get("rig_bone","head")
    bpy.data.libraries.write(f"/output/part_{slot}_{item}.blend",{o,*mats},compress=True)
    o.parent=arm; o.parent_type='BONE'; o.parent_bone="head"; bpy.context.view_layer.update(); o.matrix_world=M
def set_sex(sex):
    kb=body.data.shape_keys.key_blocks; kb["male"].value=1.0 if sex=="m" else 0.0; kb["female"].value=1.0 if sex=="f" else 0.0
    for o in PARTS.values():
        if o.data.shape_keys: o.data.shape_keys.key_blocks["female"].value=1.0 if sex=="f" else 0.0
PARTS={}
def render_head(sex,slot,item):
    o=PARTS[f"{slot}_{item}"]
    for ob in sc.objects:
        if ob.type=='MESH': ob.hide_render=not(ob is o or ob is body); ob.is_holdout=(ob is body)
    sc.render.filepath=f"/output/raw_{sex}_{slot}_{item}_upright_s.png"; bpy.ops.render.render(write_still=True)
def anchor():
    bpy.context.view_layer.update(); hp=arm.matrix_world@arm.pose.bones["head_anchor"].head
    v=world_to_camera_view(sc,cam,hp); return [round(v.x*128,2),round((1-v.y)*128,2)]
bpy.data.objects["Root"].rotation_euler.z=0.0

# ---- faces: model, write part files, render raw for their sex ----
skin=toon("skin1",1); eye=toon("eye",9); brow=toon("hair_brow",6); white=toon("white",21)
mouth=toon("mouth",3); lip=toon("lip",25); scar=toon("scar",25); frk=toon("freckle",3)
gm=toon("gunmetal",17); cy=glow("glow_cyan",28)
def eyes(lid=0.0, big=False):
    """eye boxes that enclose the body's baked eye cubes (x .055-.095, y -.21..-.17, z 1.30-1.36)"""
    P=[]
    for s in (1,-1):
        w=0.06 if big else 0.05; h=0.08 if big else 0.07
        P.append(box(skin,(0.07*s,-0.19,1.333),(0.08,0.04,0.085)))  # skin patch hides the body's baked eye edges
        P.append(box(eye,(0.075*s,-0.19,1.33),(w,0.05,h)))
        if lid: P.append(box(skin,(0.075*s,-0.192,1.365-lid/2+0.006),(w+0.01,0.056,lid+0.012)))
        if big: P.append(box(white,(0.075*s+0.012*s,-0.214,1.345),(0.03,0.012,0.026)))
    return P
def brows(tilt=0, z=1.40, w=0.075, h=0.026, dz=0.0):
    return [face_box(brow,0.08*s,z+dz,w,h,d=0.03,tilt=tilt*s,out=0.012) for s in (1,-1)]
def mouth_line(w=0.06,h=0.022,z=1.262,mat=None):
    return [face_box(mat or mouth,0,z,w,h,d=0.03,out=0.012)]
FACES={
 "m":{
  "determined": lambda: eyes(lid=0.014)+brows(tilt=-22,dz=-0.005)+mouth_line(w=0.07),
  "calm":       lambda: eyes(lid=0.032)+brows(tilt=6,dz=0.01,h=0.024)+mouth_line(w=0.05),
  "scarred":    lambda: eyes(lid=0.018)+brows(tilt=-10)+mouth_line(w=0.06)+
                         [face_box(scar,-0.12,1.29,0.03,0.085,d=0.03,tilt=-35,out=0.012)],
  "grinning":   lambda: eyes(lid=0.012)+brows(tilt=10,dz=0.012)+
                         [face_box(mouth,0,1.258,0.10,0.036,d=0.03,out=0.012),face_box(white,0,1.268,0.08,0.02,d=0.03,out=0.018)],
  "visor_eye":  lambda: eyes(lid=0.02)+brows(tilt=-12)+mouth_line(w=0.06)+
                         [box(gm,(-0.08,-0.205,1.335),(0.09,0.05,0.09)),box(cy,(-0.08,-0.233,1.335),(0.05,0.012,0.045))],
 },
 "f":{
  "bright":       lambda: eyes(big=True)+brows(tilt=8,dz=0.02,h=0.022)+mouth_line(w=0.045,mat=lip),
  "cool":         lambda: eyes(lid=0.04)+brows(tilt=-4,dz=0.002)+mouth_line(w=0.04,mat=lip),
  "freckled":     lambda: eyes(big=True)+brows(tilt=5,dz=0.015)+mouth_line(w=0.05,mat=lip)+
                           [face_box(frk,x,z,0.03,0.022,d=0.03,out=0.012) for x,z in ((0.12,1.29),(0.155,1.305),(-0.12,1.29),(-0.155,1.305))],
  "fierce":       lambda: eyes(lid=0.022)+brows(tilt=-28,dz=-0.004,h=0.028)+mouth_line(w=0.05,mat=lip),
  "cyber_tattoo": lambda: eyes(lid=0.012)+brows(tilt=4,dz=0.01)+mouth_line(w=0.045,mat=lip)+
                           [face_box(cy,0.125,1.275,0.03,0.07,d=0.03,out=0.014),face_box(cy,0.15,1.255,0.045,0.024,d=0.03,out=0.014)],
 }}
meta={}
for sex,fs in FACES.items():
    for item,fn in fs.items():
        o=finish(fn(),f"face_{item}"); PARTS[f"face_{item}"]=o; write_part(o,"face",item); meta[f"{sex}_{item}"]=tris(o)
for sex,fs in FACES.items():
    set_sex(sex)
    for item in fs: render_head(sex,"face",item)
with bpy.data.libraries.load("/output/part_face_calm.blend") as (src,dst): content={"objects":list(src.objects),"armatures":list(src.armatures),"cameras":list(src.cameras),"meshes":list(src.meshes)}
print("META:"+json.dumps({"tris":meta,"file_content":content,"anchor_s_upright":anchor(),"secs":round(time.time()-T0,1)}))
