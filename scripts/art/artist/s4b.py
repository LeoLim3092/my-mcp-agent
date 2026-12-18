import time
from bpy_extras.object_utils import world_to_camera_view
t0=time.time()
sc=bpy.context.scene
arm=bpy.data.objects["Armature"]; root=bpy.data.objects["Root"]; body=bpy.data.objects["Body"]; cam=sc.camera
body.data.shape_keys.key_blocks["male"].value=1.0; body.data.shape_keys.key_blocks["female"].value=0.0
G="/workspace/assets/generated/"
parts={}
for slot,item in (("outfit","warrior"),("weapon","warrior")):
    nm=f"{slot}_{item}"
    with bpy.data.libraries.load(G+f"part_{nm}.blend") as (src,dst): dst.objects=[nm]
    o=dst.objects[0]; sc.collection.objects.link(o); o.parent=arm; o.modifiers["Armature"].object=arm; parts[nm]=o
DIRS={"s":0,"sw":-45,"w":-90,"nw":-135,"n":180}
layers=[("body_base",[body],[]),("outfit_warrior",[parts["outfit_warrior"]],[body]),
        ("weapon_warrior",[parts["weapon_warrior"]],[body,parts["outfit_warrior"]])]
anch={}
for dname,deg in DIRS.items():
    root.rotation_euler.z=math.radians(deg); bpy.context.view_layer.update()
    hp=arm.matrix_world@arm.pose.bones["head_anchor"].head
    v=world_to_camera_view(sc,cam,hp); anch[dname]=[round(v.x*128,2),round((1-v.y)*128,2)]
    for lname,show,hold in layers:
        for ob in sc.objects:
            if ob.type=='MESH': ob.hide_render=not(ob in show or ob in hold); ob.is_holdout=ob in hold
        sc.render.filepath=f"/output/raw_m_{lname}_idle_{dname}_00.png"; bpy.ops.render.render(write_still=True)
print("META:"+json.dumps({"head_anchor_px":anch,"renders":15,"secs":round(time.time()-t0,1)}))
