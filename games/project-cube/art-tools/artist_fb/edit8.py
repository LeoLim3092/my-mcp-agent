s=open('fb.py').read()
s=s.replace('CUTS=[','HZ={"m":4/(C40*PXU),"f":DZ["f"]}               # head parts: male head 2 px clear of the chest\nCUTS=[',1)
s=s.replace('return Vector((x,y,z+DZ[sex]))','return Vector((x,y,z+HZ[sex]))')
s=s.replace('    return Vector((x+s*min(a,0.17)*(k-1), y*ky, z+zs(sex,z)))','    up=(HZ[sex]-DZ[sex])*ss((z-1.10)/0.05) if a<0.10 and g!="scarf" else 0      # neck follows the head\n    return Vector((x+s*min(a,0.17)*(k-1), y*ky, z+zs(sex,z)+up))')
open('fb.py','w').write(s)
s=open('faces.py').read()
a=s.index('def hit('); b=s.index('def make_face(')
s=s[:a]+'''def hit(px,py,off,deg=0):
    """pixel corner in the view with the root turned by deg -> point on the head mesh, lifted toward the camera"""
    R=Matrix.Rotation(math.radians(-deg),3,"Z"); x=(px-64)/PXU; u=(116-py)/PXU; d=Vector((0,C40,-S40)); p=R@(Vector((x,u*S40,u*C40))-d*5); d=R@d
    h=BVH.ray_cast(p,d)[0]
    return h-d*off if h and h.z>1.14 else None
CEN=Vector((0,0,1.36))
VIEWS=[(None,0,COL0,ROW0),("profile_sw",-45,51,48),("profile",-90,51,44)]
def make_face(name,maps):
    """three plate sets (S, SW, W). Unused sets are folded into the head centre; a key swaps the set."""
    bm=bmesh.new(); mats=[]; own=[]; off=0
    for vi,((kn,deg,c0,r0),rs) in enumerate(zip(VIEWS,maps)):
        vc={}
        for r,line in enumerate(rs):
            for c,ch in enumerate(line):
                if ch==".": continue
                i=KEY[ch]
                if i not in mats: mats.append(i)
                vs=[]
                for k in ((c,r+1),(c+1,r+1),(c+1,r),(c,r)):
                    if k not in vc:
                        h=hit(c0+k[0],r0+k[1],0.012,deg); vc[k]=bm.verts.new(h) if h else None
                        if h: own.append((vi,h.copy()))
                    vs.append(vc[k])
                if None in vs: off+=1; continue
                bm.faces.new(vs).material_index=mats.index(i)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for i in mats: me.materials.append(flat(i))
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    for v,(vi,h) in zip(me.vertices,own): v.co=h if vi==0 else CEN
    o.vertex_groups.new(name="head").add(range(len(me.vertices)),1,'REPLACE'); o.modifiers.new("Armature",'ARMATURE')
    d=rekey(o,floor=.015)
    for vi,(kn,*_) in enumerate(VIEWS):
        if kn:
            k=o.shape_key_add(name=kn,from_mix=False); k.value=0
            for kv,(w,h) in zip(k.data,own): kv.co=h if w==vi else CEN
    if off: print("off head",name,off)
    return o
'''
open('faces.py','w').write(s)
open('mkfaces.py','w').write('''for sex,fs in FACES.items():
    for it,rows in fs.items(): o=make_face("face_"+it,(rows,SW[it],wmap(it))); wr(o,f"part_face_{it}.blend")
meta(faces="ok")
''')
t=open('render.py').read().replace('profile=float(d=="w"))','profile=float(d=="w"),profile_sw=float(d=="sw"))'); open('render.py','w').write(t)
t=open('refit.py').read()
t=t.replace('n in("outfit_warrior_v2","weapon_warrior")','n=="outfit_warrior_v2"')
t=t.replace('    if c[1]<0.1: return','    if HELD: g0=Vector((-0.285,0,0.62)); return Vector(c)+deform(sex,"hand.R",tuple(g0))-g0\n    if c[1]<0.1: return',1)
t=t.replace("slot=n.split(\"_\")[0]\n","slot=n.split(\"_\")[0]; HELD=n==\"weapon_warrior\"\n",1)
t=t.replace('    res[n]=','''    if n in("outfit_ranger","outfit_mage","top_zip_jacket"):      # close the sleeve/torso gap on the male
        k=o.data.shape_keys.key_blocks; m=k["male"].data
        for i,g in enumerate(groups(o)):
            x,y,z=k["Basis"].data[i].co; s=1 if x>0 else -1; a=abs(x)
            if g in("spine","hips") and a>0.12 and 0.74<z<1.14: m[i].co.x+=s*0.035
            elif g.startswith(("upper_arm","lower_arm")) and a<0.225+(0.96-z)*0.2 and z>0.72: m[i].co.x-=s*0.025
    res[n]=''',1)
open('refit.py','w').write(t)
s=open('anchor.py').read().replace('DZ[s]','HZ[s]').replace('dz=DZ','dz=HZ'); open('anchor.py','w').write(s)
s=open('sh_fit.py').read()
s=s.replace('suit=bodyvis&(raw[...,0]<0.4)','suit=bodyvis&(raw[...,0]<0.4)\n            for x in (["hat_"+hat] if hat else [])+["hair_"+h]+([w] if w else []): suit&=~(get(sex,x,d)[...,3]>.5)')
s=s.replace('            y=r*(CH+14)+13;','            rw=np.where((s[...,3]>.5).any(1))[0]; HT.setdefault(sex+" "+nm,[]).append(int(rw[-1]-rw[0]+1)) if d=="s" else 0\n            y=r*(CH+14)+13;').replace('poke={}','poke={}; HT={}').replace('print("suit','print("heights S",json.dumps(HT)); print("suit')
s+='''
cv=np.tile(BG,(276,512,1))
for i,sex in enumerate("mf"):
    for j,d in enumerate(("s","sw")):
        s=np.zeros((128,128,4),np.float32)
        for x in ("body_base","outfit_warrior","face_"+SETS[sex][0][3],"hair_"+SETS[sex][0][4],"hat_warrior_helmet","weapon_warrior"): over(s,get(sex,x,d))
        X=i*256+j*128; text(cv,f"{sex} {d}",X+4,1); over(cv[12:140,X:X+128],s)
        s=np.zeros((128,128,4),np.float32)
        for x in ("body_base","weapon_warrior"): over(s,get(sex,x,d))
        over(cv[146:274,X:X+128],s)
save_rgba(cv,OUT+"sword_hand_check.png"); print("after sword",BAD)
'''
open('sh_fit.py','w').write(s)
s=open('pix.py').read().replace('PF={"body_base"','PF={"weapon_warrior":["gun","steel","red","orange"],"body_base"'); open('pix.py','w').write(s)
s=open('sh_faces.py').read()
s+='''
def thin(a):
    A=a[...,3]>.5; c=np.where(A,(a[...,:3]*255).round()@np.array([65536,256,1]),-1); q_=(c[1:,1:]==c[:-1,:-1])&(c[1:,:-1]==c[:-1,1:])&(c[1:,1:]==c[1:,:-1])&(c[1:,1:]>=0); ok=np.zeros_like(A)
    ok[1:,1:]|=q_; ok[:-1,:-1]|=q_; ok[1:,:-1]|=q_; ok[:-1,1:]|=q_; return f"{int((A&~ok).sum())}/{int(A.sum())}"
for sex,fl in (("m",FM),("f",FF)):
    print(sex,{it:[thin(get(sex,"face_"+it,d)) for d in ("s","sw","w")] for it in fl})
    for d in("sw","w"):
        L={it:get(sex,"face_"+it,d) for it in fl}; print(d,"min pair",min((int((np.abs(L[a]-L[b]).sum(-1)>.01).sum()),a,b) for i,a in enumerate(fl) for b in fl[i+1:]))
'''
open('sh_faces.py','w').write(s)
t=open('l_m.py').read().replace('need("m")]','need("m")+["weapon_warrior"]]'); open('l_m.py','w').write(t)
t=open('l_f.py').read().replace('need("f")]','need("f")+["weapon_warrior"]]'); open('l_f.py','w').write(t)
