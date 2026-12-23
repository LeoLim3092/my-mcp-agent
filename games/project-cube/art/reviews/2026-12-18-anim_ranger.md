# Art review: Ranger animations, male and female, round 1 (2026-12-18)
Verdict: APPROVED WITH FIXES (LEO has delegated art decisions until the game is playable; this review is the gate)

Scope: `assets/generated/anim_ranger_m/` and `anim_ranger_f/`: 250 stacks, 890 `spr_*` files, two sheets. Method: Blender measurement of every file. Visual: `strip_attack` and `strip_walk` at 1x; idle 00 and 02, hurt, dead and skill at 2x from the stacks, all directions, both sexes. Idle 01 and 03 were measured, not viewed.

| # | Severity | Asset | Spec rule | Finding | Fix for the artist |
| --- | --- | --- | --- | --- | --- |
| 1 | Major | `idle_w_00`-`03`, `walk_w_00`-`07`, both sexes (and mirrored E) | Class designs, Ranger silhouette: "long rifle across the back" | The rifle is seen edge-on behind the torso and head. Only a dark stub at the shoulder blade shows, with no muzzle or barrel, so the Ranger looks unarmed in 2 of 8 directions. At most 87 to 122 of 346 to 383 weapon px show in the male walk, 88 to 166 of 321 to 384 in the female (upper bounds: matching outline px count as visible). | In W only, for idle and walk, slide the back rifle 6 to 8 px toward screen right and tilt it 15 to 20 degrees, so the muzzle and about 12 px of barrel clear the back of the head. Keep it drawn first. `hurt_w_00` already shows the target read. |
| 2 | Minor | `hurt_*_00`, both sexes | Hurt: "flash frame" | Every layer flashes, but gloves, boot parts and the rifle stock stay dark brown, which leaves brown patches on a white figure. | Extend the white-plate remap to the two darkest browns; keep only the outline dark. |
| 3 | Minor | `idle_s_00`, `idle_sw_00`, both sexes | Idle: "accent glow pulse" | The muzzle tip drops from full lime to brown in one frame, so it blinks off. In N and NW the tip never dims. | Use the darkest lime or green palette tone for the tip in frame 00, never brown, and apply the same step in all 5 directions. |
| 4 | Minor | `hurt_nw_00`, both sexes (and NE) | Weapons "carried on the back" in hurt | The recoil foreshortens the rifle: 229 px against 475 in frame 01 (female 236 and 479). It pops for one frame. | Reduce the torso lean in the NW key until the muzzle shows beside the head. |
| 5 | Minor | `attack_w_03`, both sexes | Attack: "Ranger fires" | The tracer is about half as long as in SW. The shot still reads from the flash in frame 02. | Lengthen it to 14 to 16 px toward the rifle; do not move it nearer the cell edge. |
| 6 | Minor | `skill_w_01`-`03`, both sexes | Readability of the face | The receiver glint overlaps the cheek and scarf or visor edge. | Move the glint 4 px forward along the barrel in W. |
| 7 | Minor | female, all actions | Class designs, female: "Short hair with a visor, no hood" | The white, smooth pixie hair inside the dark visor band reads as a crash helmet. This comes from the base head parts, not the animation. | Preview her with a dark or brown hair ramp and break the lower edge with 2 to 3 hair tips. |

## Artist's doubts
- Closed eyes in dead: see the measurement below.
- W tracer short: Minor 5. Muzzle dim in `idle_00`: Minor 3. Skill glint: Minor 6.
- Back rifle crossing the hood or visor edge in NW: accepted. The rifle is nearer the camera, and the spec draws it last in NW.
- N attack 00 and 05 showing only the muzzle: accepted. They are the ready and recovery poses; frames 01 to 04 show the barrel clear of the shoulder.
- Shortened hand rifle: accepted. It still reads as a long weapon, and both hands hold it.

## Checked and passed
- Attack and skill read in all 5 directions. The charge grows over the 4 skill frames (lime px 90 to 245 male, 112 to 274 female, S).
- Walk alternates legs and loops. Rifle is on the back in idle, walk, hurt and dead, and in the hands in attack and skill.
- No layer order errors or gaps seen. Hood and visor stay fitted to the head. Dead reads as lying in all 5 directions.
- Idle pulses in every direction (lime px 65 to 102 male, 85 to 143 female, S), weakest in W and N.

## Dead eyes, measured

The only lying face sprite in either folder is the `_closed` one (no open lying face exists). It was matched pixel for pixel against each dead stack; pixels not found are covered by the hood, visor or hair. At 2x the closed eyes are hard to make out, so the pose, not the eyes, carries the read.

```
{"who": "m s", "closed_face_px": 69, "found_in_stack": 39, "dark_px": 29, "dark_found": 19
{"who": "m sw", "closed_face_px": 59, "found_in_stack": 32, "dark_px": 25, "dark_found": 15
{"who": "m w", "closed_face_px": 80, "found_in_stack": 55, "dark_px": 36, "dark_found": 27
{"who": "m nw", "closed_face_px": 73, "found_in_stack": 51, "dark_px": 34, "dark_found": 27
{"who": "m n", "closed_face_px": 43, "found_in_stack": 18, "dark_px": 23, "dark_found": 11
{"who": "f s", "closed_face_px": 73, "found_in_stack": 61, "dark_px": 14, "dark_found": 14
{"who": "f sw", "closed_face_px": 70, "found_in_stack": 60, "dark_px": 10, "dark_found": 10
{"who": "f w", "closed_face_px": 81, "found_in_stack": 64, "dark_px": 16, "dark_found": 16
{"who": "f nw", "closed_face_px": 67, "found_in_stack": 50, "dark_px": 14, "dark_found": 14
{"who": "f n", "closed_face_px": 33, "found_in_stack": 21, "dark_px": 9, "dark_found": 9
```

## Measured

| Rule | Result |
| --- | --- |
| 250 stacks: 128 x 128, alpha 0 or 255, palette only | Pass, 250 of 250 |
| Edge contact | Pass, none; minimum margin 1 px |
| 890 `spr_*`: size, alpha, palette, edge, max 12 colours | Pass, 890 of 890; maximum 11 colours |
| Sheets 1024 x 3840, cells equal stacks, spare cells empty | Pass, 0 mismatches, both sexes |
| Flash on body, outfit, weapon and head in `hurt_*_00` | Pass, all brighter than frame 01 in every direction |
