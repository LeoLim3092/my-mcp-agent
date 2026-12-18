# Neon Frontier (working title)

Sci-fi pixel-art action RPG built in **Godot 4.8** (GDScript, GL Compatibility renderer).
Offline single player now; co-op for up to 6 players is designed in and comes later.

## Run it

1. Download Godot 4.8 (standard, not .NET) from https://godotengine.org/download.
2. Open Godot, choose **Import**, and pick `game/project.godot`. Press F5.
   Or from a terminal: `godot --path game`.

## What's in this build

- **Start menu:** Start Game (Offline, Co-op shown as coming later), Continue
  (resumes the last save), Settings, Exit. Animated backdrop with your last character.
- **Character creator:** name (2 to 16 characters), male/female, Warrior/Mage/Ranger
  with base stats, accent glow and armor trim colours, and paper-doll part slots
  (hair, face, headgear, earrings, necklace, belt) that fill in from
  `data/characters.json` as the art pipeline exports part sheets. Live preview turns
  through all 8 directions and plays every animation.
- **Playable character:** 8-direction movement (WASD, arrows, left stick, or
  click-to-move), walk/idle animation, attack (Space/J) and skill (K), blob shadow,
  name tag, camera follow with zoom (wheel or +/-), walls and obstacles.
- **Pause menu (Esc):** Resume, Save Game, Settings, Main Menu, Exit Game.
  The game also saves when you create a character, go to the main menu or exit.

Mage and Ranger art is still in production, so they borrow the Warrior body for now.

## Layout

| Path | What |
| --- | --- |
| `scripts/autoload/` | `Settings`, `Catalog`, `SaveSystem`, `Net`, `Game` singletons |
| `scripts/character/character_sprite.gd` | Layered sprite renderer (sheet layout, 8-way mirroring, head-part anchors) |
| `scripts/character/player.gd` | Player controller, input, replication setup |
| `scripts/world/world.gd` | Play area, player spawner, placeholder floor and props |
| `scripts/ui/` | Menus, creator, settings, HUD/pause, theme |
| `shaders/palette_swap.gdshader` | Exact-colour palette swap for accent/trim options |
| `data/characters.json` | Classes, stats, colours, part catalog |
| `assets/characters/` | Sprite sheets and per-frame JSON from the art pipeline |
| `tests/` | Headless test suite and screenshot tour |

## Art contract

Uses the sheet layout from `docs/art/sci-fi-character-sprites.md`: 128 px cells,
body sheets 8 columns x 30 rows (idle, walk, attack, skill, hurt, dead x S, SW, W,
NW, N), pivot (64, 116) on the ground point, SE/E/NE mirrored in engine. Head part
sheets (5 x 3) are placed with the per-frame `head_offset` from the frame JSON.
To add a part, export its sheet and add an item to the slot in `data/characters.json`:
`{"id": "pixie", "name": "Pixie", "sheets": {"m": "res://...", "f": "res://..."}}`.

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
godot --headless --path game --import          # first run only
godot --headless --path game res://tests/test_runner.tscn
# Screenshots of menu -> creator -> world (needs a display or xvfb-run):
godot --path game res://tests/screenshot_tour.tscn -- /tmp/tour
```

CI runs the suite on every push that touches `game/` (`.github/workflows/game-tests.yml`).
