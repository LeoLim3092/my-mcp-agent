cd ${ART_WIN}/parts; date
for i in combat_boots mag_boots sneakers; do bash pgo.sh warrior m body b_feet_$i "ITEMS=[(\"feet\",\"$i\")]" & sleep 1; done; wait; bash pall.sh warrior m head
for cs in "ranger f" "mage m" "warrior f" "mage f" "ranger m"; do bash pall.sh $cs; done; date
for c in warrior mage ranger; do for s in m f; do bash psx.sh $c $s cmp pcmp.py; bash psx.sh $c $s cat pcat.py; grep -hE "^(CMP|CAT)|Error" log_${c}_${s}_{cmp,cat}.txt | cut -c1-420; done; done; echo ALLDONE
