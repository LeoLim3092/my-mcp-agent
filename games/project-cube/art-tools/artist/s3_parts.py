arm=bpy.data.objects["Armature"]
gm=toon("gunmetal",17); red=toon("darkred",25); stl=toon("steel",20); org=glow("glow_orange",27)
# helmet: open-face shell
bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=0.25,location=(0,0.02,1.39))
h=bpy.context.object; h.scale=(1.0,1.0,0.92); bpy.ops.object.transform_apply(scale=True)
bm=bmesh.new(); bm.from_mesh(h.data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().y<-0.06 and f.calc_center_median().z<1.47],context='FACES')
bm.to_mesh(h.data); bm.free()
sol=h.modifiers.new("s",'SOLIDIFY'); sol.thickness=0.03; bpy.ops.object.modifier_apply(modifier="s")
h.data.materials.append(gm); vg=h.vertex_groups.new(name="head"); vg.add(range(len(h.data.vertices)),1,'REPLACE')
P=[h, prim("cube",(0,0.02,1.62),(0.07,0.36,0.08),red,"head",bevel=0.015),          # crest
   prim("cube",(0,-0.215,1.47),(0.3,0.04,0.045),org,"head"),                        # brow visor strip
   prim("cube",(0,0,0.97),(0.44,0.3,0.36),gm,"spine",bevel=0.05),                    # chest plate
   prim("cube",(0,-0.155,1.0),(0.16,0.03,0.04),org,"spine"),                         # chest glow
   prim("cube",(0,0.22,1.0),(0.3,0.16,0.3),gm,"spine",bevel=0.03),                   # power pack
   prim("cube",(0.08,0.31,1.0),(0.05,0.03,0.2),org,"spine"),prim("cube",(-0.08,0.31,1.0),(0.05,0.03,0.2),org,"spine"),
   prim("cube",(0,0,0.73),(0.34,0.25,0.16),red,"hips",bevel=0.03)]                   # cloth faulds
for s,x in (("L",1),("R",-1)):
    P+=[prim("sphere",(0.3*x,0,1.1),(0.34,0.32,0.24),gm,"upper_arm."+s,seg=10,rings=6),   # pauldron
        prim("cube",(0.3*x,0,1.0),(0.3,0.28,0.05),red,"upper_arm."+s),                   # trim
        prim("cube",(0.27*x,0,0.74),(0.15,0.15,0.18),gm,"lower_arm."+s,bevel=0.02),       # gauntlet
        prim("cube",(0.285*x,0,0.61),(0.15,0.15,0.12),gm,"hand."+s,bevel=0.02),           # fist plate
        prim("cube",(0.1*x,-0.02,0.6),(0.15,0.2,0.18),gm,"hips",bevel=0.02),               # tasset
        prim("cube",(0.09*x,0,0.46),(0.17,0.18,0.16),gm,"upper_leg."+s,bevel=0.02),       # thigh
        prim("cube",(0.09*x,-0.03,0.16),(0.18,0.27,0.3),gm,"lower_leg."+s,bevel=0.03),    # boot
        prim("cube",(0.09*x,0,0.3),(0.19,0.21,0.05),red,"lower_leg."+s)]                  # boot cuff
out=join(P,"outfit_warrior"); rig(out,arm)
save("/output/part_outfit_warrior.blend"); t_out=tris(out)
bpy.data.objects.remove(out,do_unlink=True)
# plasma greatsword in right hand (-X), tip up and outward
W=[prim("cyl",(0,0,0),(0.05,0.05,0.2),red,"weapon"),
   prim("cube",(0,0,0.12),(0.26,0.07,0.05),gm,"weapon",bevel=0.01),
   prim("cube",(0,0,0.52),(0.14,0.035,0.76),stl,"weapon"),
   prim("cube",(0.085,0,0.52),(0.035,0.04,0.76),org,"weapon"),prim("cube",(-0.085,0,0.52),(0.035,0.04,0.76),org,"weapon"),
   prim("cube",(0,0,0.93),(0.1,0.04,0.08),org,"weapon",rot=(0,45,0))]
wp=join(W,"weapon_warrior")
wp.matrix_world=Matrix.Translation((-0.29,-0.02,0.6))@Matrix.Rotation(math.radians(-18),4,'Y')@Matrix.Rotation(math.radians(-10),4,'X')
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); rig(wp,arm)
save("/output/part_weapon_warrior.blend")
b=bpy.data.objects["Body"]
print("META:"+json.dumps({"tris_outfit":t_out,"tris_weapon":tris(wp),"tris_body":tris(b),"tris_total":t_out+tris(wp)+tris(b)}))
