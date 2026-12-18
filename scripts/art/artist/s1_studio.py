import bpy, math, json, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
bpy.context.preferences.filepaths.save_version = 0
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=16
sc.cycles.use_denoising=False; sc.cycles.max_bounces=2; sc.cycles.filter_width=0.01
sc.render.threads_mode='FIXED'; sc.render.threads=1
sc.render.resolution_x=sc.render.resolution_y=128; sc.render.resolution_percentage=100
sc.render.film_transparent=True
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
PITCH=40
cd=bpy.data.cameras.new("SpriteCam"); cd.type='ORTHO'; cd.ortho_scale=1.64
cam=bpy.data.objects.new("SpriteCam",cd); sc.collection.objects.link(cam)
d,tz=10.0,0.8
cam.location=(0,-d*math.cos(math.radians(PITCH)),tz+d*math.sin(math.radians(PITCH)))
cam.rotation_euler=(math.radians(90-PITCH),0,0); sc.camera=cam
def to_px(co):
    bpy.context.view_layer.update()
    v=world_to_camera_view(sc,cam,Vector(co)); return v.x*128,(1-v.y)*128
# calibrate: scale first (shift is in frame units, so it must be set after scale)
h0=to_px((0,0,1.6))[1]-to_px((0,0,0))[1]
cd.ortho_scale*=abs(h0)/96.0
px,py=to_px((0,0,0)); cd.shift_x+=(px-64)/128; cd.shift_y+=(116-py)/128
px,py=to_px((0,0,0)); top=to_px((0,0,1.6))
sun=bpy.data.objects.new("Key",bpy.data.lights.new("Key",'SUN'))
sun.data.energy=3.0; sun.rotation_euler=(math.radians(50),0,math.radians(-35))
sc.collection.objects.link(sun)
piv=bpy.data.objects.new("Pivot",None); sc.collection.objects.link(piv)
sc.world=sc.world or bpy.data.worlds.new("World"); sc.world.use_nodes=True
bg=sc.world.node_tree.nodes["Background"]
bg.inputs[0].default_value=(0.35,0.37,0.45,1); bg.inputs[1].default_value=0.6
bpy.ops.wm.save_as_mainfile(filepath="/output/studio.blend",compress=True)
print("META:"+json.dumps({"ortho_scale":round(cd.ortho_scale,5),"shift_x":round(cd.shift_x,5),"shift_y":round(cd.shift_y,5),"origin_px":[round(px,2),round(py,2)],"top_px":[round(top[0],2),round(top[1],2)]}))
# palette 32x1
HEX="F6D3B3 E0A882 B97A5A 7E4A38 8A5A3A 6A4028 44281A 4A4552 2F2B36 1C1A22 E8C872 C49A48 8E6A2E C8D2E0 9AA6BA 6A7488 6E7480 4C525E 30343E A9B3BE 7C8794 F2F4F6 CDD3DA 9AA3AE B23A3A 862A30 561C24 FF7A00 00E5FF 8CFF00 2A1C20 1A2030".split()
assert len(HEX)==32
pal=np.array([[int(h[i:i+2],16)/255 for i in (0,2,4)]+[1.0] for h in HEX],dtype=np.float32)
img=bpy.data.images.new("pal",32,1,alpha=True); img.pixels[:]=pal.ravel()
img.filepath_raw="/output/palette_master.png"; img.file_format='PNG'; img.save()
# tone test (not saved): flat low-poly sphere, gunmetal base
def lin(c): return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=0.4,location=(0,0,0.8)); bpy.ops.object.shade_flat()
s=bpy.context.object
base=[lin(x) for x in pal[17,:3]]
def mk(sizes,E):
    m=bpy.data.materials.new("t"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new("ShaderNodeOutputMaterial"); add=None
    toons=[]
    for sz in sizes:
        t=nt.nodes.new("ShaderNodeBsdfToon"); t.component='DIFFUSE'
        t.inputs["Color"].default_value=(*base,1); t.inputs["Size"].default_value=sz; t.inputs["Smooth"].default_value=0; toons.append(t)
    if len(toons)==1: nt.links.new(toons[0].outputs[0],out.inputs[0])
    else:
        mx=nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value=0.5
        nt.links.new(toons[0].outputs[0],mx.inputs[1]); nt.links.new(toons[1].outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
    sun.data.energy=E; return m
for tag,sizes,E in [("a",[0.6],3.0),("b",[0.6],1.2),("c",[0.25,0.6],1.5),("d",[0.35,0.7],1.2)]:
    s.data.materials.clear(); s.data.materials.append(mk(sizes,E))
    sc.render.filepath=f"/output/tonetest_{tag}.png"; bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(f"/output/tonetest_{tag}.png"); a=np.array(im.pixels[:]).reshape(-1,4)
    op=a[a[:,3]>0.5][:,:3]; u,c=np.unique(np.round(op*255).astype(int),axis=0,return_counts=True)
    top=np.argsort(-c)[:6]
    print("TONE",tag,"alphas",sorted(set(np.round(a[:,3]*255).astype(int).tolist()))[:8],[(tuple(u[i]),int(c[i])) for i in top])
