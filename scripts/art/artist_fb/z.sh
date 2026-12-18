#!/bin/bash
# z.sh sheet scale out crops...
S=${ART_WSL}; G=$HOME/game_workspace/assets/generated/faces_bodies
f=$1; k=$2; o=$3; shift 3
MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-26.04 -- ${ART_MAIN}/.runtime/blender/blender -b --factory-startup --python $S/artist_fb/zoom.py -- $G/$f $k $S/view/$o "$@" | grep -i error
