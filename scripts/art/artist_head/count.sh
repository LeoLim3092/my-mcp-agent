cd $HOME/game_workspace/assets/generated
for s in m f; do for k in face hair hat earrings; do echo $s $k raw=$(ls raw_${s}_${k}_*_upright_s.png|wc -l) spr=$(ls spr_${s}_${k}_*_upright_s.png|wc -l); done; done
for k in face hair hat earrings; do echo part_$k $(ls part_${k}_*.blend|wc -l); done
