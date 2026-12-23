SEL="pixie bob long_straight high_ponytail side_ponytail twin_tails braid wavy_long space_buns half_shaved".split()

# ---- hair: 20 styles from shared helpers. SEL (list of names) is defined in a prefix file ----
C={"black":toon("hair_black",7),"brown":toon("hair_brown",4),"blonde":toon("hair_blonde",10),"red":toon("hair_red",24),
   "ice":toon("hair_ice",13),"silver":toon("hair_silver",22),"blonde_dk":toon("hair_blonde_dk",12),"red_dk":toon("hair_red_dk",25),
   "silver_dk":toon("hair_silver_dk",23),"cy":glow("glow_cyan",28),"lime":glow("glow_lime",29)}
def ring(mat,c,rad,th=0.03,axis=(0,0,1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=rad,depth=th,location=c); o=bpy.context.object
    o.rotation_euler=Vector((0,0,1)).rotation_difference(Vector(axis).normalized()).to_euler()
    bpy.ops.object.transform_apply(location=False,rotation=True); return obj_from_op(mat)
def tufts(mat,lst):  # short tufts that droop: (theta,phi,L,r) leaning downward
    return spikes(mat,[(t,p,L,r,(0,0,-0.8)) for t,p,L,r in lst])
def curtain(mat,x,y0,y1,z0,z1,w=0.05):
    return box(mat,(x,(y0+y1)/2,(z0+z1)/2),(w,y1-y0,z1-z0))
def wave(mat,s,y,z0,z1,amp=0.025,r=0.05):
    P=[]; n=int((z0-z1)/0.055)+1
    for k in range(n):
        z=z0-(z0-z1)*k/(n-1); x=s*(0.215+amp*math.sin(k*1.9)); P.append(ball(mat,(x,y,z),(2*r*0.8,2*r*1.4,2*r*1.1),seg=6,rings=4))
    return P
def S_buzz_cut():   return [cap(C["black"],1.47,1.33,1.22,t=0.014)]
def S_crew_cut():   return [cap(C["black"],1.48,1.33,1.22,t=0.03), ball(C["black"],(0,-0.14,1.56),(0.2,0.12,0.08))]
def S_undercut():
    return [cap(C["blonde_dk"],1.47,1.30,1.22,t=0.012), cap(C["blonde"],1.47,1.49,1.45,t=0.055),
            ball(C["blonde"],(0.02,-0.12,1.6),(0.3,0.16,0.1)), ball(C["blonde"],(0,0.06,1.63),(0.3,0.24,0.08))]
def S_mohawk():
    sp=[(0,40,0.14,0.05),(0,62,0.18,0.055),(0,84,0.2,0.055),(180,72,0.19,0.055),(180,50,0.16,0.05),(180,28,0.12,0.045)]
    return [cap(C["red_dk"],1.47,1.33,1.22,t=0.012)]+spikes(C["red"],sp)
def S_spiky():
    sp=[(t,p,L,0.055) for t,p,L in ((0,55,0.13),(40,48,0.13),(-40,48,0.13),(80,30,0.12),(-80,30,0.12),(130,40,0.13),(-130,40,0.13),(180,40,0.13),
        (20,78,0.15),(-20,78,0.15),(160,72,0.15),(90,62,0.14),(-90,62,0.14))]
    return [cap(C["ice"],1.48,1.32,1.22,t=0.03)]+spikes(C["ice"],sp)
def S_slick_back():
    return [cap(C["blonde"],1.50,1.34,1.20,t=0.035,sz=1.03,cy=0.015), ball(C["blonde"],(0,-0.02,1.6),(0.3,0.38,0.12)), ball(C["blonde"],(0,0.17,1.3),(0.3,0.12,0.16))]
def S_side_part():
    return [cap(C["brown"],1.47,1.33,1.22,t=0.035), ball(C["brown"],(-0.09,-0.16,1.47),(0.2,0.1,0.12)), ball(C["brown"],(-0.04,-0.12,1.55),(0.24,0.14,0.1)),
            ball(C["brown"],(0.1,-0.12,1.58),(0.16,0.12,0.08))]
def S_messy_medium():
    return [cap(C["red"],1.46,1.26,1.18,t=0.04)]+tufts(C["red"],[(t,p,0.11,0.05) for t,p in ((-30,30),(0,32),(30,30),(70,10),(-70,10),(110,5),(-110,5),(150,10),(-150,10),(180,20),(60,55),(-60,55),(170,60))])
def S_man_bun():
    return [cap(C["black"],1.49,1.34,1.22,t=0.025), ball(C["black"],hpt(180,52,1.2),(0.15,0.15,0.14)), ring(C["cy"],hpt(180,48,1.08),0.05,0.03,(0,1,0.7))]
def S_dreadlocks():
    P=[cap(C["brown"],1.47,1.30,1.22,t=0.03)]
    for t in (55,80,105,130,155,180,-155,-130,-105,-80,-55):
        b=hpt(t,5,1.08); o=Vector((b.x*1.25,b.y*1.25,0.98)); P.append(seg(C["brown"],b,o,0.028,0.022,5))
    for t in (-25,0,25): b=hpt(t,40,1.1); P.append(seg(C["brown"],b,b+Vector((0,-0.05,-0.08)),0.026,0.02,5))
    return P
def S_pixie():
    return [cap(C["silver"],1.48,1.30,1.22,t=0.03)]+spikes(C["silver"],[(t,48,0.11,0.05,(0.5*math.copysign(1,t+1),-0.2,-1.0)) for t in (-35,-12,12,35)])
def S_bob():
    return [cap(C["black"],1.44,1.22,1.18,t=0.045,sx=1.1)]
def S_long_straight():
    P=[cap(C["blonde"],1.46,1.24,1.2,t=0.035)]
    for s in (1,-1): P+= [curtain(C["blonde"],s*0.225,-0.12,0.16,0.98,1.36,w=0.05)]
    P.append(curtain(C["blonde"],0,0.17,0.23,0.95,1.36,w=0.42))
    return P
def S_high_ponytail():
    pts=[(0,0.14,1.56),(0,0.27,1.62),(0,0.39,1.52),(0,0.43,1.36),(0,0.40,1.2)]
    return [cap(C["red"],1.48,1.32,1.22,t=0.03)]+tail(C["red"],pts,[0.055,0.07,0.065,0.05,0.032])+[ring(C["cy"],(0,0.14,1.58),0.06,0.03,(0,1,0.5))]
def S_side_ponytail():
    pts=[(0.2,-0.02,1.46),(0.28,-0.08,1.32),(0.29,-0.12,1.14),(0.27,-0.13,0.98)]
    return [cap(C["brown"],1.48,1.32,1.22,t=0.03)]+tail(C["brown"],pts,[0.06,0.06,0.05,0.032])+[ring(C["cy"],(0.24,-0.05,1.4),0.06,0.03,(1,-0.5,-1))]
def S_twin_tails():
    P=[cap(C["ice"],1.48,1.32,1.22,t=0.03)]
    for s in (1,-1):
        pts=[(s*0.18,0.04,1.52),(s*0.3,0.06,1.46),(s*0.34,0.05,1.28),(s*0.33,0.02,1.08),(s*0.3,0.0,0.94)]
        P+=tail(C["ice"],pts,[0.05,0.06,0.055,0.045,0.03])+[ring(C["cy"],(s*0.2,0.045,1.52),0.055,0.03,(s,0,-0.3))]
    return P
def S_braid():
    pts=[(0.17,0.06,1.32),(0.22,-0.08,1.18),(0.19,-0.15,1.04),(0.17,-0.17,0.9)]
    return [cap(C["blonde"],1.48,1.30,1.2,t=0.032)]+braid(C["blonde"],pts,0.038,3)+[ring(C["cy"],(0.17,-0.17,0.93),0.04,0.03)]
def S_wavy_long():
    P=[cap(C["brown"],1.46,1.24,1.2,t=0.04)]
    for s in (1,-1): P+=wave(C["brown"],s,-0.02,1.34,0.96)
    P+=[ball(C["brown"],(x,0.17,z),(0.14,0.1,0.12),seg=6,rings=4) for x in (-0.12,0,0.12) for z in (1.28,1.16,1.04)]
    return P
def S_space_buns():
    P=[cap(C["red"],1.47,1.30,1.2,t=0.03)]
    for s in (1,-1): P+=[ball(C["red"],hpt(s*58,52,1.42),(0.18,0.18,0.18)), ring(C["cy"],hpt(s*58,52,1.17),0.065,0.03,hpt(s*58,46)-HC)]
    return P
def S_half_shaved():
    P=[cap(C["silver_dk"],1.47,1.30,1.22,t=0.012,keep=lambda c:c.x<0.02),
       cap(C["silver"],1.46,1.22,1.2,t=0.045,keep=lambda c:c.x>-0.04),
       ball(C["silver"],(0.12,-0.12,1.5),(0.2,0.14,0.14))]
    for z in (1.34,1.42): P.append(box(C["lime"],(-0.215,-0.02,z),(0.03,0.09,0.024),rot=(0,-25,0)))
    return P
STY={k[2:]:v for k,v in globals().items() if k.startswith("S_")}
meta={}
for name in SEL:
    o=finish(STY[name](),f"hair_{name}",under_hat=True,fem=fem_hair); PARTS[f"hair_{name}"]=o; write_part(o,"hair",name); meta[name]=tris(o)
print("META:"+json.dumps({"tris":meta,"keys":[k.name for k in o.data.shape_keys.key_blocks],"anchor_s_upright":anchor(),"model_secs":round(time.time()-T0,1)}),flush=True)
for sex in ("m","f"):
    set_sex(sex)
    for name in SEL: render_head(sex,"hair",name)
