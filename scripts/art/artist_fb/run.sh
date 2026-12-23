#!/bin/bash
# run.sh a.py b.py -- blend : concat and run
S=${ART_WIN}; cd $S/artist_fb
out=$1; blend=$2; shift 2; cat "$@" > $out
MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-26.04 -- bash ${ART_WSL}/studio.sh blender ${ART_WSL}/artist_fb/$out $blend 2>&1 | grep -v "mounted file-systems" | cut -c1-6000
