import bpy, json
b=bpy.data.objects["Body"]; me=b.data; mw=b.matrix_world
ei=[i for i,m in enumerate(me.materials) if m and "eye" in m.name]
vs=set()
for p in me.polygons:
    if p.material_index in ei: vs|=set(p.vertices)
co=[mw@me.vertices[i].co for i in vs]
allv=[mw@v.co for v in me.vertices]
r=lambda L,k:[round(min(c[k] for c in L),3),round(max(c[k] for c in L),3)] if L else None
arm=bpy.data.objects["Armature"]
print("META:"+json.dumps({"eye":{"x":r(co,0),"y":r(co,1),"z":r(co,2),"n":len(co)},"all":{"x":r(allv,0),"y":r(allv,1),"z":r(allv,2)},
 "mw":[list(map(lambda v:round(v,3),row)) for row in mw],"parent":str(b.parent),"mats":[m.name for m in me.materials],
 "bones":{bn.name:[list(map(lambda v:round(v,3),bn.head_local)),list(map(lambda v:round(v,3),bn.tail_local))] for bn in arm.data.bones if bn.name in("head","head_anchor","spine")},
 "armw":[list(map(lambda v:round(v,3),row)) for row in arm.matrix_world],
 "objs":[(o.name,o.type,o.hide_render) for o in bpy.data.objects]}))
