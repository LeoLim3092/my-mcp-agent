F=../artist_fb/fb.py; A=assets/generated/anim_warrior_m
echo "YAW={'s':$1}; HEADS=1; HP=[('lying','dead')]; HD=['s']; PROF={'lying':{}}; JOBS=[('dead',['s'])]" > j4.py
bash go.sh r_r4.py $A/anim_warrior_m.blend $F fbx.py j4.py dead.py rend.py
{ grep -v '^"""$' an.py; grep -h '"anchors"' log_r_r4.py.txt | grep -o 'META:.*'; echo '"""'; } > an4.py
echo 'DO=["dead"]' > do4.py
bash go.sh r_s4.py $A/anim_warrior_m.blend $F fbx.py ../artist_fb/pix.py post.py an4.py do4.py sheets.py
bash go.sh r_full.py $A/anim_warrior_m.blend $F fbx.py ../artist_fb/pix.py full.py
bash zoom.sh strip_dead.png 3 a_d.png 0,0,128,256
