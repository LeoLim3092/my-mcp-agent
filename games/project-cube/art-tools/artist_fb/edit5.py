t=open('refit.py').read()
t=t.replace('else 0.055','else 0.085').replace('''            for i in vs: k.data[i].co.z+=dz''','''            for i in vs: k.data[i].co.z+=dz
    if n=="hat_ranger_hood":                     # male scarf was narrower than the new vest neck
        b=ks["Basis"].data; c=0
        for i in range(len(b)):
            if b[i].co.z<1.215: b[i].co.x*=1.30; c+=1
        print("scarf verts widened",c)''')
open('refit.py','w').write(t)
