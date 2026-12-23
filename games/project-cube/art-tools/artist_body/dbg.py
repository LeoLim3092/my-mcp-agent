import bpy, json
with bpy.data.libraries.load("/workspace/assets/generated/part_outfit_mage.blend") as (s,d): d.objects=["outfit_mage"]
o=d.objects[0]; kb=o.data.shape_keys.key_blocks; b=kb["Basis"]; f=kb["female"]
gi={g.index:g.name for g in o.vertex_groups}
out=[]
for i,v in enumerate(o.data.vertices):
    dv=f.data[i].co-b.data[i].co
    if dv.length>0.06: out.append([gi[v.groups[0].group] if v.groups else None,[round(c,2) for c in b.data[i].co],[round(c,2) for c in dv]])
print("META:"+json.dumps({"n":len(out),"keys":[k.name for k in kb],"rel":[k.relative_key.name for k in kb],"sample":out[:25]}))
