from bpy_extras.object_utils import world_to_camera_view as w2c
arm=bpy.data.objects["Armature"]; cam=sc.camera; body=bpy.data.objects["Body"]; r={}
P=lambda c:(lambda v:[round(v.x*128,2),round((1-v.y)*128,2)])(w2c(sc,cam,Vector(c)))
h=arm.matrix_world@arm.data.bones["head_anchor"].head_local
for s in "mf": r[s]=P(h+Vector((0,0,HZ[s])))
k={n:round(float(np.linalg.norm(getk(body,n)-getk(body,"Basis"),axis=1).max()),4) for n in("male","female")}
meta(anchor=r,bone_anchor=P(h),ground=P((0,0,0)),dz=HZ,saved_key_delta=k)
