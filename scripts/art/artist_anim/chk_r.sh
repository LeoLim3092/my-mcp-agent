cd $HOME/game_workspace/assets/generated/anim_ranger_$1 || exit 1
for p in '*.blend' 'raw_*' 'spr_*' 'stack_*' 'strip_*' 'anim_ranger_*.png'; do echo "$p n=$(ls -d $p|wc -l) oldest $(stat -c '%y' $p|sort|head -1|cut -c6-19) newest $(stat -c '%y' $p|sort|tail -1|cut -c6-19)"; done
file strip_*.png anim_ranger_$1.png | cut -d, -f1,2
find . -name 'spr_*' ! -newer anim_ranger_$1.blend | head
