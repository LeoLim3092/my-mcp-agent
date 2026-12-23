print("PAL"," ".join("%d:%02X%02X%02X"%((i,)+tuple((np.round(m*255)).astype(int))) for i,m in enumerate(master)))
def cnt(n,rows):
    A=loadA(PI+f"sheet_{SX}_{CLS}_{n}.png"); A=A[rows[0]:rows[1]]; v=A[A[...,3]>.5][:,:3]; k=((v[:,None]-master[None])**2).sum(-1).argmin(1); return {int(a):int(b) for a,b in zip(*np.unique(k,return_counts=True))}
for n in ("feet_combat_boots","bottom_cargo_pants","bottom_shorts_leggings","bottom_utility_skirt","top_crew_tee"): print("CNT",n,cnt(n,(0,2560)),"flash",cnt(n,(2560,3200)))
for f in sorted(glob.glob(PI+f"sheet_{SX}_{CLS}_face_*.png")): n=os.path.basename(f)[len(f"sheet_{SX}_{CLS}_"):-4]; print("CNT",n,cnt(n,(0,384)),"r3",cnt(n,(384,512)))
print("CNT weapon",cnt("weapon_"+CLS,(0,3840)))
for n in HI:
    o=fresh(*n.split("_",1)); B=getk(o,KN); print("GRP",n,[g.name for g in o.vertex_groups],[k.name for k in o.data.shape_keys.key_blocks],"cent",{k.name:np.round(getk(o,k.name)[:76].mean(0),3).tolist() for k in o.data.shape_keys.key_blocks}, "img", o.data.uv_layers.keys())
    if n in("hair_bob","hair_crew_cut","hair_long_straight","hat_cap_visor"): 
        print("FR",n,"nv",len(B)," ".join("%d(%.2f,%.2f,%.2f)"%(i,*p) for i,p in enumerate(B) if p[1]<-.08 and p[2]<1.6 and p[0]>-.01))
