---
name: level-design
description: Design maps, dungeons, encounters and quest flow for a 2D tile-based game, with a tile blockout and an automatic check for unreachable areas. Use when creating, changing or reviewing a level.
---

# Level design

A level is done when it has a level doc, a blockout that passes the checker, and
an encounter list with numbers.

## Measurements

Load the game's record first (`python3 scripts/game_meta.py show CODE`). Take
these values from it and the files it links to, and write them at the top of the
level doc with where each came from. Never reuse another game's numbers.

| Measure | Why it matters |
| --- | --- |
| Tile size in px | The grid for every blockout |
| Walk speed in px/s | Divide by the tile size for tiles per second, and time every route |
| Player collision size and drawn size | Collision sets the narrowest gap, drawn size sets what gets hidden |
| View size in tiles at the default zoom | How far away a threat can first be seen |
| Largest party | How many people spawns and boss areas must hold |
| Whether characters move while attacking | How much safe standing room a fight needs |

What to do with them:

- A threat is first seen at half the view size, which differs by direction on a
  wide screen. Give the shorter direction more warning, do not rely on players
  zooming out, and never let an enemy hit from off screen.
- Main paths fit two characters side by side, and fighting areas at least three.
  Gaps for one are for optional shortcuts and secrets only.
- In an angled or top-down view, tall sprites and props hide what stands behind
  them. Keep pickups, doors and enemy spawns out of those tiles.
- If characters stop to attack, every fight needs safe ground to stand on, not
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

**6. Class check.** Walk through each fight with each class, alone if the game can
be played alone. Long sightlines favour ranged classes and tight rooms favour
melee, so mix them across the map. No fight may need a specific class unless the
record says so.

**7. Party scaling.** If the game has co-op, state what changes from one player
to the largest party. Prefer adding enemies or roles over only raising HP. Say
where the party can get split, what happens when someone dies, and who triggers
doors and bosses.

## Blockout format

Plain text, one character per tile, saved as `levels/<map_id>.map.txt` in the
record's `design` folder. Every row has the same length. Lines that start with
`;` are comments.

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
python3 .claude/skills/level-design/scripts/check_level.py <design folder>/levels/<map_id>.map.txt \
  --tile-px N --speed N --party N --view COLUMNSxROWS
```

The four values come from the record and have no defaults. `--path-width` sets how
many tiles wide the main route must be (default 2); raise it if a character is
wider than a tile.

It fails on uneven rows, a leaking border, unknown characters, a missing spawn
or exit, doors without a reachable key, anything the player cannot reach, and too
little room for the party at the spawn. It warns when no exit has a wide enough
route, when that route must cross a hazard, and when enemies are within view of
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
| Id | Tile (col,row) | Enemies (id x count) | Roles | Terrain used | Warning the player gets | Solo target time | Change for larger parties |

## Quest flow
Objective, steps, gating, rewards. Text needed from the writer.

## Checks
Checker command and output, plus the result for each class.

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
