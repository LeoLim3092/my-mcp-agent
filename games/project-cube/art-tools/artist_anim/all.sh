#!/bin/bash
# all.sh "jobs" : build, render, sheets
cd ${ART_WIN}/artist_anim; F=../artist_fb/fb.py; A=assets/generated/anim_warrior_m
bash go.sh r_build.py $A/base_body.blend $F fbx.py rig.py poses.py build.py | tee b.txt; grep -q saved b.txt || exit 1
for j in 1 2 3; do bash go.sh r_r$j.py $A/anim_warrior_m.blend $F fbx.py j$j.py dead.py rend.py | grep -vE 'anchors|order_beh' & sleep 1; done; wait
{ echo 'ANTXT=r"""'; grep -hE '"anchors"|order_behind' log_r_r1.py.txt log_r_r2.py.txt log_r_r3.py.txt | grep -o 'META:.*' ; echo '"""'; } > an.py
k=0; for s in '["idle","walk"]' '["attack","skill","hurt","dead"]'; do k=$((k+1)); echo "DO=$s" > do.py; bash go.sh r_s$k.py $A/anim_warrior_m.blend $F fbx.py ../artist_fb/pix.py post.py an.py do.py sheets.py; done
bash go.sh r_full.py $A/anim_warrior_m.blend $F fbx.py ../artist_fb/pix.py full.py
