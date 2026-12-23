# viewing helper: stack each layer on a body sprite, crop, upscale, tile into one sheet
import bpy, sys, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; out=a[0]; scale=int(a[1]); crop=[int(v) for v in a[2].split(",")]; bodyp=a[3]; layers=a[4:]
def load(p):
    i=bpy.data.images.load(p); w,h=i.size; return np.flipud(np.array(i.pixels[:],np.float32).reshape(h,w,4))
B=np.zeros((128,128,4),np.float32) if bodyp.endswith("none") else load(bodyp); y0,y1,x0,x1=crop; cells=[]
for p in layers:
    st=B.copy()
    for q in p.split("+"):
        L=load(q); m=L[...,3]>0.5; st[m]=L[m]
    c=st[y0:y1,x0:x1]; chk=0.75+0.1*((np.indices(c.shape[:2]).sum(0))%2)[...,None]
    rgb=c[...,:3]*c[...,3:]+chk*(1-c[...,3:]); cells.append(np.pad(rgb,((1,1),(1,1),(0,0)),constant_values=1))
n=len(cells); cols=min(n,6); rows=(n+cols-1)//cols; h,w,_=cells[0].shape
S=np.ones((rows*h,cols*w,3),np.float32)
for i,c in enumerate(cells): S[(i//cols)*h:(i//cols+1)*h,(i%cols)*w:(i%cols+1)*w]=c
S=S.repeat(scale,0).repeat(scale,1); H,W,_=S.shape
o=bpy.data.images.new("o",W,H); o.pixels[:]=np.concatenate([np.flipud(S),np.ones((H,W,1),np.float32)],-1).ravel()
o.filepath_raw=out; o.file_format='PNG'; o.save(); print("wrote",out)
