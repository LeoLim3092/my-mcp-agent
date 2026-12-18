import bpy, json, math, os, sys, time, numpy as np
t0=time.time(); sc=bpy.context.scene; bpy.context.preferences.filepaths.save_version=0
G="/workspace/assets/generated/"; OUT="/output/headgear_test/"; os.makedirs(OUT,exist_ok=True)
DIRS={"s":0,"sw":-45,"w":-90,"nw":-135,"n":180}
HAIR="buzz_cut crew_cut undercut mohawk spiky slick_back side_part messy_medium man_bun dreadlocks pixie bob long_straight high_ponytail side_ponytail twin_tails braid wavy_long space_buns half_shaved".split()
arm=bpy.data.objects["Armature"]
def load(fn,nm):
    with bpy.data.libraries.load(G+fn) as (s,d): d.objects=[nm]
    o=d.objects[0]; sc.collection.objects.link(o); o.parent=None; return o
meta={}
for cls,fn,hat in (("warrior","part_outfit_warrior_v2.blend","warrior_helmet"),("ranger","part_outfit_ranger.blend","ranger_hood")):
    o=load(fn,f"outfit_{cls}"); n0=len(o.data.vertices)
    hi=o.vertex_groups["head"].index
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    o.active_shape_key_index=0
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='VERT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    for v in o.data.vertices: v.select=any(g.group==hi and g.weight>0 for g in v.groups)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    h=[x for x in bpy.context.selected_objects if x is not o][0]
    h.name=h.data.name=f"hat_{hat}"; o.name=o.data.name=f"outfit_{cls}"
    for ob,f in ((o,f"part_outfit_{cls}.blend"),(h,f"part_hat_{hat}.blend")):
        for m in ob.modifiers:
            if m.type=='ARMATURE': m.object=None
        bpy.data.libraries.write(OUT+f,{ob,*[m for m in ob.data.materials if m]},compress=True)
        kb=ob.data.shape_keys.key_blocks; n=len(ob.data.vertices); a=np.empty(n*3); b=np.empty(n*3)
        kb[0].data.foreach_get("co",a); kb["female"].data.foreach_get("co",b)
        meta[f]={"verts":n,"of":n0,"female_delta":round(float(np.abs(a-b).max()),3),"z":[round(float(a[2::3].min()),2),round(float(a[2::3].max()),2)]}
print("META:"+json.dumps(meta),flush=True)
# bbox probe of head parts, to see which need re-placing
for f,nm in (("part_face_calm.blend","face_calm"),("part_hair_spiky.blend","hair_spiky")):
    x=load(f,nm); bpy.context.view_layer.update(); c=np.array([(x.matrix_world@v.co)[:] for v in x.data.vertices]); print("META:"+json.dumps({nm:[c.min(0).round(2).tolist(),c.max(0).round(2).tolist()],"rig":[x.get("rig_parent"),x.get("rig_bone")]}),flush=True)
hb=arm.data.bones["head"]; print("META:"+json.dumps({"head_bone":[list(hb.head_local),list(hb.tail_local)],"arm_mw":[list(r) for r in arm.matrix_world]}))
