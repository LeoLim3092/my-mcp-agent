r={}
for a,i in (("idle",0),("walk",2),("attack",3),("hurt",0)):
    for d in("sw","w","nw"):
        st=f"{a}_{d}_{i:02d}"; s=load_rgba(AN+f"stack_{st}.png"); pose="hurt" if a=="hurt" else "upright"
        hb=load_rgba(AN+f"spr_f_hair_high_ponytail_uh_{pose}_{d}.png")[...,3]>.5
        wb=load_rgba(AN+f"spr_f_weapon_warrior_{st}.png" if a=="attack" else AN+f"spr_f_weapon_warrior_back_{st}.png")[...,3]>.5; A=(s[...,3]>.5)&~wb; col=np.all(np.abs(s[...,:3][...,None,:]-master[[10,11,12]][None,None])<.01,-1).any(-1)&A   # blonde px in the stack
        ys=np.where(col.any(1))[0]; best=0
        for y in ys:
            xs=np.where(col[y])[0]; o=np.where(A[y]&~col[y])[0]
            if len(o): best=max(best,int(xs.max()-o.max()), int(o.min()-xs.min()))
        r[st]=best
meta(ponytail_px_past=r)
