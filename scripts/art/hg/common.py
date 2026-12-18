import bpy, json, math, os, sys, time, numpy as np
t0=time.time(); sc=bpy.context.scene; bpy.context.preferences.filepaths.save_version=0
G="/workspace/assets/generated/"; OUT="/output/headgear_test/"; os.makedirs(OUT,exist_ok=True)
DIRS={"s":0,"sw":-45,"w":-90,"nw":-135,"n":180}
HAIR="buzz_cut crew_cut undercut mohawk spiky slick_back side_part messy_medium man_bun dreadlocks pixie bob long_straight high_ponytail side_ponytail twin_tails braid wavy_long space_buns half_shaved".split()
