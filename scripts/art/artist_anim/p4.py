for nm in("outfit_mage","weapon_mage"):
    with bpy.data.libraries.load(FB+f"part_{nm}.blend") as (s,t): t.objects=list(s.objects)
    for o in t.objects:
        print("##",o.name,[m.name for m in o.data.materials],[k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else None, len(o.data.vertices))
        gi={g.index:g.name for g in o.vertex_groups}; K=getk(o,"male")
        e={}
        for v in o.data.vertices:
            gs=sorted([(round(g.weight,2),gi[g.group]) for g in v.groups],reverse=True); key=(gs[0][1] if gs else "none")+("~" if len(gs)>1 and gs[1][0]>.05 else "")
            e.setdefault((key,o.data.polygons and 0),[]).append(K[v.index])
        for n,c in e.items(): c=np.array(c); print(n[0],len(c),c.min(0).round(2),c.max(0).round(2))
        for i,m in enumerate(o.data.materials):
            idx=sorted({j for p in o.data.polygons if p.material_index==i for j in p.vertices}); c=K[idx]; print(" mat",m.name,len(idx),c.min(0).round(2),c.max(0).round(2))
