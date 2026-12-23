#!/bin/bash
# usage: run.sh <stage.py> [blend]  (Git Bash side)
export MSYS_NO_PATHCONV=1
D=${ART_WIN}
S=${ART_WSL}
st=$1; B=${2:-assets/generated/base_body.blend}
if [ "$B" = none ]; then B=""; fi
if [ "${3:-}" = nolib ]; then cat $D/artist_head/$st > $D/artist_head/run_$st; else cat $D/artist/lib.py $D/artist_head/hlib.py $D/artist_head/$st > $D/artist_head/run_$st; fi
wsl.exe -d Ubuntu-26.04 -- bash $S/studio.sh blender $S/artist_head/run_$st $B
