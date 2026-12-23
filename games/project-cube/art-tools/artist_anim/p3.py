o=load(FB+"part_hair_high_ponytail.blend","hair_high_ponytail"); kb=o.data.shape_keys.key_blocks; print([k.name for k in kb])
F=getk(o,"female")+getk(o,"under_hat")-getk(o,"Basis")
for z in np.arange(.7,1.8,.05):
    m=(F[:,2]>=z)&(F[:,2]<z+.05)
    if m.any(): print(round(z,2),m.sum(),F[m].min(0).round(3),F[m].max(0).round(3))
for m in o.data.materials:
    for n in m.node_tree.nodes:
        if "Color" in n.inputs and n.type!="MIX_SHADER": print(m.name,n.type,[round(x,3) for x in n.inputs["Color"].default_value[:3]])
