B=assets/generated/base_body_v2.blend; N=assets/generated/faces_bodies/base_body.blend
[ "$1" = faces ] || { bash go.sh r_refit.py $B fb.py refit.py | grep -E "META|strip|rror"; }
bash go.sh r_body.py $B fb.py body.py faces.py facemaps.py mkfaces.py | grep -E "off|META:..body|rror"
bash go.sh r_rf.py $N fb.py l_faces.py render.py
[ "$1" = faces ] || { bash go.sh r_rm.py $N fb.py l_fit.py l_m.py render.py;bash go.sh r_rff.py $N fb.py l_fit.py l_f.py render.py; bash go.sh r_sb.py $N fb.py pix.py sh_body.py; }
bash go.sh r_sf.py $N fb.py pix.py sh_faces.py; bash go.sh r_sfit.py $N fb.py pix.py l_fit.py sh_fit.py
