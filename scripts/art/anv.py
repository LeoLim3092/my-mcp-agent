import bpy,json,glob,numpy as np
D="/workspace/assets/generated/anim_warrior_m/"
def L(p):
    i=bpy.data.images.load(p); w,h=i.size; a=np.round(np.array(i.pixels[:]).reshape(h,w,4)*255).astype(int)[::-1]; bpy.data.images.remove(i); return a
pal={tuple(c) for c in L("/workspace/assets/generated/palette_master.png")[0,:,:3]}
n=0;bad=[]
for p in sorted(glob.glob(D+"spr_*.png")):
    a=L(p); n+=1; A=a[...,3]; m=A>0; c={tuple(x) for x in np.unique(a[m][:,:3],axis=0)} if m.any() else set()
    if not set(np.unique(A))<={0,255} or len(c)>12 or not c<=pal or m[0].any() or m[-1].any() or m[:,0].any() or m[:,-1].any(): bad.append(p.split("/")[-1])
print("META:"+json.dumps({"sprites":n,"bad":bad[:20],"nbad":len(bad)}),flush=True)
