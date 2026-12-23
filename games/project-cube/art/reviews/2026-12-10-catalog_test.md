# Art review: catalog test, both sexes, round 1 (2026-12-10)
Verdict: APPROVED WITH FIXES (recommendation only: LEO has not seen the catalogs or the style test, and LEO gives the final sign-off)

Scope: spec pipeline step 5. Files: `catalog_m.png`, `catalog_f.png`, 112 `spr_<sex>_<slot>_<item>_{idle_s_00|upright_s}.png` (56 per sex) and matching `raw_*`, 58 new `part_*.blend` (22 body-region, 36 head), `part_outfit_warrior_v2.blend`, `base_body.blend`, `base_body_v2.blend`. Scratch files (`chk_*`, `tonetest_*`, `smoke_test.png`) were not audited. Method: one Blender pass over every `spr_*` and catalog cell, one pass over every part file, 20 random stacks (10 per sex), and 4x/3x crops of faces, outfits, weapons, long hair and four full stacks.

| # | Severity | Asset | Spec rule | Finding | Fix for the artist |
| --- | --- | --- | --- | --- | --- |
| 1 | Major | `palette_master.png`; `spr_*_outfit_mage`, `spr_*_outfit_ranger` | Class designs: "Base colors … White plate, navy coat … Olive, sand"; Master palette: "Skin (4 tones, 2 skin sets)"; Modular parts, Body: "skin set 1 or 2" | The 32 colours hold one skin set (`f6d3b3 e0a882 b97a5a 7e4a38`), no navy, no olive, no sand. The Mage coat uses steel blue `9aa6ba/6a7488` and the Ranger uses the blonde hair ramp `c49a48/8e6a2e`, so the Ranger reads brown, not olive. The style-test review missed this. The spec freezes the palette after the style test, so this needs LEO. | Propose `palette_master_v2.png` to LEO: replace one ramp (for example steel `a9b3be/7c8794` merged into steel blue) and the two spare outline darks with navy (3 tones), olive (3 tones), sand (2 tones) and skin set 2 (4 tones), keeping 32 or growing to 40. Re-snap Mage and Ranger layers only after LEO approves. |
| 2 | Major | random stacks, both sexes | Checklist: "a stacked character uses 24 colors or fewer" | 13 of 20 random stacks exceed 24 colours (range 20 to 30). Example: `m` combo of sneakers, cargo pants, zip jacket, energy-cell belt, fingerless, data-chip pendant, scarred, side ponytail, ear cuff, beanie, mage staff = 28. Each part is valid alone (single-part stacks 10 to 17). | LEO decides (spec gap 3). Until then, cap every non-outfit part at 4 colours plus outline, and reuse the body's ramps: belts, necklaces and earrings take only gunmetal (`6e7480 4c525e 30343e`) plus one accent. |
| 3 | Major | all 10 `spr_*_face_*_upright_s.png` | Art direction: "read clearly at 96 px … not from fine detail"; brief/skill: "a detail smaller than about 0.03 units (2 px) disappears" | Faces sit on rows 50 to 60, directly on the collar, at the bottom of a head that reads as a bald dome from the 40 degree camera. Expressions are 1 px brow and eye marks: Calm, Determined, Cool and Fierce are hard to tell apart at 1x. `hat_cap_visor` covers the eye row entirely, so the face is lost under that hat. | Move face features up 0.04 units (about 3 px) on the head, so the eye row lands near px 50 and the mouth near 56. Draw eyes 2 x 3 px and brows 3 x 1 px minimum, with a 1 px skin gap between them. Re-check that `hat_cap_visor`'s brim ends at least 1 px above the eye row. |
| 4 | Major | head layers over `outfit_warrior`, `outfit_ranger` | Modular parts: "The class outfit hides the top, bottom, gloves and feet layers when equipped. Hats sit over every hairstyle." | Draw order puts hair and face after the outfit, and the head parts were rendered with only the bare body as holdout. In a stack, `hair_spiky` sits on top of the Warrior helmet, and `hair_high_ponytail` sits over the female Ranger visor. Any helmeted or hooded outfit will show this with any long or tall hairstyle. | Spec decision needed (spec gap 4). Recommended: split each outfit's headgear (Warrior helmet, Ranger hood or visor) into a `hat` item (`hat_warrior_helmet`, `hat_ranger_hood`, `hat_ranger_visor`) so the existing hat-over-hair rule and `_uh` variants handle it. |
| 5 | Major | all 58 new `part_*.blend`, `part_outfit_warrior_v2.blend` | Modular parts, Clothing box: "parented to the shared armature, and rendered with the same script as the existing items" | Verified: no part file has a camera, light, armature or scene (Major 1 of the style test fixed for these). But there are two rebind conventions. Body-region parts have an Armature modifier whose `object` is None, plus property `armature`. Head parts have no modifier and properties `rig_parent`/`rig_bone`. Head parts also use two coordinate spaces: faces, earrings and `hat_headset_band` are stored bone-local (z about -0.15 to 0.25), while all hair, `hat_beanie` and `hat_cap_visor` are stored in world space (z 0.89 to 1.76). One rebind routine cannot place both groups. The artist's reason (`libraries.write` writes dependencies, so a parent drags the armature in) matches Blender's documented behaviour. It was not re-tested here. | Pick one convention and re-save: all parts store world-space geometry with custom properties `rig_parent="Armature"` and `rig_bone` (`""` for deform parts) and keep the Armature modifier with an empty object. Add the rebind snippet to the skill (spec gap 5). Print the z range of every part in its save `META:` line. |
| 6 | Major (carried) | `spr_m_weapon_warrior_idle_*`, new `spr_f_weapon_warrior_idle_s_00.png` | Camera and light: "Asymmetric gear … must still look right when mirrored" | Style-test Major 2 is still open. The female greatsword was rendered in the same one-hand side carry (x 19 to 51). | As in the style-test review: carry it across the back or planted centred, then re-render both sexes. |
| 7 | Major (carried) | `part_weapon_warrior.blend` | Pipeline 1: "Every later file is built from it." | Style-test Major 1 is fixed for the outfit (`part_outfit_warrior_v2.blend` holds one mesh and no camera) but not for the weapon. The file still has `SpriteCam` 1.634, a light, a second `Body`, `Armature` and `Pivot` (7 objects). | Save `part_weapon_warrior_v2.blend` the same way as the outfit v2. |
| 8 | Minor | `base_body_v2.blend` | Art direction: "Female has narrower shoulders, wider hips" | The `female` key now works (max delta 0.0252, shoulder width 0.494 to 0.444, 447 px differ on rows 57 to 90). At 1x the two bodies are still almost the same: hips are not visibly wider. | Raise the hip push to x * 1.2 for 0.45 < z <= 0.78, and narrow the waist (z 0.78 to 0.86) to x * 0.85. |
| 9 | Minor | `base_body*.blend`, all face parts | Modular parts: Face is its own head layer | The body still bakes eyes in, and each face carries skin patches to hide them. The patches use skin set 1, so they will show as squares on a skin set 2 body. | Remove the `eye` material faces from `Body` in `base_body_v3.blend`, then drop the skin patches from the face parts. |
| 10 | Minor | `hair_braid`, `hair_twin_tails`, `hair_space_buns`, `hair_side_ponytail`, `hair_high_ponytail` (cyan), `hair_half_shaved`, `hat_headset_band` (lime), `hat_beanie` (orange) | Pixel rules: "Glow accents … use the class accent color … They are the only fully saturated pixels" | Saturated accent pixels on hair ties and hats that are not glow parts and belong to no class. A cyan tie on a Warrior clashes with orange. | Use white plate `f2f4f6` or red `b23a3a` for hair ties. Keep accents only on emitters, and see spec gap 2 for which accent classless gear uses. |
| 11 | Minor | `hair_high_ponytail`, `hair_mohawk`, hats | Checklist: "height is 88 to 104 px" | The body is 91 px (rows 32 to 122). With `hair_high_ponytail` the top is row 15 (108 px), and 3 of 20 random stacks reach 105 px. | Lower the ponytail tip by 0.06 units, or LEO says hair and hats are excluded from the height rule (spec gap 6). |
| 12 | Minor | all `spr_f_{face,hair,hat,earrings}_*` | Modular parts: "rendered from the same camera, pose and frame as the body" | Head parts were rendered on `base_body.blend` (v1, where the female key did nothing), so female hair was held out by the male shoulders. No holes were visible in the 4x crops, but the female layers do not match the v2 body they are stacked on. | Re-render the female head parts from `base_body_v2.blend` with `female` = 1. |
| 13 | Minor | `spr_*_weapon_mage_idle_s_00.png` | Class designs: "Holo-staff with a ring emitter" | At 1x the staff shaft is hidden behind head and body. Only a floating cyan ring above the head and a stub at the hand remain. | Tilt the weapon bone so the shaft runs beside the body on screen right, ring above the right shoulder. |
| 14 | Minor | `spr_m_outfit_ranger`, `spr_f_outfit_ranger` | Class designs: Ranger male "Hood up, scarf over the lower face", female "Short hair with a visor, no hood" | The male hood is there but no scarf is visible. The female shows a dark band around the mouth that reads as a beard at 3x. | Give the male a 2 px tall scarf band in gunmetal under the eye row. Remove or lighten the female lower-face band. |
| 15 | Minor | all hair parts | Modular parts: "Each hairstyle has an `under_hat` shape key, rendered as a second variant" | 19 of 20 hair parts have an `under_hat` key (`hair_buzz_cut` delta 0, acceptable). No `_uh` layers are rendered yet, so the catalog cannot show hats over hair. In a stack, `hair_mohawk` pokes through `hat_cap_visor`. | Render `_uh` for all 20 hairstyles in the next head pass and add one hat-over-hair row to the catalog. |
| 16 | Minor | `base_body_v2.blend` | Art direction: "two shape keys, `male` and `female`" | The `male` key is empty (delta 0). Basis is the male shape, so this is harmless. | Leave it, or LEO allows "Basis = male" in the spec. |

Earlier review follow-up: Major 1 is fixed for all new parts and the outfit, and still open for the weapon (#7). Major 2 is open (#6). Minor 3 is not re-checked (S only). Minor 4: the stack now often goes over the limit rather than under (#2). The earlier review missed that the v1 `female` key was a no-op. It is now fixed in v2.

## Artist notes checked

| Note | Result |
| --- | --- |
| Parts saved unparented with Armature modifier or `rig_parent`/`rig_bone` | True. But there are two conventions and two coordinate spaces (#5). |
| Face parts carry skin patches over baked eyes | True. The body eyes are hidden in all 10 face stacks (#9). |
| Outline pixels inside the head dropped for faces | True. No stacked-silhouette outline gaps result. |
| Body `male` key still empty | True (delta 0.0) (#16). |
| Navy, olive, sand not in palette | True (#1). |
| Female head mesh same as male | True. Earrings and `hat_headset_band` layers are pixel-identical m and f, and the head bones are at the same px. |
| `head_anchor` at px (64, 46.55) | True in both `base_body.blend` and `base_body_v2.blend`, camera 1.92 / 0.08706 unchanged. |

## What passed (measured)

- Inventory: 56 cells per sex: body, 3 outfits, 3 weapons, 3 each of top, bottom, gloves, feet, belt and necklace, 5 faces, 20 hair, 3 hats and 3 earrings. Names follow Outputs. Catalogs are 1024 x 1008.
- Every catalog cell equals body plus its `spr_*` layer restacked (0 differing px, 112 cells).
- Alpha is only 0 or 255 in all 112 layers. Every opaque colour is in `palette_master.png`.
- No layer touches the cell edge. No outline gaps on any single-part stack or on 20 random stacks.
- Only `ff7a00`, `00e5ff` and `8cff00` are fully saturated. Outfits use them only on glow parts.
- Part files: one mesh each, no camera, light, armature or scene. Female keys are present on every part that needs one. Tris: part 24 to 972, worst full stack about 4,300 (under 5,000).
- Visual: the three outfits read apart in silhouette (Warrior widest with pauldrons, Mage narrow coat with orb, Ranger hood and rifle across the back). Male and female outfits are clearly the same class. Female Mage has the asymmetric coat and female Ranger has the visor with no hood. Light direction and toon banding match the style test. All designs look original.

## Acceptance checklist items that apply to the catalog test

| Item | Result |
| --- | --- |
| Catalog shows every slot at its minimum count, both sexes | Pass |
| Files named as under Outputs (frames and sheets beyond step 5 out of scope) | Pass |
| Any combination stacks with no gaps or misaligned pixels (20 combos) | Pass. Alignment is exact, but see #4 for layer-order conflicts. |
| Hair under every hat | Not testable: no `_uh` renders (#15) |
| Head layers on the head anchor within 1 px | Pass (one pose, anchor identical m and f) |
| Alpha 0 or 255 | Pass |
| Master palette, 24 colours or fewer per stack | Fail: palette pass, but 13 of 20 stacks have 25 to 30 colours (#2) |
| Height 88 to 104 px, S idle | Fail on 3 of 20 stacks. Body (91) and outfits (93 to 100) pass (#11). |
| Feet on row 116 ±1 | Fail as written (lowest row 122 to 124). Passes under the style-test spec gap 1 wording. |
| No edge touch | Pass |
| 1 px outline unbroken | Pass |
| Class outfit recognizable in black silhouette at 1x | Pass |
| Mirrored SE/E/NE | Not applicable (S only) |
| Male and female clearly the same class | Pass |
| LEO approved the style test and the catalog test | Pending |

Of the 12 items that can be scored: 9 pass and 3 fail (75%), or 10 of 12 (83%) if LEO adopts the style-test foot-row wording.

## Spec, skill and role gaps for LEO

1. Palette vs spec: "Base colors … navy coat … Olive, sand" and "Skin (4 tones, 2 skin sets)" cannot be met by the 32 frozen colours. Spec also says "The agent defines the exact hex values in the first style test and keeps them fixed after that." Allow one approved palette revision.
2. "Glow accents (visors, energy blades, conduits) use the class accent color" does not say what colour classless parts (belts, hats, hair ties) use.
3. "a stacked character uses 24 colors or fewer" cannot be guaranteed with free mixing of 12 slots, 3 accents and many ramps. Either budget colours per slot or raise the limit for player combinations.
4. "The class outfit hides the top, bottom, gloves and feet layers when equipped" says nothing about hair, hat or face under helmets and hoods. Class designs also put hair in outfits ("Ponytail out of the helmet", "swept-back hair", "side ponytail", "Short hair"), while hair is a separate player-chosen slot.
5. "parented to the shared armature" (Clothing box) vs the skill's `append_part` (`dst.objects = list(src.objects)`) and "each with objects parented to the shared armature from `base_body.blend`": parented saving drags the armature into the file. Specify the unparented-plus-rebind convention and add the rebind code to skill §4b.
6. "The character's height is 88 to 104 px" does not say whether hair and hats count.
7. Still open from the style test: "This spec renders the whole character in one layer for now" contradicts Modular parts, and "Feet touch the pivot at pixel (64, 116)" (gap 1).
8. Spec Tooling cites "`docs/blender-mcp-limitations.md`", which does not exist.
9. Skill §5 `pixel_pass` uses `np.roll`, which wraps opaque pixels from one edge to the other. The artists pad instead. Change the skill to padding.
10. Role file lists assets as "`char_*.blend`, `raw_*.png`, `spr_*.png`, `sheet_*.png` and `test_*.png`". It omits `part_*.blend`, `base_body*.blend` and `catalog_*.png`. Its check "the camera, ortho scale and light match `studio.blend`" no longer applies to part files, which by design carry no camera.
