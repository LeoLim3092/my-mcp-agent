cat >> ../artist_anim/NOTES.md <<'N'

## Parts (swappable sheets for the character creator)
Dir: S\parts. Output: assets/generated/parts/ (`sheet_<sex>_<class>_<slot>_<item>.png`, `mask_<sex>_<class>_hat_<item>.png`). Sheets only, no single frames.
- Everything for one set, about 3 min: `bash pall.sh <class> <sex> [body|head|pack]`. All six: all6.sh.
- pgo.sh makes one Blender call on the approved blend of that set (read only, nothing is saved back). It retries once. Log: log_<class>_<sex>_<tag>.txt; wanted: "cut 0", "left 0".
- pcommon.py: loader, pose() (same yaw, slide and per-view actions as the approved renders), palette from material colours, trim() (keeps the cell edge free). pbody.py: clothes. phead.py: head parts, closed eyes, high_ponytail build, hair masks. ppack.py: packs body, outfit, weapon and orb from the approved spr files. pstack.py: comp() = the draw order in code. pcmp.py: rebuilds the approved stacks from the sheets and counts pixels that differ.

### Add one item
1. Save `faces_bodies/part_<slot>_<item>.blend` (mesh and materials only, shape keys male/female, hair also under_hat, weights on the Armature bones).
2. Clothes over an elbow, knee, shoulder, wrist or ankle: add a line to JB in pbody.py (joint, part of the material name), or the suit joint balls show through. Covering hats: add the name to COVER in phead.py and COVERI in pstack.py.
3. Render all six sets (`body` with ITEMS, or `head` with HI; hair also needs `<name>_uh`):
   `for c in warrior mage ranger; do for s in m f; do bash pgo.sh $c $s body b_top_x 'ITEMS=[("top","x")]'; done; done`
   `... bash pgo.sh $c $s head h_x 'HI=["hair_x","hair_x_uh"]' ...`
4. Check: `bash psx.sh <class> <sex> chk pchk.py` (BAD must be 0), then look at chk_body/chk_hair/chk_head (pcat.py).

### Sheet rules
- Body sheets 1024x3840: rows = action x direction. hurt_00 is the flash frame, idle 00/01/03 carry the glow pulse. Weapon sheet: back weapon in idle, walk, hurt, dead; hand weapon in attack and skill.
- Head sheets 640x768: rows upright, hurt, lying, flash, pulse0, pulse1. idle 00 uses pulse0, 01 and 03 pulse1. Faces do not flash (same as the approved sets). Place with head_offset from games/project-cube/art/test-output/anim_<class>_<sex>.json; weapon order is weapon_draw there.
- Masks: white = erase hair. Covering hats also erase everything above the brim; open hats (headset_band, female ranger_hood) only the hat area. Move the mask with the same head_offset.
N
