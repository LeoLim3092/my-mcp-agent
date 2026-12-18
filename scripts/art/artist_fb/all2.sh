B=assets/generated/base_body_v2.blend; N=assets/generated/faces_bodies/base_body.blend
r(){ bash run.sh "$@" | grep -vE '"assets|^Blender|^Read|^$|^[{}]|exports| \]|STDOUT|timed_out|exit_code": 0|^belt_|strip verts' | cut -c1-900; }
[ "$1" = f ] || r r_refit.py $B fb.py refit.py
r r_body.py $B fb.py body.py faces.py facemaps.py sidemaps.py mkfaces.py
r r_rf.py $N fb.py l_faces.py render.py; r r_sf.py $N fb.py pix.py sh_faces.py
[ "$1" = f ] || { r r_rm.py $N fb.py l_fit.py l_m.py render.py; r r_rff.py $N fb.py l_fit.py l_f.py render.py; }
r r_sfit.py $N fb.py pix.py l_fit.py sh_fit.py | cut -c1-620
