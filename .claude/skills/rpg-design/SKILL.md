---
name: rpg-design
description: Design RPG systems for any game with a record - stats, combat formulas, class skills, levelling, enemies, loot, economy and balance - and prove the numbers with a simulation. Use when creating, tuning or reviewing any game system or number.
---

# RPG systems design

Decide how a fight should feel, choose the simplest rules that produce it, then
simulate to check. Never start from a table of numbers.

## What exists

Load the game's record first (`python3 scripts/game_meta.py show CODE`). From it
and the files it links to, list in the system doc, with sources:

- classes, base stats, resources and level rules that exist, and which rules do
  not exist yet, because the first system you design will set them;
- the length of each combat animation (frames divided by fps), and whether the
  character can move during it;
- tile size, movement speed and view size;
- the supported player counts, and which machine decides combat results.

What to do with the animation and view numbers:

- Attack length caps the attack rate: a 0.5 s attack allows at most 2 per second.
  Attack speed bonuses need faster playback, so say so and set a cap.
- If several skills share one animation, make them differ by effect, area, cost
  and timing. A new animation has an art cost, so list it.
- If a hurt animation interrupts the player, limit how often it plays. A stun on
  every hit locks a player against a group.
- Keep attack range within half the view in the shorter direction, or say how the
  player sees what is hitting them.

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
7. **Party scaling.** One player to the largest party, if there is co-op.

## Combat targets

If the record sets targets, use those. Otherwise start from these, which suit a
medium-paced action RPG, and log what you change.

| Situation (same level, one player) | Target |
| --- | --- |
| Normal enemy | Dies in 2 to 4 s |
| Elite | 12 to 20 s |
| Boss | 2 to 4 min |
| Player ignoring one normal enemy | Survives 20 s or more |
| Boss's biggest hit | 40 to 60% of the frailest class's HP, always avoidable, with a 0.8 s warning or longer |
| Class balance | Time to clear the same fight within 15% across classes |

Compare classes on time to clear with the damage they take and the resource they
use, not on damage per second alone. Write one line per class on what it is best
at and what it gives up for that, such as range for toughness. A class that
gives up nothing is too strong.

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
Resource cost · cooldown · cast time · effects with chance and duration
Scaling per rank · works with · countered by
Animation used (existing or new) · effect art needed
Solo use · co-op use
```

Status effects state their duration, stacking rule, what removes them, and how
bosses resist. No effect may take control from the player for more than 1.5 s, or
repeat without a gap.

## Enemies

Design by role first: rusher, tank, shooter, support, area denial. Each enemy
asks the player one question ("can you dodge the charge?"). List: id, role,
level, HP, attack, defense, speed in px/s, range in tiles, attack pattern with
warning times, weakness, drops, EXP. An enemy faster than the player's walk
speed cannot be escaped on foot, so use that on purpose.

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
- Say clearly when an item changes stats, looks or both, and which slot it uses.
  Take the slots, and which ones hide others, from the record.

## Party scaling

For a game with co-op, state HP, enemy count, EXP share and loot rule for every
supported party size. Loot is personal unless there is a reason otherwise.
Playing together should be slightly faster per person than solo, never required.
Skills that help allies must still be worth using alone. Results are calculated
where the record says, never on a machine that could cheat others.

## Prove it

Write a small Python script with only the standard library as `sim/<topic>.py`
in the record's `design` folder. It reads the proposed values from the `data`
folder beside it, so that the doc and the simulation cannot disagree. Use a
fixed random seed and print a table. Check at least:

- time to kill and damage taken for each class against each enemy role, at the
  first, middle and last level in scope;
- the resource budget over a 60 s fight, including what happens when it runs out;
- the strongest and weakest sensible build, which should be within about 2x;
- one deliberate attempt to break it: stack a single stat, or repeat one skill;
- for progression and economy: hours per level, and currency per hour.

Simulate the real animation times. If characters stand still to attack, ignoring
that makes melee look better than it is. Put the output in the doc, with every
target that was missed and what you changed.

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
