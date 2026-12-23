# faces: pixel maps in the S view, projected along the camera ray onto the head ellipsoid (flat 3D plates)
HEX="F6D3B3 E0A882 B97A5A 7E4A38 8A5A3A 6A4028 44281A 4A4552 2F2B36 1C1A22 E8C872 C49A48 8E6A2E C8D2E0 9AA6BA 6A7488 6E7480 4C525E 30343E A9B3BE 7C8794 F2F4F6 CDD3DA 9AA3AE B23A3A 862A30 561C24 FF7A00 00E5FF 8CFF00 2A1C20 1A2030".split()
def lin(c): return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
def flat(i):
    n=f"face_flat_{i:02d}"
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new("ShaderNodeOutputMaterial"); e=nt.nodes.new("ShaderNodeEmission"); h=HEX[i]
    e.inputs[0].default_value=(*[lin(int(h[k:k+2],16)/255) for k in (0,2,4)],1); g=nt.nodes.new("ShaderNodeNewGeometry"); x=nt.nodes.new("ShaderNodeMixShader"); t=nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(g.outputs["Backfacing"],x.inputs[0]); nt.links.new(e.outputs[0],x.inputs[1]); nt.links.new(t.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs[0]); return m
KEY={"B":6,"b":5,"K":9,"k":8,"W":21,"w":22,"S":24,"s":25,"M":3,"m":2,"L":24,"l":25,"T":21,"C":28,"G":17,"g":16,"D":18,"F":3,"I":4,"V":15,"v":14,"R":25,"Y":11,"y":12,"H":0}
ROW0=49.0; COL0=53
from mathutils.bvhtree import BVHTree
_b=bpy.data.objects["Body"]; BVH=BVHTree.FromPolygons([tuple(v.co) for v in _b.data.vertices],[tuple(p.vertices) for p in _b.data.polygons])
def hit(px,py,off,deg=0):
    """pixel corner in the view with the root turned by deg -> point on the head mesh, lifted toward the camera"""
    R=Matrix.Rotation(math.radians(-deg),3,"Z"); x=(px-64)/PXU; u=(116-py)/PXU; d=Vector((0,C40,-S40)); p=R@(Vector((x,u*S40,u*C40))-d*5); d=R@d
    h=BVH.ray_cast(p,d)[0]
    return h-d*off if h and h.z>1.14 else None
CEN=Vector((0,0,1.36))
VIEWS=[(None,0,COL0,ROW0),("profile_sw",-45,51,48),("profile",-90,51,44)]
def make_face(name,maps):
    """three plate sets (S, SW, W). Unused sets are folded into the head centre; a key swaps the set."""
    bm=bmesh.new(); mats=[]; own=[]; off=0
    for vi,((kn,deg,c0,r0),rs) in enumerate(zip(VIEWS,maps)):
        vc={}
        for r,line in enumerate(rs):
            for c,ch in enumerate(line):
                if ch==".": continue
                i=KEY[ch]
                if i not in mats: mats.append(i)
                vs=[]
                for k in ((c,r+1),(c+1,r+1),(c+1,r),(c,r)):
                    if k not in vc:
                        h=hit(c0+k[0],r0+k[1],0.012,deg); vc[k]=bm.verts.new(h) if h else None
                        if h: own.append((vi,h.copy()))
                    vs.append(vc[k])
                if None in vs: off+=1; continue
                bm.faces.new(vs).material_index=mats.index(i)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for i in mats: me.materials.append(flat(i))
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    for v,(vi,h) in zip(me.vertices,own): v.co=h if vi==0 else CEN
    o.vertex_groups.new(name="head").add(range(len(me.vertices)),1,'REPLACE'); o.modifiers.new("Armature",'ARMATURE')
    d=rekey(o,floor=.015)
    for vi,(kn,*_) in enumerate(VIEWS):
        if kn:
            k=o.shape_key_add(name=kn,from_mix=False); k.value=0
            for kv,(w,h) in zip(k.data,own): kv.co=h if w==vi else CEN
    if off: print("off head",name,off)
    return o
