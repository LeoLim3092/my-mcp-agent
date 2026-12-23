#!/bin/bash
# usage: view.sh <scale> <file name in assets/generated> [...]
# Writes <name>_x<scale>.png (checkerboard background) into the scratchpad view/ folder.
S=$(cd "$(dirname "$0")" && pwd)
G=${ART_GENERATED:-$HOME/game_workspace/assets/generated}
scale=$1; shift
files=(); for f in "$@"; do files+=("$G/$f"); done
"${ART_BLENDER:?set ART_BLENDER}" -b --factory-startup --python "$S/upscale.py" -- "$S/view" "$scale" "${files[@]}" 2>&1 | grep -E "^wrote|Error"
