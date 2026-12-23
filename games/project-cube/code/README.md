# Neon Frontier (working title)

Sci-fi pixel-art action RPG built in **Godot 4.8** (GDScript, GL Compatibility renderer).
Offline single player now; co-op for up to 6 players is designed in and comes later.

## Run it

1. Download Godot 4.8 (standard, not .NET) from https://godotengine.org/download.
2. Open Godot, choose **Import**, and pick `games/project-cube/code/project.godot`. Press F5.
   Or from a terminal: `godot --path game`.

## What's in this build

- **Start menu:** Start Game (Offline, Co-op shown as coming later), Continue
  (resumes the last save), Settings, Exit. Animated backdrop with your last character.
- **Character creator:** name (2 to 16 characters), male/female, Warrior/Mage/Ranger
  with base stats, and every paper-doll slot from the art manifest: class outfit,
  headgear (5), hair (20), face (5 per sex), earrings, top, bottom, gloves, shoes,
  belt and necklace. The class outfit hides top/bottom/gloves/shoes. Live preview
  turns through all 8 directions and plays every animation.
- **Playable character:** 8-direction movement (WASD, arrows, left stick, or
  click-to-move), walk/idle animation, attack (Space/J) and skill (K), blob shadow,
  name tag, camera follow with zoom (wheel or +/-), walls and obstacles.
- **Pause menu (Esc):** Resume, Save Game, Settings, Main Menu, Exit Game.
  The game also saves when you create a character, go to the main menu or exit.


## Layout

| Path | What |
| --- | --- |
| `scripts/autoload/` | `Settings`, `Catalog`, `SaveSystem`, `Net`, `Game` singletons |
| `scripts/character/character_sprite.gd` | Paper-doll renderer: draw order, per-frame weapon/orb order, head anchors, hair masks, 8-way mirroring |
| `scripts/character/player.gd` | Player controller, input, replication setup |
| `scripts/world/world.gd` | Play area, player spawner, placeholder floor and props |
| `scripts/ui/` | Menus, creator, settings, HUD/pause, theme |
| `shaders/hair_mask.gdshader` | Erases hair under a hat using the hat's hair mask |
| `data/characters.json` | Class names, stats, creator slot labels |
| `data/character_manifest.json` | Copy of the art pipeline's `games/project-cube/art/export/manifest.json` |
| `assets/sprites/characters/` | Every part sheet from the art pipeline (494 sheets) |
| `tests/` | Headless test suite and screenshot tour |

## Art contract

Everything visual comes from the art pipeline's manifest (PR 1:
`games/project-cube/art/export/manifest.json` and `games/project-cube/assets/sprites/characters/`). To update art,
copy both into `games/project-cube/code/data/character_manifest.json` and `games/project-cube/code/assets/sprites/characters/`;
no code change is needed. The renderer follows the manifest's rules: 128 px cells,
pivot (64, 116), body sheets by frame x (action row + direction), head sheets by
direction x head pose shifted by `head_offset` (with hurt-flash and idle pulse rows),
`draw_order` plus per-frame `weapon_draw`/`orb_draw`, sleeve `over_sheet` after the
belt, under-hat hair when the hat `covers_crown`, the hat's hair mask, and SE/E/NE
mirrored around x = 64.

A character is plain data, identical in saves and over the network:
`{name, sex, class, level, parts: {slot: item_id}}`. `Catalog.sanitize` checks every
id against the manifest, so a peer can't inject unknown parts or file paths.

## Multiplayer design (co-op up to 6)

Offline play already runs on Godot's high-level multiplayer API through an
`OfflineMultiplayerPeer`, so co-op reuses the same code:

- `Net.host()` / `Net.join()` (ENet, UDP port 24860) are written but not in the menu yet.
- One player hosts as a listen server (peer 1); up to 5 join.
- Clients send their character to the host, which validates it against the catalog
  (`Catalog.sanitize`) and shares the roster.
- The world spawns one `Player` per peer through a `MultiplayerSpawner`. Each player
  node is owned by its peer, which moves it locally; a `MultiplayerSynchronizer`
  sends position, facing and action to everyone.
- The host will own enemies, loot and combat results so clients can't cheat them.
- For internet play without port forwarding, the transport in `net.gd` can switch to a
  relay, Steam networking or WebRTC without touching game code.

## Tests

```bash
godot --headless --path games/project-cube/code --import          # first run only
godot --headless --path games/project-cube/code res://tests/test_runner.tscn
# Screenshots of menu -> creator -> world (needs a display or xvfb-run):
godot --path games/project-cube/code res://tests/screenshot_tour.tscn -- /tmp/tour
```

CI runs the suite on every push that touches `games/project-cube/code/` (`.github/workflows/game-tests.yml`).
