#!/bin/bash
F='"assets|^Blender|^Read|^$|^{|^}|exports|^ \]|STDOUT|timed_out|exit_code": 0'
bash run.sh "$@" | grep -vE "$F"
