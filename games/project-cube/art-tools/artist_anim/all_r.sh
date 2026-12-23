#!/bin/bash
# all_c.sh <sex> : Ranger pipeline
cd ${ART_WIN}/artist_anim; F=../artist_fb/fb.py; X=$1; A=assets/generated/anim_ranger_$X; H="fbx.py sex_ranger_$X.py"
bash go.sh r_gb_$X.py assets/generated/anim_warrior_m/base_body.blend $F $H rig.py rig_sex.py poses.py poses_ranger.py build_ranger.py fx_ranger.py | tee b.txt; grep -q saved b.txt || exit 1
for j in 1 2 3 4; do bash go.sh r_gr${j}_$X.py $A/anim_ranger_$X.blend $F $H jc$j.py dead_r.py rend_r.py | grep -vE 'anchors|order_beh' & sleep 1; done; wait
{ echo 'ANTXT=r"""'; grep -hE '"anchors"|order_behind' log_r_gr[1234]_$X.py.txt | grep -o 'META:.*' ; echo '"""'; } > an_ranger_$X.py
k=0; for s in '["idle","walk"]' '["attack","skill","hurt","dead"]'; do k=$((k+1)); echo "DO=$s" > do_g$X.py; CUT=3000 bash go.sh r_gs${k}_$X.py $A/anim_ranger_$X.blend $F $H ../artist_fb/pix.py post.py an_ranger_$X.py do_g$X.py sheets_r.py; done
bash go.sh r_gf_$X.py $A/anim_ranger_$X.blend $F $H ../artist_fb/pix.py full_c.py
