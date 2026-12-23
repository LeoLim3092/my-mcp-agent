body=bpy.data.objects["Body"]; me=body.data; kb=me.shape_keys.key_blocks; n=len(me.vertices)
mw=body.matrix_world; mi=mw.inverted()
basis=np.zeros(n*3,np.float32); kb["Basis"].data.foreach_get("co",basis); basis=basis.reshape(n,3)
fem=basis.copy()
for i in range(n):
    w=mw@Vector(basis[i]); x,y,z=w; nx=x
    if 0.84<z<1.12 and abs(x)<0.18: nx=x*0.88
    elif 0.55<z<=1.12 and abs(x)>=0.18: nx=x-0.025*np.sign(x)
    if 0.78<z<=0.86: nx=x*0.9
    if 0.45<z<=0.78 and abs(x)<0.2: nx=x*1.13
    fem[i]=mi@Vector((nx,y,z))
kb["female"].data.foreach_set("co",fem.ravel()); me.update()
d={}
for k in kb:
    a=np.zeros(n*3,np.float32); k.data.foreach_get("co",a); d[k.name]=float(np.abs(a.reshape(n,3)-basis).max())
kb["male"].value=1.0; kb["female"].value=0.0
save("/output/base_body_v2.blend")
# warrior outfit female key, saved as a new v2 part file (style-test file untouched)
