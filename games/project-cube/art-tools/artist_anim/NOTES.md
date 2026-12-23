# artist_anim: sprite animation pipeline (Warrior, Mage)
Dir: S\artist_anim. Outputs: WSL ~/game_workspace/assets/generated/anim_<class>_<m|f>/ ; scripts write them as /output/...

## Run
- Mage, whole pipeline, about 1.5 min per sex: `bash all_c.sh m > am.txt 2>&1` (or f). Warrior: `bash all_f.sh <m|f>`.
- Steps in all_c.sh: build (r_mb_X) > 4 parallel renders (r_mr1-4_X) > an_mage_X.py (anchors, occlusion) > sheets (r_ms1_X idle/walk, r_ms2_X rest) > full sheet (r_mf_X).
- `go.sh <out.py> <blend> <parts...>` joins the parts into one script, runs it in the headless Blender tool, logs to log_<out>.txt and calls.txt.
- 30 s limit per Blender call: keep each job near 15 s of work. A render that runs out of time lists frames under "left" (must be []).
- Run one pipeline at a time. Tool timeout is 180 s in the foreground, so run both sexes in the background.
- Look: `AD=anim_mage AW=m bash zoom.sh strip_walk.png 1 out.png 0,0,2000,2000` writes S\view\out.png. The region argument is required.
- Same-build check: `chk.sh <m|f>` (run in WSL) prints counts and times. Expect blend < raw < spr/stack/strip < sheet; 125 stacks, 6 strips.

## File roles
- sex_*.py: per class and sex settings (below). fbx.py, ../artist_fb/fb.py: shared helpers, camera, palette.
- rig.py: pose library and IK. rig_sex.py: female joints. poses.py: Warrior and shared poses. poses_mage.py: Mage attack, skill, orb offsets, attack_v.
- build.py / build_mage.py: assemble parts, bind, key the actions. fx_mage.py: effect meshes; saves the blend.
- rend_c.py: renders layers (body is a holdout for the others). jc1-4.py: which actions each render job does. dead_c.py: dead yaw, slide, order() ray test.
- ../artist_fb/pix.py, post.py: pixel pass, pulse(), flash(). sheets_c.py: sprites, stacks, strips, checks. full_c.py: full sheet.
- bak_r2/: scripts from before the last Mage round 2 edits.

## Settings per class
- Keys: CLS, OUTFIT, WH (hand weapon), WB (back weapon), HAT, ORB, FACE, FACESRC, HAIR, UH, AN/OUT, ANCH (head anchor), DYAW (dead yaw).
- Warrior: sex_w_m.py, sex_w_f.py; DYAW s=60; weapon trail; fixed draw-order overrides for skill_w and skill_sw.
- Mage: sex_mage_m.py, sex_mage_f.py; DYAW s=50; HAT None; ORB on bone "orb" (child of spine); glow colour is master[28].
- New class: add sex_<class>_<sex>.py, build_<class>.py, poses_<class>.py, fx_<class>.py and a copy of all_c.sh.

## Mage rules (rend_c.py)
- Orb: shifted in screen x to clear the hair and face: nw -.16, w +.30 (world units). Not in dead. In nw it is drawn over the stack, in n under it.
- Its light ring is a separate object (fx_skillorb_NN) that follows the orb.
- S and N attack use action attack_v (staff leans outboard, so the flash clears the face). attack_s_02-04: staff always drawn last.
- AIM = bolt heading on screen per view; 22 px in 03, up to 44 px in 04, pulled back to stay 4 px inside the cell. N bolt is drawn at 0.7.

## Pixel rules checked by sheets_c.py
- 128x128 cells, at most 12 colours per layer ("cols"), alpha 0/255, nothing on the cell edge ("bad" must be []), "min_margin".
- orb_px = visible orb pixels per frame. draw_order first/last = weapon layer under or over the body.
- Hurt frame 00 uses the _flash variant on all layers. Dead uses the closed face.

## Traps
- Set arm.animation_data.action=None after a manual pose change, or the render can re-evaluate the keys.
- In sheets_c.py `back` drives the back-weapon order and `oback` the orb. Do not merge them: the staff shaft vanished in nw.
- Metrics miss visual faults (orb on face, bolt hidden by the body). Always look at the strips.
- Style-test files are read-only. Draw order: log_r_ms2_X.py.txt. Anchors: an_mage_X.py.

## Ranger
- Run: `bash all_r.sh <m|f>`. mk_r.py generates build_ranger, fx_ranger, dead_r, rend_r, sheets_r and all_r.sh from the Mage files (run with python3 in WSL: `ed.sh`); edit mk_r.py, fx_tail.py and poses_ranger.py, not the generated files.
- Male: scarred face, side_part (under_hat), hood. Female: freckled face, pixie (UH=0), same hat part (the female shape is the visor). DYAW s=50.
- attack and skill are one action per view (attack_s ... skill_n). AY in poses_ranger.py = aim yaw per view, so the barrel always clears the body and head.
- The hand rifle is a copy of the back rifle shortened to RL=.84 (real length 1.36 does not fit the cell when aimed in W), no strap, glow strip on top.
- FIRST in sheets_r.py: hand rifle under the body in nw and n, over it in s, sw, w, for all frames. Dead: rifle always under the body.
- Glow master[29], dim master[12], flash adds 12 and 29.
- `bash looks.sh <sex> out.png 2 attack:123 walk:0246` writes chosen frames of all 5 views side by side to S\view.

## Trap (Ranger)
- Changing shape keys and then calling bm.to_mesh shifts the other keys by the old offset: set vertices.co to the same values first.
- W rifle rule (rend_r.py, BACKW): in idle, walk and hurt, view w only, the back rifle is moved 7 px screen right and tilted 18 degrees, muzzle outwards, so it shows past the head. Not in dead. sheets_r prints "VIS rifle px w". In walk the torso twist (12 degrees x ARM) is cancelled for the rifle and replaced by a constant 8, or frames 04 and 05 hide the barrel.
- idle in s and sw: the muzzle tip keeps a lime core when the glow dims. W only: rifle held 2 px further back, tracer may run to 2 px from the edge, skill glint sits ahead of the face.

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
- Head sheets 640x768: rows upright, hurt, lying, flash, pulse0, pulse1. idle 00 uses pulse0, 01 and 03 pulse1. Faces flash since round 2 (row 3: brows and mouth in the grey ramp, eyes stay dark). Place with head_offset from games/project-cube/art/test-output/anim_<class>_<sex>.json; weapon order is weapon_draw there.
- Masks: white = erase hair. Covering hats also erase everything above the brim; open hats (headset_band, female ranger_hood) only the hat area. Move the mask with the same head_offset.

### Round 2 fixes (review 2026-12-18-parts)
Rerun all: `bash round2.sh` in S\parts (renders, palette swaps, _over, check, contacts). Sheets from before: scratchpad\parts_backup_r2\parts.
- Models: `assets/generated/parts_src/` wins over `faces_bodies/` (fresh() in pcommon.py). pmk.py builds them: hat_cap_visor, hair_bob, hair_long_straight (both states), hair_high_ponytail_uh, hair_twin_tails_uh. A `part_<name>_uh.blend` replaces only the under-hat sheet. tube() makes a curved, tapered tail with strand lines.
- **`sheet_<sex>_<class>_top_<item>_over.png`** for all 3 tops: draw right after the belt, before gloves, only if the set has a belt and no outfit. Made by pover2.py (pbody.py head + pover.py). It holds the sleeves AND the torso above the belt line where the belt is more than .07 m behind it: the bars in W and N were mostly the far side of the belt ring, seen from above, so sleeves alone did not remove them. Pixels are copied from the top sheet. If a top or a belt model changes, rerun `bash pgo.sh <class> <sex> over2 ov_<item> "ITEMS=['<item>'];SAVE=True"`.
- ppal.py (safe to run twice): combat_boots brown to dark, shorts_leggings and utility_skirt red to tan (blonde ramp), face flash row from the hurt row, weapon_ranger colour 4 to 5. A fresh body or head render of these items brings the old colours back: run `bash pgo.sh <class> <sex> pal pal ""` after it.
- space_buns: soft() in phead.py rounds the cut at the cell edge in the lying row.
- `_over` sheets are not items: pchk.py and pcat.py skip them in their lists. Contact sheets use full 128 px cells.
