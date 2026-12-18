# pose library: global bone deforms -> keyed matrix_basis. Character faces -Y, its right hand is at -X.
V=Vector; I3=Matrix.Identity(3)
def nv(a): return V(a).normalized()
def eul(rx=0,ry=0,rz=0): return (Matrix.Rotation(math.radians(rz),3,'Z')@Matrix.Rotation(math.radians(ry),3,'Y')@Matrix.Rotation(math.radians(rx),3,'X'))
def TRS(J,Q,P): return Matrix.Translation(P)@Q.to_4x4()@Matrix.Translation(-V(J))      # rest point J goes to P
def frame(d,f):
    z=nv(d); x=V(f).cross(z); x=x.normalized() if x.length>1e-4 else z.orthogonal().normalized(); y=z.cross(x); return Matrix((x,y,z)).transposed()
def ik(A,T,l1,l2,pole):
    d=T-A; L=min(d.length,(l1+l2)*0.998); L=max(L,abs(l1-l2)+.01); u=d.normalized(); T=A+u*L
    a=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(0,l1*l1-a*a)); p=V(pole)-u*V(pole).dot(u); p=p.normalized(); return A+u*a+p*h,T,p
PX=1/(C40*PXU)                                   # world z for 1 screen px
JH=V((0,0,.72)); JS=V((0,0,.82)); JN=V((0,0,1.17)); ANCH=V((0,0,1.36+4*PX))
J={}
for s,k in ((1,"L"),(-1,"R")):
    J["hip"+k]=V((s*.108,0,.64)); J["kne"+k]=V((s*.118,0,.366)); J["ank"+k]=V((s*.122,0,.10))
    J["sho"+k]=V((s*.262,0,1.05)); J["elb"+k]=V((s*.290,0,.898)); J["wri"+k]=V((s*.318,0,.712)); J["han"+k]=V((s*.327,0,.655))
SW_A=nv((-.309,.173,.935)); SW_N=nv((-.049,-.985,.166)); SW_C=V((-.41688,.02805,.89465)); GRIP=SW_C-SW_A*.27
def solve(p):
    """p: pose dict -> {bone: 4x4 global deform}, extra points"""
    D={}; g=lambda k,d: p.get(k,d)
    ln=lambda t: eul(-t[0],t[1],t[2]); Qh=ln(g("hipQ",(0,0,0))); Qs=ln(g("spineQ",g("hipQ",(0,0,0)))); Qn=g("headQ",I3)
    D["hips"]=TRS(JH,Qh,JH+V(g("pel",(0,0,0)))); D["spine"]=TRS(JS,Qs,D["hips"]@JS+V(g("chest",(0,0,0)))); D["head"]=TRS(JN,Qn,D["spine"]@JN+V(g("neck",(0,0,0)))); D["head_anchor"]=D["head"]
    for s,k in ((1,"L"),(-1,"R")):
        A=D["hips"]@J["hip"+k]; H,K,F=J["hip"+k],J["kne"+k],J["ank"+k]; T=V(g("ft"+k,tuple(F))); pole=g("kp"+k,(s*.15,-1,0))
        M,T2,f=ik(A,T,(K-H).length,(F-K).length,pole); f0=V((0,-1,0))
        D["upper_leg."+k]=TRS(H,frame(M-A,f)@frame(K-H,f0).transposed(),A); D["lower_leg."+k]=TRS(K,frame(T2-M,f)@frame(F-K,f0).transposed(),M)
        D["foot."+k]=TRS(F,eul(*g("fq"+k,(0,0,0))),T2)
        A=D["spine"]@J["sho"+k]; H,K,F=J["sho"+k],J["elb"+k],J["wri"+k]; T=V(g("h"+k,tuple(D["spine"]@F))); pole=g("ep"+k,(s*.4,1,0))
        M,T2,f=ik(A,T,(K-H).length,(F-K).length,pole); f=-f
        D["upper_arm."+k]=TRS(H,frame(M-A,f)@frame(K-H,f0).transposed(),A); D["lower_arm."+k]=TRS(K,frame(T2-M,f)@frame(F-K,f0).transposed(),M); D["hand."+k]=TRS(F,D["lower_arm."+k].to_3x3(),T2)
    if "sw" in p:
        u=nv(p["sw"]); n=V(g("swn",(0,-1,.3))); D["weapon"]=TRS(GRIP,frame(u,n)@frame(SW_A,SW_N).transposed(),D["hand.R"]@J["hanR"])
    else: D["weapon"]=D["hand.R"]
    return D
ORDER=["hips","spine","head","head_anchor"]+[f"{b}.{k}" for k in "LR" for b in("upper_arm","lower_arm","hand")]+["weapon"]+[f"{b}.{k}" for k in "LR" for b in("upper_leg","lower_leg","foot")]
def key(arm,D,fr):
    for b in ORDER:
        pb=arm.pose.bones[b]; R=pb.bone.matrix_local; par=pb.parent; L=(D[par.name].inverted() if par else Matrix())@D[b]
        pb.rotation_mode='QUATERNION'; pb.matrix_basis=R.inverted()@L@R
        pb.keyframe_insert("location",frame=fr); pb.keyframe_insert("rotation_quaternion",frame=fr)
def px(co,d):
    """world point of the unrotated character -> pixel in direction d"""
    c=Matrix.Rotation(math.radians(DIRS[d]),3,'Z')@V(co); return 64+c.x*PXU,116-(c.z*C40+c.y*S40)*PXU
