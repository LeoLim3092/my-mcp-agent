# JOBS: list of (action, dirs)
arm=bpy.data.objects["Armature"]; root=bpy.data.objects["Root"]; body=bpy.data.objects["Body"]; jo=bpy.data.objects["body_joints"]; O=bpy.data.objects; NF=dict(idle=4,walk=8,attack=6,skill=4,hurt=2,dead=1)
VIEWV=("s","n"); AIM=dict(s=(-.15,-1),sw=(-.8,-.6),w=(-.55,-.85),nw=(-1,.12),n=(-.97,.22))
PV=Vector((0,.17,1.1)); BACKW=Matrix.Translation(PV+Vector((0,7/PXU,0)))@Matrix.Rotation(math.radians(-18),4,"X")@Matrix.Translation(-PV)   # W: back rifle 7 px right, tilted 18 deg
ORD={}; T=[]; left=[]; anch={}
def shot(show,hold,fn):
    for ob in sc.objects:
        if ob.type=='MESH': ob.hide_render= ob not in show and ob not in hold; ob.is_holdout= ob in hold
    sc.render.filepath=OUT+fn; t=time.time(); q(); T.append(time.time()-t)
def act(a,i):
    arm.animation_data.action=bpy.data.actions[a]; arm.animation_data.action_slot=bpy.data.actions[a].slots[0]; sc.frame_set(i+1)
def ap():
    v=arm.matrix_world@arm.pose.bones["head_anchor"].matrix@(arm.data.bones["head_anchor"].matrix_local.inverted()@Vector(ANCH)); return 64+v.x*PXU,116-(v.z*C40+v.y*S40)*PXU
for a,ds in JOBS:
    for d in ds:
        root.rotation_euler.z=math.radians(DIRS[d])
        for i in range(NF[a]):
            if time.time()-t0>24: left.append((a,d,i)); continue
            act(f"{a}_{d}" if a in("attack","skill") else a,i); deadyaw(d) if a=="dead" else None; SL=slide(a,d,[body,*[O[n] for n in (OUTFIT,"outfit_joints",HAT,WB,ORB) if n]])
            dO=Vector()
            if ORB and a!="dead" and d in ("nw","w"):   # orb clear of the hair (nw) and of the face (w); wx = world/screen x
                pb=arm.pose.bones["orb"]; o0=pb.matrix.translation.copy(); wx=root.rotation_euler.to_matrix().inverted()@Vector(({"nw":-.16,"w":.30}[d],0,0))
                arm.animation_data.action=None; pb.location.x+=wx.x; pb.location.z-=wx.y; bpy.context.view_layer.update(); dO=pb.matrix.translation-o0
            if SL: print("slide",a,d,SL)
            O[WB].matrix_basis=(Matrix.Rotation(math.radians(8-12*[1,.8,.1,-.6,-1,-.8,-.1,.6][i]),4,"Z") if a=="walk" else Matrix())@BACKW if d=="w" and a in("idle","walk","hurt") else Matrix()
            st=f"{a}_{d}_{i:02d}"; x,y=ap(); anch[st]=[round(x,2),round(y,2)]
            wn=WH if a in("attack","skill") else WB; fxo=[o for o in O if o.name in (f"fx_{a}_{d}_{i:02d}",)]; fs=fxo if a=="attack" and CLS=="warrior" else []; fxo=[] if fs else fxo
            if fs: shot(fs,[body,jo],f"raw_{SX}_fx_{CLS}_{st}.png")
            for o in fxo:
                o.matrix_basis=Matrix.Translation(dO) if "skillorb" in o.name else Matrix()
                if CLS=="mage" and a=="attack":
                    tp=Vector(o["tipv" if d in VIEWV else "tip"])
                    if "c" not in o: o.matrix_basis=Matrix.Translation(tp-Vector(o["tip"])); continue
                    # bolt: one fixed screen heading per view, 22 px out in 03, 44 px in 04, pulled back to stay 4 px inside the cell
                    ux,uy=AIM[d]; T_=Vector((ux,uy*S40,uy*C40)).normalized(); Wm=arm.matrix_world.copy(); R0=Wm.to_3x3(); q0=(R0@Vector((0,-.77,-.64))).normalized().rotation_difference(T_).to_matrix(); tw=Wm@tp
                    for px_ in range(44 if i==4 else 22,0,-1):
                        Mw=Matrix.Translation(tw+T_*(px_/PXU))@(q0@R0).to_4x4()@Matrix.Scale(.7 if d=="n" else 1,4)@Matrix.Translation(-Vector(o["c"])); P_=[Mw@v.co for v in o.data.vertices]; X_=[64+v.x*PXU for v in P_]; Y_=[116-(v.z*C40+v.y*S40)*PXU for v in P_]
                        if min(X_+Y_)>=4 and max(X_+Y_)<=123: break
                    o.matrix_basis=Wm.inverted()@Mw; print("bolt",st,px_,"tip",round(64+tw.x*PXU),round(116-(tw.z*C40+tw.y*S40)*PXU))
            if a in("attack","skill"): ORD[st]=order()
            shot([body,jo],[],f"raw_{SX}_body_base_{st}.png"); shot([O[OUTFIT],O["outfit_joints"]],[body,jo],f"raw_{SX}_{OUTFIT}_{st}.png"); shot([O[ORB]],[body,jo],f"raw_{SX}_{ORB}_{st}.png") if ORB else None; shot([O[wn]]+fxo,[body,jo],f"raw_{SX}_{wn}_{st}.png")
if HEADS:
    f=O[FACE]
    for pose,a in HP:
        for d in HD:
            root.rotation_euler.z=math.radians(DIRS[d]); act(a,0); deadyaw(d) if a=="dead" else None; slide(a,d,[body,*[O[n] for n in (OUTFIT,"outfit_joints",HAT,WB,ORB) if n]]); x,y=ap(); anch[f"{pose}_{d}"]=[round(x,2),round(y,2)]
            setk(f,profile=float(PROF[pose].get(d)=="w"),profile_sw=float(PROF[pose].get(d)=="sw"))
            fn_=FACE+("_closed" if pose=="lying" else "")
            for n,fn in [(fn_,fn_),(HAIR,HAIR+("_uh" if UH else ""))]+([(HAT,HAT)] if HAT else []): shot([O[n]]+([O["hair_extra"]] if n==HAIR and "hair_extra" in O else []),[body,jo],f"raw_{SX}_{fn}_{pose}_{d}.png")
for k in range(0,len(anch),25): meta(anchors=dict(list(anch.items())[k:k+25]))
if ORD: meta(order_behind_front=ORD)
meta(renders=len(T),mean=round(sum(T)/len(T),3),max=round(max(T),3),left=left,secs=round(time.time()-t0,1))
