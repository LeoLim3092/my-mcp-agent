for sex,d,x,y in (("f","sw",66,60),("f","sw",66,62),("f","w",64,61),("m","n",80,61)):
    for nm in ("weapon_ranger","body_base","outfit_ranger","hat_ranger_hood"):
        a=get(sex,nm,d)[y,x]; r=load_rgba(FB+f"raw_{sex}_{st5(nm,d)}.png")[y,x]
        if a[3]>.5: print(sex,d,x,y,nm,(a[:3]*255).astype(int),(r*255).astype(int))
