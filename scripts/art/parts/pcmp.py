# approved look rebuilt from the part sheets against the approved stack_*.png
r=[]; 
for a in ACTS:
    for d in DN:
        for i in range(NF[a]):
            q_=(load_rgba(AN+f"stack_{a}_{d}_{i:02d}.png")*255+.5).astype(np.uint8); c=comp(APP,a,d,i); r.append((int((np.abs(q_.astype(int)-c).sum(-1)>0).sum()),f"{a}_{d}_{i:02d}"))
r.sort(reverse=True); print("CMP",SX,CLS,"total",sum(x for x,_ in r),"worst",r[:14])
