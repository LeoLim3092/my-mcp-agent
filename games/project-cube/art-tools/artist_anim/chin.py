b=bpy.data.objects["Body"]; gr=groups(b); M=getk(b,"male").copy(); B=getk(b,"Basis"); F0=getk(b,"female").copy()
def rot(p,a): c,s_=math.cos(a),math.sin(a); return p[0]*c-p[1]*s_,p[0]*s_+p[1]*c
for i,g in enumerate(gr):
    if g=="head":
        z=M[i][2]; M[i]=warp(M[i])
        if 1.22<z<1.25: a=math.atan2(M[i][1],M[i][0]); M[i][0],M[i][1]=rot((0.15*math.cos(a),0.145*math.sin(a)),math.radians(15))
    elif g=="spine" and M[i][2]>1.135 and abs(M[i][0])<0.08 and abs(M[i][1])<0.08:
        a=math.atan2(M[i][1],M[i][0]); a=round(a/(math.pi/4))*math.pi/4+math.pi/8; r=0.112 if M[i][2]>1.2 else 0.07; M[i][0],M[i][1]=r*math.cos(a),r*math.sin(a)
b.data.shape_keys.key_blocks["male"].data.foreach_set("co",M.ravel())
assert np.abs(getk(b,"female")-F0).max()==0
setk(b,male=1.0,female=0.0)
bpy.ops.wm.save_as_mainfile(filepath=OUT+"base_body.blend",compress=True)
arm=bpy.data.objects["Armature"]; FACES_=[]
for n in "determined calm scarred grinning visor_eye".split():
    o=load(FB+f"part_face_{n}.blend","face_"+n); warp_face(o); wr(o,f"part_face_{n}.blend"); FACES_.append(o)
meta(saved=1,secs=round(time.time()-t0,1))
root=bpy.data.objects["Root"]
for o in FACES_:
    o.parent=arm
    for m in o.modifiers:
        if m.type=='ARMATURE': m.object=arm
    setk(o,male=1.0)
for d in DN:
    root.rotation_euler.z=math.radians(DIRS[d])
    for f in [None]+FACES_:
        if f: setk(f,profile=float(d=="w"),profile_sw=float(d=="sw"))
        for ob in sc.objects:
            if ob.type=='MESH': ob.hide_render=ob is not b and ob is not f; ob.is_holdout=ob is b and f is not None
        sc.render.filepath=OUT+(f"raw_m_{f.name}_upright_{d}.png" if f else f"raw_m_body_base_idle_{d}_00.png"); q()
meta(secs=round(time.time()-t0,1))
