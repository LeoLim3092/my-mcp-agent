import json,re,sys
D=sys.argv[1]; A={};O={}; AF,LG=sys.argv[2],sys.argv[3].split(",")
for f in [AF]:
    for l in open(f"{D}/{f}"):
        if '"anchors"' in l: A.update(json.loads(l[l.index("META:")+5:])["anchors"])
for f in LG:
    for l in open(f"{D}/{f}"):
        if "META:" in l and '"draw_order"' in l: O.update(json.loads(l[l.index("META:")+5:])["draw_order"])
NF=dict(idle=4,walk=8,attack=6,skill=4,hurt=2,dead=1); out={}
for a,n in NF.items():
    for d in ["s","sw","w","nw","n"]:
        pose={"hurt":"hurt","dead":"lying"}.get(a,"upright")
        for i in range(n):
            k=f"{a}_{d}_{i:02d}"; x,y=A[k]; rx,ry=A[f"{pose}_{d}"]; hand=a in("attack","skill")
            out[k]={"weapon":"hand" if hand else "back","weapon_draw":O[k] if hand else ("last" if d in("nw","n") else "first"),"head_pose":pose,"head_anchor":[x,y],"head_offset":[round(x-rx),round(y-ry)]}
assert len(out)==125
print("{\n"+",\n".join(f' "{k}": {json.dumps(v)}' for k,v in out.items())+"\n}")
