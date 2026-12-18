Z=np.full((4*70,14*60,4),(140,145,153,255),np.uint8); E_=dict(face="calm",hair="crew_cut",bottom="cargo_pants",feet="combat_boots",gloves="tactical")
for r,(t,b) in enumerate((("zip_jacket","utility_belt"),("zip_jacket","energy_cell_belt"),("crew_tee","holster_belt"),("armored_vest","utility_belt"))):
    for j,f in enumerate([("idle",d,2) for d in DN]+[("walk","w",2),("attack","s",3)]):
        for o in(0,1): comp_over=o; ov(Z[r*70:r*70+70,(j*2+o)*60:(j*2+o)*60+60],comp({**E_,"top":t,"belt":b},*f)[44:114,34:94])
saveU(Z.repeat(2,0).repeat(2,1),PO+f"chk_r2d_{CLS}_{SX}.png"); print("LK ok")
