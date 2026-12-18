# Art review: female Warrior animations, round 1 (2026-12-18)
Verdict: APPROVED WITH FIXES (recommendation only: LEO gives the final sign-off)

Scope: `assets/generated/anim_warrior_f/`: 125 stacks, 570 `spr_*` and `stack_*` files, `anim_warrior_f.png`, and the six strips. The stray `anim_warrior_m.blend` in that folder was ignored as instructed. Also checked: the male idle glow fix in `anim_warrior_m/strip_idle.png`. Method: one Blender pass (integrity, sheet, exposed suit, hair colours, silhouette against the male, helmet cover), and a visual check of all strips at 2x.

| # | Severity | Asset | Spec rule | Finding | Fix for the artist |
| --- | --- | --- | --- | --- | --- |
| 1 | Major | `spr_f_hair_high_ponytail_uh_*` and every N, NW and W stack | Palette: "Hair (4 colors x 3 tones): Hair, eyebrows"; Class designs: "Ponytail out of the helmet" | The ponytail uses only armour reds (`b23a3a`, `862a30`, `561c24`, `2a1c20`), all also in the outfit. In N and NW it reads as a red armour stripe, or a tie, from neck to belt, and in W as a back pad. Nothing shows it is hair. | Recolour the ponytail with one hair family from the master palette that is not red (for example the brown set, 3 tones plus its outline dark), in all 15 head sprites. |
| 2 | Major | idle, walk and attack in SW, W and NW | Class designs: female has "slimmer plates on the same bulk"; LEO: male and female "more different" | She reads as female at 1x in S and N: shoulders 60 px against 74, waist 52 against 64, plus the face. In SW, W and NW the dressed outlines overlap the male's by 83% to 87%, and shoulder, waist and hip widths are within 4 px. The flat ponytail adds nothing to the outline. | Angle the ponytail out about 30 degrees from the back of the helmet, so that it clears the back outline by 6 to 8 px in SW, W and NW. Keep it rigid; no extra frames are needed. |
| 3 | Minor | `stack_skill_sw_00` to `_03`, `skill_w_00` | Layers: the body "hides the parts behind it" | The far-hand sword covers 17 to 33 helmet px in skill SW, and 22 px in `skill_w_00`. The male has the same issue at a smaller size (9 to 12 px in skill SW). | Draw the weapon first in these five frames as well, and add them to the exception list. |
| 4 | Minor | `dead_sw_00`, `dead_s_00` | Checklist: "stacks with no gaps" | 78 and 44 interior bodysuit px at the joints. The highest standing frame is 35 (`skill_sw_02`). Better than the male; it reads as shadow at 1x. | Extend the thigh cuffs of the female outfit 1 to 2 px in the dead pose. |

## Male idle glow (round 3 Minor 13)
Fixed. The centre of each glow strip stays orange in frame 00 in all five directions.

## Motion (looked at, all pass)
- Poses carry over from the male without layer popping. Head layers sit on the body, and none detach.
- Walk alternates legs and arms and loops; the slimmer legs still read.
- Idle breathes and pulses. Attack has wind-up, swing, follow-through and recovery in every direction, and the W exceptions work: the sword hides 0 helmet px in `attack_w`, `skill_w_01` to `_03` and `attack_nw` (8 px in `attack_nw_04`).
- Skill is distinct, hurt flashes, and dead reads as lying with eyes closed in all five directions.
- The sword is the same size as the male's (within 1%). The female is 99 px tall in S idle, against 104.
- Suggestion: the rigid ponytail is acceptable for now. A 1 px lag in walk frames 01 and 05 would add life later.

## Measured, 125 stacks

| Rule | Result |
| --- | --- |
| 128 x 128, alpha 0 or 255, palette only | Pass, 570 of 570 files |
| Edge margin | Pass, no contact, minimum 1 px |
| Colours per layer | Pass, maximum 11 |
| Sheet 1024 x 3840, cells equal stacks, spare cells empty | Pass, 0 mismatches |
| S idle height 88 to 104 px | Pass, 99 px |
| Head anchor, pivot | Not measured in this round |

## For LEO
- The spec gives no hair colour per class or per character. Name the Warrior's hair family so that it never repeats the armour reds.
- Add `skill_sw_00` to `_03` and `skill_w_00` to the weapon draw-order exceptions, for both sexes.

# Re-check, round 2 (2026-12-18)
Verdict: APPROVED WITH FIXES (recommendation only: LEO gives the final sign-off). 1 Major: the ponytail shape.

Method: female walk, attack, skill and dead strips and the male skill strip, viewed at 2x. No script was run, so the artist's pixel counts are unverified.

| # | Status | Evidence |
| --- | --- | --- |
| 1 Ponytail colour | Fixed | Blonde. It no longer merges with the armour and reads as hair-coloured in all five directions. |
| 2 Female in side views | Fixed, but see finding 5 | The ponytail now clears the back outline in SW, W and NW in every frame, so she reads as female at a glance in all five directions. |
| 3 Helmet cover in skill SW and W | Fixed in frames 01 to 03, regression in 00 | Both sexes now draw the sword behind the helmet. In `skill_sw_00` and `skill_w_00` the sword is held across the front of the body, and drawing it first hides it completely; this was wrong in my round 1 finding. See finding 6. |
| 4 Dead suit | Fixed (artist's figure, 33 px, not re-measured) | Nothing shows at 1x. |

| # | Severity | Asset | Spec rule | Finding | Fix |
| --- | --- | --- | --- | --- | --- |
| 5 | Major | ponytail in all SW and W frames, both sexes' mirrored SE and E | Art direction: "read clearly"; Class designs: "Ponytail out of the helmet" | The 45 degree tilt points the tip up and back. With its smooth taper and no tie, it reads as a horn on the helmet in SW and as a curved tusk in W. In N and NW it hangs down and reads as hair. | Point it back and 20 to 30 degrees below horizontal, so that the tip sits lower than the root while still clearing the back by 5 px or more. Add a 2 px dark-red tie at the root, and one darker strand line along its length. |
| 6 | Minor | `skill_sw_00`, `skill_w_00`, both sexes | Animations, Skill | The sword is now hidden behind the body, so the skill starts with no visible weapon. | Draw the weapon last again in frame 00 only, and keep it first in frames 01 to 03. |

Minor count: 1 open (6). Finding 6 replaces round 1 Minor 3 for frame 00.
