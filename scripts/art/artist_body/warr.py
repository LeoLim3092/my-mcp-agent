arm=bpy.data.objects["Armature"]; BONES=set(b.name for b in arm.data.bones)
with bpy.data.libraries.load("/workspace/assets/generated/part_outfit_warrior.blend") as (src,dst): dst.objects=["outfit_warrior"]
o=dst.objects[0]; sc.collection.objects.link(o); o.parent=None
bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active=o
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
gi={g.index:g.name for g in o.vertex_groups}
o.shape_key_add(name="Basis"); kf=o.shape_key_add(name="female",from_mix=False)
for i,v in enumerate(o.data.vertices):
    bone=next(gi[g.group] for g in v.groups if gi[g.group] in BONES); kf.data[i].co=fem_default(bone,*v.co)
md=o.modifiers.get("Armature"); md.object=None; o["armature"]="Armature"
bpy.data.libraries.write("/output/part_outfit_warrior_v2.blend",{o,*[m for m in o.data.materials]},compress=True)
a=np.array([kf.data[i].co-v.co for i,v in enumerate(o.data.vertices)])
cam=sc.camera.data
print("META:"+json.dumps({"key_max_delta":d,"warrior_f_delta":float(np.abs(a).max()),"ortho":cam.ortho_scale,"shift":[cam.shift_x,cam.shift_y],"body_world_mtx_identity_rot":[round(c,3) for c in mw.to_euler()]+[round(c,3) for c in mw.to_scale()]}))
