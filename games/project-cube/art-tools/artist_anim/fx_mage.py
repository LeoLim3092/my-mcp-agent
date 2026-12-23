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
def tip(p):
    D=solve(p); return D["weapon"]@(GRIP+SW_A*(STAFF_TOP-.08)), D
FW=V((0,-.77,-.64)).normalized()
# attack: spark at the tip (02), bolt leaving (03), bolt far out (04)
t2,_=tip(P["attack"][2]); t3,_=tip(P["attack"][3]); t4,_=tip(P["attack"][4])
mk("fx_attack_02",[(0,ico(t2,.10)),(1,ico(t2,.05))]+[(0,spike(t2,V(d).normalized(),.20,.03)) for d in ((1,0,1),(-1,0,1),(0,-1,.3),(1,0,-1),(-1,0,-1))])["tip"]=list(t2)
def far(t,k):
    c=t+FW*k; meta(bolt=[k])
    pass
    return c
b3=far(t3,.38); b4=far(t4,.75)
o3=mk("fx_attack_03",[(0,spike(b3,FW,.24,.06)),(1,spike(b3,FW,.14,.03))]); o3["tip"]=list(t3)
o4=mk("fx_attack_04",[(0,spike(b4,FW,.28,.065)),(1,spike(b4,FW,.16,.03))]); o4["tip"]=list(t4); o3["c"]=list(b3); o4["c"]=list(b4)
for _i in (2,3,4): bpy.data.objects[f"fx_attack_{_i:02d}"]["tipv"]=list(tip(P["attack_v"][_i])[0])
# skill: halo round the staff head, glowing hands, ring of light round the orb
def ring(c,r,n,s,ph=0):
    return [(0,ico(c+V((r*math.cos(ph+2*math.pi*j/n),r*math.sin(ph+2*math.pi*j/n),0)),s,False,1)) for j in range(n)]
for i,k in enumerate((.04,.07,.10,.13)):
    t,D=tip(P["skill"][i]); hl=D["hand.L"]@J["hanL"]; hr=D["hand.R"]@J["hanR"]; oc=D["spine"]@(V(map(float,OC))+V(P["skill"][i]["orb"])+V((0,.10,.20)))
    parts=ring(t,.06+k*.6,8,.022+k*.06,i*.4)+[(0,spike(t+V((0,0,.05)),V((0,0,1)),.06+k*.8,.025))]+[(0,ico(hl,.03+k*.12)),(0,ico(hr,.025+k*.1))]
    if i>=1: mk(f"fx_skillorb_{i:02d}",ring(oc,.07+k*.3,6,.018,-i*.5))
    if i>=2: parts+=ring(D["head"]@V(ANCH)+V((0,0,.06)),.27,10,.02,i*.3)
    mk(f"fx_skill_{i:02d}",parts)
arm.animation_data.action=bpy.data.actions["idle"]; arm.animation_data.action_slot=bpy.data.actions["idle"].slots[0]; sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT+f"anim_mage_{SX}.blend",compress=True)
W=getk(wh,KN)
for a in("attack","attack_v","skill"):
    for i,p in enumerate(P[a]):
        M=solve(p)["weapon"]; b=[]
        for d in DN:
            q_=[px(M@V(map(float,c)),d) for c in W]; b.append(min(min(x for x,_ in q_),127-max(x for x,_ in q_),min(y for _,y in q_),127-max(y for _,y in q_)))
        print(a,i,"margin",[round(x) for x in b])
meta(saved=True,secs=round(time.time()-t0,1))
