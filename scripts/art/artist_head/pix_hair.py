HF={"buzz_cut":["dark"],"crew_cut":["dark"],"undercut":["blonde"],"mohawk":["red"],"spiky":["ice"],"slick_back":["blonde"],"side_part":["brown"],
 "messy_medium":["red"],"man_bun":["dark","cyan"],"dreadlocks":["brown"],"pixie":["white"],"bob":["dark"],"long_straight":["blonde"],
 "high_ponytail":["red","cyan"],"side_ponytail":["brown","cyan"],"twin_tails":["ice","cyan"],"braid":["blonde","cyan"],"wavy_long":["brown"],
 "space_buns":["red","cyan"],"half_shaved":["white","lime"]}
JOBS=[(f"{s}_hair_{k}_upright_s",v) for s in ("m","f") for k,v in HF.items()]
