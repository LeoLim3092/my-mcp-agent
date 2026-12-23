for n in ("hat_ranger_hood","outfit_ranger"):
    o=load(G+f"headgear_test/part_{n}.blend",n); par=list(range(len(o.data.vertices)))
    def fi(i):
        while par[i]!=i: i=par[i]
        return i
    for e in o.data.edges: par[fi(e.vertices[0])]=fi(e.vertices[1])
    D={}; mt={}
    for p in o.data.polygons: mt[fi(p.vertices[0])]=o.data.materials[p.material_index].name
    for i in range(len(par)): D.setdefault(fi(i),[]).append(o.data.vertices[i].co)
    for k,c in D.items():
        if max(v.z for v in c)>1.0: print(n[:3],mt.get(k),len(c),[round(f(v[a] for v in c),2) for a in range(3) for f in (min,max)])
