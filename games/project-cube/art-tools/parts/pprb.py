for n in HI:
    slot,item=n.split("_",1); o=fresh(slot,item); me=o.data; nv=len(me.vertices); par=list(range(nv))
    def fd(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for e in me.edges:
        a,b=map(fd,e.vertices)
        if a!=b: par[a]=b
    cc={}
    for i in range(nv): cc.setdefault(fd(i),[]).append(i)
    F=getk(o,KN); U=getk(o,"under_hat") if "under_hat" in me.shape_keys.key_blocks else getk(o,"Basis"); B=getk(o,"Basis")
    mt={}
    for p in me.polygons: mt.setdefault(fd(p.vertices[0]),set()).add(p.material_index)
    print("PRB",n,"v",nv,"isl",len(cc),"mods",[m.type for m in o.modifiers],"mats",[(m.name,"%02X%02X%02X"%tuple((s2(mhex(m))*255+.5).astype(int))) for m in me.materials])
    for k,v in sorted(cc.items(),key=lambda x:-len(x[1]))[:22]:
        q_=F[v]; u=F[v]+U[v]-B[v]; fm=lambda z:" ".join("%.2f:%.2f"%(z[:,j].min(),z[:,j].max()) for j in range(3))
        print("  i",len(v),sorted(mt.get(k,[])),"|",fm(q_),"| uh",fm(u))
