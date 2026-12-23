---
name: level-design
description: Design maps, dungeons, encounters and quest flow for the 2D sci-fi RPG, with a tile blockout and an automatic check for unreachable areas. Use when creating, changing or reviewing a level.
---

# Level design

A level is done when it has a level doc, a blockout that passes the checker, and
an encounter list with numbers.

## Measurements

These come from the game code as of December 2026. Check them again in
`player.gd` and `world.gd` before you use them.

| Thing | Value | What it means |
| --- | --- | --- |
| Tile | 64 px | All blockouts use this grid |
| Walk speed | 150 px/s | About 2.3 tiles per second; 10 tiles take 4.3 s |
| Player collision | 24 px circle | Fits a 1 tile gap, but the sprite is about 96 px tall |
| Default view | 640 x 360 px (1280 x 720 at zoom 2) | About 10 x 5.6 tiles on screen |
| Zoomed out view | 1280 x 720 px | About 20 x 11 tiles; do not rely on players using it |
| First test map | 2400 x 1600 px | About 37 x 25 tiles; 16 s to cross on the long side |
| Co-op party | Up to 6 | Spawn and boss areas must hold everyone |

What follows from them:

- The view is much shorter than it is wide. A threat above or below the player
  appears at about 3 tiles, one at the side at about 5. Give vertical approaches
  more warning, and never let an enemy hit from off screen.
- Main paths are at least 2 tiles wide, and 3 or more where fighting happens.
  One-tile gaps are for optional shortcuts and secrets only.
- Tall sprites and props hide what stands behind them. Keep pickups, doors and
  enemy spawns out of the tile directly north of a wall or tall prop.
- Characters stop to attack, so every fight needs safe ground to stand on, not
  only a path to run along.

## Steps

**1. Purpose.** One sentence on why the map exists, plus the level range, target
time for a first run, the one new thing it teaches, and what it leads to.

**2. Beat list.** Write the sequence before you draw: safe start, introduce the
idea, test it, rest or reward, combine it with something known, peak, exit. Vary
the intensity, and never put two peaks in a row. Teach a danger where failing is
cheap before using it where it is not.

**3. Flow.** Sketch rooms and links as a list or graph. Aim for:
- one clear main path, plus at least one optional branch that pays off;
- a loop or shortcut back, so nobody walks a long empty path twice;
- a landmark visible at each decision point, so the player can navigate without
  a map;
- each locked door seen before its key, and the key never behind its own door.

**4. Blockout.** Draw the tile map (format below) and run the checker.

**5. Encounters.** Fill in the table below. Build each fight from enemy *roles*
(rusher, tank, shooter, support, area denial) and the terrain. More of the same
enemy is the weakest way to raise difficulty. Take HP and damage from the RPG
data tables, never invent them in a level doc.

**6. Solo and class check.** Walk through each fight as a lone Warrior, Mage and
Ranger. A long sightline favours the Ranger and a tight room the Warrior, so mix
them across the map. No fight may need a specific class.

**7. Co-op scaling.** State what changes from 1 to 6 players. Prefer adding
enemies or roles over only raising HP. Say where the party can get split, what
happens when someone dies, and who triggers doors and bosses.

## Blockout format

Plain text, one character per 64 px tile, saved as
`docs/design/levels/<map_id>.map.txt`. Every row has the same length. Lines that
start with `;` are comments.

| Char | Meaning | Char | Meaning |
| --- | --- | --- | --- |
| `#` | Wall (solid) | `M` | Enemy pack |
| `.` | Floor | `L` | Elite enemy |
| `o` | Prop or cover (solid) | `Z` | Boss |
| `~` | Hazard (walkable, hurts) | `T` | Treasure or reward |
| `S` | Player spawn (exactly one) | `P` | Checkpoint or rest point |
| `X` | Exit (at least one) | `Q` | Quest object or NPC |
| `a` `b` `c` | Key or switch | `A` `B` `C` | Door opened by the matching key |

```bash
python3 .claude/skills/level-design/scripts/check_level.py docs/design/levels/<map_id>.map.txt
```

It fails on uneven rows, a leaking border, unknown characters, a missing spawn
or exit, doors without a reachable key, anything the player cannot reach, and too
little room for 6 players at the spawn. It warns when no exit has a route 2 tiles
wide, when that route must cross a hazard, and when enemies are within view of
the spawn. It prints the walking time to the nearest exit. A pass proves the map
is connected, not that it is fun.

Fix every failure. Fix each warning or explain it in the doc.

## Level doc template

```
# <Map name> (`<map_id>`)
Purpose · level range · first-run time · teaches · leads to

## Beats
| # | Area | Beat | Intensity 1-5 | What the player learns or gets |

## Encounters
| Id | Tile (col,row) | Enemies (id x count) | Roles | Terrain used | Warning the player gets | Solo target time | Change for 2-6 players |

## Quest flow
Objective, steps, gating, rewards. Text needed from the writer.

## Checks
Checker output, plus the solo result for each class.

## Needs
Art, UI, writing and code this level needs that does not exist yet.
```

Columns and rows count from 0 at the top left, comments excluded, the same way
the checker reports them.

## Common faults

- A map made of equal rooms joined by corridors, with nothing to decide.
- Rewards on the main path and nothing in the branches.
- A respawn point more than about 30 s of walking from the fight that kills you.
- A boss room with no cover or landmark, or an exit that opens onto a fight.
- Difficulty that comes from not seeing the threat instead of from handling it.
