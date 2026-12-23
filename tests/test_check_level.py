import contextlib
import importlib.util
import io
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / ".claude/skills/level-design/scripts/check_level.py"
)
spec = importlib.util.spec_from_file_location("check_level", SCRIPT)
check_level = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_level)

RULES = check_level.Rules(tile_px=64, speed=150, party=6, view=(10, 5.6))

GOOD = [
    "################",
    "#..........A..X#",
    "#.S........A...#",
    "#.......########",
    "#......o......a#",
    "#..............#",
    "################",
]


def edit(row, col, char):
    grid = list(GOOD)
    grid[row] = grid[row][:col] + char + grid[row][col + 1 :]
    return grid


class CheckLevelTest(unittest.TestCase):
    def assert_fails(self, grid, text):
        errors, _, _ = check_level.check(grid, RULES)
        self.assertTrue(any(text in e for e in errors), errors)

    def test_good_map_passes_through_its_door(self):
        errors, warnings, info = check_level.check(GOOD, RULES)
        self.assertEqual(([], []), (errors, warnings))
        self.assertIn("Nearest exit: 13 tiles, 6 s", info[-1])

    def test_structure_errors(self):
        self.assert_fails([], "empty")
        self.assert_fails([*GOOD[:-1], "###"], "wide, expected")
        self.assert_fails(edit(0, 4, "."), "Border is open")
        self.assert_fails(edit(1, 4, "?"), "Unknown character")
        self.assert_fails(edit(1, 4, "S"), "exactly one spawn")
        self.assert_fails(edit(1, 14, "."), "No exit")

    def test_missing_key_blocks_door_and_exit(self):
        grid = edit(4, 14, ".")
        self.assert_fails(grid, "no reachable key")
        self.assert_fails(grid, "'X' at 14,1 cannot be reached")

    def test_key_behind_its_own_door_fails(self):
        grid = edit(4, 14, ".")
        grid[2] = grid[2][:13] + "a" + grid[2][14:]
        self.assert_fails(grid, "no reachable key")

    def test_cramped_spawn_fails(self):
        self.assert_fails(["######", "#S..X#", "######"], "Spawn area")

    def test_warnings(self):
        narrow = edit(2, 11, "#")
        _, warnings, _ = check_level.check(narrow, RULES)
        self.assertIn("route 2 tiles wide", warnings[0])
        hazard = edit(1, 9, "~")
        _, warnings, _ = check_level.check(hazard, RULES)
        self.assertIn("crosses a hazard", warnings[0])
        _, warnings, _ = check_level.check(edit(2, 6, "M"), RULES)
        self.assertIn("within view", warnings[0])

    def test_rules_change_the_result(self):
        rules = check_level.Rules(tile_px=32, speed=32, party=99, view=(4, 4))
        errors, _, info = check_level.check(GOOD, rules)
        self.assertIn("needs 99", errors[0])
        self.assertIn("13 tiles, 13 s", info[-1])
        wide = check_level.Rules(64, 150, 6, (4, 4), path_width=3)
        _, warnings, _ = check_level.check(GOOD, wide)
        self.assertIn("route 3 tiles wide", warnings[0])

    def test_measurements_are_required(self):
        with (
            contextlib.redirect_stderr(io.StringIO()),
            self.assertRaises(SystemExit),
        ):
            check_level.main(["some.map.txt"])


if __name__ == "__main__":
    unittest.main()
