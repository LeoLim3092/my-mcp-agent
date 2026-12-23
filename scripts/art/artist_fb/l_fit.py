FM="determined calm scarred grinning visor_eye".split(); FF="bright cool freckled fierce cyber_tattoo".split()
SETS={"m":[("warrior","weapon_warrior_back",["outfit_warrior"],"determined","undercut_uh","warrior_helmet"),("mage","weapon_mage",["outfit_mage"],"visor_eye","slick_back",None),
 ("ranger","weapon_ranger",["outfit_ranger"],"scarred","side_part_uh","ranger_hood"),("tee cargo",None,["feet_sneakers","bottom_cargo_pants","top_crew_tee"],"grinning","spiky",None),
 ("jacket leggings",None,["feet_combat_boots","bottom_shorts_leggings","top_zip_jacket"],"calm","side_part",None)],
"f":[("warrior","weapon_warrior_back",["outfit_warrior"],"fierce","high_ponytail_uh","warrior_helmet"),("mage","weapon_mage",["outfit_mage"],"cool","side_ponytail",None),
 ("ranger","weapon_ranger",["outfit_ranger"],"freckled","pixie","ranger_hood"),("tee skirt",None,["feet_sneakers","bottom_utility_skirt","top_crew_tee"],"bright","twin_tails",None),
 ("vest cargo",None,["feet_combat_boots","bottom_cargo_pants","top_armored_vest"],"cyber_tattoo","bob",None)]}
def need(sex):
    r=[]
    for _,w,b,f,h,hat in SETS[sex]:
        for x in ([w] if w else [])+b+["hair_"+h]+(["hat_"+hat] if hat else []):
            if x not in r: r.append(x)
    return r
