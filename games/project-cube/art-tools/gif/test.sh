T=$(mktemp -d); G=$HOME/game_workspace/assets/generated/faces_bodies
L=($(ls $G/spr_m_*_s*.png)); i=0
for a in idle:4 walk:8 attack:6 skill:4 hurt:2 dead:1; do for d in s sw w nw n; do for f in $(seq 0 $((${a#*:}-1))); do cp ${L[$((i % ${#L[@]}))]} $T/stack_${a%:*}_${d}_0$f.png; i=$((i+1)); done; done; done
H=$(dirname $0); mkdir -p $H/test; time python3 $H/gif.py $T $H/test 2
