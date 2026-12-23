#!/bin/bash
# usage (inside WSL): studio.sh list | studio.sh blender <script> [blend_file]
S=$(cd "$(dirname "$0")" && pwd)
R=${ART_REPO:-$(cd "$S/../../.." && pwd)}
cd "$R"
"${ART_PYTHON:-$R/.venv/bin/python}" "$S/studio_call.py" "$@" 2>&1
echo "$(date -u +%FT%TZ) $*" >> "$S/calls.log"
