# Plain-Python GIF maker (no PIL/numpy). Frame n shows the 5 directions side by side.
# usage: gif.py <frames dir> <out dir> <scale>
import sys,zlib,struct,os
D,O,SC=sys.argv[1],sys.argv[2],int(sys.argv[3])
ACT={"idle":(4,25),"walk":(8,10),"attack":(6,10),"skill":(4,18),"hurt":(2,20),"dead":(1,100)}
DIRS=["s","sw","w","nw","n"]; BG=(158,168,178)
def png(p):
    b=open(p,"rb").read(); i=8; z=b""
    while i<len(b):
        n,t=struct.unpack(">I4s",b[i:i+8]); d=b[i+8:i+8+n]; i+=n+12
        if t==b"IHDR": w,h,bd,ct,_,_,il=struct.unpack(">IIBBBBB",d); assert (bd,ct,il)==(8,6,0),(p,bd,ct,il)
        if t==b"IDAT": z+=d
    r=zlib.decompress(z); s=w*4; prev=bytearray(s); out=[]; k=0
    for _ in range(h):
        f=r[k]; L=bytearray(r[k+1:k+1+s]); k+=1+s
        for x in range(s):
            a=L[x-4] if x>3 else 0; u=prev[x]; c=prev[x-4] if x>3 else 0
            if f==1: v=a
            elif f==2: v=u
            elif f==3: v=(a+u)//2
            elif f==4:
                q=a+u-c; pa,pb,pc=abs(q-a),abs(q-u),abs(q-c); v=a if pa<=pb and pa<=pc else (u if pb<=pc else c)
            else: v=0
            L[x]=(L[x]+v)&255
        out.append([tuple(L[j:j+3]) if L[j+3]>127 else BG for j in range(0,s,4)]); prev=L
    return out
def lzw(px,m):
    clr=1<<m; end=clr+1; out=bytearray(); acc=nb=0
    def put(c,n):
        nonlocal acc,nb
        acc|=c<<nb; nb+=n
        while nb>7: out.append(acc&255); acc>>=8; nb-=8
    T={(i,):i for i in range(clr)}; nx=end+1; sz=m+1; put(clr,sz); cur=()
    D2={}; cur=px[0]
    for p in px[1:]:
        k=(cur,p)
        if k in D2: cur=D2[k]
        else:
            put(cur,sz); D2[k]=nx; nx+=1
            if nx>(1<<sz) and sz<12: sz+=1
            if nx>=4095: put(clr,sz); D2={}; nx=end+1; sz=m+1
            cur=p
    put(cur,sz); put(end,sz)
    if nb: out.append(acc&255)
    return bytes(out)
for act,(n,dl) in ACT.items():
    fr=[]
    for f in range(n):
        im=[png(f"{D}/stack_{act}_{d}_{f:02d}.png") for d in DIRS]
        fr.append([[c for c in sum((i[y] for i in im),[]) for _ in range(SC)] for y in range(len(im[0])) for _ in range(SC)])
    cols=sorted({c for a in fr for r in a for c in r}); m=max(2,(len(cols)-1).bit_length()); ix={c:i for i,c in enumerate(cols)}
    h,w=len(fr[0]),len(fr[0][0]); pal=b"".join(bytes(c) for c in cols).ljust(3*(1<<m),b"\0")
    g=b"GIF89a"+struct.pack("<HHBBB",w,h,0xF0|(m-1),0,0)+pal+b"\x21\xff\x0bNETSCAPE2.0\x03\x01\0\0\0"
    for i,a in enumerate(fr):
        hold=dl+(50 if act in("attack","skill","hurt") and i==n-1 else 0)
        g+=b"\x21\xf9\x04\x04"+struct.pack("<H",hold)+b"\0\0"+b"\x2c"+struct.pack("<HHHHB",0,0,w,h,0)+bytes([m])
        z=lzw([ix[c] for r in a for c in r],m)
        for j in range(0,len(z),255): g+=bytes([len(z[j:j+255])])+z[j:j+255]
        g+=b"\0"
    open(f"{O}/anim_warrior_{sys.argv[4]}_{act}.gif","wb").write(g+b"\x3b"); print(act,n,"frames",w,h,len(cols),"colours",len(g),"bytes")
