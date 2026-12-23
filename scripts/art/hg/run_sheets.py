import bpy, json, math, os, sys, time, numpy as np
t0=time.time(); sc=bpy.context.scene; bpy.context.preferences.filepaths.save_version=0
G="/workspace/assets/generated/"; OUT="/output/headgear_test/"; os.makedirs(OUT,exist_ok=True)
DIRS={"s":0,"sw":-45,"w":-90,"nw":-135,"n":180}
HAIR="buzz_cut crew_cut undercut mohawk spiky slick_back side_part messy_medium man_bun dreadlocks pixie bob long_straight high_ponytail side_ponytail twin_tails braid wavy_long space_buns half_shaved".split()
SEXES=[]
T=G+"headgear_test/"
def load_rgba(p):
    i=bpy.data.images.load(p); w,h=i.size; a=np.flipud(np.array(i.pixels[:],dtype=np.float32).reshape(h,w,4)); bpy.data.images.remove(i); return a
def save_rgba(a,p):
    h,w,_=a.shape; i=bpy.data.images.new("o",w,h,alpha=True); i.pixels[:]=np.flipud(a).ravel(); i.filepath_raw=p; i.file_format='PNG'; i.save(); bpy.data.images.remove(i)
master=np.round(load_rgba(G+"palette_master.png")[0,:,:3]*255)/255
FAM={"skin":[0,1,2,3],"brown":[4,5,6],"dark":[7,8,9],"blonde":[10,11,12],"ice":[13,14,15],"gun":[16,17,18],"steel":[19,20],"white":[21,22,23],"red":[24,25,26],"orange":[27],"cyan":[28],"lime":[29]}
HF={"buzz_cut":["dark"],"crew_cut":["dark"],"undercut":["blonde"],"mohawk":["red"],"spiky":["ice"],"slick_back":["blonde"],"side_part":["brown"],"messy_medium":["red"],"man_bun":["dark","cyan"],"dreadlocks":["brown"],"pixie":["white"],"bob":["dark"],"long_straight":["blonde"],"high_ponytail":["red","cyan"],"side_ponytail":["brown","cyan"],"twin_tails":["ice","cyan"],"braid":["blonde","cyan"],"wavy_long":["brown"],"space_buns":["red","cyan"],"half_shaved":["white","lime"]}
PF={"body_base":["skin","dark"],"outfit_warrior":["gun","steel","red","orange"],"hat_warrior_helmet":["gun","red","orange"],
    "outfit_ranger":["brown","blonde","gun","lime"],"hat_ranger_hood":["blonde","brown","gun","lime"],"face_calm":["skin","brown","dark","white"],"face_bright":["skin","brown","dark","white"]}
for h,v in HF.items(): PF["hair_"+h]=v
def snap(c,p): return p[((c[...,None,:]-p[None,None])**2).sum(-1).argmin(-1)]
def sh(a,dy,dx):
    o=np.zeros_like(a); h,w=a.shape[:2]; o[max(dy,0):h+min(dy,0),max(dx,0):w+min(dx,0)]=a[max(-dy,0):h+min(-dy,0),max(-dx,0):w+min(-dx,0)]; return o
def pp(arr,pal,f=0.3,outline=True):
    al=arr[...,3]>=0.5; out=np.zeros_like(arr); out[...,:3]=np.where(al[...,None],snap(arr[...,:3],pal),0); out[...,3]=al
    if not outline: return out
    e=np.zeros_like(al); src=np.zeros_like(arr[...,:3])
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
        nb=sh(al,dy,dx); c=sh(out[...,:3],dy,dx); new=nb&~al&~e; src[new]=c[new]; e|=new
    out[...,:3]=np.where(e[...,None],snap(src*f,pal),out[...,:3]); out[...,3]=np.where(e,1,out[...,3]); return out
DN=["s","sw","w","nw","n"]; CROP=(slice(14,78),slice(32,96)); res={}; bad=[]
for sex in SEXES:
    face="face_calm" if sex=="m" else "face_bright"; lay={}
    for nm,fm in PF.items():
        if nm.startswith("face") and nm!=face: continue
        pal=master[sorted({i for k in fm for i in FAM[k]}|{9,30,31})]
        for d in DN:
            st=f"{nm}_uh_upright_{d}" if nm.startswith("hair") else (f"{nm}_upright_{d}" if nm[:3] in("hat","fac") else f"{nm}_idle_{d}_00")
            a=pp(load_rgba(T+f"raw_{sex}_{st}.png"),pal,outline=not nm.startswith("face")); lay[nm,d]=a; save_rgba(a,OUT+f"spr_{sex}_{st}.png")
            A=a[...,3]>0.5
            if A[0].any() or A[-1].any() or A[:,0].any() or A[:,-1].any(): bad.append(f"{sex}_{st}")
            nc=len(np.unique(np.round(a[A][:,:3]*255),axis=0)) if A.any() else 0
            if nc>12: bad.append(f"{sex}_{st}:{nc}col")
    for cls,hat in (("warrior","hat_warrior_helmet"),("ranger","hat_ranger_hood")):
        sheet=np.zeros((640,640,4),np.float32); full=np.zeros((128,640,4),np.float32)
        for hi,h in enumerate(HAIR):
            for di,d in enumerate(DN):
                s=lay["body_base",d].copy()
                for nm in ("outfit_"+cls,face,"hair_"+h,hat):
                    a=lay[nm,d]; m=a[...,3]>0.5; s[m]=a[m]
                y=(hi//10)*320+di*64; x=(hi%10)*64; sheet[y:y+64,x:x+64]=s[CROP]
                H=lay[hat,d][...,3]>0.5; R=(lay["hair_"+h,d][...,3]>0.5)&~H
                above=np.cumsum(H[::-1],0)[::-1]>0   # hat pixel at or below this row, same column
                first=np.where(H.any(0),H.argmax(0),999); rr=np.arange(128)[:,None]
                poke=int((R&(rr<first[None])&H.any(0)[None]).sum())
                if poke: res.setdefault(f"{sex}_{cls}",{}).setdefault(h,{})[d]=poke
                if h=="high_ponytail": full[:,di*128:di*128+128]=s
        save_rgba(sheet,OUT+f"check_{sex}_{cls}_hair.png"); save_rgba(full,OUT+f"check_{sex}_{cls}_ponytail_5dir.png")
PF["weapon_warrior_back"]=["gun","steel","red","orange"]
MEM={}
def get(sex,nm,st):
    if (sex,st) not in MEM: MEM[sex,st]=_get(sex,nm,st)
    return MEM[sex,st]
def _get(sex,nm,st):
    new=T+f"raw_{sex}_{st}.png"
    a=pp(load_rgba(new),master[sorted({i for k in PF[nm] for i in FAM[k]}|{9,30,31})],outline=not nm.startswith("face")); save_rgba(a,OUT+f"spr_{sex}_{st}.png")
    A=a[...,3]>0.5
    if A[0].any() or A[-1].any() or A[:,0].any() or A[:,-1].any(): bad.append(f"{sex}_{st}")
    return a
def over(s,a): m=a[...,3]>0.5; s[m]=a[m]
def st5(nm,d): return f"{nm}_upright_{d}" if nm[:3] in("hat","fac") else f"{nm}_idle_{d}_00"
for sex in "mf":
    face="face_calm" if sex=="m" else "face_bright"
    strip=np.zeros((256,640,4),np.float32)
    for di,d in enumerate(DN):
        W=get(sex,"weapon_warrior_back",f"weapon_warrior_back_idle_{d}_00")
        for r,hn in enumerate(("high_ponytail","long_straight")):
            s=np.zeros((128,128,4),np.float32); back=d in("nw","n")
            if not back: over(s,W)
            for nm in ("body_base","outfit_warrior",face): over(s,get(sex,nm,st5(nm,d)))
            over(s,get(sex,"hair_"+hn,f"hair_{hn}_uh_upright_{d}")); over(s,get(sex,"hat_warrior_helmet",st5("hat_warrior_helmet",d)))
            if back: over(s,W)
            strip[r*128:r*128+128,di*128:di*128+128]=s
    save_rgba(strip,OUT+f"check_{sex}_warrior_sword_back.png")
    for cls,hat in (("warrior","hat_warrior_helmet"),("ranger","hat_ranger_hood")):
        sheet=np.zeros((640,640,4),np.float32)
        for hi,h in enumerate(HAIR):
            for di,d in enumerate(DN):
                s=np.zeros((128,128,4),np.float32); uh="" if (sex=="f" and cls=="ranger") else "_uh"
                for nm,st in (("body_base",st5("body_base",d)),("outfit_"+cls,st5("outfit_"+cls,d)),(face,st5(face,d)),("hair_"+h,f"hair_{h}{uh}_upright_{d}"),(hat,st5(hat,d))): over(s,get(sex,nm,st))
                y=(hi//10)*320+di*64; x=(hi%10)*64; sheet[y:y+64,x:x+64]=s[CROP]
        save_rgba(sheet,OUT+f"check_{sex}_{cls}_hair.png")
print("META:"+json.dumps({"edge":sorted(set(bad)),"secs":round(time.time()-t0,1)}),flush=True)
