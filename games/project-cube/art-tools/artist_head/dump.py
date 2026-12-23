import bpy, sys, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; y0,y1,x0,x1=[int(v) for v in a[0].split(",")]
for p in a[1:]:
    i=bpy.data.images.load(p); w,h=i.size; A=np.flipud(np.array(i.pixels[:],np.float32).reshape(h,w,4))
    print(p.split("/")[-1])
    for y in range(y0,y1):
        print("%3d "%y+" ".join(("......" if A[y,x,3]<0.5 else "%02x%02x%02x"%tuple((A[y,x,:3]*255+.5).astype(int))) for x in range(x0,x1)))
