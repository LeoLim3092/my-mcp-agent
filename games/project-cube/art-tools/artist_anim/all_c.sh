#!/bin/bash
# all_c.sh <sex> : Mage pipeline
cd ${ART_WIN}/artist_anim; F=../artist_fb/fb.py; X=$1; A=assets/generated/anim_mage_$X; H="fbx.py sex_mage_$X.py"
bash go.sh r_mb_$X.py assets/generated/anim_warrior_m/base_body.blend $F $H rig.py rig_sex.py poses.py poses_mage.py build_mage.py fx_mage.py | tee b.txt; grep -q saved b.txt || exit 1
for j in 1 2 3 4; do bash go.sh r_mr${j}_$X.py $A/anim_mage_$X.blend $F $H jc$j.py dead_c.py rend_c.py | grep -vE 'anchors|order_beh' & sleep 1; done; wait
{ echo 'ANTXT=r"""'; grep -hE '"anchors"|order_behind' log_r_mr[1234]_$X.py.txt | grep -o 'META:.*' ; echo '"""'; } > an_mage_$X.py
k=0; for s in '["idle","walk"]' '["attack","skill","hurt","dead"]'; do k=$((k+1)); echo "DO=$s" > do_c$X.py; CUT=3000 bash go.sh r_ms${k}_$X.py $A/anim_mage_$X.blend $F $H ../artist_fb/pix.py post.py an_mage_$X.py do_c$X.py sheets_c.py; done
bash go.sh r_mf_$X.py $A/anim_mage_$X.blend $F $H ../artist_fb/pix.py full_c.py
