# QZ: list of (equip dict, action, dir, frame), NC columns, KZ scale -> parts/chk_zoom.png
Z=np.full(((len(QZ)+NC-1)//NC*116,NC*88,4),(140,145,153,255),np.uint8)
for k,(e,a,d,i) in enumerate(QZ):
    r,c=divmod(k,NC); ov(Z[r*116:r*116+116,c*88:c*88+88],((load_rgba(AN+f"stack_{a}_{d}_{i:02d}.png")*255+.5).astype(np.uint8) if e==0 else sheet("hat_warrior_helmet",True)[0:128,DN.index(d)*128:DN.index(d)*128+128] if e==1 else comp(e,a,d,i))[8:124,20:108])
saveU(Z.repeat(KZ,0).repeat(KZ,1),PO+"chk_zoom.png")
