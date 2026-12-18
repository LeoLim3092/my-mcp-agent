arm=bpy.data.objects["Armature"]; root=bpy.data.objects["Root"]; body=bpy.data.objects["Body"]
T=G+"headgear_test/"
def q():
    sys.stdout.flush(); s,n=os.dup(1),os.open(os.devnull,os.O_WRONLY); os.dup2(n,1)
    try: bpy.ops.render.render(write_still=True)
    finally: os.dup2(s,1); os.close(n); os.close(s)
face="face_calm" if SEX=="m" else "face_bright"
L=[(T+"part_outfit_warrior.blend","outfit_warrior","idle"),(T+"part_outfit_ranger.blend","outfit_ranger","idle"),
   (T+"part_hat_warrior_helmet.blend","hat_warrior_helmet","upright"),(T+"part_hat_ranger_hood.blend","hat_ranger_hood","upright"),
   (G+f"part_{face}.blend",face,"upright")]+[(G+f"part_hair_{h}.blend","hair_"+h,"uh") for h in HAIR]
P={}
for f,nm,k in L:
    with bpy.data.libraries.load(f) as (s,d): d.objects=[nm]
    o=d.objects[0]; sc.collection.objects.link(o); o.parent=arm
    for m in o.modifiers:
        if m.type=='ARMATURE': m.object=arm
    P[nm]=(o,k)
def setk(o,n,v):
    ks=o.data.shape_keys
    if ks and n in ks.key_blocks: ks.key_blocks[n].value=v
f=1.0 if SEX=="f" else 0.0
for o in [body]+[p[0] for p in P.values()]: setk(o,"female",f); setk(o,"under_hat",1.0)
setk(body,"male",1-f)
left=[]; n=0
for d in DSEL:
    root.rotation_euler.z=math.radians(DIRS[d])
    for nm,(o,k) in [("body_base",(None,"idle"))]+list(P.items()):
        if time.time()-t0>24: left.append((d,nm)); continue
        for ob in sc.objects:
            if ob.type=='MESH': ob.hide_render= ob is not body and ob is not o; ob.is_holdout= ob is body and o is not None
        stem=f"{nm}_uh_upright_{d}" if k=="uh" else (f"{nm}_upright_{d}" if k=="upright" else f"{nm}_idle_{d}_00")
        sc.render.filepath=OUT+f"raw_{SEX}_{stem}.png"; q(); n+=1
print("META:"+json.dumps({"n":n,"left":left,"secs":round(time.time()-t0,1)}),flush=True)
