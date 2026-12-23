---
name: rpg-design
description: Design RPG systems for the 2D sci-fi RPG - stats, combat formulas, class skills, levelling, enemies, loot, economy and balance - and prove the numbers with a simulation. Use when creating, tuning or reviewing any game system or number.
---

# RPG systems design

Decide how a fight should feel, choose the simplest rules that produce it, then
simulate to check. Never start from a table of numbers.

## What exists

Snapshot from December 2026. Check it again in `game/data/characters.json`,
`player.gd` and the sprite spec before you use it.

| Class | STR | INT | DEX | VIT | HP | EN |
| --- | --- | --- | --- | --- | --- | --- |
| Warrior | 9 | 2 | 4 | 7 | 140 | 40 |
| Mage | 2 | 10 | 5 | 4 | 90 | 120 |
| Ranger | 4 | 3 | 10 | 5 | 110 | 70 |

EN is the energy that skills cost. Characters also have a saved `level`. The
rules for damage, EXP, enemies, items and loot do not exist yet, so the first
system you design sets them.

| Animation | Length | Limit it puts on design |
| --- | --- | --- |
| Attack | 6 frames at 10 fps, 0.6 s | The character stands still, so at most 1.67 attacks per second |
| Skill | 4 frames at 6 fps, 0.67 s | One pose per class; make skills differ by effect, area, cost and timing |
| Hurt | 2 frames at 5 fps, 0.4 s | A stun on every hit would lock a player against a pack; limit how often it plays |

- Attack speed bonuses need faster playback. Say so, and set a cap.
- The default view is about 10 x 5.6 tiles of 64 px. Keep attack range at 5
  tiles or less, and remember that only about 3 tiles show above and below.

## Order of work

Each step uses the numbers from the one before. If an earlier step is missing,
write a minimal version of it first and mark it as a draft.

1. **Combat targets.** How long fights last and how many mistakes a player
   survives.
2. **Stats and formulas.** What each stat does, and the damage formula.
3. **Class kits.** Basic attack plus skills.
4. **Enemies.** Roles and stats that hit the targets.
5. **Progression.** EXP curve, points per level, unlocks.
6. **Loot and economy.** Item budgets, drop rates, currency in and out.
7. **Co-op scaling.** 1 to 6 players.

## Combat targets

Starting proposals. Change them on purpose and log the decision.

| Situation (same level, solo) | Target |
| --- | --- |
| Normal enemy | Dies in 2 to 4 s |
| Elite | 12 to 20 s |
| Boss | 2 to 4 min |
| Player ignoring one normal enemy | Survives 20 s or more |
| Boss's biggest hit | 40 to 60% of a Mage's HP, always avoidable, with a 0.8 s warning or longer |
| Class balance | Time to clear the same fight within 15% across classes |

Compare classes on time to clear with the damage they take and the EN they use,
not on damage per second alone. The Warrior trades range for toughness, the Mage
trades toughness for area and burst, the Ranger trades burst for range and
steadiness.

## Stats and formulas

- Every stat has one clear main job and is worth at least something to every
  class. If a player would never pick a stat, cut it or fix it.
- Use one damage formula for players and enemies. Prefer reduction with
  diminishing returns, such as `damage = attack * K / (K + defense)`, because
  `attack - defense` swings between zero and huge as levels rise.
- Say how bonuses stack. Default: add bonuses of the same kind together, then
  multiply different kinds. Cap crit chance, attack speed, cooldown reduction
  and damage reduction, and write each cap down.
- Write each formula with its rounding, minimum and one worked example, so that
  a programmer can turn the example into a test.

## Skills

Give each class a small kit whose parts work together: a bread-and-butter skill,
an area skill, a defensive or movement skill, and a big one on a long cooldown.
Each skill needs a reason not to be used every time it is ready.

```
Id · class · unlock level · type (active, passive, toggle)
Fantasy in one line, and the decision it gives the player
Damage as % of attack · targets · shape, range and radius in tiles
EN cost · cooldown · cast time · effects with chance and duration
Scaling per rank · works with · countered by
Animation used (attack, skill, or new) · effect art needed
Solo use · co-op use
```

Status effects state their duration, stacking rule, what removes them, and how
bosses resist. No effect may take control from the player for more than 1.5 s, or
repeat without a gap.

## Enemies

Design by role first: rusher, tank, shooter, support, area denial. Each enemy
asks the player one question ("can you dodge the charge?"). List: id, role,
level, HP, attack, defense, speed in px/s, range in tiles, attack pattern with
warning times, weakness, drops, EXP. Player walk speed is 150 px/s, so an enemy
faster than that cannot be escaped on foot.

## Progression

- Set the target time per level and total time to the level cap first, then
  derive EXP from `kills per minute x EXP per kill`. Include quest EXP.
- The player should get something to use or decide on at least every 2 levels. A
  level that only adds 3% damage is empty.
- Enemies must not cancel out the player's growth. Older enemies should visibly
  get easier.
- Offer a cheap way to reset stat or skill points, so that a bad early choice
  does not ruin a character.

## Loot and economy

- Give each item level a stat budget and let rarity change how it is spent, not
  only how big it is.
- Give drop chances per kill as well as the expected kills and time to get one.
  For anything important, add a guarantee after a set number of tries.
- List every source and sink of currency per hour at three levels (early,
  middle, cap). If sources beat sinks for long, prices stop mattering.
- Paper-doll parts are cosmetic today. Say clearly when an item changes stats,
  looks or both, and which slot it uses. Class outfits hide top, bottom, gloves
  and shoes.

## Co-op scaling

State HP, enemy count, EXP share and loot rule for 1 to 6 players. Loot is
personal unless there is a reason otherwise. Playing together should be slightly
faster per person than solo, never required. Skills that help allies must still
be worth using alone. The host calculates every result.

## Prove it

Write a small Python script with only the standard library in
`docs/design/sim/<topic>.py`. It reads the proposed values from
`docs/design/data/`, so that the doc and the simulation cannot disagree. Use a
fixed random seed and print a table. Check at least:

- time to kill and damage taken for each class against each enemy role, at the
  first, middle and last level in scope;
- the EN budget over a 60 s fight, including what happens at 0 EN;
- the strongest and weakest sensible build, which should be within about 2x;
- one deliberate attempt to break it: stack a single stat, or repeat one skill;
- for progression and economy: hours per level, and currency per hour.

Simulate the action times in the table above. Ignoring that characters stand
still to attack makes melee look better than it is. Put the output in the doc,
with every target that was missed and what you changed.

## System doc template

```
# <System>
Goal · status (draft, simulated, playtested) · data files

## Rules
Formulas with units, rounding, limits and a worked example.

## Tables
The values, or a link to the data file.

## Checks
Simulation command, results against the targets, and misses.

## Risks
How a player might break this, and what to playtest first.

## Needs
Code, art, UI and writing this depends on.
```

Data files use snake_case ids and units in the key names (`cooldown_s`,
`range_tiles`, `drop_chance`), plus a `version` field.
