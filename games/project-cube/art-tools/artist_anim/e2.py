def rp(s,a,z):
    assert a in s,a; return s.replace(a,z,1)
p=open("poses_ranger.py").read(); p=rp(p,'u*(.03-back)','u*(.03-back-(.03 if yaw==AY["w"] else 0))'); open("poses_ranger.py","w").write(p)
f=open("fx_tail.py").read()
f=rp(f,'L=fit(c,u,0,.55,d);','L=fit(c,u,0,.55,d,2 if d=="w" else 4);'); f=rp(f,'L=fit(c,u,0,.75,d);','L=fit(c,u,0,.75,d,2 if d=="w" else 4);')
f=rp(f,'wp(S_[i],.30,.14)','wp(S_[i],*((.52,.09) if d=="w" else (.30,.14)))   # w: glint ahead of the face\n       '); open("fx_tail.py","w").write(f)
m=open("mk_r.py").read()
m=rp(m,'open("rend_r.py","w").write(r)','''r=rp(r,'st=f"{a}_{d}_{i:02d}"; x,y=ap()',"""O[WB].matrix_basis=BACKW if d=="w" and a in("idle","walk","hurt") else Matrix()
            st=f"{a}_{d}_{i:02d}"; x,y=ap()""")
r=rp(r,"ORD={}; T=[]","""PV=Vector((0,.17,1.1)); BACKW=Matrix.Translation(PV+Vector((0,7/PXU,0)))@Matrix.Rotation(math.radians(-18),4,"X")@Matrix.Translation(-PV)   # W: back rifle 7 px right, tilted 18 deg
ORD={}; T=[]"""); open("rend_r.py","w").write(r)''')
m=rp(m,"open('sheets_r.py','w').write(s)","""s=rp(s,'a=pulse(a,int(var[-1]))',PUL)
s=rp(s,'if not first: over(s,w)','if not first: over(s,w)\\n            if d=="w" and wn==WB: VIS.setdefault(a,[]).append(int(((w[...,3]>.5)&(np.abs(s[...,:3]-w[...,:3]).sum(-1)<.01)).sum()))'); s=rp(s,'if TAB: meta','print("VIS rifle px w",VIS)\\nif TAB: meta'); s=rp(s,'FIRST=dict','VIS={}; FIRST=dict')
open('sheets_r.py','w').write(s)""")
m='''PUL="""a0=a; a=pulse(a,int(var[-1]))
    if var[:5]=="pulse" and nm==WB and st[5:-3] in("s","sw"):   # muzzle tip keeps a lime core
        l=eq(a0,ORG); k=l&sh(l,1,0)&sh(l,-1,0)&sh(l,0,1)&sh(l,0,-1); r_=np.where(l.any(1))[0]; k[r_.min()+7:]=False; a[k,:3]=ORG"""
'''+m
open("mk_r.py","w").write(m)
