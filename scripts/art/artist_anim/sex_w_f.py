SX="f"; FACE="face_bright"; FACESRC=FB; HAIR="hair_high_ponytail"
AN=G+"anim_warrior_f/"; OUT="/output/anim_warrior_f/"; os.makedirs(OUT,exist_ok=True)
ANCH=(0,0,1.36+(4 if SX=="m" else -1)/(C40*PXU))
UH=1; CLS="warrior"; OUTFIT="outfit_warrior"; WH="weapon_warrior"; WB="weapon_warrior_back"; HAT="hat_warrior_helmet"; ORB=None
