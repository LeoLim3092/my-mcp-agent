from bpy_extras.object_utils import world_to_camera_view
def fixcam(scale):
    s=bpy.context.scene; cam=s.camera; cam.data.ortho_scale=scale; cam.data.shift_x=0; cam.data.shift_y=0
    bpy.context.view_layer.update()
    for _ in range(2):
        v=world_to_camera_view(s,cam,Vector((0,0,0))); px,py=v.x*128,(1-v.y)*128
        cam.data.shift_x+=(px-64)/128; cam.data.shift_y+=(116-py)/128; bpy.context.view_layer.update()
    v=world_to_camera_view(s,cam,Vector((0,0,0)))
    return {"ortho_scale":scale,"shift_x":round(cam.data.shift_x,5),"shift_y":round(cam.data.shift_y,5),"origin_px":[round(v.x*128,2),round((1-v.y)*128,2)]}
SCALE=1.92
m1=fixcam(SCALE); save("/output/studio.blend")
bpy.ops.wm.open_mainfile(filepath="/workspace/assets/generated/base_body.blend")
bpy.context.preferences.filepaths.save_version=0
m2=fixcam(SCALE); save("/output/base_body.blend"); sc=bpy.context.scene
print("META:"+json.dumps({"studio":m1,"base_body":m2}))
