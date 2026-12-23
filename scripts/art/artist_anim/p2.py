import bpy,numpy as np
for nm in("weapon_warrior","weapon_warrior_back"):
    with bpy.data.libraries.load(f"/workspace/assets/generated/faces_bodies/part_{nm}.blend") as (s,t): t.objects=list(s.objects)
    o=t.objects[0]; k=o.data.shape_keys.key_blocks; print([x.name for x in k])
    B=np.array([v.co[:] for v in k["Basis"].data]); M=np.array([v.co[:] for v in k["male"].data]); print("shift",(M-B).min(0),(M-B).max(0))
    c=M.mean(0); u,s,v=np.linalg.svd(M-c); print("c",c,"ax",v.round(3).tolist(),"ext",[(round(float(((M-c)@a).min()),3),round(float(((M-c)@a).max()),3)) for a in v])
    for i,m in enumerate(o.data.materials):
        idx=sorted({j for p in o.data.polygons if p.material_index==i for j in p.vertices}); q=(M[idx]-c)@v.T; print(m.name,len(idx),q.min(0).round(3),q.max(0).round(3))
