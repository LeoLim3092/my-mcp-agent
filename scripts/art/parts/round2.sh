#!/bin/bash
# round2.sh : everything of fix round 2 for all six sets (models from pmk.py must exist in parts_src/)
cd ${ART_WIN}/parts
slot(){ while [ $(jobs -rp | wc -l) -ge 3 ]; do sleep .3; done; }
H='HI=["hat_cap_visor","hair_bob","hair_bob_uh","hair_high_ponytail_uh","hair_twin_tails_uh","hair_long_straight","hair_long_straight_uh","hair_space_buns","hair_space_buns_uh"]'
for c in warrior mage ranger; do for s in m f; do
slot; bash pgo.sh $c $s head r2h "$H" & sleep .5; slot; bash pgo.sh $c $s pal pal "" & sleep .5
for t in zip_jacket crew_tee armored_vest; do slot; bash pgo.sh $c $s over2 ov_$t "ITEMS=['$t'];SAVE=True" & sleep .5; done; done; done; wait
for c in warrior mage ranger; do for s in m f; do slot; { bash psx.sh $c $s chk pchk.py; bash pgo.sh $c $s contact contact "" ; } & sleep 1.5; done; done; wait
for c in warrior mage ranger; do bash pgo.sh $c f contact contact ""; done
echo ALLDONE
