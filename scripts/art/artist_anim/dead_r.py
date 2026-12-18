import numpy as np
def slide(a,d,objs):
    root.location=(0,0,0)
    if a!="dead": return 0
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); lo=0; hi=999; X0=999; X1=-999
    for o in objs:
        e=o.evaluated_get(dg); me=e.to_mesh(); ys_=[116-((e.matrix_world@v.co).z*C40+(e.matrix_world@v.co).y*S40)*PXU for v in me.vertices]; xs_=[64+(e.matrix_world@v.co).x*PXU for v in me.vertices]; lo=max(lo,max(ys_)); hi=min(hi,min(ys_)); X0=min(X0,min(xs_)); X1=max(X1,max(xs_)); e.to_mesh_clear()
    n=max(0,math.ceil(lo-124)); n=min(n,max(0,int(hi-4))) if hi<200 else n; root.location.y=n/(S40*PXU); root.location.x=round(64-(X0+X1)/2)/PXU if CLS!="warrior" else 0; bpy.context.view_layer.update(); return n
from mathutils.bvhtree import BVHTree
TOCAM=Vector((0,-C40,S40))
def order():
    """share of blade samples behind / in front of head, helmet and torso armour"""
    dg=bpy.context.evaluated_depsgraph_get(); tr=[(tree(o,dg),Matrix()) for o in [O[n] for n in (OUTFIT,HAT) if n]+[body]]
    w=O[WH].evaluated_get(dg); me=w.to_mesh(); st=[i for i,m in enumerate(me.materials) if "steel" in m.name or CLS!="warrior"]; pts=[]
    for p in me.polygons:
        if p.material_index in st:
            vs=[w.matrix_world@me.vertices[v].co for v in p.vertices]; c=sum(vs,Vector())/len(vs)
            for v in vs:
                for k in range(8): pts.append(c.lerp(v,k/8))
    for p in me.polygons:
        if p.material_index in st and len(p.vertices)==4:
            a,b,c_,d=[w.matrix_world@me.vertices[v].co for v in p.vertices]
            for i in range(1,8):
                for j in range(1,8): pts.append(a.lerp(b,i/8).lerp(d.lerp(c_,i/8),j/8))
    w.to_mesh_clear(); be=fr=0
    for p in pts:
        h=lambda s: any(t.ray_cast(m@(p+TOCAM*s*.01),(m.to_3x3()@(TOCAM*s)).normalized())[0] for t,m in tr)
        if h(1): be+=1
        elif h(-1): fr+=1
    return [round(100*be/len(pts)),round(100*fr/len(pts))]
def tree(o,dg):
    e=o.evaluated_get(dg); me=e.to_mesh(); gi={g.index:g.name for g in o.vertex_groups}
    arm_=[any("arm" in gi[g.group] or "hand" in gi[g.group] for g in v.groups) for v in o.data.vertices]
    t=BVHTree.FromPolygons([e.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons if not any(arm_[v] for v in p.vertices)]); e.to_mesh_clear(); return t
def deadyaw(d):
    """dead pose only: extra yaw so the body lies across the cell; the head roll is mirrored so the face still turns to the camera"""
    y=globals().get('DYAW',{'s':60}).get(d,0); root.rotation_euler.z=math.radians(DIRS[d]+y)
    if y>0:
        arm.animation_data.action=None   # or the render re-evaluates the keyed head
        h=arm.pose.bones["head"]; q_=h.rotation_quaternion.copy(); h.rotation_quaternion=(q_.w,q_.x,-q_.y,-q_.z); h.location.x*=-1
    bpy.context.view_layer.update()
