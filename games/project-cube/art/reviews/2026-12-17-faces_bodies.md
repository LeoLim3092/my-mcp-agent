# Art review: faces and bodies, round 1 (2026-12-17)
Verdict: APPROVED WITH FIXES (recommendation only: LEO gives the final sign-off)

Scope: `assets/generated/faces_bodies/`: `base_body.blend`, 64 `part_*.blend`, 363 `spr_*.png`, and the five comparison sheets. Method: one Blender pass over every sprite, shape key and part file, one pass for exposed bodysuit in 7 outfit stacks, and a visual check of all sheets plus 4x crops of 10 stacked heads (S and SW) and 4 male outfits (S).

Acceptance: (a) **FAIL in part**: S faces are easy to tell apart, but the "features 2 px or larger" rule fails in SW and W. (b) **PASS**. (c) **PASS with fixes** (Minors 4 and 5, and the missing weapon in finding 3).

"Thin" below means a face pixel that is not part of any 2 x 2 block of one colour.

| # | Severity | Asset | Spec rule | Finding | Fix for the artist |
| --- | --- | --- | --- | --- | --- |
| 1 | Major | `spr_*_face_*_upright_sw`, `_w` | Art direction: "read clearly at 96 px tall ... not from fine detail"; LEO's brief: features 2 px or larger | Features break into 1 px specks when turned. Thin share in SW: freckled 40/44, calm 36/40, bright 39/47, scarred 41/51, determined 30/38. In W: calm 21/25, bright 21/29, freckled 18/26. Calm's eye becomes a black and white checker, and the freckles smear. Only visor_eye, cyber_tattoo and the scar keep a clear mark. | Add a `profile` shape key to all 10 face parts and use it at 1 for W and SW (or a separate `profile_sw` value if one shape cannot serve both). Per visible eye: one brow bar 4 x 2 px, one dark eye block 2 x 3 px, one white block 2 x 2 px, each facing the camera at that angle. Freckles: two 2 x 2 px dots. Target: at most 25% thin pixels per face in S, SW and W. |
| 2 | Major | male faces in SW; `base_body.blend` `male` key | Faces: "Determined (sharp brows), Calm (soft eyes), Scarred (cheek scar), Grinning (open smile)"; LEO's brief: distinct mouths | The raised male chest covers the chin and mouth in SW. Determined, calm and scarred show no readable mouth there, and the closest pair, determined/scarred, differs by only 36 px in SW and 30 px in W (44 in S). | Raise the male head by 2 px at render scale through a per-sex head offset on the head bone and the exported head anchor, female -1 px only if the neck still joins. Move the male mouths up 1 px. Re-render every head part with the same offset. Keep S height at 104 px or less in the Mage stack, now exactly 104. |
| 3 | Major | `part_weapon_warrior.blend` (missing from this folder) | Camera and light: weapons are "held in the hand in attack and skill" | Only the back-carried Warrior weapon was refitted. The hand-held one exists only as the old file in the parent folder, fitted to the old hands. | Refit the hand-held weapon to the new `male` and `female` hand positions, save it here as `part_weapon_warrior.blend`, and render S and SW for both sexes in the grip pose. |
| 4 | Minor | male Ranger, Mage and jacket stacks, S and N | Checklist: "stacks with no gaps or misaligned pixels" | Bodysuit shows as a dark sliver between sleeve and torso: interior pixels, outline excluded, Ranger 32, Mage 16, jacket 16, at rows 72 to 79. This is above the reported 9 px, and the male Ranger was not reported. At 1x it reads as a shadow line. | In the `male` key of `outfit_ranger`, `outfit_mage` and `top_zip_jacket`, extend the inner sleeve and side torso faces over the arm gap at rows 72 to 79. Target: 4 px or fewer per frame. |
| 5 | Minor | Warrior stacks, both sexes | Same rule | 6 interior px at the waist (row 72 male, 74 female), up to 4 at the male knee in W, and 15 to 16 px of boot sole outline in S. | Lower the chest plate hem by 1 px and drop the boot sole to the body's foot row. |
| 6 | Minor | `hair_bob`, `hair_dreadlocks`, `hair_messy_medium` | Faces: brows carry the expression | Visible face features in S, worst face: bob 62%, messy medium 68% male and 72% female, dreadlocks 72%. Eyes stay visible, so the faces still read, but brows are lost. | Raise the fringe hem by 2 px in all three, in both sex keys. |
| 7 | Minor | `hat_cap_visor` | Faces | Only 24% to 25% of the face features show; the eyes are fully covered. Acceptable for a visor hat, so this is a LEO choice (see gap 1). | If LEO wants eyes: raise the visor plate by 3 px so that it covers the brows only. |
| 8 | Minor | `face_calm`, `face_freckled`, `face_visor_eye` in S | LEO's brief: features 2 px or larger | Thin share in S is 30/58, 32/64 and 47/102. They still read at 1x. | Make calm's brows and smile 2 px thick, freckled's eyes solid 2 x 3 px, and the visor_eye frame 2 px thick. |
| 9 | Minor | Warrior strip and Ranger visor in N | Checklist: stacking with no misaligned pixels | Reported by the artist as slightly visible from behind. Too small to show at 1x on `fit_check.png`; not measured here. | End both strips at the side of the head, so that no face points backward. |

## Suggestion (no spec rule broken)

- In W the two bare bodies overlap by 87%, so sex reads mainly from hair and outfit there. A slightly deeper male chest and a fuller female hip in profile would help. The female hips look wide against her waist but are not wider than the male's in pixels.

## Measured

| Rule | Result |
| --- | --- |
| Cell 128 x 128, alpha 0 or 255, no edge touch | Pass, 363 of 363 sprites |
| All colours in `palette_master.png` (32) | Pass, 363 of 363 |
| 12 colours per part or fewer | Pass, maximum 12 (`m_outfit_mage` S); face layers 4 to 8 |
| S height 88 to 104 px | Pass: bare body 92 male, 89 female; dressed stacks with weapon 93 to 104 |
| Shape keys on the body | Pass: `male` 0.0615, `female` 0.0469, matching the artist |
| Shape keys on parts | Pass: every part has working `male` and `female` keys. `hair_buzz_cut` `under_hat` is 0, accepted in the catalog review |
| Part files: mesh only, Armature modifier | Pass, 64 of 64 |
| Face pairs in S, pixels that differ | Closest: determined/scarred 44, determined/calm 56, bright/cyber_tattoo 57, cool/fierce 60. The artist's two figures are confirmed |
| Bare silhouette overlap, male against female | S 64%, SW 76%, W 87%, NW 77%, N 65% (lower is more different) |
| Dressed overlap in S, without weapon | Warrior 77%, Mage 75%, Ranger 69%, tee set 67% |

The shoulder rows agree with the artist's 44-46 against 30-32 px. The waist figures (26 against 18) were not confirmed, because the arms overlap the waist rows in S.

## What passed

S faces read at 1x, each with its own brows, eyes and mouth: the scar, grin, cyber eye, half-lidded eyes, red war paint and cyan cheek line are clear. Male and female read as different people in solid black. All five outfit sets per sex keep their class shape, and nothing looks copied from an existing game.

## Not checked

Outline gaps, tones in the raw renders, triangle counts, camera and light against `studio.blend`, pivot projection, random stacks, and the hurt-tilt and lying head poses.

## Spec gaps for LEO

1. May a hat hide the eyes completely (`hat_cap_visor`)?
2. The spec has no `profile` key for faces and no per-sex head offset. Add both to Modular parts if LEO accepts findings 1 and 2.
3. Add "face features are 2 px or larger in S, SW and W" to Pixel rules, so that it can be checked.

## Order of work

Before any animation: 1 and 2, because the head anchor and every head layer depend on them. Before the Warrior attack and skill: 3. Findings 4 and 5 should be fixed for an outfit before its own animation is rendered, since each defect would be repeated in every frame. The rest can wait.
