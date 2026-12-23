# open base_body_v2.blend; drop baked eyes; add loops; real male/female keys
body=bpy.data.objects["Body"]; bpy.context.view_layer.update()
mw=body.matrix_world.copy()
d0=len(body.data.vertices)
body.shape_key_clear()
if mw!=Matrix(): body.data.transform(mw); body.parent=None; body.matrix_world=Matrix(); body.parent=bpy.data.objects["Armature"]
ei=[i for i,m in enumerate(body.data.materials) if m.name.startswith("eye")]
bm=bmesh.new(); bm.from_mesh(body.data)
fs=[f for f in bm.faces if f.material_index in ei]; vs={v for f in fs for v in f.verts}; bmesh.ops.delete(bm,geom=list(vs),context='VERTS'); bm.to_mesh(body.data); bm.free()
body.data.materials.pop(index=ei[0])
cut(body.data,CUTS+[0.91,1.0,0.16])
for v,g in zip(body.data.vertices,groups(body)):
    if g.startswith("upper_arm") and v.co.z>1.03: v.co.z-=0.03; v.co.y*=0.85      # keep arm caps under every sleeve
d=rekey(body)
body.data.shape_keys.key_blocks["male"].value=1.0
bpy.ops.wm.save_as_mainfile(filepath=OUT+"base_body.blend",compress=True)
meta(body_deltas=d,tris=tris(body),verts=[d0,len(body.data.vertices)],mats=[m.name for m in body.data.materials],secs=round(time.time()-t0,1))
