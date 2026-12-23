cd ${ART_WIN}/artist_anim
for x in m f; do bash all_c.sh $x > a$x.txt 2>&1; done
export AD=anim_mage
for x in m f; do for s in attack walk skill hurt; do AW=$x bash zoom.sh strip_$s.png 1 r4${s}_$x.png 0,0,2000,2000; done; AW=$x bash zoom.sh strip_dead.png 1 r4dead_$x.png 0,0,2000,2000; AW=$x bash zoom.sh strip_skill.png 3 r4z_$x.png 128,256,512,512; done
echo done
