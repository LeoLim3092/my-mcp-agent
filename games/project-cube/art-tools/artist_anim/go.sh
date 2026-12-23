#!/bin/bash
# go.sh out blend files... (files relative to artist_anim)
W=${ART_WSL}; cd ${ART_WIN}/artist_anim
out=$1; b=$2; shift 2; cat "$@" > $out
MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-26.04 -- bash $W/studio.sh blender $W/artist_anim/$out $b > log_$out.txt 2>&1
echo "$(date +%s) $out $(grep -oE '"?(exit_code|timed_out)"?: [a-zA-Z0-9-]+' log_$out.txt|tr '\n' ' ')" >> calls.txt
grep -vE '"assets|^Blender|^Read|^$|^[{}]|exports|^ *\]|STDOUT|timed_out": false|exit_code": 0|mounted file' log_$out.txt | cut -c1-${CUT:-1500} | head -${HD:-40}
grep -oE 'Traceback.*' log_$out.txt | tail -c 500
