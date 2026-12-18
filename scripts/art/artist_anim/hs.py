import bpy,sys,numpy as np
a=sys.argv[sys.argv.index("--")+1:]
def L(p):
    i=bpy.data.images.load(p); w,h=i.size; return np.array(i.pixels[:],dtype=np.float32).reshape(h,w,4)
x=L(a[0]); y=L(a[1]); H=max(x.shape[0],y.shape[0]); o=np.zeros((H,x.shape[1]+y.shape[1],4),np.float32); o[H-x.shape[0]:,:x.shape[1]]=x; o[H-y.shape[0]:,x.shape[1]:]=y; o[...,3]=1
j=bpy.data.images.new("o",o.shape[1],H,alpha=True); j.pixels[:]=o.ravel(); j.filepath_raw=a[2]; j.file_format='PNG'; j.save()
