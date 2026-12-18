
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
