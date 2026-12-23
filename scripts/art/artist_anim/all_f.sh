#!/bin/bash
# all_f.sh m|f [build] : full pipeline for one sex
cd ${ART_WIN}/artist_anim; F=../artist_fb/fb.py; X=$1; A=assets/generated/anim_warrior_$X
bash go.sh r_build_$X.py assets/generated/anim_warrior_m/base_body.blend $F fbx.py sex_$X.py rig.py rig_sex.py poses.py build.py | tee b.txt; grep -q saved b.txt || exit 1
for j in 1 2 3; do bash go.sh r_r${j}_$X.py $A/anim_warrior_$X.blend $F fbx.py sex_$X.py j$j.py dead.py rend.py | grep -vE 'anchors|order_beh' & sleep 1; done; wait
{ echo 'ANTXT=r"""'; grep -hE '"anchors"|order_behind' log_r_r[123]_$X.py.txt | grep -o 'META:.*' ; echo '"""'; } > an_$X.py
k=0; for s in '["idle","walk"]' '["attack","skill","hurt","dead"]'; do k=$((k+1)); echo "DO=$s" > do_$X.py; CUT=3000 bash go.sh r_s${k}_$X.py $A/anim_warrior_$X.blend $F fbx.py sex_$X.py ../artist_fb/pix.py post.py hf.py an_$X.py do_$X.py sheets5.py; done
bash go.sh r_full_$X.py $A/anim_warrior_$X.blend $F fbx.py sex_$X.py ../artist_fb/pix.py full.py
