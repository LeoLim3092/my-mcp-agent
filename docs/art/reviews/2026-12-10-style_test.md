# Art review: style test, Warrior male v1, round 1 (2026-12-10)
Verdict: APPROVED WITH FIXES (recommendation only: LEO has not seen the strip yet, and LEO gives the final sign-off)

Scope: spec pipeline steps 1 to 4. Files: `studio.blend`, `palette_master.png`, `base_body.blend`,
`part_outfit_warrior.blend`, `part_weapon_warrior.blend`, 15 `raw_m_*_idle_*_00.png`, 15 matching `spr_*`,
`test_warrior_m_v1.png`. `smoke_test.png` and `tonetest_*.png` are scratch files and were not audited.
No earlier review exists.

| # | Severity | Asset | Spec rule | Finding | Fix for the artist |
| --- | --- | --- | --- | --- | --- |
| 1 | Major | `part_outfit_warrior.blend`, `part_weapon_warrior.blend` | Camera and light: "One fixed ortho scale for all six characters"; Pipeline 1: "Every later file is built from it." | Both part files carry their own `SpriteCam` with `ortho_scale` 1.63423 and `shift_y` 0.03125. `studio.blend` and `base_body.blend` have 1.92 and 0.08706. Each part file also holds a second `Body` (748 tris), `Armature`, `Key` and `Pivot`. The v1 layers were rendered at 1.92 (all layers stack cleanly), but any later render that opens a part file as `blend_file`, or appends all of its objects as the skill's `append_part` does, would render at the wrong scale or with a duplicate body. | Rebuild both part files from `base_body.blend` (camera 1.92 / 0.08706). Save only the part mesh, parented to `Armature`. Print `cam.data.ortho_scale` and `shift_y` in the `META:` line of the save call. Save as `_v2` or check with LEO before overwriting. |
| 2 | Major | `test_warrior_m_v1.png`, SW / W / NW cells | Camera and light: "Asymmetric gear (a weapon in one hand) must still look right when mirrored"; checklist: "Mirrored SE, E and NE frames look correct, including the weapon hand." | The greatsword is held upright in the right hand at the side: screen left in S (x 19 to 48) and screen right in N (x 81 to 108). If SW is mirrored for SE, the sword lands on screen right (x 77 to 91), so it jumps hands when the character turns S to SE to E. | For idle, move the greatsword to a centered pose so mirroring cannot show a hand swap. Either sheathe it diagonally across the back power pack (weapon bone on `spine`, blade tip over the right shoulder) or plant it point-down in front, held in both hands at x 64. Re-render the weapon layer in all 5 directions. If LEO accepts RO-style hand swapping, this item becomes a spec change instead (see spec gaps). |
| 3 | Minor | W and SW cells | Class designs, Warrior silhouette rule: "huge shoulder pauldrons and a big weapon" | In W the holdout hides all but 62 px of the sword, leaving a thin orange spike above the helmet that reads as an antenna. In SW one orange edge strip shows down the left side of the torso, separate from the blade. | Fix #2 also fixes this. Otherwise tilt the weapon bone 25 to 30 degrees back so the blade clears the helmet silhouette in W. |
| 4 | Minor | all `spr_*`, strip | Pixel rules: "16 to 24 colors drawn from a 32-color master palette"; "Shading uses 3 tones per material" | The stacked character uses 15 colours, below the 16 minimum. Skin shows only 2 tones (`e0a882`, `b97a5a`; shadow `7e4a38` unused). Steel shows only `7c8794`. | Let the face get its shadow tone: lower the Toon BSDF `Size` on `skin1` from 0.6 to 0.4, or rotate the helmet brim so it shades the lower face. That brings the count to 16 or more with 3 skin tones. |
| 5 | Minor (spec gap) | `spr_m_weapon_warrior_idle_*` | Modular parts: "Render each part on its own, with the base body set as a holdout" | The weapon layer used body plus warrior outfit as the holdout. That is correct for this outfit, but it ties the weapon layer to the warrior outfit: a weapon worn over any other outfit would have holes or overlaps. | No change for v1. LEO decides the rule (see spec gaps). Record the holdout set in each render call's `META:` line. |

## What passed (measured)

- Inventory: all files present, named per Outputs (`raw_m_body_base_…`, `spr_m_outfit_warrior_…`, `test_warrior_m_v1.png`).
- Triangles: body 748 + outfit 1216 + weapon 120 = 2084, inside the 2,000 to 5,000 range.
- Camera in `studio.blend` and `base_body.blend`: ORTHO, pitch 40 degrees (rot X 50), ortho 1.92, shift_y 0.08706. The world origin projects to px (64.00, 116.00).
- Render settings: Cycles, CPU, 16 samples, denoising off, filter 0.01, transparent film, 128 x 128 at 100 %, Standard view transform.
- Light: one SUN (energy 2, rotation 50/0/-35, light from screen upper left, as the sprites confirm), world background as soft fill, no ground plane.
- `base_body.blend`: shape keys `male` and `female`. The armature has hips, spine, head, `head_anchor`, arms, hands, legs, feet and `weapon` bones.
- Strip: 640 x 128, cell order S, SW, W, NW, N. Restacking the `spr_*` layers in the spec draw order (front: body, outfit, weapon; back: weapon first) reproduces the strip exactly (0 differing px).
- Alpha {0, 255} in every `spr_*` and the strip. 15 colours, all in `palette_master.png` (32 x 1).
- Only `ff7a00` (orange accent) is fully saturated. It is used only on glow parts (visor, chest bar, blade edge, power-pack vents).
- S height 101 px (rows 22 to 122), inside 88 to 104. Lowest opaque row: S 122, SW 124, W 122, NW 122, N 119. The artist's numbers are correct.
- No edge touch. Smallest margins: SW bottom 3 px, W top 11 px.
- Outline: every boundary pixel of the stacked silhouette is a dark shade (`1c1a22` 916, `561c24` 369, `2a1c20` 157, `2f2b36` 1). No gaps, and none are pure black.
- Feet: centred on x 64 (S feet at x 54 to 61 and 66 to 73). Body sole at z 0.00, boots at z 0.01.
- Visual: the chunky armoured trooper with pauldrons, glowing blade, open-face helmet with visor and back power pack reads as a Warrior in solid black in S, SW, NW and N. Light direction and 3-tone toon banding are consistent. The design looks original (no RO costume, sprite or palette resemblance).

## Spec gaps for LEO

1. **Foot row vs pivot (the artist's dispute): spec gap, not a defect.** Pixel rules say "Feet touch the pivot at pixel (64, 116)" and the checklist says "The feet sit on row 116 … plus or minus 1 px". With a 40-degree ortho camera, a ground point 0.15 units in front of the origin projects to row 122.4 (measured). Oversized feet plus the 1 px outline therefore always reach below 116, and how far depends on direction (119 to 124). The artist met the pivot exactly. Suggested wording: "The ground point between the feet (world origin) projects to pixel (64, 116) ±1, and the lowest opaque row is 124 or above in every frame." Under that wording the item passes. Taken literally, it fails.
2. Palette size: Pixel rules say "16 to 24 colors", but the checklist only says "24 colors or fewer". Is 16 a minimum or not?
3. Step 4 says "idle frame 1" while Outputs say "Frame numbers are two digits starting at `00`". The artist used `_00`. Say "frame `00`".
4. Holdout set: "with the base body set as a holdout" does not say whether a weapon (or a hat over hair) should also hold out the outfit layer. Decide which layers hold out which.
5. Mirroring vs weapon hand: the rule "including the weapon hand" cannot hold for a one-handed side carry under mirroring. Either require centered or back-carried weapons in idle and walk, or accept hand swapping in mirrored directions, as RO does.
6. Head layers: step 4 does not require a hair or face layer, so leaving them out is correct. But `base_body.blend` bakes eyes into the body (material `eye`), while Modular parts makes Face its own head layer. The open question also says "This spec renders the whole character in one layer for now", which contradicts Modular parts. Decide before the catalog test.
7. "plus a soft fill" is not defined. The world background serves as fill (strength 1.15). Say whether a second light is required.

## Acceptance checklist items that apply to the style test

| Item | Result |
| --- | --- |
| Files named as under Outputs | Pass |
| Layers stack with no gaps or misaligned pixels (1 combination) | Pass |
| Alpha 0 or 255 | Pass |
| Colours in master palette, 24 or fewer | Pass (15) |
| Height 88 to 104 px, S idle | Pass (101) |
| Feet on row 116 ±1 | Fail as written (122); pass under spec gap 1 wording |
| No edge touch | Pass |
| 1 px outline unbroken | Pass |
| Class recognizable in black silhouette at 1x | Pass (only one class exists to compare) |
| Mirrored SE/E/NE correct, incl. weapon hand | Fail (finding #2) |
| LEO approved the style test | Pending |
