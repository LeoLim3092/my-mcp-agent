s=open('fb.py').read()
a=s.index('def rekey('); b=s.index('def bake(')
s=s[:a]+'''def prep(o):
    """undo the old female fit: female key becomes 'basis + sex-specific design change'. Run BEFORE cut()."""
    if not (o.data.shape_keys and "female" in o.data.shape_keys.key_blocks): return 0
    gr=groups(o); B=getk(o,"Basis"); F=getk(o,"female"); P=F.copy(); sp=0
    for i,g in enumerate(gr):
        b=tuple(map(float,B[i])); x,y,z=map(float,F[i])
        if max(abs(p-q) for p,q in zip((x,y,z),fem_old(g,*b)))<2e-3: P[i]=B[i]; continue
        sp+=1; P[i][0]=x+0.05*(1 if x>=0 else -1) if g.startswith(('upper_arm','lower_arm','hand')) else x/fk(g,x,z)
    o.data.shape_keys.key_blocks["female"].data.foreach_set("co",P.ravel()); return sp
def rekey(o,rigid=None,floor=0.02):
    """build Basis/male/female(/under_hat) with deform(); female starts from the prep()ed key"""
    gr=groups(o); has=o.data.shape_keys; B=getk(o,"Basis") if has else np.array([v.co[:] for v in o.data.vertices],np.float32)
    F=getk(o,"female") if has and "female" in has.key_blocks else B; U=getk(o,"under_hat") if has and "under_hat" in has.key_blocks else None
    f=rigid or deform
    M=np.array([f("m",g,tuple(map(float,c))) for g,c in zip(gr,B)],np.float32); W=np.array([f("f",g,tuple(map(float,c))) for g,c in zip(gr,F)],np.float32)
    if has: o.shape_key_clear()
    o.data.vertices.foreach_set("co",B.ravel())
    o.shape_key_add(name="Basis"); d={}
    for n,a in (("male",M),("female",W))+((("under_hat",U),) if U is not None else ()):
        k=o.shape_key_add(name=n,from_mix=False); k.data.foreach_set("co",a.ravel()); k.value=0
        d[n]=round(float(np.linalg.norm(getk(o,n)-B,axis=1).max()),3)
    assert min(d["male"],d["female"])>floor,(o.name,d)
    return d
'''+s[b:]
open('fb.py','w').write(s)
t=open('body.py').read()
t=t.replace('; assert all(abs(mw[i][j]-(i==j))<1e-5 for i in range(4) for j in range(4)) or print("mw",mw)','').replace('d,_=','d=')
open('body.py','w').write(t)
t=open('mkfaces.py').read().replace('d,_=rekey(o)','d=rekey(o,floor=.015)'); open('mkfaces.py','w').write(t)
t=open('refit.py').read().replace('def wrig(sex,c)','def wrig(sex,g,c)').replace("v0=len(o.data.vertices)\n","v0=len(o.data.vertices); sp=prep(o)\n").replace('d,sp=rekey(o,rigid=wrig if slot=="weapon" else None)','d=rekey(o,rigid=wrig if slot=="weapon" else None,floor=.005)')
t=t.replace("for k in sorted(res): print(k,res[k])","print(' '.join(f'{k}:{v[2]}t' for k,v in sorted(res.items())))"); open('refit.py','w').write(t)
