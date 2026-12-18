PUL="""a0=a; a=pulse(a,int(var[-1]))
    if var[:5]=="pulse" and nm==WB and st[5:-3] in("s","sw"):   # muzzle tip keeps a lime core
        l=eq(a0,ORG); k=l&sh(l,1,0)&sh(l,-1,0)&sh(l,0,1)&sh(l,0,-1); r_=np.where(l.any(1))[0]; k[r_.min()+7:]=False; a[k,:3]=ORG"""
b=open("build_mage.py").read()
def cut(s,a,z): i=s.index(a); return s[:i]+s[s.index(z,i):]
def rp(s,a,z):
    assert a in s,a; return s.replace(a,z)
b=rp(b,'(FB,"outfit_mage"),(FB,"weapon_mage"),(FACESRC,FACE),(FB,HAIR))','(FB,OUTFIT),(FB,WH),(FACESRC,FACE),(FB,HAIR),(FB,HAT))'); b=rp(b,'under_hat=0.0','under_hat=float(UH)')
b=cut(b,'# ---- staff','# joint balls')
b=b.replace('# joint balls','''# ---- rifle: the part file is the back-carried one; the hand rifle is a shorter copy (no strap, glow strip on top) on the weapon bone
wb=bpy.data.objects[WH]; wb.name=WB; wh=wb.copy(); wh.data=wb.data.copy(); wh.name=WH; sc.collection.objects.link(wh)
K=getk(wh,"male").copy(); dk=[m.name for m in wh.data.materials]; strap=set(np.where(K[:,1]<0)[0].tolist())
def isle(nm): return sorted({j for p in wh.data.polygons if dk[p.material_index].startswith(nm) for j in p.vertices}-strap)
gl=[i for i in isle("glow_lime") if K[i][1]<.141 and K[i][2]<1.66 and K[i][0]<.44]; st_c=K[isle("cl_brown.")].mean(0); bar=K[isle("cl_steel")].mean(0)
A0=(bar-st_c)*(1,0,1); A0/=np.linalg.norm(A0); N0=np.array((0,1.,0)); L0_=np.cross(N0,A0); o0=st_c.copy(); o0[1]=.17
keep=[i for i in range(len(K)) if i not in strap]; t=(K-o0)@A0; n_=(K-o0)@N0; l_=(K-o0)@L0_; t0_=t[keep].min(); kx=RL/(t[keep].max()-t0_); n_[gl]+=.075
meta(rifle=[round(float(t[keep].max()-t0_),3),round(float(kx),3),len(strap),len(gl)])
F=np.array(frame(SW_A,SW_N)); lf=float(np.sign(F[:,0]@np.cross(F[:,1],F[:,2])))
Fx=np.cross(F[:,1],F[:,2])
NEW=np.array(GRIP)+np.outer((t-t0_)*kx-RG,F[:,2])+np.outer(n_*.95+.02,F[:,1])+np.outer(l_*.9,Fx)
for kb in wh.data.shape_keys.key_blocks: kb.data.foreach_set("co",NEW.astype(np.float32).ravel())
wh.data.vertices.foreach_set("co",NEW.astype(np.float32).ravel())   # or to_mesh shifts the other keys by the old offset
bm=bmesh.new(); bm.from_mesh(wh.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in strap],context='VERTS'); bm.to_mesh(wh.data); bm.free()
regroup(wh,lambda i,c:{"weapon":1}); bind(wh)
# joint balls''',1)
b=rp(b,'if "navy" in m.name or "gunmetal" in m.name)','if "olive" in m.name)')
b=rp(b,'key(arm,solve(p),i+1); pb=arm.pose.bones["orb"]; o_=V(p.get("orb",(0,0,0)))+V((0,.10,.20)); pb.location=(o_[0],o_[2],-o_[1]); pb.keyframe_insert("location",frame=i+1)','key(arm,solve(p),i+1)')
open("build_ranger.py","w").write(b)
f=open("fx_mage.py").read(); open("fx_ranger.py","w").write(f[:f.index("def tip(p)")]+open("fx_tail.py").read())
d=open("dead_c.py").read(); open("dead_r.py","w").write(rp(d,'CLS=="mage"','CLS!="warrior"'))
r=open("rend_c.py").read(); r=rp(r,'act("attack_v" if CLS=="mage" and a=="attack" and d in VIEWV else a,i)','act(f"{a}_{d}" if a in("attack","skill") else a,i)')
r=rp(r,'(f"fx_{a}_{i:02d}",f"fx_{a}orb_{i:02d}")','(f"fx_{a}_{d}_{i:02d}",)'); r=rp(r,'st=f"{a}_{d}_{i:02d}"; x,y=ap()',"""O[WB].matrix_basis=(Matrix.Rotation(math.radians(8-12*[1,.8,.1,-.6,-1,-.8,-.1,.6][i]),4,"Z") if a=="walk" else Matrix())@BACKW if d=="w" and a in("idle","walk","hurt") else Matrix()
            st=f"{a}_{d}_{i:02d}"; x,y=ap()""")
r=rp(r,"ORD={}; T=[]","""PV=Vector((0,.17,1.1)); BACKW=Matrix.Translation(PV+Vector((0,7/PXU,0)))@Matrix.Rotation(math.radians(-18),4,"X")@Matrix.Translation(-PV)   # W: back rifle 7 px right, tilted 18 deg
ORD={}; T=[]"""); open("rend_r.py","w").write(r)
s=open("sheets_c.py").read(); h='setcls(CLS); '
s=s.replace(h,h+'''ORG=master[29]; DIM=master[12]; FL[29]=21; FL[12]=23
for _n in (WH,WB): PF[_n]=["gun","steel","lime","brown","white"]
print("PF",{k:PF.get(k) for k in (OUTFIT,HAT,"hair_side_part","hair_pixie")})
FIRST=dict(s=0,sw=0,w=0,nw=1,n=1)   # hand rifle under (1) or over (0) the body, one value per view
''',1)
s=rp(s,'TAB[st]="first" if first','first=bool(FIRST[d]); TAB[st]="first" if first'); open("sheets_r.py","w").write(s)
a=open("all_c.sh").read().replace("mage","ranger").replace("Mage","Ranger").replace("dead_c","dead_r").replace("rend_c","rend_r").replace("sheets_c","sheets_r").replace("r_m","r_g").replace("do_c$X","do_g$X").replace("warrior_g","warrior_m")
s=open('sheets_r.py').read(); s=rp(s,'first=hand==back','first=hand==back or a=="dead"'); s=rp(s,'a=pulse(a,int(var[-1]))',PUL)
s=rp(s,'if not first: over(s,w)','if not first: over(s,w)\n            if d=="w" and wn==WB: VIS.setdefault(a,[]).append(int(((w[...,3]>.5)&(np.abs(s[...,:3]-w[...,:3]).sum(-1)<.01)).sum()))'); s=rp(s,'if TAB: meta','print("VIS rifle px w",VIS)\nif TAB: meta'); s=rp(s,'FIRST=dict','VIS={}; FIRST=dict')
open('sheets_r.py','w').write(s)   # dead: the rifle lies under the body
open("all_r.sh","w",newline="\n").write(a)
