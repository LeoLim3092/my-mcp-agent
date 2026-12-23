NF=dict(idle=4,walk=8,attack=6,skill=4,hurt=2,dead=1); S_=np.zeros((3840,1024,4),np.float32); r=0; cnt=0; mn=[]; tops=[]
pal=set(map(tuple,np.round(master*255).astype(int).tolist())); bad=0; al=set(); mg=127; mk={}
for a,n in NF.items():
    for d in DN:
        for i in range(n):
            s=load_rgba(AN+f"stack_{a}_{d}_{i:02d}.png"); S_[r*128:r*128+128,i*128:i*128+128]=s; cnt+=1; A=s[...,3]>.5; al|=set(np.unique(s[...,3]).tolist())
            bad+=len(set(map(tuple,np.round(s[A][:,:3]*255).astype(int).tolist()))-pal); ys=np.where(A.any(1))[0]; xs=np.where(A.any(0))[0]; m=min(ys[0],127-ys[-1],xs[0],127-xs[-1]); mk[int(m)]=mk.get(int(m),0)+1
            if a=="idle" and d=="s": tops.append([int(ys[0]),int(ys[-1])])
        r+=1
save_rgba(S_,OUT+f"anim_warrior_{SX}.png"); meta(frames=cnt,offpal=bad,alpha=sorted(al),min_margin=min(mk),margin1=mk.get(1,0),idle_s_rows=tops,secs=round(time.time()-t0,1))
