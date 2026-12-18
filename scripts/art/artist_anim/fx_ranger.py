def flatm(n,hx):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new("ShaderNodeOutputMaterial"); e=nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value=(*[(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(hx[k:k+2],16)/255 for k in(0,2,4))],1); nt.links.new(e.outputs[0],o.inputs[0]); return m
CY=flatm("fx_cyan","00E5FF"); WH_=flatm("fx_white","F2F4F6")
HALO=flatm("fx_halo","00E5FF"); nt=HALO.node_tree; _g=nt.nodes.new("ShaderNodeNewGeometry"); _t=nt.nodes.new("ShaderNodeBsdfTransparent"); _m=nt.nodes.new("ShaderNodeMixShader"); _e=next(n for n in nt.nodes if n.type=="EMISSION"); _o=next(n for n in nt.nodes if n.type=="OUTPUT_MATERIAL"); nt.links.new(_g.outputs["Backfacing"],_m.inputs[0]); nt.links.new(_t.outputs[0],_m.inputs[1]); nt.links.new(_e.outputs[0],_m.inputs[2]); nt.links.new(_m.outputs[0],_o.inputs[0])
def inb(c,m=3.0): return all(m<px(c,d)[0]<128-m and m<px(c,d)[1]<128-m for d in DN)
def mk(name,parts):
    """parts: (material, bmesh builder) -> object in the weapon layer"""
    bm=bmesh.new(); mi=[]
    for m,fn in parts:
        n=len(bm.faces); fn(bm); mi+=[m]*(len(bm.faces)-n)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in (CY,WH_,HALO): me.materials.append(m)
    for p,m in zip(me.polygons,mi): p.material_index=m
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.parent=arm; o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; return o
def ico(c,r,flip=False,sub=1):
    def f(bm):
        g=bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r,matrix=Matrix.Translation(c))
        if flip: bmesh.ops.reverse_faces(bm,faces=list({f_ for v in g["verts"] for f_ in v.link_faces}))
    return f
def spike(c,d,L,r):
    def f(bm):
        R=frame(d,V((0,0,1)) if abs(d.z)<.9 else V((1,0,0))).to_4x4(); bmesh.ops.create_cone(bm,segments=6,radius1=r,radius2=0,depth=L,matrix=Matrix.Translation(c)@R@Matrix.Translation((0,0,L/2)))
        bmesh.ops.create_cone(bm,segments=6,radius1=r,radius2=0,depth=L*.45,matrix=Matrix.Translation(c)@R@Matrix.Rotation(math.pi,4,'X')@Matrix.Translation((0,0,L*.225)))
    return f
LX=bpy.data.images.load(G+"palette_master.png").pixels[29*4:29*4+3]; LX="%02X%02X%02X"%tuple(round(c*255) for c in LX)
for m_ in (CY,HALO):
    e=next(n for n in m_.node_tree.nodes if n.type=="EMISSION"); e.inputs[0].default_value=(*[(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(LX[k:k+2],16)/255 for k in(0,2,4))],1)
CY.name="fx_lime"; HALO.name="fx_halo_lime"
def wp(p,s,h=0):
    D=solve(p); u=V(p["sw"]).normalized(); up=V(p["swn"]).normalized(); g=D["hand.R"]@J["hanR"]; return g+u*(s-RG)+up*(h+.02),u,up
def cam(d):   # screen right / screen up, in character space
    R=Matrix.Rotation(math.radians(-DIRS[d]),3,'Z'); return R@V((1,0,0)),R@V((0,S40,C40)),R@V((0,-C40,S40))
def streak(c,u,a,b,r): return spike(c+u*(a+(b-a)*.31),u,(b-a)*.69,r)
def star(c,d,r,w,n=4,ph=0):
    x,y,z=cam(d); return [(0,spike(c+z*.03,(x*math.cos(ph+2*math.pi*j/n)+y*math.sin(ph+2*math.pi*j/n)).normalized(),r*(1 if j%2==0 or n==4 else .6),w)) for j in range(n)]
def fit(c,u,a,L,d,m=4):
    while L>.06 and not inb1(c+u*(a+L),d,m): L-=.01
    return L
def inb1(q,d,m): x,y=px(q,d); return m<x<127-m and m<y<127-m
def cl(c,d,r):   # largest radius that keeps 3 px to the cell edge
    x,y=px(c,d); return max(.03,min(r,(min(x,y,127-x,127-y)-3)/PXU))
info={}
for d in DN:
    A_=P["attack_"+d]; S_=P["skill_"+d]
    c,u,up=wp(A_[2],RL+.03); L=fit(c,u,0,.55,d,2 if d=="w" else 4); r=cl(c,d,.15); mk(f"fx_attack_{d}_02",star(c,d,r,.032,6,.5)+[(0,ico(c,min(r,.075))),(1,ico(c+cam(d)[2]*.06,.04)),(0,streak(c,u,0,L,.034)),(1,streak(c+cam(d)[2]*.04,u,.02,L*.7,.018))]); info[d]=[round(L,2),round(r,2),[round(v) for v in px(c,d)]]
    c,u,up=wp(A_[2],RL+.03); m3,_,_=wp(A_[3],RL+.02); L=fit(c,u,0,.75,d,2 if d=="w" else 4); mk(f"fx_attack_{d}_03",[(0,streak(c,u,max(0,L-.30),L,.03)),(1,streak(c+cam(d)[2]*.04,u,max(0,L-.22),L-.05,.016)),(0,ico(m3,.045))])
    c,u,up=wp(A_[4],RL+.01); mk(f"fx_attack_{d}_04",[(0,ico(c,.032))])
    for i,r0 in enumerate((.045,.07,.095,.115)):
        c,u,up=wp(S_[i],RL+.03); r=cl(c,d,r0); sc_,_,_=wp(S_[i],*((.52,.09) if d=="w" else (.30,.14))); z=cam(d)[2]
        parts=[(0,ico(c,r,False,2)),(1,ico(c+z*r*.8,r*.5))]
        if i>=1: parts+=star(sc_+z*.12,d,(0,.07,.10,.14)[i],.022)+[(1,ico(sc_+z*.18,(0,.02,.026,.034)[i]))]
        if i>=2: rr=cl(c,d,(0,0,.20,.17)[i]); x_,y_,_z=cam(d); parts+=[(0,ico(c+x_*rr*math.cos(i*.5+j*math.pi/3)+y_*rr*math.sin(i*.5+j*math.pi/3),.018,False,1)) for j in range(6)]
        if i==3: parts+=star(c,d,cl(c,d,.21),.026)
        mk(f"fx_skill_{d}_{i:02d}",parts)
print("muzzle",json.dumps(info))
arm.animation_data.action=bpy.data.actions["idle"]; arm.animation_data.action_slot=bpy.data.actions["idle"].slots[0]; sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT+f"anim_{CLS}_{SX}.blend",compress=True); W=getk(wh,KN)
for d in DN:
    for a in("attack","skill"):
        mn=[]; 
        for p in P[a+"_"+d]:
            M=solve(p)["weapon"]; q_=[px(M@V(map(float,c)),d) for c in W]; mn.append(round(min(min(min(x,y,127-x,127-y)) if 0 else min(x,y,127-x,127-y) for x,y in q_)))
        print(a,d,"margin",mn)
D=solve(P["attack_w"][1]); u=V(P["attack_w"][1]["sw"]); print("hand gap R/L",[(round(((D["hand."+k]@J["han"+k])-wp(P["attack_w"][1],s)[0]).length,3)) for k,s in(("R",RG),("L",RF))])
meta(saved=True,secs=round(time.time()-t0,1))
