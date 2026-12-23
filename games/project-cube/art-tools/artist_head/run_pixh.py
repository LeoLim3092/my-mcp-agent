HF={"buzz_cut":["dark"],"crew_cut":["dark"],"undercut":["blonde"],"mohawk":["red"],"spiky":["ice"],"slick_back":["blonde"],"side_part":["brown"],
 "messy_medium":["red"],"man_bun":["dark","cyan"],"dreadlocks":["brown"],"pixie":["white"],"bob":["dark"],"long_straight":["blonde"],
 "high_ponytail":["red","cyan"],"side_ponytail":["brown","cyan"],"twin_tails":["ice","cyan"],"braid":["blonde","cyan"],"wavy_long":["brown"],
 "space_buns":["red","cyan"],"half_shaved":["white","lime"]}
JOBS=[(f"{s}_hair_{k}_upright_s",v) for s in ("m","f") for k,v in HF.items()]

# ---- pixel pass for head layers (standalone; JOBS defined above this file) ----
import bpy, json, time, numpy as np
t0=time.time()
G="/workspace/assets/generated/"
def load_rgba(p):
    img=bpy.data.images.load(p); w,h=img.size
    a=np.flipud(np.array(img.pixels[:],dtype=np.float32).reshape(h,w,4)); bpy.data.images.remove(img); return a
def save_rgba(arr,p):
    h,w,_=arr.shape; img=bpy.data.images.new("o",w,h,alpha=True)
    img.pixels[:]=np.flipud(arr).ravel(); img.filepath_raw=p; img.file_format='PNG'; img.save(); bpy.data.images.remove(img)
master=np.round(load_rgba(G+"palette_master.png")[0,:,:3]*255)/255
FAM={"skin":[0,1,2,3],"brown":[4,5,6],"dark":[7,8,9],"blonde":[10,11,12],"ice":[13,14,15],"gun":[16,17,18],"steel":[19,20],
     "white":[21,22,23],"red":[24,25,26],"orange":[27],"cyan":[28],"lime":[29],"out":[30,31]}
def snap(rgb,p): return p[((rgb[...,None,:]-p[None,None])**2).sum(-1).argmin(-1)]
def pixel_pass(arr0,palette,f=0.3,inner=None):
    arr=np.pad(arr0,((1,1),(1,1),(0,0)))
    alpha=arr[...,3]>=0.5; rgb=arr[...,:3]
    out=np.zeros_like(arr); out[...,:3]=np.where(alpha[...,None],snap(rgb,palette),0); out[...,3]=alpha
    edge=np.zeros_like(alpha); src=np.zeros_like(rgb)
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
        nb=np.roll(np.roll(alpha,dy,0),dx,1); nbc=np.roll(np.roll(out[...,:3],dy,0),dx,1)
        new=nb&~alpha&~edge; src[new]=nbc[new]; edge|=new
    if inner is not None: edge&=~np.pad(inner,1)   # no outline inside the head (face features)
    dk=snap(src*f,palette)
    out[...,:3]=np.where(edge[...,None],dk,out[...,:3]); out[...,3]=np.where(edge,1.0,out[...,3]); return out[1:-1,1:-1]
m255=np.round(master*255).astype(int); meta={}
BODYA=load_rgba(G+"raw_m_body_base_idle_s_00.png")[...,3]>=0.5
for name,fams in JOBS:
    idx=sorted({i for f in fams+["out","dark"] for i in FAM[f]}); pal=master[idx]
    out=pixel_pass(load_rgba(G+"raw_"+name+".png"),pal,inner=(BODYA if "_face_" in name else None))
    save_rgba(out,"/output/spr_"+name+".png")
    a=out[...,3]>0.5; op=np.round(out[a][:,:3]*255).astype(int); cols=np.unique(op,axis=0)
    inpal=bool(all((m255==c).all(1).any() for c in cols))
    meta[name]={"colors":len(cols),"in_master":inpal,"alpha":sorted(set(np.round(out[...,3]*255).astype(int).ravel().tolist())),
                "edge":bool(a[0].any() or a[-1].any() or a[:,0].any() or a[:,-1].any()),"opaque":int(a.sum())}
print("META:"+json.dumps({"layers":meta,"n":len(meta),"secs":round(time.time()-t0,1)}),flush=True)
