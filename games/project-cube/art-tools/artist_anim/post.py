ORG=master[27]; DIM=master[24]
def setcls(c):
    global ORG,DIM
    if c=="mage": ORG=master[28]; DIM=master[14]; FL[15]=23
def eq(a,c): return (a[...,3]>.5)&(np.abs(a[...,:3]-c).sum(-1)<.01)
def comps(m):
    m=m.copy(); r=[]
    while m.any():
        s=[tuple(np.argwhere(m)[0])]; m[s[0]]=False; c=[]
        while s:
            y,x=s.pop(); c.append((y,x))
            for dy in(-1,0,1):
                for dx in(-1,0,1):
                    n=(y+dy,x+dx)
                    if 0<=n[0]<128 and 0<=n[1]<128 and m[n]: m[n]=False; s.append(n)
        r.append(np.array(c))
    return r
def pulse(a,mode):
    """mode 0: all strips dim; 1: only the middle half of every strip stays lit; 2: full"""
    a=a.copy()
    if mode==2: return a
    for c in comps(eq(a,ORG)):
        if np.ptp(c[:,0])+np.ptp(c[:,1])<3: continue
        if 1:
            ax=int(np.ptp(c[:,1])>=np.ptp(c[:,0])); t=c[:,ax]; lo,hi=t.min(),t.max()+1; q_=(hi-lo)*(.2 if mode==0 else .1); k=(t<lo+q_)|(t>=hi-q_)
        a[c[k,0],c[k,1],:3]=DIM
    return a
FL={13:21,14:22,28:21,0:21,1:22,7:21,8:22,4:21,5:22,10:21,11:22,16:21,17:22,19:21,20:22,24:21,25:22,27:21}
def flash(a,raw):
    b=a.copy(); inn=raw[...,3]>=.5
    for s_,t_ in FL.items(): b[eq(a,master[s_])&inn,:3]=master[t_]
    return b
def dil(m,n):
    for _ in range(n): m=m|sh(m,1,0)|sh(m,-1,0)|sh(m,0,1)|sh(m,0,-1)
    return m
def trailmix(w,raw):
    t=(raw[...,3]>=.5)&~dil(w[...,3]>.5,1); o=w.copy()
    for c in comps(t):
        if len(c)<8: t[c[:,0],c[:,1]]=False
    o[t,:3]=ORG; o[t,3]=1; return o
