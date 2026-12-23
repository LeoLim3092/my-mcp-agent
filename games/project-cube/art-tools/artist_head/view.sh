#!/bin/bash
# view.sh <outname> <scale> <crop y0,y1,x0,x1> <body png> <layer[+layer]>...   (names relative to generated/)
export MSYS_NO_PATHCONV=1
S=${ART_WSL}; G=$HOME/game_workspace/assets/generated
o=$1; sc=$2; cr=$3; b=$4; shift 4; L=()
for f in "$@"; do L+=("$(echo "$G/$f" | sed "s#+#+$G/#g")"); done
wsl.exe -d Ubuntu-26.04 -- ${ART_MAIN}/.runtime/blender/blender -b --factory-startup --python $S/artist_head/compose.py -- $S/view/$o.png $sc $cr $G/$b "${L[@]}" 2>&1 | grep -E "^wrote|Error"
