import bpy,os,json,glob
G="/workspace/assets/generated/"
print([(o.name,o.type) for o in bpy.data.objects]); b=bpy.data.objects["Body"]
print("body",[k.name for k in b.data.shape_keys.key_blocks],[g.name for g in b.vertex_groups],[m.name for m in b.data.materials],b.parent_type)
fs=sorted(glob.glob(G+"part_*.blend")+glob.glob(G+"headgear_test/part_*.blend"))
for f in fs:
    with bpy.data.libraries.load(f) as (s,d): d.objects=list(s.objects)
    r=[]
    for o in d.objects:
        if o.type!='MESH': r.append(o.type); continue
        M=o.matrix_world; c=[M@v.co for v in o.data.vertices]
        bb=[round(fn(p[i] for p in c),2) for i in range(3) for fn in (min,max)]
        ks=[k.name[:2] for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else None
        r.append((o.name,len(c),bb,ks,len(o.vertex_groups),[m.type[:4] for m in o.modifiers],o.get("rig_bone"),o.parent is not None, M.to_translation().length>1e-5 or o.matrix_basis!=M))
    print(f.split("generated/")[1][5:-6] if "head" not in f else "HG"+f.split("part_")[1][:-6],r)
