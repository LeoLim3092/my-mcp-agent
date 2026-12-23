# round 2 palette swaps on finished sheets (safe to run twice)
FACEFL={3:14,4:14,5:14,6:14,12:14,8:15,15:14,16:21,17:19,18:15,24:15,25:15,28:13}   # dark eyes (9) and white stay
def swap(A,mp):
    B=A.copy(); al=A[...,3]>.5
    for s_,t_ in mp.items(): B[eq(A,master[s_])&al,:3]=master[t_]
    return B
def do(n,fn):
    p=f"sheet_{SX}_{CLS}_{n}.png"; A=loadA(PI+p); B=fn(A); saveA(B,PO+p); print("PALSWAP",SX,CLS,n,"px",int((np.abs(A-B).max(-1)>.002).sum()))
def face(A): A=A.copy(); A[384:512]=swap(A[128:256],FACEFL); return A
do("feet_combat_boots",lambda A:swap(A,{4:7,5:8,6:9}))
def tan(A): A=swap(A,{24:10,25:11,26:12}); A[2560:3200,:128]=swap(A[2560:3200,:128],{12:23}); return A   # flash cells: darkest tone flashes too
for n in("bottom_shorts_leggings","bottom_utility_skirt"): do(n,tan)
for f in sorted(glob.glob(PI+f"sheet_{SX}_{CLS}_face_*.png")): do(os.path.basename(f)[len(f"sheet_{SX}_{CLS}_"):-4],face)
if CLS=="ranger": do("weapon_ranger",lambda A:swap(A,{4:5}))
