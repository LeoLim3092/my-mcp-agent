K=3; cv=np.tile(BG,(256*1+14,640,1)); res={}
big=np.tile(BG,(128*4+40,640,1))
for si,sex in enumerate("mf"):
    for di,d in enumerate(DN):
        b=get(sex,"body_base",d); A=b[...,3]>.5
        for r,a in ((si,b),(si+2,np.where(A[...,None],np.array([0,0,0,1],np.float32),0).astype(np.float32))):
            s=big[r*138+10:r*138+138,di*128:di*128+128]; over(s,a)
        if d in "sw": 
            rows=np.where(A.any(1))[0]; R={"top":int(rows[0]),"bot":int(rows[-1]),"h":int(rows[-1]-rows[0]+1)}
            def run(y):   # central run (torso) and full extent
                xs=np.where(A[y])[0]; c=64; l=c
                while A[y,l]: l-=1
                q2=c
                while A[y,q2]: q2+=1
                return int(q2-l-1),int(xs[-1]-xs[0]+1)
            off=-2 if sex=="m" else 1
            if d=="s": R.update(prof=[[y]+list(run(y)) for y in range(60,100,2) if A[y,64]],feet=int(np.where(A[-20+128+off])[0].ptp()+1))
            res[sex+"_"+d]=R
    text(big,"male" if sex=="m" else "female",4,si*138+2); text(big,("male" if sex=="m" else "female")+" silhouette",4,(si+2)*138+2)
save_rgba(big,OUT+"body_compare.png")
for k,v in res.items(): print(k,json.dumps(v))
meta(cols={k:len(v) for k,v in COL.items()},bad=BAD)
