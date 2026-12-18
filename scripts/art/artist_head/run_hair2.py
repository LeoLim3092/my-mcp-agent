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
SEL="pixie bob long_straight high_ponytail side_ponytail twin_tails braid wavy_long space_buns half_shaved".split()

# ---- hair: 20 styles from shared helpers. SEL (list of names) is defined in a prefix file ----
C={"black":toon("hair_black",7),"brown":toon("hair_brown",4),"blonde":toon("hair_blonde",10),"red":toon("hair_red",24),
   "ice":toon("hair_ice",13),"silver":toon("hair_silver",22),"blonde_dk":toon("hair_blonde_dk",12),"red_dk":toon("hair_red_dk",25),
   "silver_dk":toon("hair_silver_dk",23),"cy":glow("glow_cyan",28),"lime":glow("glow_lime",29)}
def ring(mat,c,rad,th=0.03,axis=(0,0,1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=rad,depth=th,location=c); o=bpy.context.object
    o.rotation_euler=Vector((0,0,1)).rotation_difference(Vector(axis).normalized()).to_euler()
    bpy.ops.object.transform_apply(location=False,rotation=True); return obj_from_op(mat)
def tufts(mat,lst):  # short tufts that droop: (theta,phi,L,r) leaning downward
    return spikes(mat,[(t,p,L,r,(0,0,-0.8)) for t,p,L,r in lst])
def curtain(mat,x,y0,y1,z0,z1,w=0.05):
    return box(mat,(x,(y0+y1)/2,(z0+z1)/2),(w,y1-y0,z1-z0))
def wave(mat,s,y,z0,z1,amp=0.025,r=0.05):
    P=[]; n=int((z0-z1)/0.055)+1
    for k in range(n):
        z=z0-(z0-z1)*k/(n-1); x=s*(0.215+amp*math.sin(k*1.9)); P.append(ball(mat,(x,y,z),(2*r*0.8,2*r*1.4,2*r*1.1),seg=6,rings=4))
    return P
def S_buzz_cut():   return [cap(C["black"],1.47,1.33,1.22,t=0.014)]
def S_crew_cut():   return [cap(C["black"],1.48,1.33,1.22,t=0.03), ball(C["black"],(0,-0.14,1.56),(0.2,0.12,0.08))]
def S_undercut():
    return [cap(C["blonde_dk"],1.47,1.30,1.22,t=0.012), cap(C["blonde"],1.47,1.49,1.45,t=0.055),
            ball(C["blonde"],(0.02,-0.12,1.6),(0.3,0.16,0.1)), ball(C["blonde"],(0,0.06,1.63),(0.3,0.24,0.08))]
def S_mohawk():
    sp=[(0,40,0.14,0.05),(0,62,0.18,0.055),(0,84,0.2,0.055),(180,72,0.19,0.055),(180,50,0.16,0.05),(180,28,0.12,0.045)]
    return [cap(C["red_dk"],1.47,1.33,1.22,t=0.012)]+spikes(C["red"],sp)
def S_spiky():
    sp=[(t,p,L,0.055) for t,p,L in ((0,55,0.13),(40,48,0.13),(-40,48,0.13),(80,30,0.12),(-80,30,0.12),(130,40,0.13),(-130,40,0.13),(180,40,0.13),
        (20,78,0.15),(-20,78,0.15),(160,72,0.15),(90,62,0.14),(-90,62,0.14))]
    return [cap(C["ice"],1.48,1.32,1.22,t=0.03)]+spikes(C["ice"],sp)
def S_slick_back():
    return [cap(C["blonde"],1.50,1.34,1.20,t=0.035,sz=1.03,cy=0.015), ball(C["blonde"],(0,-0.02,1.6),(0.3,0.38,0.12)), ball(C["blonde"],(0,0.17,1.3),(0.3,0.12,0.16))]
def S_side_part():
    return [cap(C["brown"],1.47,1.33,1.22,t=0.035), ball(C["brown"],(-0.09,-0.16,1.47),(0.2,0.1,0.12)), ball(C["brown"],(-0.04,-0.12,1.55),(0.24,0.14,0.1)),
            ball(C["brown"],(0.1,-0.12,1.58),(0.16,0.12,0.08))]
def S_messy_medium():
    return [cap(C["red"],1.46,1.26,1.18,t=0.04)]+tufts(C["red"],[(t,p,0.11,0.05) for t,p in ((-30,30),(0,32),(30,30),(70,10),(-70,10),(110,5),(-110,5),(150,10),(-150,10),(180,20),(60,55),(-60,55),(170,60))])
def S_man_bun():
    return [cap(C["black"],1.49,1.34,1.22,t=0.025), ball(C["black"],hpt(180,52,1.2),(0.15,0.15,0.14)), ring(C["cy"],hpt(180,48,1.08),0.05,0.03,(0,1,0.7))]
def S_dreadlocks():
    P=[cap(C["brown"],1.47,1.30,1.22,t=0.03)]
    for t in (55,80,105,130,155,180,-155,-130,-105,-80,-55):
        b=hpt(t,5,1.08); o=Vector((b.x*1.25,b.y*1.25,0.98)); P.append(seg(C["brown"],b,o,0.028,0.022,5))
    for t in (-25,0,25): b=hpt(t,40,1.1); P.append(seg(C["brown"],b,b+Vector((0,-0.05,-0.08)),0.026,0.02,5))
    return P
def S_pixie():
    return [cap(C["silver"],1.48,1.30,1.22,t=0.03)]+spikes(C["silver"],[(t,48,0.11,0.05,(0.5*math.copysign(1,t+1),-0.2,-1.0)) for t in (-35,-12,12,35)])
def S_bob():
    return [cap(C["black"],1.44,1.22,1.18,t=0.045,sx=1.1)]
def S_long_straight():
    P=[cap(C["blonde"],1.46,1.24,1.2,t=0.035)]
    for s in (1,-1): P+= [curtain(C["blonde"],s*0.225,-0.12,0.16,0.98,1.36,w=0.05)]
    P.append(curtain(C["blonde"],0,0.17,0.23,0.95,1.36,w=0.42))
    return P
def S_high_ponytail():
    pts=[(0,0.14,1.56),(0,0.27,1.62),(0,0.39,1.52),(0,0.43,1.36),(0,0.40,1.2)]
    return [cap(C["red"],1.48,1.32,1.22,t=0.03)]+tail(C["red"],pts,[0.055,0.07,0.065,0.05,0.032])+[ring(C["cy"],(0,0.14,1.58),0.06,0.03,(0,1,0.5))]
def S_side_ponytail():
    pts=[(0.2,-0.02,1.46),(0.28,-0.08,1.32),(0.29,-0.12,1.14),(0.27,-0.13,0.98)]
    return [cap(C["brown"],1.48,1.32,1.22,t=0.03)]+tail(C["brown"],pts,[0.06,0.06,0.05,0.032])+[ring(C["cy"],(0.24,-0.05,1.4),0.06,0.03,(1,-0.5,-1))]
def S_twin_tails():
    P=[cap(C["ice"],1.48,1.32,1.22,t=0.03)]
    for s in (1,-1):
        pts=[(s*0.18,0.04,1.52),(s*0.3,0.06,1.46),(s*0.34,0.05,1.28),(s*0.33,0.02,1.08),(s*0.3,0.0,0.94)]
        P+=tail(C["ice"],pts,[0.05,0.06,0.055,0.045,0.03])+[ring(C["cy"],(s*0.2,0.045,1.52),0.055,0.03,(s,0,-0.3))]
    return P
def S_braid():
    pts=[(0.17,0.06,1.32),(0.22,-0.08,1.18),(0.19,-0.15,1.04),(0.17,-0.17,0.9)]
    return [cap(C["blonde"],1.48,1.30,1.2,t=0.032)]+braid(C["blonde"],pts,0.038,3)+[ring(C["cy"],(0.17,-0.17,0.93),0.04,0.03)]
def S_wavy_long():
    P=[cap(C["brown"],1.46,1.24,1.2,t=0.04)]
    for s in (1,-1): P+=wave(C["brown"],s,-0.02,1.34,0.96)
    P+=[ball(C["brown"],(x,0.17,z),(0.14,0.1,0.12),seg=6,rings=4) for x in (-0.12,0,0.12) for z in (1.28,1.16,1.04)]
    return P
def S_space_buns():
    P=[cap(C["red"],1.47,1.30,1.2,t=0.03)]
    for s in (1,-1): P+=[ball(C["red"],hpt(s*58,52,1.42),(0.18,0.18,0.18)), ring(C["cy"],hpt(s*58,52,1.17),0.065,0.03,hpt(s*58,46)-HC)]
    return P
def S_half_shaved():
    P=[cap(C["silver_dk"],1.47,1.30,1.22,t=0.012,keep=lambda c:c.x<0.02),
       cap(C["silver"],1.46,1.22,1.2,t=0.045,keep=lambda c:c.x>-0.04),
       ball(C["silver"],(0.12,-0.12,1.5),(0.2,0.14,0.14))]
    for z in (1.34,1.42): P.append(box(C["lime"],(-0.215,-0.02,z),(0.03,0.09,0.024),rot=(0,-25,0)))
    return P
STY={k[2:]:v for k,v in globals().items() if k.startswith("S_")}
meta={}
for name in SEL:
    o=finish(STY[name](),f"hair_{name}",under_hat=True,fem=fem_hair); PARTS[f"hair_{name}"]=o; write_part(o,"hair",name); meta[name]=tris(o)
print("META:"+json.dumps({"tris":meta,"keys":[k.name for k in o.data.shape_keys.key_blocks],"anchor_s_upright":anchor(),"model_secs":round(time.time()-T0,1)}),flush=True)
for sex in ("m","f"):
    set_sex(sex)
    for name in SEL: render_head(sex,"hair",name)
