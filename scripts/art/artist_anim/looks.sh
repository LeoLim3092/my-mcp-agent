cd ${ART_WIN}/artist_anim
# rows of the full sheet: idle 0-4, walk 5-9, attack 10-14, skill 15-19, hurt 20-24, dead 25-29 -> side by side, trimmed 14 px each side
cat > look.py <<'P'
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index("--")+1:]; i=bpy.data.images.load(a[0]); w,h=i.size; p=np.flipud(np.array(i.pixels[:],dtype=np.float32).reshape(h,w,4)).copy()
g=np.array([.55,.57,.6],np.float32); m=p[...,3:]<.5; p[...,:3]=np.where(m,g,p[...,:3]); p[...,3]=1
col=[]
for f in a[3:]:
    act,fr=f.split(":"); r0=dict(idle=0,walk=5,attack=10,skill=15,hurt=20,dead=25)[act]
    for k in map(int,fr): col.append(p[r0*128:(r0+5)*128,k*128+4:k*128+124])
o=np.concatenate(col,1).repeat(int(a[2]),0).repeat(int(a[2]),1); H,W,_=o.shape
j=bpy.data.images.new("o",W,H,alpha=True); j.pixels[:]=np.flipud(o).ravel(); j.filepath_raw=a[1]; j.file_format='PNG'; j.save()
P
S=${ART_WSL}; G=$HOME/game_workspace/assets/generated/anim_ranger_$1/anim_ranger_$1.png; o=$2; k=$3; shift 3; x=$(echo $G)
MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-26.04 -- ${ART_MAIN}/.runtime/blender/blender -b --factory-startup --python $S/artist_anim/look.py -- $x $S/view/$o $k "$@" 2>&1 | grep -iE "error|line" | tail -4
