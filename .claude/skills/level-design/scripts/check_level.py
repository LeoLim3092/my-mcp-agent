"""Check a tile blockout (.map.txt). Exit 0 = pass, 1 = fail, 2 = unreadable.

Format and rules: .claude/skills/level-design/SKILL.md
"""

import argparse
import math
import sys
from collections import deque
from dataclasses import dataclass
from pathlib import Path

SOLID = "#o"
KEYS = "abc"
DOORS = "ABC"
MUST_REACH = "XMLZTPQ" + KEYS + DOORS
KNOWN = set(SOLID + ".~S" + MUST_REACH)
STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))


@dataclass(frozen=True)
class Rules:
    """Measurements of the game being designed. They come from its record."""

    tile_px: float
    speed: float  # walking, in px per second
    party: int
    view: tuple[float, float]  # visible columns and rows
    path_width: int = 2


def load(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [row for row in (line.rstrip() for line in lines) if row and row[0] != ";"]


def find(grid, chars):
    return [
        (x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in chars
    ]


def flood(start, is_open):
    """Return the walking distance in tiles to every tile reachable from start."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in STEPS:
            step = (x + dx, y + dy)
            if step not in dist and is_open(step):
                dist[step] = dist[(x, y)] + 1
                queue.append(step)
    return dist


def walkable(grid, blocked):
    return lambda p: grid[p[1]][p[0]] not in blocked


def explore(grid, start):
    """Flood the map, opening each door once its key has been reached."""
    opened = set()
    while True:
        blocked = set(SOLID) | (set(DOORS) - opened)
        dist = flood(start, walkable(grid, blocked))
        found = {grid[y][x].upper() for x, y in dist if grid[y][x] in KEYS}
        if found <= opened:
            return dist, opened
        opened |= found


def wide_route(grid, start, exits, closed, size):
    """True if a size x size tile footprint can move from the spawn to an exit."""
    is_open = walkable(grid, set(SOLID) | closed)
    height, width = len(grid), len(grid[0])
    offsets = [(i, j) for i in range(size) for j in range(size)]

    def fits(p):
        x, y = p
        return (
            0 <= x <= width - size
            and 0 <= y <= height - size
            and all(is_open((x + i, y + j)) for i, j in offsets)
        )

    def covering(p):
        return [(p[0] - i, p[1] - j) for i, j in offsets]

    goals = {c for e in exits for c in covering(e)}
    return any(
        goals & flood(corner, fits).keys() for corner in covering(start) if fits(corner)
    )


def check(grid, rules):
    """Return (errors, warnings, info) for a blockout given as a list of rows."""
    if not grid:
        return ["The map is empty."], [], []
    width = len(grid[0])
    errors = [
        f"Row {y} is {len(row)} wide, expected {width}."
        for y, row in enumerate(grid)
        if len(row) != width
    ]
    if errors:
        return errors, [], []

    height = len(grid)
    for x, y in ((x, y) for y in range(height) for x in range(width)):
        c = grid[y][x]
        if c not in KNOWN:
            errors.append(f"Unknown character {c!r} at ({x},{y}).")
        if (x in (0, width - 1) or y in (0, height - 1)) and c != "#":
            errors.append(f"Border is open at ({x},{y}): {c!r} should be '#'.")
    spawns, exits = find(grid, "S"), find(grid, "X")
    if len(spawns) != 1:
        errors.append(f"Expected exactly one spawn 'S', found {len(spawns)}.")
    if not exits:
        errors.append("No exit 'X'.")
    if errors:
        return errors, [], []

    spawn = spawns[0]
    dist, opened = explore(grid, spawn)
    for door in DOORS:
        if find(grid, door) and door not in opened:
            errors.append(f"Door {door!r} has no reachable key {door.lower()!r}.")
    for p in find(grid, MUST_REACH):
        if p not in dist:
            errors.append(f"{grid[p[1]][p[0]]!r} at {p[0]},{p[1]} cannot be reached.")
    # Look only near the spawn, but far enough that a bigger party can fit.
    radius = math.ceil((math.sqrt(4 * rules.party) - 1) / 2)
    room = [
        p
        for p in find(grid, ".S")
        if p in dist and max(abs(p[0] - spawn[0]), abs(p[1] - spawn[1])) <= radius
    ]
    if len(room) < rules.party:
        errors.append(f"Spawn area has {len(room)} free tiles, needs {rules.party}.")

    warnings = []
    if not errors:
        closed = set(DOORS) - opened
        size = rules.path_width
        if not wide_route(grid, spawn, exits, closed, size):
            warnings.append(f"No exit has a route {size} tiles wide from the spawn.")
        elif not wide_route(grid, spawn, exits, closed | {"~"}, size):
            warnings.append(
                f"Every route {size} tiles wide to an exit crosses a hazard."
            )
    columns, rows = (math.ceil(n / 2) for n in rules.view)
    for x, y in find(grid, "MLZ"):
        if abs(x - spawn[0]) <= columns and abs(y - spawn[1]) <= rows:
            warnings.append(f"{grid[y][x]!r} at {x},{y} is within view of the spawn.")

    counts = {c: len(find(grid, c)) for c in "MLZTPQ"}
    pixels = f"{width * rules.tile_px:g} x {height * rules.tile_px:g} px"
    info = [
        f"Size: {width} x {height} tiles ({pixels})",
        "Contents: " + ", ".join(f"{c}={n}" for c, n in counts.items()),
    ]
    reached = [dist[e] for e in exits if e in dist]
    if reached:
        seconds = min(reached) * rules.tile_px / rules.speed
        info.append(
            f"Nearest exit: {min(reached)} tiles, {seconds:.0f} s of walking "
            "(no fights, key detours not counted)"
        )
    return errors, warnings, info


def positive(text):
    value = float(text)
    if not (math.isfinite(value) and value > 0):
        raise ValueError
    return value


def positive_int(text):
    if int(text) < 1:
        raise ValueError
    return int(text)


def view_size(text):
    columns, rows = text.lower().split("x")
    return positive(columns), positive(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("map", help="the .map.txt file")
    parser.add_argument("--tile-px", type=positive, required=True)
    parser.add_argument("--speed", type=positive, required=True, help="walk, px/s")
    parser.add_argument("--party", type=positive_int, required=True)
    parser.add_argument(
        "--view", type=view_size, required=True, help="visible tiles, such as 12x7"
    )
    parser.add_argument("--path-width", type=positive_int, default=2)
    args = parser.parse_args(argv)
    rules = Rules(args.tile_px, args.speed, args.party, args.view, args.path_width)
    try:
        grid = load(args.map)
    except (OSError, UnicodeDecodeError) as error:
        print(f"Cannot read the map: {error}", file=sys.stderr)
        return 2
    errors, warnings, info = check(grid, rules)
    for label, lines in (("", info), ("WARN  ", warnings), ("FAIL  ", errors)):
        for line in lines:
            print(label + line)
    print("RESULT: " + ("FAIL" if errors else "PASS"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
