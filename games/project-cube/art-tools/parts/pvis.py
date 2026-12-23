FC=sorted(os.path.basename(f)[len(f"sheet_{SX}_{CLS}_face_"):-4] for f in glob.glob(PI+f"sheet_{SX}_{CLS}_face_*.png"))
def vis(hair,hat):
    r=[]
    for x in FC:
        f=headcell("face_"+x,"idle","s",2)[...,3]>127; h=headcell("hair_"+hair,"idle","s",2)[...,3]>127
        if hat: h&=~(headcell("hat_"+hat,"idle","s",2,True)[...,3]>127); h|=headcell("hat_"+hat,"idle","s",2)[...,3]>127
        r.append(int(100*(f&~h).sum()/f.sum()))
    return min(r)
print("VIS",SX,CLS,"cap",vis("crew_cut_uh","cap_visor"),"bob",vis("bob",None),"bob+beanie",vis("bob_uh","beanie"),"bob+cap",vis("bob_uh","cap_visor"),"crew",vis("crew_cut",None))
