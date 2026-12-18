import time, os
t0=time.time()
arm=bpy.data.objects["Armature"]; root=bpy.data.objects["Root"]; body=bpy.data.objects["Body"]
G="/workspace/assets/generated/"
ITEMS=[("outfit","warrior"),("outfit","mage"),("outfit","ranger"),("weapon","warrior"),("weapon","mage"),("weapon","ranger")]
for s,its in (("top","crew_tee zip_jacket armored_vest"),("bottom","cargo_pants shorts_leggings utility_skirt"),("gloves","fingerless tactical tech_gauntlet"),
              ("feet","sneakers combat_boots mag_boots"),("belt","utility_belt holster_belt energy_cell_belt"),("necklace","dog_tags data_chip_pendant glowing_collar")):
    ITEMS+=[(s,i) for i in its.split()]
parts={}
for slot,item in ITEMS:
    nm=f"{slot}_{item}"
    fn=G+(f"part_{nm}_v2.blend" if nm=="outfit_warrior" else f"part_{nm}.blend")
    with bpy.data.libraries.load(fn) as (src,dst): dst.objects=[nm]
    o=dst.objects[0]; sc.collection.objects.link(o); o.parent=arm
    md=o.modifiers.get("Armature") or o.modifiers.new("Armature",'ARMATURE'); md.object=arm; parts[nm]=o
root.rotation_euler.z=0; bpy.context.view_layer.update()
kb=body.data.shape_keys.key_blocks
done=[]; skipped=[]; left=[]
jobs=[(sx,"body_base",None) for sx in "mf"]+[(sx,nm,o) for sx in "mf" for nm,o in parts.items()]
for sx,nm,o in jobs:
    p=f"raw_{sx}_{nm}_idle_s_00.png"
    if os.path.exists(G+p) and p not in globals().get("FORCE",()): skipped.append(p); continue
    if time.time()-t0>21: left.append(p); continue
    kb["male"].value=1.0 if sx=="m" else 0.0; kb["female"].value=1.0 if sx=="f" else 0.0
    for q in parts.values():
        if q.data.shape_keys: q.data.shape_keys.key_blocks["female"].value=1.0 if sx=="f" else 0.0
    for ob in sc.objects:
        if ob.type=='MESH':
            if o is None: ob.hide_render= ob is not body; ob.is_holdout=False
            else: ob.hide_render= ob not in (o,body); ob.is_holdout= ob is body
    sc.render.filepath="/output/"+p; bpy.ops.render.render(write_still=True); done.append(p)
print("META:"+json.dumps({"done":len(done),"skipped":skipped,"left":len(left),"holdout":"Body only","secs":round(time.time()-t0,1)}))
