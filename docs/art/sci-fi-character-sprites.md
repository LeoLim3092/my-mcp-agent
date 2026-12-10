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

Out of scope for this spec: monsters, NPCs, maps, headgear items and UI art.

**Hard rule:** all designs are original. Do not copy Ragnarok Online characters, outfits, sprites or palettes. Take only the general presentation (chibi proportions, camera angle, 8 directions) from it.

## Tooling and limits

Every step runs through `run_blender_script(script_content, blend_file=None)`. Each call starts a fresh headless Blender, so the agent must plan around these limits (from `docs/blender-mcp-limitations.md`):

| Limit | Value | What the agent must do |
| --- | --- | --- |
| Wall time | 30 s per call | Render at most one action in one direction per call (8 frames or fewer). Split anything slower. |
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
- 8 facing directions made by rotating the character in 45 degree steps, never the camera. Render 5 directions: S, SW, W, NW and N. Make SE, E and NE in-engine by mirroring SW, W and NW. Asymmetric gear (a weapon in one hand) must still look right when mirrored.
- One sun light from the upper left of the screen, at the same angle in every render, plus a soft fill. No cast shadow on the ground. The game draws a separate blob shadow.

**Pixel rules**

- Sprite cell is 128 x 128 px. The character is 96 px tall (plus or minus 8 px). Feet touch the pivot at pixel (64, 116).
- Render settings: Cycles on CPU, 16 samples, denoising off, pixel filter width 0.01 px, transparent film.
- After rendering, snap every pixel to the character's palette (16 to 24 colors drawn from a 32-color master palette). Alpha is either 0 or 255, never partial.
- Add a 1 px outline around the silhouette, using a darker shade of the neighboring color, not pure black.
- Shading uses 3 tones per material: light, base and shadow. Use no gradients or dithering on characters.
- Glow accents (visors, energy blades, conduits) use the class accent color at full brightness. They are the only fully saturated pixels on the sprite.

**Master palette families**

| Family | Use |
| --- | --- |
| Skin (4 tones, 2 skin sets) | Faces, hands |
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
| Base colors | Gunmetal, dark red | White plate, navy coat | Olive, sand |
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

## Pipeline

The agent works in this order and stops for LEO's approval after step 4, before rendering at full scale.

1. **Studio scene.** Write `studio.blend` with the camera, lights, render settings and pivot marker from Art direction. Every later file is built from it.
2. **Base body.** Model `base_body.blend` with the `male` and `female` shape keys and the armature. Print the triangle count and the head-to-height ratio to stdout.
3. **One character.** Pass `base_body.blend` in as `blend_file`, add the Warrior gear and weapon, and save it as `char_warrior_m.blend`.
4. **Style test.** Render Warrior male idle frame 1 in all 5 directions, run the pixel pass, and export a 5-cell strip `test_warrior_m_v1.png`. Show it to LEO and wait for approval or notes.
5. **Remaining characters.** Build the other 5 `.blend` files the same way.
6. **Animation.** Key each action as a named action on the armature (`idle`, `walk`, `attack`, `skill`, `hurt`, `dead`), with the frame counts from Class designs.
7. **Render.** One call per character, action and direction. Rotate the character root to the direction, render each frame to `/output` as raw PNG, and print a `META:` line.
8. **Pixel pass.** In a separate call, read the raw PNGs from `/workspace`, then snap to the palette, set hard alpha, add the outline, and save the final frames.
9. **Sheets.** Pack each character's final frames into one sheet with the layout under Outputs.
10. **Check.** Run the acceptance checklist and report any frame that fails it.

If a call times out, the agent halves the work in that call (fewer frames) and retries once. It must never raise the sample count or the resolution to fix a problem.

## Outputs

All files publish to `~/game_workspace/assets/generated/`. Class codes are `warrior`, `mage` and `ranger`. Sex codes are `m` and `f`. Direction codes are `s`, `sw`, `w`, `nw` and `n`.

| File | Pattern | Example |
| --- | --- | --- |
| Character model | `char_<class>_<sex>.blend` | `char_mage_f.blend` |
| Raw render | `raw_<class>_<sex>_<action>_<dir>_<frame>.png` | `raw_mage_f_walk_sw_03.png` |
| Final frame | `spr_<class>_<sex>_<action>_<dir>_<frame>.png` | `spr_mage_f_walk_sw_03.png` |
| Sprite sheet | `sheet_<class>_<sex>.png` | `sheet_mage_f.png` |
| Style test | `test_<class>_<sex>_v<n>.png` | `test_warrior_m_v1.png` |

Frame numbers are two digits starting at `00`.

**Sheet layout.** Each cell is 128 x 128 px. A sheet has 8 columns (frames) and 30 rows: the 6 actions in the order idle, walk, attack, skill, hurt, dead, and the 5 directions in the order S, SW, W, NW, N within each action. That makes a 1024 x 3840 px sheet. Unused cells stay fully transparent. Because the layout is fixed, the game can find any frame without a metadata file.

## Acceptance checklist

A character set is done when every item below holds. The agent checks the measurable items in a script and prints the results.

- [ ] All 125 final frames and the sheet exist with the names under Outputs.
- [ ] Every pixel's alpha is either 0 or 255.
- [ ] Every opaque pixel's color is in the master palette, and the character uses 24 colors or fewer.
- [ ] The character's height is 88 to 104 px in the S direction idle frame.
- [ ] The feet sit on row 116 in every idle and walk frame, plus or minus 1 px.
- [ ] No frame touches the edge of its 128 px cell.
- [ ] The 1 px outline is unbroken around the silhouette.
- [ ] The class is recognizable from the black silhouette alone at 1x zoom.
- [ ] Mirrored SE, E and NE frames look correct, including the weapon hand.
- [ ] Male and female versions are clearly the same class side by side.
- [ ] LEO approved the style test before full production.

**Open questions for LEO**

- Should heads render as separate layers, as Ragnarok Online does, so that hairstyles and headgear can be swapped later? This spec renders the whole character in one layer for now.
- Is 96 px the right character height for the game's camera and screen resolution?
- Should Ranger use the rail rifle or the energy longbow?
