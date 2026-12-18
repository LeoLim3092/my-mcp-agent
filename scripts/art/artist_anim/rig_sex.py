HS=(-.03,-.05)
JM=dict(J); FEM=SX=="f"
if FEM:
    for s,k in ((1,"L"),(-1,"R")):
        J["hip"+k]=V((s*.096,0,.63)); J["kne"+k]=V((s*.079,0,.356)); J["ank"+k]=V((s*.069,0,.10))
        for n,(x,z) in (("sho",(.180,.995)),("elb",(.211,.843)),("wri",(.248,.657)),("han",(.257,.600))): J[n+k]=V((s*x,0,z))
    JN=V((0,0,1.15))
DSH={k:J["sho"+k]-JM["sho"+k] for k in "LR"}
_solve=solve
def solve(p):
    if FEM:
        p=dict(p)
        for k in "LR":
            if "h"+k in p: p["h"+k]=tuple(V(p["h"+k])+V((p.get("hsx",HS[0])*(1 if k=="L" else -1),0,DSH[k].z+p.get("hsz",HS[1]))))
    return _solve(p)
