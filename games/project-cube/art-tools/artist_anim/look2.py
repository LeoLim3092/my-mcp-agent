import bpy,sys,numpy as np
a=sys.argv[sys.argv.index("--")+1:]; R=[]
def ld(f):
    i=bpy.data.images.load(f); w,h=i.size; p=np.flipud(np.array(i.pixels[:],dtype=np.float32).reshape(h,w,4)).copy(); m=p[...,3:]<.5; p[...,:3]=np.where(m,np.array([.55,.57,.6],np.float32),p[...,:3]); p[...,3]=1; return p
for f in a[1:]:
    p=ld(f); c=lambda r,k:p[r*128+10:r*128+128,k*128:k*128+128]
    R.append(np.concatenate([c(7,k) for k in range(8)],1))
o=np.concatenate(R,0).repeat(2,0).repeat(2,1); H,W,_=o.shape; j=bpy.data.images.new("o",W,H,alpha=True); j.pixels[:]=np.flipud(o).ravel(); j.filepath_raw=a[0]; j.file_format='PNG'; j.save()
