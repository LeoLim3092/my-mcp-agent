#!/bin/bash
# pall.sh <class> <sex> [body|head|pack] : all part sheets of one set, 5 Blender calls at a time
cd ${ART_WIN}/parts; c=$1; s=$2; w=${3:-all}; T0=$(date +%s)
BODY="top:crew_tee top:zip_jacket top:armored_vest bottom:cargo_pants bottom:shorts_leggings bottom:utility_skirt gloves:fingerless gloves:tactical gloves:tech_gauntlet feet:sneakers feet:combat_boots feet:mag_boots belt:utility_belt belt:holster_belt belt:energy_cell_belt necklace:dog_tags necklace:data_chip_pendant necklace:glowing_collar"
HAIR="buzz_cut crew_cut undercut mohawk spiky slick_back side_part messy_medium man_bun dreadlocks pixie bob long_straight high_ponytail side_ponytail twin_tails braid wavy_long space_buns half_shaved"
[ $s = m ] && FACES="determined calm scarred grinning visor_eye" || FACES="bright cool freckled fierce cyber_tattoo"
H=""; for x in $HAIR; do H="$H hair_$x hair_${x}_uh"; done; for x in $FACES; do H="$H face_$x"; done; H="$H hat_cap_visor hat_headset_band hat_beanie hat_warrior_helmet hat_ranger_hood earrings_studs earrings_hoops earrings_cyber_ear_cuff"
slot(){ while [ $(jobs -rp | wc -l) -ge 5 ]; do sleep .3; done; }
if [ $w = all ] || [ $w = pack ]; then bash pgo.sh $c $s pack pack "" & sleep 1; fi
if [ $w = all ] || [ $w = body ]; then for b in $BODY; do slot; bash pgo.sh $c $s body b_${b/:/_} "ITEMS=[(\"${b%%:*}\",\"${b#*:}\")]" & sleep .6; done; fi
if [ $w = all ] || [ $w = head ]; then k=0; for g in $(echo $H | xargs -n 11 | tr ' ' ','); do slot; k=$((k+1)); bash pgo.sh $c $s head h$k "HI='$g'.split(',')" & sleep .6; done; fi
wait; echo "SET $c $s ok=$(grep -lE '^(BODY|HEAD|PACK)' log_${c}_${s}_{b_,h,pack}*.txt | wc -l) bad=$(grep -lE 'cut [1-9]|left [1-9]|Traceback|timed_out": true|TOOL ERROR' log_${c}_${s}_{b_,h,pack}*.txt | tr '\n' ' ') secs=$(( $(date +%s)-T0 ))"
