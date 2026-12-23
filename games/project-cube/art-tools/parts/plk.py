B2=dict(face=APP["face"],top="armored_vest",bottom="cargo_pants",feet="sneakers")
RW=[dict(hair="crew_cut_uh",hat="cap_visor"),dict(hair="bob_uh",hat="cap_visor"),dict(hair="bob"),dict(hair="bob_uh",hat="beanie"),dict(hair="high_ponytail_uh",hat="beanie"),dict(hair="high_ponytail_uh",hat="warrior_helmet"),dict(hair="twin_tails_uh",hat="beanie"),dict(hair="twin_tails_uh",hat="warrior_helmet"),dict(hair="long_straight"),dict(hair="long_straight_uh",hat="warrior_helmet")]
FR_=[("idle",d,2) for d in DN]; cw,ch=84,78; Z=np.full((5*ch,10*cw,4),(140,145,153,255),np.uint8)
for k,e in enumerate(RW):
    for j,f in enumerate(FR_): r_,c_=k//2,(k%2)*5+j; ov(Z[r_*ch:r_*ch+ch,c_*cw:c_*cw+cw],comp({**B2,**e},*f)[8:8+ch,22:22+cw])
saveU(Z.repeat(2,0).repeat(2,1),PO+f"chk_r2_{CLS}_{SX}.png"); print("LK ok")
