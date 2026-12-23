import bpy,sys,numpy as np
a=sys.argv[sys.argv.index("--")+1:]; i=bpy.data.images.load(a[0]); w,h=i.size; p=np.flipud(np.array(i.pixels[:],dtype=np.float32).reshape(h,w,4))
out=[]; k=int(a[1])
for r in a[3:]:
    x,y,W,H=map(int,r.split(",")); out.append(p[y:y+H,x:x+W])
o=np.concatenate(out,0).repeat(k,0).repeat(k,1); o[...,3]=1; H,W,_=o.shape
j=bpy.data.images.new("o",W,H,alpha=True); j.pixels[:]=np.flipud(o).ravel(); j.filepath_raw=a[2]; j.file_format='PNG'; j.save()
