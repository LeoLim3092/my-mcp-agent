# crop.py -- out.png scale [file x y w h]... : crops side by side (files on disk, outside the studio)
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index("--")+1:]; out,s=a[0],int(a[1]); cs=[]
for k in range(2,len(a),5):
    i=bpy.data.images.load(a[k]); w,h=i.size; p=np.empty(w*h*4,np.float32); i.pixels.foreach_get(p); p=np.flipud(p.reshape(h,w,4)); x,y,cw,ch=map(int,a[k+1:k+5]); c=p[y:y+ch,x:x+cw]; al=c[...,3:]; c=c*al+(1-al)*.6; c[...,3]=1; cs.append(c.repeat(s,0).repeat(s,1))
W=max(c.shape[1] for c in cs); Z=np.concatenate([np.pad(c,((0,6),(0,W-c.shape[1]),(0,0)),constant_values=1) for c in cs]); H=Z.shape[0]
o=bpy.data.images.new("o",W,H,alpha=True); o.pixels.foreach_set(np.ascontiguousarray(np.flipud(Z),dtype=np.float32).ravel()); o.filepath_raw=out; o.file_format="PNG"; o.save()
