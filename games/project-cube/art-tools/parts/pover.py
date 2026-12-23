# <top>_over: sleeve pixels of the finished jacket sheet that lie in front of the belt
def em(c):
    m=bpy.data.materials.new("id"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); a=nt.nodes.new("ShaderNodeOutputMaterial"); e=nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value=(*c,1); nt.links.new(e.outputs[0],a.inputs[0]); return m
BL=("utility_belt","holster_belt","energy_cell_belt"); bo=[fresh("belt",b) for b in BL]; bs=[loadA(PI+f"sheet_{SX}_{CLS}_belt_{b}.png")[...,3]>.5 for b in BL]
DM=[]   # torso pixels count only where the belt is more than .07 behind them (belts are pulled that far to the camera)
for b in bo:
    for ax_,st in (("Y",-.07*C40),("Z",.07*S40)): m=b.modifiers.new("pull","DISPLACE"); m.direction=ax_; m.space="GLOBAL"; m.mid_level=0; m.strength=st; DM.append(m)
def pull(on):
    for m in DM: m.show_render=on; m.show_viewport=on
for item in ITEMS:
    n="top_"+item; o=fresh("top",item); ex=joints(n,o); src=loadA(PI+f"sheet_{SX}_{CLS}_{n}.png"); out=np.zeros_like(src); cut=0; hit={}
    gi={g.index for g in o.vertex_groups if "arm" in g.name or "hand" in g.name}
    w=np.array([sum(g.weight for g in v.groups if g.group in gi)/max(1e-6,sum(g.weight for g in v.groups)) for v in o.data.vertices]); Z_=getk(o,KN)[:,2]; zb=max(float(getk(b,KN)[:,2].max()) for b in bo); f=[int(w[list(p.vertices)].mean()>.5) for p in o.data.polygons]; f2=[int(a_ or Z_[list(p.vertices)].mean()>zb) for a_,p in zip(f,o.data.polygons)]   # sleeves, and the chest above the belt line: from W and N the far side of the belt shows up there
    o.data.materials.clear(); o.data.materials.append(em((0,0,0))); o.data.materials.append(em((1,1,1))); o.data.polygons.foreach_set("material_index",f)
    for x in ex:
        x.data.materials.clear(); x.data.materials.append(em((1,1,1))); x.data.polygons.foreach_set("material_index",[0]*len(x.data.polygons))
    for ai,a in enumerate(ACTS):
        for di,d in enumerate(DN):
            for i in range(NF[a]):
                if time.time()-t0>27.5: cut+=1; continue
                pose(a,d,i); raw=s=False
                for pl,f_ in ((False,f),(True,f2)):
                    pull(pl); o.data.polygons.foreach_set("material_index",f_); o.data.update(); r,_=trim(shoot([o]+ex,[body,jo]+bo)); al=r[...,3]>=.5; raw=raw|al; s=s|(al&(r[...,0]>.5))
                s=s&raw; y=(ai*5+di)*128; c=src[y:y+128,i*128:i*128+128]; al=c[...,3]>.5
                full=dil(raw,0); k=al&(s|(dil(s,1)&~raw&~dil(raw&~s,0)))
                # outline pixels only where the jacket itself has no inner pixel
                out[y:y+128,i*128:i*128+128]=c*k[...,None]; h=sum(int((b[y:y+128,i*128:i*128+128]&k).sum()) for b in bs); hit[d]=hit.get(d,0)+h; hit["max_"+d]=max(hit.get("max_"+d,0),h//3)
    if SAVE and not cut: saveA(out,PO+f"sheet_{SX}_{CLS}_{n}_over.png")
    print("OVER",SX,CLS,n,"cut",cut,"zbelt",round(zb,3),"z",round(float(Z_.min()),2),"over faces",sum(f),sum(f2),"of",len(f),"px",int((out[...,3]>.5).sum()),"belt px covered",hit,"secs",round(time.time()-t0,1))
