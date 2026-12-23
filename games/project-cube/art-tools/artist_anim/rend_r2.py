# JOBS: list of (action, dirs)
arm=bpy.data.objects["Armature"]; root=bpy.data.objects["Root"]; body=bpy.data.objects["Body"]; jo=bpy.data.objects["body_joints"]; O=bpy.data.objects; NF=dict(idle=4,walk=8,attack=6,skill=4,hurt=2,dead=1)
ORD={}; T=[]; left=[]; anch={}
def shot(show,hold,fn):
    for ob in sc.objects:
        if ob.type=='MESH': ob.hide_render= ob not in show and ob not in hold; ob.is_holdout= ob in hold
    sc.render.filepath=OUT+fn; t=time.time(); q(); T.append(time.time()-t)
def act(a,i):
    arm.animation_data.action=bpy.data.actions[a]; arm.animation_data.action_slot=bpy.data.actions[a].slots[0]; sc.frame_set(i+1)
def ap():
    v=arm.matrix_world@arm.pose.bones["head_anchor"].matrix@(arm.data.bones["head_anchor"].matrix_local.inverted()@Vector((0,0,1.36+4/(C40*PXU)))); return 64+v.x*PXU,116-(v.z*C40+v.y*S40)*PXU
for a,ds in JOBS:
    for d in ds:
        root.rotation_euler.z=math.radians(DIRS[d])
        for i in range(NF[a]):
            if time.time()-t0>24: left.append((a,d,i)); continue
            act(a,i); SL=slide(a,d,[body,O["outfit_warrior"],O["outfit_joints"],O["hat_warrior_helmet"],O["weapon_warrior_back"]])
            if SL: print("slide",a,d,SL)
            st=f"{a}_{d}_{i:02d}"; x,y=ap(); anch[st]=[round(x,2),round(y,2)]
            wn="weapon_warrior" if a in("attack","skill") else "weapon_warrior_back"; fxo=[o for o in O if o.name==f"fx_{a}_{i:02d}"]; fs=fxo if a=="attack" else []; fxo=[] if fs else fxo
            if fs: shot(fs,[body,jo],f"raw_m_fx_warrior_{st}.png")
            if a in("attack","skill"): ORD[st]=order()
            shot([body,jo],[],f"raw_m_body_base_{st}.png"); shot([O["outfit_warrior"],O["outfit_joints"]],[body,jo],f"raw_m_outfit_warrior_{st}.png"); shot([O[wn]]+fxo,[body,jo],f"raw_m_{wn}_{st}.png")
if HEADS:
    f=O["face_determined"]
    for pose,a in (("upright","idle"),("hurt","hurt"),("lying","dead")):
        for d in DN:
            root.rotation_euler.z=math.radians(DIRS[d]); act(a,0); slide(a,d,[body,O["outfit_warrior"],O["outfit_joints"],O["hat_warrior_helmet"],O["weapon_warrior_back"]]); x,y=ap(); anch[f"{pose}_{d}"]=[round(x,2),round(y,2)]
            setk(f,profile=float(PROF[pose].get(d)=="w"),profile_sw=float(PROF[pose].get(d)=="sw"))
            fn_="face_determined"+("_closed" if pose=="lying" else "")
            for n,fn in ((fn_,fn_),("hair_messy_medium","hair_messy_medium_uh"),("hat_warrior_helmet","hat_warrior_helmet")): shot([O[n]],[body,jo],f"raw_m_{fn}_{pose}_{d}.png")
for k in range(0,len(anch),25): meta(anchors=dict(list(anch.items())[k:k+25]))
if ORD: meta(order_behind_front=ORD)
meta(renders=len(T),mean=round(sum(T)/len(T),3),max=round(max(T),3),left=left,secs=round(time.time()-t0,1))
