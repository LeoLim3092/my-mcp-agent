#!/bin/bash
# pgo.sh <class> <sex> <body|head|pack|...> <tag> "<python line>" : one Blender call; log goes to parts/log_<tag>.txt
cd ${ART_WIN}/parts; W=${ART_WSL}; R=../artist_anim; c=$1; s=$2; k=$3; t=${c}_${s}_$4
sx=$R/sex_${c}_$s.py; [ $c = warrior ] && sx=$R/sex_w_$s.py
echo "$5" > cfg_$t.py; cat $R/../artist_fb/fb.py $R/fbx.py $sx $R/../artist_fb/pix.py $R/post.py $R/dead_r.py pcommon.py cfg_$t.py p$k.py > run_$t.py
for try in 1 2; do
MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-26.04 -- bash $W/studio.sh blender $W/parts/run_$t.py assets/generated/anim_${c}_$s/anim_${c}_$s.blend > log_$t.txt 2>&1
grep -q 'exit_code": 0' log_$t.txt && ! grep -qE 'cut [1-9]|left [1-9]|Traceback|timed_out": true' log_$t.txt && break; echo "RETRY $t try$try $(grep -E 'Error|timed_out": true|cut [1-9]|left [1-9]' log_$t.txt | head -2 | cut -c1-300)"; done
