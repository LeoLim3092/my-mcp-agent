
# ---- hats and earrings ----
gm=toon("gunmetal",16); gmd=toon("gunmetal_dk",18); stl=toon("steel",19); red=toon("beanie_red",24); redd=toon("beanie_red_dk",25)
gold=toon("gold",10); cyn=glow("glow_cyan",28); lime=glow("glow_lime",29); org=glow("glow_orange",27)
def torus(mat,loc,R,r,rot=(90,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=10,minor_segments=4,location=loc,rotation=[math.radians(a) for a in rot])
    return obj_from_op(mat)
def H_cap_visor():
    return [cap(gm,1.51,1.43,1.36,t=0.07,sz=1.02), box(gmd,(0,-0.27,1.51),(0.3,0.12,0.035),rot=(12,0,0)),
            box(cyn,(0,-0.235,1.575),(0.16,0.02,0.03),rot=(-35,0,0)), ball(gmd,(0,0,1.68),(0.06,0.06,0.04),seg=6,rings=3)]
def H_headset_band():
    P=[]; pts=[hpt(90,p,1.24) for p in range(0,181,20)]
    for a,b in zip(pts,pts[1:]): P.append(seg(stl,a,b,0.026,0.026,4))
    for s in (1,-1):
        P.append(seg(gm,(s*0.21,0,1.33),(s*0.28,0,1.33),0.075,0.075,8))
        P.append(seg(lime,(s*0.279,0,1.33),(s*0.29,0,1.33),0.035,0.035,8))
    P+= [seg(gmd,(-0.27,-0.03,1.31),(-0.16,-0.2,1.3),0.016,0.016,4), ball(lime,(-0.15,-0.21,1.3),(0.04,0.04,0.04),seg=6,rings=4)]
    return P
def H_beanie():
    return [cap(red,1.48,1.38,1.32,t=0.07,sz=1.1), cap(redd,1.465,1.36,1.30,t=0.095,keep=lambda c:c.z<1.5-0.06*max(0,c.y/0.2)),
            box(org,(0.13,-0.24,1.49),(0.05,0.02,0.03))]
def E_studs():
    return [box(stl,(s*0.222,-0.01,1.29),(0.036,0.036,0.036)) for s in (1,-1)]
def E_hoops():
    return [torus(gold,(s*0.228,-0.01,1.245),0.042,0.016) for s in (1,-1)]
def E_cyber_ear_cuff():
    return [box(gm,(-0.222,0.0,1.33),(0.034,0.09,0.11)), box(cyn,(-0.24,-0.01,1.33),(0.008,0.032,0.08)),
            seg(gm,(-0.225,0.03,1.38),(-0.25,0.07,1.47),0.016,0.0,4), box(stl,(0.222,-0.01,1.29),(0.034,0.034,0.034))]
def fem_hat(c):
    if c.z>1.45: c.z+=0.01      # room for the female hair key's extra crown volume
    return c
meta={}
for slot,fn,fem in [("hat",k[2:],fem_hat) for k in ("H_cap_visor","H_headset_band","H_beanie")]+[("earrings",k[2:],None) for k in ("E_studs","E_hoops","E_cyber_ear_cuff")]:
    o=finish(globals()[("H_" if slot=="hat" else "E_")+fn](),f"{slot}_{fn}",fem=fem); PARTS[f"{slot}_{fn}"]=o; write_part(o,slot,fn); meta[f"{slot}_{fn}"]=tris(o)
print("META:"+json.dumps({"tris":meta,"anchor_s_upright":anchor(),"model_secs":round(time.time()-T0,1)}),flush=True)
for sex in ("m","f"):
    set_sex(sex)
    for k in PARTS: s,i=k.split("_",1); render_head(sex,s,i)
