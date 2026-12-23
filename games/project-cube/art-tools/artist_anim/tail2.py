TA=35; TL=1.3; TW=.16
if SX=="f":
    h=bpy.data.objects[HAIR]; B=getk(h,"Basis"); Fk=getk(h,"female"); U=getk(h,"under_hat"); E_=Fk+U-B; P0=np.array((0,.24,1.27)); a=math.radians(TA); c,s_=math.cos(a),math.sin(a); n=0
    for i,p in enumerate(E_):
        if p[2]<1.27 and p[1]>.15:
            d=p-P0; d=np.array((d[0],d[1]*.8,d[2]*TL)); r=np.array((d[0],d[1]*c-d[2]*s_,d[1]*s_+d[2]*c)); Fk[i]+=P0+r-p; n+=1
    h.data.shape_keys.key_blocks["female"].data.foreach_set("co",Fk.ravel())
    for m in h.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type=="BSDF_TOON": nd.inputs["Color"].default_value=(*[(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in (0xE8/255,0xC8/255,0x72/255)],1)
    ax=V((0,math.sin(a),-math.cos(a))); P=V(P0)+V((0,.01,-.03)); bm=bmesh.new()
    def tm(hx,toon=True):
        m=bpy.data.materials.new("hx"+hx); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new("ShaderNodeOutputMaterial"); col=(*[(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in (int(hx[k:k+2],16)/255 for k in(0,2,4))],1)
        if toon:
            t=nt.nodes.new("ShaderNodeBsdfToon"); t.inputs["Color"].default_value=col; t.inputs["Size"].default_value=.6; t.inputs["Smooth"].default_value=0
        else:
            t=nt.nodes.new("ShaderNodeEmission"); t.inputs[0].default_value=col
        nt.links.new(t.outputs[0],o.inputs[0]); return m
    Rm=frame(ax,V((1,0,0)))
    bmesh.ops.create_cone(bm,cap_ends=True,segments=8,radius1=.085,radius2=.085,depth=.05,matrix=Matrix.Translation(P+ax*.04)@Rm.to_4x4())
    nt_=len(bm.faces)
    bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation(P+ax*(.10+.22*TL))@Rm.to_4x4()@Matrix.Diagonal((TW,.022,.36*TL,1)))
    me=bpy.data.meshes.new("hair_extra"); bm.to_mesh(me); bm.free(); me.materials.append(tm("862A30")); me.materials.append(tm("8E6A2E",False))
    for i,p in enumerate(me.polygons): p.material_index=0 if i<nt_ else 1
    hx=bpy.data.objects.new("hair_extra",me); sc.collection.objects.link(hx); hx.vertex_groups.new(name="head").add(range(len(me.vertices)),1,'REPLACE'); bind(hx)
    meta(ponytail_verts=n)
