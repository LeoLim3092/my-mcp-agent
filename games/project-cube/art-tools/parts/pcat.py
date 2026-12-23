# catalog views: every item on a dressed body. CV="body" or "head"
import itertools
def lst(p): return [x for x in sorted(os.path.basename(f)[len(f"sheet_{SX}_{CLS}_{p}_"):-4] for f in glob.glob(PI+f"sheet_{SX}_{CLS}_{p}_*.png")) if not x.endswith("_over")]
BASE=dict(face=APP["face"],hair="crew_cut",top="crew_tee",bottom="cargo_pants",feet="sneakers")
def tile(rows,cols,fn,x0=20,x1=108,y0=8,y1=128):
    w,h=x1-x0,y1-y0; Z=np.full((rows*h,cols*w,4),(140,145,153,255),np.uint8)
    for r in range(rows):
        for c in range(cols):
            s=fn(r,c)
            if s is not None: ov(Z[r*h:r*h+h,c*w:c*w+w],s[y0:y1,x0:x1])
    return Z
L=[(k,i) for k in BODYO for i in lst(k)]; F=[("idle","s",2),("walk","sw",2),("idle","w",2),("walk","nw",5),("idle","n",2),("skill","s",2)]
saveU(tile(6,18,lambda r,c:comp({**BASE,**({"top":None} if 0 else {}),L[r//1*3+c//6][0]:L[r*3+c//6][1]},*F[c%6])),PO+f"chk_body_{CLS}_{SX}.png")
HR=[h for h in lst("hair") if not h.endswith("_uh")]; B2=dict(face=APP["face"],top="armored_vest",bottom="cargo_pants")
def hf(r,c):
    h=HR[r*4+c//5%5] if 0 else HR[(r*18+c)//9*1] if 0 else None
VW=[("s",0),("sw",0),("w",0),("n",0),("s",1),("w",1),("nw",1)]   # 1 = under beanie
def hh(r,c):
    k=r*3+c//7
    if k>=len(HR): return None
    d,u=VW[c%7]; return comp({**B2,"hair":HR[k]+("_uh" if u else ""),"hat":"beanie" if u else None},"idle",d,2)
saveU(tile(7,21,hh,30,104,6,86),PO+f"chk_hair_{CLS}_{SX}.png")
HT=lst("hat"); ER=lst("earrings"); FC=lst("face"); V5=[("idle","s",2),("idle","sw",2),("idle","w",2),("idle","nw",2),("idle","n",2),("hurt","s",1),("dead","w",0)]
def h3(r,c):
    k=c//7; v=V5[c%7]
    if r<5: e=[dict(face=FC[r],hair="crew_cut"),dict(face=FC[0],hair=("pixie" if HT[r] not in COVERI else "messy_medium_uh"),hat=HT[r]),dict(face=FC[1],hair=("twin_tails" if HT[r] not in COVERI else "twin_tails_uh"),hat=HT[r])][k]
    else: e=dict(face=FC[2],hair="buzz_cut",earrings=ER[k])
    return comp({**B2,**e},*v)
saveU(tile(6,21,h3,20,108,6,106),PO+f"chk_head_{CLS}_{SX}.png")
print("CAT ok",round(time.time()-t0,1))
