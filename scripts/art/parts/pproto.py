EQS=[dict(top="crew_tee",bottom="cargo_pants",face="determined",hair="mohawk_uh",hat="beanie"),APP]
F=[("idle",2),("walk",2),("attack",3),("skill",2),("hurt",1),("dead",0)]; Z=np.full((640,1536,4),(140,145,153,255),np.uint8)
for di,d in enumerate(DN):
    for j,(a,i) in enumerate(F):
        for e in(0,1): ov(Z[di*128:di*128+128,(j*2+e)*128:(j*2+e)*128+128],comp(EQS[e],a,d,i))
saveU(Z,PO+"chk_proto.png")
