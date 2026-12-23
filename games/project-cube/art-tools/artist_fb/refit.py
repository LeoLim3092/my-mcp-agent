HG=G+"headgear_test/"; files={}
for f in sorted(glob.glob(G+"part_*.blend"))+sorted(glob.glob(HG+"part_*.blend")):
    n=os.path.basename(f)[5:-6]
    if n.startswith("face_") or n=="outfit_warrior_v2": continue
    files[n]=f
res={}; bad=[]
def fixup(o,n,slot):
    ks=o.data.shape_keys.key_blocks if o.data.shape_keys else []; gr=groups(o)
    if slot in("top","outfit"):                  # sleeve tops were level with the body arm caps: lift them clear
        for k in ks:
            for i,g in enumerate(gr):
                if g.startswith("upper_arm") and k.data[i].co.z>1.04 and abs(k.data[i].co.x)<0.34: k.data[i].co.z+=0.015
    if n in("hat_warrior_helmet","hat_ranger_hood"):   # glowing brow strip / visor up, so the eyes show under it
        dz,dy=(0.025,0.03) if "warrior" in n else (0.06,0.02)
        vs={v for p in o.data.polygons if any(t in o.data.materials[p.material_index].name.lower() for t in("glow","orange","lime")) for v in p.vertices}
        print(n,"strip verts",len(vs),[m.name for m in o.data.materials])
        for k in ks:
            zc=sum(k.data[i].co.z for i in vs)/len(vs)
            for i in vs: k.data[i].co.z=zc+dz+(k.data[i].co.z-zc)*(1 if "warrior" in n else 0.6); k.data[i].co.y+=dy
    if n=="hat_ranger_hood":                     # male scarf was narrower than the new vest neck
        b=ks["Basis"].data
        for i in {v for p in o.data.polygons if "sand_dk" in o.data.materials[p.material_index].name for v in p.vertices}: b[i].co.x*=1.42
    if n=="outfit_ranger":                       # vest top was coplanar with the suit top: black self-shadow
        for i in {v for p in o.data.polygons if "ranger_sand" in o.data.materials[p.material_index].name for v in p.vertices}:
            for k in ks:
                if k.data[i].co.z>1.10: k.data[i].co.z+=0.02
def wrig(sex,g,c):      # weapons stay rigid; only a chest strap follows the torso
    if HELD: g0=Vector((-0.285,0,0.62)); return Vector(c)+deform(sex,"hand.R",tuple(g0))-g0
    if c[1]<0.1: return deform(sex,"spine",c)
    return Vector((c[0],c[1],c[2]+DZ[sex]))
for n,f in files.items():
    o=load(f,n); o.name=o.data.name=n; bake(o); slot=n.split("_")[0]; HELD=n=="weapon_warrior"
    if not any(m.type=='ARMATURE' for m in o.modifiers): o.modifiers.new("Armature",'ARMATURE')
    if not o.vertex_groups: o.vertex_groups.new(name="head").add(range(len(o.data.vertices)),1,'REPLACE')
    v0=len(o.data.vertices); sp=prep(o); fixup(o,n,slot)
    if slot not in("hair","face","hat","earrings"): cut(o.data)
    try: d=rekey(o,rigid=wrig if slot=="weapon" else None,floor=.005)
    except AssertionError as e: bad.append(str(e)); continue
    if n in("outfit_ranger","outfit_mage","top_zip_jacket"):      # close the sleeve/torso gap on the male
        k=o.data.shape_keys.key_blocks; m=k["male"].data
        for i,g in enumerate(groups(o)):
            x,y,z=k["Basis"].data[i].co; s=1 if x>0 else -1; a=abs(x)
            if g in("spine","hips") and a>0.12 and 0.74<z<1.14: m[i].co.x+=s*0.035
            elif g.startswith(("upper_arm","lower_arm")) and a<0.225+(0.96-z)*0.2 and z>0.72: m[i].co.x-=s*0.025
    res[n]=[v0,len(o.data.vertices),tris(o),d["male"],d["female"],sp]; wr(o,f"part_{n}.blend"); bpy.data.objects.remove(o)
print(' '.join(f'{k}:{v[2]}t' for k,v in sorted(res.items())))
meta(n=len(res),bad=bad,secs=round(time.time()-t0,1))
