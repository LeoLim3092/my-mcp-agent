def load_rgba(p):
    i=bpy.data.images.load(p); w,h=i.size; a=np.flipud(np.array(i.pixels[:],dtype=np.float32).reshape(h,w,4)); bpy.data.images.remove(i); return a
def save_rgba(a,p):
    h,w,_=a.shape; i=bpy.data.images.new("o",w,h,alpha=True); i.pixels[:]=np.flipud(a).ravel(); i.filepath_raw=p; i.file_format='PNG'; i.save(); bpy.data.images.remove(i)
master=np.round(load_rgba(G+"palette_master.png")[0,:,:3]*255)/255
FAM={"skin":[0,1,2,3],"brown":[4,5,6],"dark":[7,8,9],"blonde":[10,11,12],"ice":[13,14,15],"gun":[16,17,18],"steel":[19,20],"white":[21,22,23],"red":[24,25,26],"orange":[27],"cyan":[28],"lime":[29]}
def snap(c,p): return p[((c[...,None,:]-p[None,None])**2).sum(-1).argmin(-1)]
def sh(a,dy,dx):
    o=np.zeros_like(a); h,w=a.shape[:2]; o[max(dy,0):h+min(dy,0),max(dx,0):w+min(dx,0)]=a[max(-dy,0):h+min(-dy,0),max(-dx,0):w+min(-dx,0)]; return o
def pp(arr,pal,f=0.3,outline=True):
    al=arr[...,3]>=0.5
    # fully occluded pixels render pure black (toon lobes see no light): give them a shadow tone of their neighbours
    blk=al&(arr[...,:3].max(-1)<0.05)
    if blk.any() and outline:
        arr=arr.copy(); ok=al&~blk
        for _ in range(20):
            if ok.sum()==al.sum(): break
            for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                nb=sh(ok,dy,dx)&al&~ok; arr[nb,:3]=sh(arr[...,:3],dy,dx)[nb]; ok=ok|nb
        arr[blk,:3]*=0.6
    out=np.zeros_like(arr); out[...,:3]=np.where(al[...,None],snap(arr[...,:3],pal),0); out[...,3]=al
    if not outline: return out
    e=np.zeros_like(al); src=np.zeros_like(arr[...,:3])
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
        nb=sh(al,dy,dx); c=sh(out[...,:3],dy,dx); new=nb&~al&~e; src[new]=c[new]; e|=new
    out[...,:3]=np.where(e[...,None],snap(src*f,pal),out[...,:3]); out[...,3]=np.where(e,1,out[...,3]); return out
HF={"buzz_cut":["dark"],"crew_cut":["dark"],"undercut":["blonde"],"mohawk":["red"],"spiky":["ice"],"slick_back":["blonde"],"side_part":["brown"],"messy_medium":["red"],"man_bun":["dark","cyan"],"dreadlocks":["brown"],"pixie":["white"],"bob":["dark"],"long_straight":["blonde"],"high_ponytail":["red","cyan"],"side_ponytail":["brown","cyan"],"twin_tails":["ice","cyan"],"braid":["blonde","cyan"],"wavy_long":["brown"],"space_buns":["red","cyan"],"half_shaved":["white","lime"]}
PF={"weapon_warrior":["gun","steel","red","orange"],"body_base":["skin","dark"],"outfit_warrior":["gun","steel","red","orange"],"hat_warrior_helmet":["gun","red","orange"],"weapon_warrior_back":["gun","steel","red","orange"],
 "outfit_ranger":["brown","blonde","gun","lime"],"hat_ranger_hood":["blonde","brown","gun","lime"],"weapon_ranger":["gun","brown","lime"],
 "outfit_mage":["white","ice","gun","cyan"],"weapon_mage":["gun","steel","cyan"],"top_crew_tee":["red","dark","white"],"top_zip_jacket":["ice","gun","steel"],"top_armored_vest":["gun","steel"],
 "bottom_cargo_pants":["brown"],"bottom_shorts_leggings":["red","ice"],"bottom_utility_skirt":["red","gun","brown"],"feet_sneakers":["white","red"],"feet_combat_boots":["brown","dark"]}
for h,v in HF.items(): PF["hair_"+h]=v
FM="determined calm scarred grinning visor_eye".split(); FF="bright cool freckled fierce cyber_tattoo".split()
MEM={}; BAD=[]; COL={}
def st5(nm,d): return f"{nm}_upright_{d}" if nm[:3] in("hat","fac","hai","ear") else f"{nm}_idle_{d}_00"
def get(sex,nm,d):
    k=(sex,nm,d)
    if k in MEM: return MEM[k]
    base=nm[:-3] if nm.endswith("_uh") else nm; fc=nm.startswith("face")
    pal=master if fc else master[sorted({i for q_ in PF[base] for i in FAM[q_]}|({9,31} if base=="outfit_mage" else {9,30,31}))]
    a=pp(load_rgba(FB+f"raw_{sex}_{st5(nm,d)}.png"),pal,outline=not fc)
    if fc: a=a*(load_rgba(FB+f"raw_{sex}_{st5('body_base',d)}.png")[...,3:]>0.5)
    MEM[k]=a; save_rgba(a,OUT+f"spr_{sex}_{st5(nm,d)}.png"); A=a[...,3]>0.5
    if A[0].any() or A[-1].any() or A[:,0].any() or A[:,-1].any(): BAD.append(f"edge {sex}_{nm}_{d}")
    if A.any(): COL.setdefault(nm,set()).update(map(tuple,np.round(a[A][:,:3]*255).astype(int).tolist()))
    return a
def over(s,a): m=a[...,3]>0.5; s[m]=a[m]
BG=np.array([0.62,0.66,0.70,1],np.float32)
def up(a,k): return a.repeat(k,0).repeat(k,1)
FONT = {  # 3x5 glyphs, rows top to bottom
 'a':"010101111101101",'b':"110101110101110",'c':"011100100100011",'d':"110101101101110",
 'e':"111100110100111",'f':"111100110100100",'g':"011100101101011",'h':"101101111101101",
 'i':"111010010010111",'j':"001001001101010",'k':"101101110101101",'l':"100100100100111",
 'm':"101111111101101",'n':"110101101101101",'o':"010101101101010",'p':"110101110100100",
 'q':"010101101110011",'r':"110101110101101",'s':"011100010001110",'t':"111010010010010",
 'u':"101101101101111",'v':"101101101101010",'w':"101101111111101",'x':"101101010101101",
 'y':"101101010010010",'z':"111001010100111",'_':"000000000000111",'/':"001001010100100",
 '0':"111101101101111",'1':"010110010010111",'2':"110001010100111",'3':"110001010001110",
 '4':"101101111001001",'5':"111100110001110",'6':"011100111101111",'7':"111001010010010",
 '8':"111101111101111",'9':"111101111001110",' ':"000000000000000",'-':"000000111000000"}
def text(cv,s,x,y,rgb=(0.08,0.08,0.12),k=2):
    for ch in s.lower():
        for i,b in enumerate(FONT.get(ch,FONT['-'])):
            if b=='1': cv[y+i//3*k:y+i//3*k+k, x+i%3*k:x+i%3*k+k]=(*rgb,1)
        x+=4*k
