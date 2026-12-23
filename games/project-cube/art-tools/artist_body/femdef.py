def fem_default(g,x,y,z):
    s=1 if x>=0 else -1
    if g.startswith(('upper_arm','lower_arm','hand')): return x-0.05*s,y,z
    if g=='spine':
        if z>1.1 and abs(x)<0.11: return x,y,z   # neck items keep size
        if z>0.84: return x*0.8,y,z
        if z>0.78: return x*0.9,y,z
        return x*1.1,y,z
    if g=='hips' or g.startswith('upper_leg'):
        if z>0.78: return x*0.92,y,z
        if z>0.45: return x*1.13,y,z
        t=max(0,min(1,(z-0.36)/0.09)); return x*(1+0.13*t),y,z
    return x,y,z
