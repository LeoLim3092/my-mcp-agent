for nm,src in (("body_base",None),(OUTFIT,None),("weapon_"+CLS,1),("orb_mage",ORB)):
    if nm=="orb_mage" and not ORB: continue
    S_=np.zeros((3840,1024,4),np.float32); n=0; mis=[]
    for ai,a in enumerate(ACTS):
        for di,d in enumerate(DN):
            for i in range(NF[a]):
                f=(WH if a in("attack","skill") else WB) if src==1 else src or nm; p=AN+f"spr_{SX}_{f}_{a}_{d}_{i:02d}.png"
                if not os.path.exists(p): mis.append(os.path.basename(p)); continue
                y=(ai*5+di)*128; S_[y:y+128,i*128:i*128+128]=load_rgba(p); n+=1
    saveA(S_,PO+f"sheet_{SX}_{CLS}_{nm}.png"); print("PACK",SX,CLS,nm,n,"missing",len(mis),mis[:3])
print("secs",round(time.time()-t0,1))
