s=open('fb.py').read()
s=s.replace('LC={"m":[0.126,0.126,0.122','LC={"m":[0.122,0.123,0.121').replace('(0.94 if sex=="m" else 0.90)','(0.86 if sex=="m" else 0.88)')
s=s.replace('return Vector((s*(ax+sh)+(x-s*ax)*r, y*r, z+zs(sex,1.0)))','''dx=x-s*ax; cl=lambda q,m: q+max(-m,min(m,q))*(r-1)   # scale near the arm, only translate far from it (mage orb)
        if abs(dx)>0.11 and z>1.1: return Vector((x+s*sh, y, z+zs(sex,1.0)))
        return Vector((s*(ax+sh)+cl(dx,0.09), cl(y,0.09), z+zs(sex,1.0)))''')
s=s.replace('if z>1.07:   ','if z>1.07 and g!="scarf":   ')
open('fb.py','w').write(s)
t=open('refit.py').read()
t=t.replace("    v0=len(o.data.vertices); sp=prep(o)\n",'''    v0=len(o.data.vertices); sp=prep(o); fixup(o,n,slot)
''').replace('res={}; bad=[]','''res={}; bad=[]
def fixup(o,n,slot):
    ks=o.data.shape_keys.key_blocks if o.data.shape_keys else []; gr=groups(o)
    if slot in("top","outfit"):                  # sleeve tops were level with the body arm caps: lift them clear
        for k in ks:
            for i,g in enumerate(gr):
                if g.startswith("upper_arm") and k.data[i].co.z>1.04 and abs(k.data[i].co.x)<0.34: k.data[i].co.z+=0.015
    if n in("hat_warrior_helmet","hat_ranger_hood"):   # glowing brow strip / visor up, so the eyes show under it
        dz=0.04 if "warrior" in n else 0.055
        vs={v for p in o.data.polygons if any(t in o.data.materials[p.material_index].name.lower() for t in("glow","orange","lime")) for v in p.vertices}
        print(n,"strip verts",len(vs),[m.name for m in o.data.materials])
        for k in ks:
            for i in vs: k.data[i].co.z+=dz''')
t=t.replace('floor=.005)','floor=.005)',1)
open('refit.py','w').write(t)
s=open('fb.py').read()
s=s.replace('    f=rigid or deform\n','''    f=rigid or deform
    if o.name.startswith("hat_"): gr=["scarf" if g=="spine" else g for g in gr]   # scarf follows the shoulders, not the neck
'''); open('fb.py','w').write(s)
m=open('facemaps.py').read()
a=m.index('"bright"'); b=m.index('"cool"')
m=m[:a]+'''"bright":    ["....bbb........bbb....",
              "....bbb........bbb....",
              Z0,
              "..KKKKKK......KKKKKK..",
              "..KWWKKK......KWWKKK..",
              "...WWIIK......KWWIIK..",
              "...KIIIK......KIIIK...",
              Z0,
              ".........LLLL.........",
              ".........LLLL.........",
              Z0],
'''+m[b:]
m=m.replace('''              "...mmmmm......mmmmm...",
              "....KKKK......KKKK....",
              "....KIIK......KIIK....",''','''              Z0,
              "...KKKKKK....KKKKKK...",
              "....WKKW......WKKW....",
              "....WKKW......WKKW....",''').replace('''              "...bbbbbb....bbbbbb...",
              Z0,
              Z0,''','''              "...bbbbbb....bbbbbb...",
              Z0,''')
m=m.replace('''              "....WKKW......WKKW....",
              Z0,''','''              "....WKKW......WKKW....",
              Z0,''')
open('facemaps.py','w').write(m)
t=open('l_fit.py').read().replace('messy_medium_uh','side_part_uh'); open('l_fit.py','w').write(t)
