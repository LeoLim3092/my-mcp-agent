arm=bpy.data.objects["Armature"]
print("OBJS",[o.name for o in bpy.data.objects]); print("ACTS",[a.name for a in bpy.data.actions]); print("CPU",os.cpu_count())
for f in sorted(glob.glob(FB+"part_*.blend")):
    n=os.path.basename(f)[5:-6]; s=n.split("_")[0]
    if s in("face","hair","outfit","weapon"): continue
    o=load(f,n); gi={g.index:g.name for g in o.vertex_groups}; K=getk(o,"male"); r={}; mult=0
    for v in o.data.vertices:
        gs=sorted([(g.weight,gi[g.group]) for g in v.groups],reverse=True); mult+=len([1 for w,_ in gs if w>.01])>1
        r.setdefault(gs[0][1] if gs else "-",[]).append(v.index)
    print(n,"V",len(K),"multi",mult,"mod",[m.type for m in o.modifiers],"mats",[m.name.replace("cl_","")+":"+"".join("%02x"%round(255*(c*12.92 if c<=.0031308 else 1.055*c**(1/2.4)-.055)) for c in next((x.inputs[0].default_value[:3] for x in m.node_tree.nodes if x.type in("BSDF_TOON","EMISSION","BSDF_DIFFUSE")),(0,0,0))) for m in o.data.materials])
    print("   ",{k.replace("upper","u").replace("lower","l"):(len(v),[round(float(x),2) for x in (K[v][:,0].min(),K[v][:,0].max(),K[v][:,1].min(),K[v][:,1].max(),K[v][:,2].min(),K[v][:,2].max())]) for k,v in r.items() if not k.endswith(".R")})
