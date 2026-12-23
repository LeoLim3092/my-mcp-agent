import json,sys
for s in "mf":
    p=f"{sys.argv[1]}/anim_mage_{s}.json"; d=json.load(open(p))
    for k,v in d.items():
        a,r,_=k.split("_"); v["orb_draw"]="first" if r=="n" or (r=="nw" and a=="dead") else "last"
    open(p,"w").write("{\n"+",\n".join(f' "{k}": {json.dumps(v)}' for k,v in d.items())+"\n}\n"); print(s,len(d),d["attack_s_03"],d["walk_nw_00"])
