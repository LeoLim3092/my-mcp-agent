t=open('refit.py').read()
t=t.replace('dz=0.04 if "warrior" in n else 0.085','dz,dy=(0.025,0.03) if "warrior" in n else (0.05,0.045)').replace('k.data[i].co.z+=dz\n','k.data[i].co.z+=dz; k.data[i].co.y+=dy\n')
a=t.index('        b=ks["Basis"].data; c=0'); b=t.index('for n,f in files.items()')
t=t[:a]+'''        b=ks["Basis"].data
        for i in {v for p in o.data.polygons if "sand_dk" in o.data.materials[p.material_index].name for v in p.vertices}: b[i].co.x*=1.42
    if n=="outfit_ranger":                       # vest top was coplanar with the suit top: black self-shadow
        for i in {v for p in o.data.polygons if "ranger_sand" in o.data.materials[p.material_index].name for v in p.vertices}:
            for k in ks:
                if k.data[i].co.z>1.10: k.data[i].co.z+=0.02
'''+t[b:]
open('refit.py','w').write(t)
s=open('fb.py').read()
s=s.replace("        sp+=1; P[i][0]=","        if np.abs(F[i]-B[i]).max()<1e-5: P[i]=B[i]; continue      # rigid in the old file (orb, weapons)\n        sp+=1; P[i][0]=").replace('(0.86 if sex=="m" else 0.88)','(0.80 if sex=="m" else 0.84)')
open('fb.py','w').write(s)
s=open('body.py').read()
s=s.replace('d=rekey(body)','''for v,g in zip(body.data.vertices,groups(body)):
    if g.startswith("upper_arm") and v.co.z>1.03: v.co.z-=0.03; v.co.y*=0.85      # keep arm caps under every sleeve
d=rekey(body)''')
open('body.py','w').write(s)
s=open('sh_rest.py').read()
s=s.replace('n=len(REST)','PF["gloves_tech_gauntlet"]=["white","gun","cyan"]; PF["hat_headset_band"]=["white","gun","lime"]\nn=len(REST)'); open('sh_rest.py','w').write(s)
