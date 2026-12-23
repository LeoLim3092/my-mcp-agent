B2=dict(face=APP["face"],hair="crew_cut",bottom="cargo_pants",feet="combat_boots",gloves="fingerless")
FR_=[("idle",d,2) for d in DN]+[("walk","w",2),("walk","w",6),("walk","sw",2),("walk","n",2),("attack","w",3)]; cw,ch=84,100; Z=np.full((4*ch,10*cw,4),(140,145,153,255),np.uint8)
def cmp2(e,f,o):
    global comp_over; comp_over=o; return comp(e,*f)
for k,(t,b,o) in enumerate((("zip_jacket","utility_belt",0),("zip_jacket","utility_belt",1),("zip_jacket","energy_cell_belt",1),("crew_tee","holster_belt",0))):
    for j,f in enumerate(FR_): ov(Z[k*ch:k*ch+ch,j*cw:j*cw+cw],cmp2({**B2,"top":t,"belt":b},f,o)[20:20+ch,22:22+cw])
saveU(Z.repeat(2,0).repeat(2,1),PO+f"chk_r2b_{CLS}_{SX}.png"); print("LK ok")
