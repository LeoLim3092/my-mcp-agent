import bpy
from mathutils import Matrix
arm=bpy.data.objects["Armature"]; print("V",bpy.app.version_string)
for b in arm.data.bones: print(b.name,b.parent.name if b.parent else None,[round(x,3) for x in b.head_local],[round(x,3) for x in b.tail_local],b.use_connect)
print([(o.name,o.type,o.parent.name if o.parent else None,tuple(round(x,2) for x in o.location)) for o in bpy.data.objects])
body=bpy.data.objects["Body"]; me=body.data
gi={g.index:g.name for g in body.vertex_groups}
kb=me.shape_keys.key_blocks["male"].data
d={}; multi=0
for v in me.vertices:
    gs=[(g.weight,gi[g.group]) for g in v.groups]
    multi+=len([1 for g in gs if 0.01<g[0]<0.99])
    n=max(gs)[1] if gs else "none"; d.setdefault(n,[]).append(kb[v.index].co[:])
for n,c in d.items(): print(n,len(c),[[round(f(a),3) for a in zip(*c)] for f in (min,max)])
print("multi",multi,[m.name for m in me.materials],[(m.name,m.type) for m in body.modifiers])
for z in sorted({round(c[2],3) for c in d.get("spine",[])+d["head"] if 1.05<c[2]<1.42 and abs(c[0])<.2}):
    r=[c for n in("spine","head") for c in d[n] if round(c[2],3)==z and abs(c[0])<.25]; print(z,len(r),[round(f(a),3) for a in list(zip(*r))[:2] for f in (min,max)])
for nm in("outfit_warrior","weapon_warrior","weapon_warrior_back"):
    with bpy.data.libraries.load(f"/workspace/assets/generated/faces_bodies/part_{nm}.blend") as (s,t): t.objects=list(s.objects)
    for o in t.objects:
        gi={g.index:g.name for g in o.vertex_groups}; k=o.data.shape_keys.key_blocks["male"].data; e={}
        for v in o.data.vertices:
            gs=[(g.weight,gi[g.group]) for g in v.groups]; e.setdefault(max(gs)[1] if gs else "none",[]).append(k[v.index].co[:])
        print("##",o.name,[m.name for m in o.data.materials],[(m.name,m.type) for m in o.modifiers])
        for n,c in e.items(): print(n,len(c),[[round(f(a),3) for a in zip(*c)] for f in (min,max)])
