# load studio.blend: finalize light, build base body + armature
sun=bpy.data.objects["Key"]; sun.data.energy=2.0
sc.world.node_tree.nodes["Background"].inputs[1].default_value=1.15
save("/output/studio.blend")
root=bpy.data.objects.new("Root",None); sc.collection.objects.link(root)
ad=bpy.data.armatures.new("Armature"); arm=bpy.data.objects.new("Armature",ad); sc.collection.objects.link(arm); arm.parent=root
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
def B(n,h,t,p=None):
    b=ad.edit_bones.new(n); b.head=h; b.tail=t
    if p: b.parent=ad.edit_bones[p]; b.use_connect=False
B("hips",(0,0,0.62),(0,0,0.8)); B("spine",(0,0,0.8),(0,0,1.12),"hips"); B("head",(0,0,1.12),(0,0,1.6),"spine")
B("head_anchor",(0,0,1.36),(0,0,1.46),"head")
for s,x in (("L",1),("R",-1)):
    B("upper_arm."+s,(0.2*x,0,1.06),(0.25*x,0,0.86),"spine"); B("lower_arm."+s,(0.25*x,0,0.86),(0.28*x,0,0.68),"upper_arm."+s)
    B("hand."+s,(0.28*x,0,0.68),(0.29*x,0,0.56),"lower_arm."+s)
    B("upper_leg."+s,(0.09*x,0,0.62),(0.09*x,0,0.36),"hips"); B("lower_leg."+s,(0.09*x,0,0.36),(0.09*x,0,0.1),"upper_leg."+s)
    B("foot."+s,(0.09*x,0,0.1),(0.09*x,-0.14,0.03),"lower_leg."+s)
B("weapon",(-0.29,0,0.6),(-0.29,0,0.75),"hand.R")
bpy.ops.object.mode_set(mode='OBJECT')
skin=toon("skin1",1); suit=toon("suit",8); eye=toon("eye",9)
P=[prim("sphere",(0,0,1.36),(0.42,0.4,0.44),skin,"head",seg=12,rings=8),
   prim("cube",(0.075,-0.19,1.33),(0.04,0.04,0.06),eye,"head"),prim("cube",(-0.075,-0.19,1.33),(0.04,0.04,0.06),eye,"head"),
   prim("cyl",(0,0,1.13),(0.12,0.12,0.06),skin,"spine"),
   prim("cube",(0,0,0.96),(0.32,0.2,0.32),suit,"spine",bevel=0.03),
   prim("cube",(0,0,0.72),(0.28,0.19,0.18),suit,"hips",bevel=0.03)]
for s,x in (("L",1),("R",-1)):
    P+= [prim("cyl",(0.225*x,0,0.96),(0.1,0.1,0.22),suit,"upper_arm."+s,rot=(0,-14*x,0)),
         prim("cyl",(0.265*x,0,0.77),(0.09,0.09,0.2),suit,"lower_arm."+s,rot=(0,-9*x,0)),
         prim("sphere",(0.285*x,0,0.62),(0.13,0.12,0.13),skin,"hand."+s,seg=8,rings=5),
         prim("cyl",(0.09*x,0,0.5),(0.14,0.14,0.28),suit,"upper_leg."+s),
         prim("cyl",(0.09*x,0,0.23),(0.12,0.12,0.28),suit,"lower_leg."+s),
         prim("cube",(0.09*x,-0.04,0.05),(0.13,0.24,0.1),suit,"foot."+s,bevel=0.02)]
body=join(P,"Body"); rig(body,arm)
body.shape_key_add(name="Basis"); km=body.shape_key_add(name="male",from_mix=False); kf=body.shape_key_add(name="female",from_mix=False)
for i,v in enumerate(body.data.vertices):
    x,y,z=v.co
    if 0.84<z<1.12 and abs(x)<0.18: km.data[i].co.x=x*1.12; kf.data[i].co.x=x*0.88       # chest/shoulder width
    elif 0.55<z<=1.12 and abs(x)>=0.18: km.data[i].co.x=x+0.025*np.sign(x); kf.data[i].co.x=x-0.025*np.sign(x)  # arms follow
    if 0.78<z<=0.86: kf.data[i].co.x=x*0.9                                                # waist
    if 0.45<z<=0.78 and abs(x)<0.2: kf.data[i].co.x=x*1.13                                 # hips
km.value=1.0
save("/output/base_body.blend")
top=max((body.matrix_world@v.co).z for v in body.data.vertices)
print("META:"+json.dumps({"tris_body":tris(body),"height":round(top,3),"head_ratio":round((top-1.14)/top,3),"bones":len(ad.bones),"shape_keys":[k.name for k in body.data.shape_keys.key_blocks]}))
