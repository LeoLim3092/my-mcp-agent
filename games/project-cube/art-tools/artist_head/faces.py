
# ---- faces: model, write part files, render raw for their sex ----
skin=toon("skin1",1); eye=toon("eye",9); brow=toon("hair_brow",6); white=toon("white",21)
mouth=toon("mouth",3); lip=toon("lip",25); scar=toon("scar",25); frk=toon("freckle",3)
gm=toon("gunmetal",17); cy=glow("glow_cyan",28)
def eyes(lid=0.0, big=False):
    """eye boxes that enclose the body's baked eye cubes (x .055-.095, y -.21..-.17, z 1.30-1.36)"""
    P=[]
    for s in (1,-1):
        w=0.06 if big else 0.05; h=0.08 if big else 0.07
        P.append(box(skin,(0.07*s,-0.19,1.333),(0.08,0.04,0.085)))  # skin patch hides the body's baked eye edges
        P.append(box(eye,(0.075*s,-0.19,1.33),(w,0.05,h)))
        if lid: P.append(box(skin,(0.075*s,-0.192,1.365-lid/2+0.006),(w+0.01,0.056,lid+0.012)))
        if big: P.append(box(white,(0.075*s+0.012*s,-0.214,1.345),(0.03,0.012,0.026)))
    return P
def brows(tilt=0, z=1.40, w=0.075, h=0.026, dz=0.0):
    return [face_box(brow,0.08*s,z+dz,w,h,d=0.03,tilt=tilt*s,out=0.012) for s in (1,-1)]
def mouth_line(w=0.06,h=0.022,z=1.262,mat=None):
    return [face_box(mat or mouth,0,z,w,h,d=0.03,out=0.012)]
FACES={
 "m":{
  "determined": lambda: eyes(lid=0.014)+brows(tilt=-22,dz=-0.005)+mouth_line(w=0.07),
  "calm":       lambda: eyes(lid=0.032)+brows(tilt=6,dz=0.01,h=0.024)+mouth_line(w=0.05),
  "scarred":    lambda: eyes(lid=0.018)+brows(tilt=-10)+mouth_line(w=0.06)+
                         [face_box(scar,-0.12,1.29,0.03,0.085,d=0.03,tilt=-35,out=0.012)],
  "grinning":   lambda: eyes(lid=0.012)+brows(tilt=10,dz=0.012)+
                         [face_box(mouth,0,1.258,0.10,0.036,d=0.03,out=0.012),face_box(white,0,1.268,0.08,0.02,d=0.03,out=0.018)],
  "visor_eye":  lambda: eyes(lid=0.02)+brows(tilt=-12)+mouth_line(w=0.06)+
                         [box(gm,(-0.08,-0.205,1.335),(0.09,0.05,0.09)),box(cy,(-0.08,-0.233,1.335),(0.05,0.012,0.045))],
 },
 "f":{
  "bright":       lambda: eyes(big=True)+brows(tilt=8,dz=0.02,h=0.022)+mouth_line(w=0.045,mat=lip),
  "cool":         lambda: eyes(lid=0.04)+brows(tilt=-4,dz=0.002)+mouth_line(w=0.04,mat=lip),
  "freckled":     lambda: eyes(big=True)+brows(tilt=5,dz=0.015)+mouth_line(w=0.05,mat=lip)+
                           [face_box(frk,x,z,0.03,0.022,d=0.03,out=0.012) for x,z in ((0.12,1.29),(0.155,1.305),(-0.12,1.29),(-0.155,1.305))],
  "fierce":       lambda: eyes(lid=0.022)+brows(tilt=-28,dz=-0.004,h=0.028)+mouth_line(w=0.05,mat=lip),
  "cyber_tattoo": lambda: eyes(lid=0.012)+brows(tilt=4,dz=0.01)+mouth_line(w=0.045,mat=lip)+
                           [face_box(cy,0.125,1.275,0.03,0.07,d=0.03,out=0.014),face_box(cy,0.15,1.255,0.045,0.024,d=0.03,out=0.014)],
 }}
meta={}
for sex,fs in FACES.items():
    for item,fn in fs.items():
        o=finish(fn(),f"face_{item}"); PARTS[f"face_{item}"]=o; write_part(o,"face",item); meta[f"{sex}_{item}"]=tris(o)
for sex,fs in FACES.items():
    set_sex(sex)
    for item in fs: render_head(sex,"face",item)
with bpy.data.libraries.load("/output/part_face_calm.blend") as (src,dst): content={"objects":list(src.objects),"armatures":list(src.armatures),"cameras":list(src.cameras),"meshes":list(src.meshes)}
print("META:"+json.dumps({"tris":meta,"file_content":content,"anchor_s_upright":anchor(),"secs":round(time.time()-T0,1)}))
