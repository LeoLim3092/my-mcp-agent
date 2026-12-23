m={}
for sex,fl in (("m",FM),("f",FF)):
    K=4; C=44; y0c,x0c=26,42; RH=C*K+16; cv=np.tile(BG,(RH*5,(C+4)*5+(C*K+4)*5,1)); s1={}
    for r,it in enumerate(fl):
        text(cv,it,4,r*RH+2)
        for di,d in enumerate(DN):
            s=np.tile(BG,(128,128,1)); over(s,get(sex,"body_base",d)); f=get(sex,"face_"+it,d); over(s,f)
            if d=="s": s1[it]=s.copy()
            c=s[y0c:y0c+C,x0c:x0c+C]; y=r*RH+14
            cv[y:y+C,di*(C+4):di*(C+4)+C]=c; X=(C+4)*5+di*(C*K+4); cv[y:y+C*K,X:X+C*K]=up(c,K)
    save_rgba(cv,OUT+f"faces_{sex}.png")
    pr={f"{a}/{b}":int((np.abs(s1[a]-s1[b]).sum(-1)>0.01).sum()) for i,a in enumerate(fl) for b in fl[i+1:]}; k=min(pr,key=pr.get); m[sex]={"min_pair":[k,pr[k]],"all":sorted(pr.values())}
meta(diff=m,cols={k:len(v) for k,v in COL.items()},bad=BAD,secs=round(time.time()-t0,1))

def thin(a):
    A=a[...,3]>.5; c=np.where(A,(a[...,:3]*255).round()@np.array([65536,256,1]),-1); q_=(c[1:,1:]==c[:-1,:-1])&(c[1:,:-1]==c[:-1,1:])&(c[1:,1:]==c[1:,:-1])&(c[1:,1:]>=0); ok=np.zeros_like(A)
    ok[1:,1:]|=q_; ok[:-1,:-1]|=q_; ok[1:,:-1]|=q_; ok[:-1,1:]|=q_; return f"{int((A&~ok).sum())}/{int(A.sum())}"
for sex,fl in (("m",FM),("f",FF)):
    print(sex,{it:[thin(get(sex,"face_"+it,d)) for d in ("s","sw","w")] for it in fl})
    for d in("sw","w"):
        L={it:get(sex,"face_"+it,d) for it in fl}; print(d,"min pair",min((int((np.abs(L[a]-L[b]).sum(-1)>.01).sum()),a,b) for i,a in enumerate(fl) for b in fl[i+1:]))
