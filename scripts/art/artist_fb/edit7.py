s=open('pix.py').read()
s=s.replace("    al=arr[...,3]>=0.5; out=","""    al=arr[...,3]>=0.5
    # fully occluded pixels render pure black (toon lobes see no light): give them a shadow tone of their neighbours
    blk=al&(arr[...,:3].max(-1)<0.05)
    if blk.any() and outline:
        arr=arr.copy(); ok=al&~blk
        for _ in range(20):
            if ok.sum()==al.sum(): break
            for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                nb=sh(ok,dy,dx)&al&~ok; arr[nb,:3]=sh(arr[...,:3],dy,dx)[nb]; ok=ok|nb
        arr[blk,:3]*=0.6
    out=""",1)
open('pix.py','w').write(s)
t=open('refit.py').read()
t=t.replace('else (0.05,0.045)','else (0.06,0.02)').replace('            for i in vs: k.data[i].co.z+=dz; k.data[i].co.y+=dy\n','''            zc=sum(k.data[i].co.z for i in vs)/len(vs)
            for i in vs: k.data[i].co.z=zc+dz+(k.data[i].co.z-zc)*(1 if "warrior" in n else 0.6); k.data[i].co.y+=dy
''')
open('refit.py','w').write(t)
