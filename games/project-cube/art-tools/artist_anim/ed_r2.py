import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
def ed(f,rs):
    s=open(f,newline='').read()
    for a,b in rs: assert s.count(a)==1,(f,a[:50],s.count(a)); s=s.replace(a,b)
    open(f,'w',newline='').write(s)
ed('fx_mage.py',[
('(-1,0,-1))])\n','(-1,0,-1))])["tip"]=list(t2)\n'),
(',(0,ico(t3,.04))]',']'),
('o4["tip"]=list(t4)','o4["tip"]=list(t4); o3["c"]=list(b3); o4["c"]=list(b4)\nfor _i in (2,3,4): bpy.data.objects[f"fx_attack_{_i:02d}"]["tipv"]=list(tip(P["attack_v"][_i])[0])'),
('if i>=1: parts+=ring(oc,.07+k*.3,6,.018,-i*.5)','if i>=1: mk(f"fx_skillorb_{i:02d}",ring(oc,.07+k*.3,6,.018,-i*.5))'),
('for a in("attack","skill"):','for a in("attack","attack_v","skill"):')])
s=open('rend_c.py',newline='').read().split('\n')
i0=next(i for i,l in enumerate(s) if 'if ORB and d=="nw"' in l)
s[i0]='''            dO=Vector()
            if ORB and a!="dead" and d in ("nw","w"):   # orb to the near shoulder (nw) and clear of the face (w); wx = world/screen x
                pb=arm.pose.bones["orb"]; o0=pb.matrix.translation.copy(); wx=root.rotation_euler.to_matrix().inverted()@Vector(({"nw":-.14,"w":.24}[d],0,0))
                arm.animation_data.action=None; pb.location.x+=wx.x-(.80 if d=="nw" else 0); pb.location.z-=wx.y; bpy.context.view_layer.update(); dO=pb.matrix.translation-o0'''
i1=next(i for i,l in enumerate(s) if l.strip()=='for o in fxo:'); i2=next(i for i,l in enumerate(s) if 'o.matrix_basis=best[1]' in l)
s[i1:i2+1]='''            for o in fxo:
                o.matrix_basis=Matrix.Translation(dO) if "skillorb" in o.name else Matrix()
                if CLS=="mage" and a=="attack":
                    tp=Vector(o["tipv" if d in VIEWV else "tip"])
                    if "c" not in o: o.matrix_basis=Matrix.Translation(tp-Vector(o["tip"])); continue
                    # bolt: one fixed screen heading per view, 22 px out in 03, 44 px in 04, pulled back to stay 4 px inside the cell
                    ux,uy=AIM[d]; T_=Vector((ux,uy*S40,uy*C40)).normalized(); Wm=arm.matrix_world.copy(); R0=Wm.to_3x3(); q0=(R0@Vector((0,-.77,-.64))).normalized().rotation_difference(T_).to_matrix(); tw=Wm@tp
                    for px_ in range(44 if i==4 else 22,0,-1):
                        Mw=Matrix.Translation(tw+T_*(px_/PXU))@(q0@R0).to_4x4()@Matrix.Translation(-Vector(o["c"])); P_=[Mw@v.co for v in o.data.vertices]; X_=[64+v.x*PXU for v in P_]; Y_=[116-(v.z*C40+v.y*S40)*PXU for v in P_]
                        if min(X_+Y_)>=4 and max(X_+Y_)<=123: break
                    o.matrix_basis=Wm.inverted()@Mw; print("bolt",st,px_,"tip",round(64+tw.x*PXU),round(116-(tw.z*C40+tw.y*S40)*PXU))'''.split('\n')
s='\n'.join(s)
for a,b in [('            act(a,i); deadyaw','            act("attack_v" if CLS=="mage" and a=="attack" and d in VIEWV else a,i); deadyaw'),
 ('if o.name==f"fx_{a}_{i:02d}"]','if o.name in (f"fx_{a}_{i:02d}",f"fx_{a}orb_{i:02d}")]'),
 ('ORD={}; T=[]','VIEWV=("s","n"); AIM=dict(s=(-.15,-1),sw=(-.8,-.6),w=(-.55,-.85),nw=(-1,.12),n=(-.93,.37))\nORD={}; T=[]')]:
    assert s.count(a)==1,a; s=s.replace(a,b)
open('rend_c.py','w',newline='').write(s)
t=open('sheets_c.py',newline='').read()
import re
for a,b in [('back=d=="n" or (d=="nw" and a in("dead","skill"));','back=d in("nw","n"); oback=d=="n" or (d=="nw" and a=="dead");'),
 ('                if back: m_=','                if oback: m_='),
 (' OV.setdefault(f"{a}_{d}",[]).append(int(m_.sum()))',''),
 ('                OV.setdefault(f"{a}_{d}",[]).append(int(((ob_','                pass\n            if 1:\n                OVL=((ob_') ]: 
    assert t.count(a)==1,a
t=t.replace('back=d=="n" or (d=="nw" and a in("dead","skill"));','back=d in("nw","n"); oback=d=="n" or (d=="nw" and a=="dead");').replace('                if back: m_=','                if oback: m_=').replace(' OV.setdefault(f"{a}_{d}",[]).append(int(m_.sum()))','')
L=t.split('\n'); j=next(i for i,l in enumerate(L) if l.startswith('                OV.setdefault')); ov=L.pop(j); k=next(i for i,l in enumerate(L) if l.strip()=='if not first: over(s,w)'); L.insert(k+1,'            if ORB: '+ov.strip())
t='\n'.join(L).replace(' if k[:4] in("walk","idle")}','}')
open('sheets_c.py','w',newline='').write(t)
