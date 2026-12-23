arm=bpy.data.objects["Armature"]; root=bpy.data.objects["Root"]; body=bpy.data.objects["Body"]
P={"body_base":(None,None)}
for nm,uh in LIST:
    key=nm+("_uh" if uh else ""); o=load(FB+f"part_{nm}.blend",nm); o.parent=arm
    for m in o.modifiers:
        if m.type=='ARMATURE': m.object=arm
    P[key]=(o,uh)
HEADS=("hat","fac","hai","ear"); left=[]; n=0
if "body_base" not in GOBODY: P.pop("body_base")
MASK={}
for sex in SEXES:
    for o in [body]+[p[0] for p in P.values() if p[0]]: setk(o,male=float(sex=="m"),female=float(sex=="f"),under_hat=0.0)
    for k,(o,uh) in P.items():
        if uh: setk(o,under_hat=1.0)
    for d in DSEL:
        root.rotation_euler.z=math.radians(DIRS[d])
        for nm,(o,uh) in P.items():
            it=nm.split("_",1)[1]
            if nm.startswith("face_") and (it in FM)!=(sex=="m"): continue
            if time.time()-t0>25: left.append((sex,d,nm)); continue
            if nm[:4]=="face": setk(o,profile=float(d=="w"),profile_sw=float(d=="sw"))
            for ob in sc.objects:
                if ob.type=='MESH': ob.hide_render= ob is not body and ob is not o; ob.is_holdout= ob is body and o is not None
            st=f"{nm}_upright_{d}" if nm[:3] in HEADS else f"{nm}_idle_{d}_00"
            sc.render.filepath=OUT+f"raw_{sex}_{st}.png"; q(); n+=1
meta(rendered=n,left=left,secs=round(time.time()-t0,1))
