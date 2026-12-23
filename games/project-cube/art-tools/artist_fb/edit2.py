s=open('faces.py').read()
a=s.index('def hit('); b=s.index('def make_face(')
s=s[:a]+'''from mathutils.bvhtree import BVHTree
_b=bpy.data.objects["Body"]; BVH=BVHTree.FromPolygons([tuple(v.co) for v in _b.data.vertices],[tuple(p.vertices) for p in _b.data.polygons])
def hit(px,py,off):
    """S-view pixel corner -> point on the head mesh, lifted toward the camera (keeps its S pixel)"""
    x=(px-64)/PXU; u=(116-py)/PXU; d=Vector((0,C40,-S40)); p=Vector((x,u*S40,u*C40))-d*5
    h=BVH.ray_cast(p,d)[0]
    return h-d*off if h and h.z>1.14 else None
def add_profile(o):
    """W-view cheat key: slide the near half of the face 24 deg round the head, so one eye reads in profile"""
    k=o.shape_key_add(name="profile",from_mix=False); n=0
    for kv,v in zip(k.data,o.data.vertices):
        x,y,z=v.co
        if x>0.005:
            t=math.radians(24)*min(1,max(0.0,x/0.04)); t=max(t,math.radians(12)); r=Vector((x,y,0))
            kv.co=Vector((x*math.cos(t)-y*math.sin(t), y*math.cos(t)+x*math.sin(t), z)); n+=1
    return n
'''+s[b:]
s=s.replace('nt.links.new(e.outputs[0],o.inputs[0]); return m','''g=nt.nodes.new("ShaderNodeNewGeometry"); x=nt.nodes.new("ShaderNodeMixShader"); t=nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(g.outputs["Backfacing"],x.inputs[0]); nt.links.new(e.outputs[0],x.inputs[1]); nt.links.new(t.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs[0]); return m''').replace('0.008+0.004*li','0.004')
open('faces.py','w').write(s)
t=open('mkfaces.py').read().replace('floor=.015);','floor=.015); add_profile(o);'); open('mkfaces.py','w').write(t)
t=open('render.py').read().replace('            for ob in sc.objects:\n','            if nm[:4]=="face": setk(o,profile=float(d=="w"))\n            for ob in sc.objects:\n'); open('render.py','w').write(t)
t=open('pix.py').read().replace('pal,outline=not fc); MEM[k]=a;','pal,outline=not fc)\n    if fc: a=a*(load_rgba(FB+f"raw_{sex}_{st5(\'body_base\',d)}.png")[...,3:]>0.5)\n    MEM[k]=a;'); open('pix.py','w').write(t)
