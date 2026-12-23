import glob
print("faces",[os.path.basename(p) for p in glob.glob(FB+"part_face*")+glob.glob(G+"anim_warrior_*/part_*")])
for n in ("outfit_ranger","weapon_ranger","hat_ranger_hood","hair_side_part","hair_pixie"):
    with bpy.data.libraries.load(FB+f"part_{n}.blend") as (a,b): names=list(a.objects)
    o=load(FB+f"part_{n}.blend",names[0])
    ks=[k.name for k in o.data.shape_keys.key_blocks]; gi={g.index:g.name for g in o.vertex_groups}
    cnt={}
    for v in o.data.vertices:
        for g in v.groups: cnt[gi[g.group]]=cnt.get(gi[g.group],0)+1
    print(n,names,"keys",ks,"mats",[m.name for m in o.data.materials],"vg",cnt,"nv",len(o.data.vertices))
    if "weapon" in n:
        for kn in ("male","female"):
            K=getk(o,kn); bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen=set()
            print("  ",kn,"bbox",K.min(0).round(3).tolist(),K.max(0).round(3).tolist())
            if kn=="female": bm.free(); continue
            for v in bm.verts:
                if v.index in seen: continue
                st=[v]; isl={v.index}
                while st:
                    x=st.pop()
                    for e in x.link_edges:
                        y=e.other_vert(x)
                        if y.index not in isl: isl.add(y.index); st.append(y)
                seen|=isl; k=K[list(isl)]; mt={o.data.materials[p.material_index].name for p in o.data.polygons if p.vertices[0] in isl}
                print("    ",len(isl),k.min(0).round(2).tolist(),k.max(0).round(2).tolist(),list(mt))
            bm.free()
