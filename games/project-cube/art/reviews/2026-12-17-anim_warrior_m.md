# Art review: male Warrior animations, round 1 (2026-12-17)
Verdict: APPROVED WITH FIXES (recommendation only: LEO gives the final sign-off)

Scope: `assets/generated/anim_warrior_m/`: the male chin, and 25 frames x 5 directions. Method: one pass over all 565 `spr_*` and `stack_*` PNGs and the sheet, one rig pass over every key in `anim_warrior_m.blend`, one exposed-suit pass, and a visual check of the six strips at 2x with 20 frames enlarged further.

| # | Severity | Asset | Spec rule | Finding | Fix for the artist |
| --- | --- | --- | --- | --- | --- |
| 1 | Major | `stack_idle_*` | Animations, Idle: "accent glow pulse" | No pulse. The count of full-orange pixels does not change over the loop (S 120 in all four frames, W 227, NW 320). | In the pixel pass, use the darker orange from the master palette for the chest strip, visor and blade edge in frame 00, and full orange in frame 02. |
| 2 | Major | `stack_hurt_*_00` | Animations, Hurt: "flash frame" | No flash. The recoil itself reads well. | In frame 00, remap every layer's light and base tones to the white-plate tones and keep the outline. If LEO prefers an engine tint, change the spec instead (gap 1). |
| 3 | Major | `stack_attack_w_00`, `_01`, `_02`, `_05` | Layers: the body "hides the parts behind it" | The sword is in the far hand but draws over the helmet. In 00 and 01 the blade seems to grow out of the crest. The helmet matches its own sprite on only 90% to 96% of sampled pixels in these frames, against 100% in idle. | For the attack and skill weapon render, add the outfit and the posed helmet as holdouts with the body. Also check `skill_w_01` to `_03`. |
| 4 | Major | `stack_attack_s_02`, `sw_02`, `w_02`, `nw_03`, `n_03` | Class designs: "Plasma greatsword with a glowing edge" | The trail has a steel-grey inner band and a dark outline like the blade, so sword plus trail reads as a scythe. | Make `fx_attack_02` and `fx_attack_03` orange tones only, with no steel band and no outline, and leave a 1 to 2 px gap between trail and blade tip. |
| 5 | Major | `stack_attack_nw_04`, `n_04` | Animations, Attack: "Warrior swings" | The sword nearly vanishes in the follow-through: visible weapon pixels drop from 1,399 to 159 (NW) and from 1,381 to 235 (N). The NW remnant looks like a stray orange hook. | In attack key 5 (frame 04), raise the right hand and turn the blade outward, so that at least half the blade clears the body on screen left. Recheck S, SW and W, which share the key. |
| 6 | Major | `stack_walk_s_*`, `walk_n_*` | Art direction: "read clearly at 96 px tall" | The feet walk on one line. Ankles are 5.5 px apart, against 12.7 px in idle, so the front leg hides the rear one and frames 00 and 04 look like a hop on one leg. | In `walk`, move `foot.L` and `foot.R` from x = +/-0.041 to about +/-0.08. Leave the y and z keys alone. |
| 7 | Major | `stack_dead_s_00`, `sw_00`, `n_00` | Animations, Dead: "Lying on the ground" | S and SW read as sitting or leaning back: the head is raised (anchor z 0.313, hips 0.123), the face is mostly chin, and the eyes are open. S is still 89 px tall. In N the face is a thin slit above the helmet. W and NW read as a body. | Lower the head until the anchor z is about 0.15, lay the legs flat, close the eyes in the `lying` face, and tilt the lying head 20 to 30 degrees to one side. |
| 8 | Minor | `stack_attack_sw_03` | Animations, Attack | The contact trail is a thin sliver on the blade, so the hit frame is weaker than in other directions. | Widen the `fx_attack_03` arc so that it shows beyond the blade in SW. |
| 9 | Minor | `stack_attack_s_01` | Animations, Attack | The wind-up is weak in S: the sword tilts only slightly from frame 00. | Pull the right hand further back and up in attack key 2. |
| 10 | Minor | dead (all), `walk_n_02`, `attack_n_02` | Checklist: "stacks with no gaps" | Dark suit shows at joints. Interior dark body pixels: dead_s 217, dead_n 161, attack_n_02 97, hurt_s_00 95, walk_n_02 84. The measure may include some dark outline, so it runs above the artist's figures. At 1x it reads as joint shadow. | Extend the outfit's upper-arm and thigh cuffs under the neighbouring plates. Dead first. |
| 11 | Minor | hair masks | Layers: "Every hat also exports a hair mask" | No `mask_*` file is in this folder. The stacks show no hair poking through. | Export the helmet masks for upright, hurt and lying. |

## Suggestion (no spec rule broken)

- One-handed attack: acceptable. The swing reads, and two hands would hide more of the blade.
- Stride: acceptable once finding 6 is fixed. The rig's planted foot covers about 40 px of ground per 8-frame loop, so the game must move the character at that rate or the feet will slide.

## Result per action

| Action | Result |
| --- | --- |
| Chin | Pass: rounded in all five faces and all directions |
| Idle | Breathing passes (head moves 0, 1, 2, 1 px, closes cleanly). Fails on the glow pulse |
| Walk | Passes in SW, W and NW: legs and arms alternate, and the loop closes. S and N need finding 6 |
| Attack | Wind-up, swing, follow-through and recovery are all keyed. Fails in W (layering), NW and N (follow-through), and on the trail |
| Skill | Pass: distinct charged pose, with glow rising from 453 to 800 px in S |
| Hurt | Recoil passes. Fails on the flash |
| Dead | Passes in W and NW. Fails in S, SW and N |

## Measured

| Rule | Result |
| --- | --- |
| 128 x 128, alpha 0 or 255, palette only | Pass, 565 of 565 |
| 12 colours per layer | Pass, maximum 12 |
| No edge touch | Pass, smallest margin 1 px, in 21 frames |
| Sheet 1024 x 3840, cells equal stacks, unused cells empty | Pass, 0 mismatches |
| Outline | Pass, no bright pixel on any silhouette edge beyond the 3 px per frame tolerance |
| S idle height 88 to 104 px | Pass at the limit: 104 px in frame 00, including crest and sword handle |
| Planted foot | Pass: even rig steps of 0.075 units (about 3.2 px in S), so drift is under 0.5 px |
| Head on anchor | Pass: 0.5 px or less in S for idle, walk and attack, comparing helmet position with the rig. Other directions were checked by helmet match only; hurt, skill and dead anchors were not measured |
| Dead shift of 14 to 21 px | Not measured; the figure is the artist's |

## Spec gaps for LEO

1. **Flash and pulse:** decide whether they are baked into frames or done by the engine. Baking a pulse touches every glowing layer; an engine tint is cheaper across all characters.
2. **Head anchor:** the spec gives (64, 42.55) for male S upright. The current rig gives (64, 46.55) in idle 00. Update the spec, and recheck the female value.
3. **Dead pivot:** a body centred on (64, 116) cannot fit the cell in S. Allow one fixed offset per direction, exported with the anchors so the engine can undo it.
4. **Hand-held weapon layering:** the spec holds out the body only. Add the outfit and class headgear as holdouts in attack and skill. The trade-off is that the weapon sprite is then tied to that outfit and hat.
5. **Effects layer:** the trail and sparks are part of the weapon sprite. A separate `fx` slot would let the engine draw and tint them on their own.

# Re-audit, round 3 (2026-12-17)
Verdict: APPROVED WITH FIXES (recommendation only: LEO gives the final sign-off). 1 Major remains (3).

Scope: the overwritten files in the same folder. Method: two Blender scripts (all 595 `spr_*` and `stack_*` files plus the sheet; helmet cover and walk rig), all six actions viewed at 2x, and 20 frames enlarged.

## Status of the round 1 Majors

| # | Status | Evidence |
| --- | --- | --- |
| 1 Idle pulse | Fixed | Full-orange pixels now run 0, 61, 120, 61 in S, with the same pattern in every direction. |
| 2 Hurt flash | Fixed | Frame 00 is white plate in all five directions and the outline is kept. |
| 3 Sword over helmet, W | Partly | Attack is fixed: the sword hides 0 helmet px in every `attack_w` frame. `skill_w_01`, `_02` and `_03`, which round 1 asked to have checked, still draw the far-hand sword over the near helmet: 33, 55 and 100 helmet px hidden (sparks included), and part of the visor. **Remains Major.** Fix: draw the weapon first in `skill_w_01` to `_03`. |
| 4 Scythe trail | Fixed | The trail is orange only, with no steel band or outline, and reads as a swing. |
| 5 Lost follow-through | Partly | `attack_nw_04` is fixed (159 to 736 weapon px). `attack_n_04` only rose from 235 to 271 px. The blade tip now reads to the lower left, so the rest is **Minor**. Fix: turn the blade a further 20 to 30 degrees outward in N. |
| 6 Walk on one line | Fixed | Ankles are 10 px apart (5.5 before). Both legs show in S and N, and the planted foot still moves in even steps. |
| 7 Dead | Fixed | All five directions read as a body on the ground, with the head down and the face visible. |

## New findings

| # | Severity | Asset | Spec rule | Finding | Fix |
| --- | --- | --- | --- | --- | --- |
| 12 | Minor | `stack_attack_n_02`, `nw_02` | Animations, Attack | The trail ends in a straight vertical cut at about x = 108. In N it is a loose triangle beside the blade. | Taper the end of `fx_attack_02` to a point in these views, or omit it in N. |
| 13 | Minor | `stack_idle_*_00` | Pixel rules: glows use the accent colour "at full brightness" | The glow turns fully red, so visor and blade lose the class colour for one frame and jump to full orange when walking starts. | Keep the centre of each strip orange in frame 00 (the present frame 01 look) and full orange in 02. |

Round 1 Minors 8 to 11 were outside this re-audit and were not re-measured, except that no `mask_*` file is in the folder yet. `attack_sw_03` still shows no clear trail.

## The three choices

- **Draw order per frame: acceptable, and better than my holdout fix,** because the sword stays independent of armour and hat. It contradicts the spec's fixed order per direction, and I found no order table among the PNG and `.blend` files. The engine needs one, exported with the anchors.
- **Baked pulse and flash: acceptable.** They add sprites the spec does not name (`_pulse0`, `_pulse1`, `_flash`), and the 5 x 3 head sheet has no cells for them. Every head part needs the flash, and every glowing one needs the pulse.
- **`dead_s` yawed 60 degrees: acceptable.** It reads far better than the foreshortened view. It does look like a mirrored `dead_sw`, so S and SE corpses will be hard to tell apart, which matters little for a dead body. It breaks the rule of 45 degree steps, so it needs a written exception.

## Measured, all 125 stacks

| Rule | Result |
| --- | --- |
| 128 x 128, alpha 0 or 255, palette only | Pass, 0 failures (layer sprites included) |
| Edge margin | Pass: no contact, minimum 1 px, in 23 frames |
| Sheet 1024 x 3840, cells equal stacks, spare cells empty | Pass, 0 mismatches |
| Colours per layer | Pass, maximum 11 |
| Outline | Trail only: 9 attack frames have bright edge pixels, as requested in finding 4. The spec needs an exemption for effects |

## Spec changes for LEO

1. Allow a draw order per frame for hand-held weapons, exported as data.
2. Name the pulse and flash variants and give them sheet cells.
3. Exempt effects from the outline rule.
4. Allow the `dead_s` yaw.
5. Walk speed is now about 35 px of ground per 8-frame loop. This replaces the 40 px in round 1.
