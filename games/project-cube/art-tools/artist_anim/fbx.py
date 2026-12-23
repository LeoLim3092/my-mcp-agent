# extends fb.py: own output folder + jaw warp
AN=G+"anim_warrior_m/"; OUT="/output/anim_warrior_m/"; os.makedirs(OUT,exist_ok=True)
# jaw profile: z (male head space) -> xy scale. Only below the mouth.
JZ=[1.20,1.218,1.235,1.283,1.33,1.36]; JK=[1.7,1.7,1.65,1.12,1.02,1.0]
def warp(p):
    x,y,z=p; k=float(np.interp(z,JZ,JK)); return np.array([x*k,y*k,z],np.float32)
def warp_face(o):
    """lift the male face plates with the new jaw (all three plate sets)"""
    B=getk(o,"Basis"); M=getk(o,"male"); kb=o.data.shape_keys.key_blocks; M2=np.array([warp(p) for p in M],np.float32)
    for n in("profile_sw","profile"):
        K=getk(o,n); out=K.copy()
        for i in range(len(B)):
            p=M[i]+K[i]-B[i]; out[i]=B[i]+warp(p)-M2[i] if np.abs(K[i]-B[i]).max()>1e-5 or True else K[i]
        kb[n].data.foreach_set("co",out.ravel())
    kb["male"].data.foreach_set("co",M2.ravel())
