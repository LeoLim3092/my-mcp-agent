# Sci-fi RO-style character sprite spec

Owner: LEO · 2026-12-10 · Live copy: https://claude.ai/artifact/9eqZQNza6GKe24VK9U4Eve

## Goal and scope

The agent produces six playable character sprite sets: Warrior, Mage and Ranger, each as a male and a female version. The look is sci-fi pixel art, shown the way Ragnarok Online shows characters: small chibi figures seen from a fixed high camera angle, with 8 facing directions.

The agent builds every character as a low-poly 3D model in Blender, renders it from the fixed camera, and turns the render into pixel art with a scripted cleanup pass. All Blender work goes through the Solo Game Studio MCP tool `run_blender_script` under the Artist role.

| Class | Main stat | Sci-fi role | Combat range |
| --- | --- | --- | --- |
| Warrior | STR | Armored frontline trooper | Melee |
| Mage | INT | Psionic tech-caster | Ranged spells |
| Ranger | DEX | Recon sharpshooter | Long-range weapon |

Characters are built as layered parts (a paper doll), so players can mix hairstyles, faces, clothing and accessories. See Modular parts. Out of scope for this spec: monsters, NPCs, maps and UI art.

**Hard rule:** all designs are original. Do not copy Ragnarok Online characters, outfits, sprites or palettes. Take only the general presentation (chibi proportions, camera angle, 8 directions) from it.

## Tooling and limits

Every step runs through `run_blender_script(script_content, blend_file=None)`. Each call starts a fresh headless Blender, so the agent must plan around these limits (from `docs/blender-mcp-limitations.md`):

| Limit | Value | What the agent must do |
| --- | --- | --- |
| Wall time | 30 s per call | Batch frames and directions up to about 20 s per call (roughly 60 to 100 renders). Split anything slower. |
| CPU | 1 thread, no GPU | Use the Cycles engine on CPU at low samples. Do not rely on EEVEE or Workbench, which need a GPU or OpenGL. |
| Memory | 4 GiB | Keep each character under about 5,000 triangles. Use no image textures, only flat material colors. |
| Network | None | Use no downloaded assets or add-ons. Build everything in code. |
| Inputs | Read-only snapshot at `/workspace` | Load earlier work by passing its `.blend` path as `blend_file`. Read earlier PNGs from `/workspace`. |
| Outputs | Only files written under `/output` | Write only `.blend` and `.png` files. Anything else, including `.blend1` backups, `.json` or `.txt`, fails the whole call. |
| Overwrite | Same name replaces the old file | Version style tests with a suffix like `_v2` so earlier approved files are kept. |

Outputs are published to `~/game_workspace/assets/generated/`. Because JSON cannot be exported, the agent prints any metadata (frame counts, bounding boxes, pivot points) to stdout as one JSON line starting with `META:`.

Save with `bpy.ops.wm.save_as_mainfile(filepath=..., compress=True)` after setting `bpy.context.preferences.filepaths.save_version = 0`, so that Blender writes no `.blend1` backup.

The repo has no pixel editor tool yet. All pixel cleanup runs as Python with numpy inside Blender. An Aseprite tool (for example pixel-mcp) can be added later for hand touch-ups.

## Art direction

Characters are chibi, about 3.5 heads tall, and read clearly at 96 px tall. The sci-fi flavor comes from hard-surface armor panels, glowing accent strips and visors, not from fine detail.

**Proportions and model**

- Height: 3.5 heads. Head plus hair is about 30% of total height. Hands and feet are slightly oversized.
- One shared base body with two shape keys, `male` and `female`. Male has broader shoulders and a straighter waist. Female has narrower shoulders, wider hips and a different hair mesh.
- Low poly with flat shading, about 2,000 to 5,000 triangles including gear. Use one material per color, with no image textures.
- Rig: a simple armature (hips, spine, head, upper and lower arms and legs, hands, feet, plus a weapon bone).

**Camera and light (fixed for every render)**

- Orthographic camera, pitched 40 degrees down from horizontal, centered on the character's hips.
- One fixed ortho scale for all six characters, so every class is drawn at the same pixel scale.
- 8 facing directions made by rotating the character in 45 degree steps, never the camera. Render 5 directions: S, SW, W, NW and N. Make SE, E and NE in-engine by mirroring SW, W and NW. Weapons are carried on the back in idle, walk, hurt and dead, and held in the hand in attack and skill (also when attacking on the move). A hand-held weapon may switch hands when mirrored.
- One sun light from the upper left of the screen, at the same angle in every render, plus a soft fill. No cast shadow on the ground. The game draws a separate blob shadow.

**Pixel rules**

- Sprite cell is 128 x 128 px. The character is 96 px tall (plus or minus 8 px). The ground point under the feet (the world origin) sits on the pivot at pixel (64, 116). Toes may reach a few px lower because the camera looks down.
- Render settings: Cycles on CPU, 16 samples, denoising off, pixel filter width 0.01 px, transparent film.
- After rendering, snap every pixel to the 32-color master palette, with at most 12 colors per part. Alpha is either 0 or 255, never partial.
- Add a 1 px outline around the silhouette, using a darker shade of the neighboring color, not pure black.
- Shading uses 3 tones per material: light, base and shadow. Use no gradients or dithering on characters.
- Glow accents (visors, energy blades, conduits) use the class accent color at full brightness. They are the only fully saturated pixels on the sprite.

**Master palette families**

| Family | Use |
| --- | --- |
| Skin (4 tones, 1 skin set) | Faces, hands |
| Hair (4 colors x 3 tones) | Hair, eyebrows |
| Neutral metals (gunmetal, steel, white plate) | Armor, gear |
| Class accents (orange, cyan, lime) | Glow strips, energy effects |
| Outline darks | One dark per family |

The agent defines the exact hex values in the first style test and keeps them fixed after that.

## Class designs

Each class has one silhouette rule that must read at 96 px, even in solid black. Male and female versions share the gear, colors and weapon. They differ in body shape, hair and a few gear cuts.

| | Warrior (STR) | Mage (INT) | Ranger (DEX) |
| --- | --- | --- | --- |
| Concept | Heavy exo-armor trooper | Psionic technomancer | Light recon sharpshooter |
| Silhouette rule | Widest of the three: huge shoulder pauldrons and a big weapon | Tall and narrow: long split coat, floating drone orb | Lean and angled: hood or visor, long rifle across the back |
| Weapon | Plasma greatsword with a glowing edge | Holo-staff with a ring emitter | Rail rifle (or energy longbow) |
| Armor | Full plate, thick gauntlets and boots, back power pack | Light chest plate under a high-collar coat, bare hands with glowing glyphs | Fitted bodysuit, padded vest, utility belt and thigh holster |
| Base colors | Gunmetal, dark red | White plate, steel-blue coat (blue-grey: the bluest mid-tone in the 32-colour palette) | Brown, tan |
| Accent glow | Orange | Cyan | Lime |
| Male version | Open-face helmet, short hair, square jaw | Long coat to the ankles, swept-back hair | Hood up, scarf over the lower face |
| Female version | Ponytail out of the helmet, slimmer plates on the same bulk | Asymmetric coat, side ponytail | Short hair with a visor, no hood |

**Animations per character**

| Action | Frames | Loop | Notes |
| --- | --- | --- | --- |
| Idle | 4 | Yes | Breathing bob of 1 to 2 px, accent glow pulse |
| Walk | 8 | Yes | Feet stay on the pivot line |
| Attack | 6 | No | Warrior swings, Mage casts a bolt, Ranger fires |
| Skill | 4 | No | Class pose with the accent glow at maximum |
| Hurt | 2 | No | Knock back 2 px, flash frame |
| Dead | 1 | No | Lying on the ground, still inside the 128 px cell |

That makes 25 frames in each of 5 directions, so 125 sprites per character and 750 for all six.

## Modular parts (paper doll)

Every character is drawn from separate part layers that the game stacks at runtime, like classic 2D MMOs do. Each part is its own sprite set rendered from the same camera, pose and frame as the body, so any combination lines up pixel for pixel.

**Slots and minimum counts (per sex unless noted)**

| Slot | Region | Minimum | Items |
| --- | --- | --- | --- |
| Body | Body | 1 per sex | Base body in a neutral bodysuit, skin set 1 |
| Class outfit | Body | 3 (one per class) | Warrior exo-armor, Mage tech-coat, Ranger recon suit. Replaces top, bottom, gloves and feet. |
| Weapon | Body | 3 (one per class) | Plasma greatsword, holo-staff, rail rifle |
| Top | Body | 3 | Crew tee, zip jacket, armored vest |
| Bottom | Body | 3 | Cargo pants, shorts with leggings, utility skirt |
| Gloves | Body | 3 | Fingerless, tactical, tech gauntlet |
| Feet | Body | 3 | Sneakers, combat boots, mag boots |
| Belt | Body | 3 | Utility belt, holster belt, energy-cell belt |
| Necklace | Body | 3 | Dog tags, data-chip pendant, glowing collar |
| Face | Head | 5 male, 5 female | See faces below |
| Hair | Head | 20 (shared list, fitted to each sex) | See hairstyles below |
| Hat | Head | 3, plus class headgear | Cap with visor, headset band, beanie. Class headgear: `warrior_helmet`, `ranger_hood` (hood and scarf on male, visor on female) |
| Earrings | Head | 3 | Studs, hoops, cyber ear-cuff |

That is 3 class outfits for each of 2 sexes, 20 hairstyles, 5 + 5 faces, 6 baseline clothing items and 18 accessories per sex.

**Faces**

- Male: Determined (sharp brows), Calm (soft eyes), Scarred (cheek scar), Grinning (open smile), Visor-eye (one cyber eye).
- Female: Bright (big eyes), Cool (half-lidded), Freckled, Fierce (angled brows), Cyber-tattoo (glowing cheek line).

**Hairstyles (20)**

Buzz cut, crew cut, undercut, mohawk, spiky, slick back, side part, messy medium, man bun, dreadlocks, pixie, bob, long straight, high ponytail, side ponytail, twin tails, braid, wavy long, space buns, half-shaved. Each is modeled once and fitted to the male and female heads with a shape key.

**Clothing box (extensible)**

Top and bottom are open slots. A new item is one `.blend` file named `part_<slot>_<item>.blend`, parented to the shared armature, and rendered with the same script as the existing items. Adding an item needs no change to the body, camera or other parts.

**How layers are rendered**

- Render each part on its own, the weapon included, with the base body set as a holdout (`object.is_holdout = True`) so the body still hides the parts behind it. Never render two parts into one image.
- The game stacks layers in a fixed draw order per direction. Front-facing (S, SW, W): body, feet, bottom, top, belt, gloves, necklace, face, hair, earrings, hat, weapon. Back-facing (NW, N): weapon first, then the same order. That is for a weapon in the hand. A weapon carried on the back reverses it: drawn first in S, SW and W, and last in NW and N.
- The class outfit hides the top, bottom, gloves and feet layers when equipped. Hats sit over every hairstyle. Each hairstyle has an `under_hat` shape key, rendered as a second variant, that flattens the crown. Class helmets, hoods and visors are `hat` items, never part of the outfit mesh, so they draw over the hair. Hats that cover the crown use the `under_hat` hair; open ones (female Ranger visor, headset band) use the normal hair. Every hat also exports a hair mask (`mask_<sex>_<item>_<pose>_<dir>.png`), the area where hair must not show. The engine erases hair pixels inside it before drawing the hat, so tall styles never poke through.
- Head parts (face, hair, hat and earrings) are rendered only in 5 directions and 3 head poses (upright, hurt tilt, lying). The body animation exports a head anchor point for every frame, and the game places the head layers on it. This cuts head-part renders by about 90%. The `head_anchor` bone is shared and projects to (64, 46.55) in S at rest. The sex keys already move the drawn head parts (male 4 px up, to 42.55; female 1 px down, to 47.55). Place head layers by how far the anchor has moved from its rest position, with no extra per-sex shift.
- Each face has two side-view shape keys. Set `profile_sw` to 1 for SW and `profile` to 1 for W, and both to 0 in every other direction, so features stay 2 px or larger.
- The hand-held weapon's draw order is set per frame: first when the blade is behind the body, last when in front. Each animation set exports one JSON entry per frame with the weapon state, draw order, head pose, head anchor and head offset (example: `games/project-cube/art/test-output/anim_warrior_m.json`). The JSON overrides the default order above.
- The idle glow pulse and the hurt flash are baked. Head parts with glow strips add `_pulse0` and `_pulse1` variants, and every head part adds a `_flash` variant. Swing trails carry no outline.
- In the dead pose the body may be turned and shifted per direction so that it reads as lying and stays inside the cell. The sprite already includes that shift.

**Engine rules**

- Stack the layers at runtime in the draw order above. Class headgear goes in the hat slot, so wearing another hat replaces it and the armor stays on.
- Place each sprite by its pivot (64, 116) on the character's ground point. Hills, floors and jumps move the sprite on screen; the sprite itself holds no height.

**Render volume (estimate)**

| Group | Part sets | Frames each | Frames |
| --- | --- | --- | --- |
| Body-region parts (body, 3 outfits, 3 weapons, 18 clothing and accessory items) x 2 sexes | 50 | 125 | 6,250 |
| Head parts (5 faces, 40 hair variants, 3 hats, 3 earrings) x 2 sexes | 102 | 15 | 1,530 |
| Total | | | 7,780 |

Measured on the male Warrior (2026-12-17): 0.08 s per render plus 0.015 s per pixel pass, and 94 s of wall time for a full rebuild with 420 renders. At that rate the whole set is about 30 minutes of rendering. Batch several directions per call, up to about 20 s. Modeling, posing and review take far longer than rendering.

## Pipeline

The agent works in this order and stops for LEO's approval after steps 4 and 5, before rendering at full scale.

1. **Studio scene.** Write `studio.blend` with the camera, lights, render settings and pivot marker from Art direction. Every later file is built from it.
2. **Base body.** Model `base_body.blend` with the `male` and `female` shape keys, the armature and a `head_anchor` bone. Print the triangle count and the head-to-height ratio to stdout.
3. **One character.** Build the Warrior outfit and weapon as parts on the base body and save `part_outfit_warrior.blend` and `part_weapon_warrior.blend`.
4. **Style test.** Render Warrior male idle frame 00 in all 5 directions as layers, run the pixel pass, stack them, and export a 5-cell strip `test_warrior_m_v1.png`. Show it to LEO and wait for approval or notes.
5. **Catalog test.** Model every part in Modular parts at its minimum count. Render each one once (S direction, idle frame 0, both sexes) and stack it on the base body. Export `catalog_m.png` and `catalog_f.png`, one 128 px cell per part with the part name under it. This proves the spec covers every slot before full production. Show it to LEO.
6. **Animation.** Key each action as a named action on the shared armature (`idle`, `walk`, `attack`, `skill`, `hurt`, `dead`), with the frame counts from Class designs. Export the head anchor per frame.
7. **Render.** One call per part, action and direction. Body-region parts render every frame. Head parts render the 5 directions and 3 head poses. Print a `META:` line per call.
8. **Pixel pass.** In a separate call, read the raw PNGs from `/workspace`, then snap to the palette, set hard alpha, add the outline, and save the final frames.
9. **Sheets.** Pack each part's final frames into one sheet with the layout under Outputs.
10. **Check.** Run the acceptance checklist and report any frame that fails it.

If a call times out, the agent halves the work in that call (fewer frames) and retries once. It must never raise the sample count or the resolution to fix a problem.

## Outputs

All files publish to `~/game_workspace/assets/generated/`. Class codes are `warrior`, `mage` and `ranger`. Sex codes are `m` and `f`. Direction codes are `s`, `sw`, `w`, `nw` and `n`.

| File | Pattern | Example |
| --- | --- | --- |
| Part model | `part_<slot>_<item>.blend` | `part_hair_twin_tails.blend` |
| Raw render | `raw_<sex>_<slot>_<item>_<action>_<dir>_<frame>.png` | `raw_f_top_zip_jacket_walk_sw_03.png` |
| Final frame | `spr_<sex>_<slot>_<item>_<action>_<dir>_<frame>.png` | `spr_f_top_zip_jacket_walk_sw_03.png` |
| Head part frame | `spr_<sex>_<slot>_<item>_<pose>_<dir>.png` | `spr_m_face_scarred_upright_s.png` |
| Part sheet | `sheet_<sex>_<slot>_<item>.png` | `sheet_f_top_zip_jacket.png` |
| Head anchors | `anchors_<sex>.json` (written by the orchestrator from `META:` lines) | `anchors_m.json` |
| Style test | `test_<class>_<sex>_v<n>.png` | `test_warrior_m_v1.png` |
| Catalog test | `catalog_<sex>.png` | `catalog_f.png` |

Slots are `body`, `outfit`, `weapon`, `top`, `bottom`, `gloves`, `feet`, `belt`, `necklace`, `face`, `hair`, `hat` and `earrings`. Items use lowercase snake case. Hair `under_hat` variants add `_uh` to the item name.

Frame numbers are two digits starting at `00`.

**Sheet layout.** Each cell is 128 x 128 px. A sheet has 8 columns (frames) and 30 rows: the 6 actions in the order idle, walk, attack, skill, hurt, dead, and the 5 directions in the order S, SW, W, NW, N within each action. That makes a 1024 x 3840 px sheet. Unused cells stay fully transparent. Head part sheets are 640 x 384 px: 5 columns (S, SW, W, NW, N) by 3 rows (upright, hurt, lying). Because the layouts are fixed, the game can find any frame without a metadata file.

**Game export.** `python3 games/project-cube/art-tools/export_character_sprites.py <parts folder>` copies the finished sheets to `games/project-cube/assets/sprites/characters/<class>/<sex>/<slot>_<item>.png` and writes `games/project-cube/art/export/manifest.json`. The manifest lists every part per class and sex, the cell layout, draw order, hair mask and hat rules, default looks, and the weapon state, head pose and head offset for every frame. The game should read only the manifest. Parts are rendered per class and sex because attack, skill and dead poses differ per class. Exported head sheets are 640 x 768 px: the three pose rows, then hurt flash, pulse 0 and pulse 1. A top may have an `_over` sheet, drawn right after the belt.

A saved or networked character needs only its class, sex and one item id per slot.

## Acceptance checklist

A character set is done when every item below holds. The agent checks the measurable items in a script and prints the results.

- [ ] The catalog test shows every slot at its minimum count for both sexes: 3 class outfits, 3 weapons, 20 hairstyles, 5 faces, and 3 each of top, bottom, gloves, feet, belt, necklace, hat and earrings.
- [ ] Every part has all its frames and its sheet, named as under Outputs.
- [ ] Any combination of parts stacks with no gaps or misaligned pixels. Check at least 10 random combinations per sex.
- [ ] Every hairstyle looks right under every hat, using its `under_hat` variant where the hat covers the crown and the hat's hair mask.
- [ ] Head layers sit on the head anchor in every body frame, within 1 px.
- [ ] Every pixel's alpha is either 0 or 255.
- [ ] Every opaque pixel's color is in the master palette, and each part uses 12 colors or fewer.
- [ ] The character's height is 88 to 104 px in the S direction idle frame.
- [ ] The ground point projects to pixel (64, 116), plus or minus 1 px, in every idle and walk frame.
- [ ] No frame touches the edge of its 128 px cell.
- [ ] The 1 px outline is unbroken around the stacked silhouette.
- [ ] Each class outfit is recognizable from the black silhouette alone at 1x zoom.
- [ ] Mirrored SE, E and NE frames look correct. A hand-held weapon may switch hands.
- [ ] Male and female versions are clearly the same class side by side.
- [ ] LEO approved the style test and the catalog test before full production.

**Decisions (LEO, 2026-12-17)**

- Palette stays the original 32 colors, with one skin set.
- The standing point anchors the sprite. World height, slopes and floors are the engine's job.
- Color cap is 12 per part, with no per-character cap.
- Hair shows under headgear: class headgear is a hat item drawn over the hair, clipped by its hair mask.
- Weapons ride on the back except in attack and skill. Hand switching under mirroring is accepted there.
- Style test and catalog test images approved. Before full production: make faces easier to tell apart and the male and female bodies more different.

**Open questions for LEO**

- Is 96 px the right character height for the game's camera and screen resolution?
- Should Ranger use the rail rifle or the energy longbow?
