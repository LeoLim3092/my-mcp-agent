if SX=="f":
    h=bpy.data.objects[HAIR]; B=getk(h,"Basis"); Fk=getk(h,"female"); U=getk(h,"under_hat"); E_=Fk+U-B; P0=np.array((0,.24,1.27)); a=math.radians(30); c,s_=math.cos(a),math.sin(a); n=0
    for i,p in enumerate(E_):
        if p[2]<1.27 and p[1]>.15:
            d=p-P0; r=np.array((d[0],d[1]*c-d[2]*s_,d[1]*s_+d[2]*c)); Fk[i]+=r-d; n+=1
    h.data.shape_keys.key_blocks["female"].data.foreach_set("co",Fk.ravel())
    for m in h.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type=="BSDF_TOON": nd.inputs["Color"].default_value=(*[(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in (0xE8/255,0xC8/255,0x72/255)],1)
    meta(ponytail_verts=n)
