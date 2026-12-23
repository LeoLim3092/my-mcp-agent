"""Checks for the dialogue format used by the narrative writer."""

import copy
import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "check_narrative", ROOT / "scripts" / "check_narrative.py"
)
check_narrative = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_narrative)

SKILL = ROOT / ".claude" / "skills" / "game-narrative" / "SKILL.md"
FLAG = "ch01_offered_help"


def skill_examples():
    """The story.json and conversation shown in the skill."""
    blocks = re.findall(
        r"```json\n(.*?)```", SKILL.read_text(encoding="utf-8"), re.DOTALL
    )
    return [json.loads(block) for block in blocks]


STORY = skill_examples()[0]


def skill_example():
    return skill_examples()[1]


class CheckNarrativeTests(unittest.TestCase):
    def check(self, dialogue, story=STORY, raw=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "dialogue").mkdir()
            (root / "story.json").write_text(json.dumps(story), encoding="utf-8")
            (root / "dialogue" / "ch01_s02_example.json").write_text(
                raw or json.dumps(dialogue), encoding="utf-8"
            )
            return check_narrative.check(root)[0]

    def assert_problem(self, text, change, story=STORY):
        dialogue = copy.deepcopy(skill_example())
        change(dialogue, dialogue["nodes"])
        problems = self.check(dialogue, story)
        self.assertTrue(any(text in problem for problem in problems), problems)

    def test_documented_example_passes(self):
        self.assertEqual(self.check(skill_example()), [])

    def test_branch_on_a_flag_passes(self):
        dialogue = skill_example()
        dialogue["nodes"]["good"] = {
            "speaker": "guide",
            "text": "Ready, {player_name}?",
            "branch": [{"if": {"flag": FLAG, "is": True}, "next": "thanks"}],
            "next": "bye",
        }
        for name in ("thanks", "bye"):
            dialogue["nodes"][name] = {"speaker": "guide", "text": "Go.", "end": True}
        self.assertEqual(self.check(dialogue), [])

    def test_unknown_references_are_reported(self):
        self.assert_problem(
            "speaker 'nobody'", lambda d, n: n["good"].update(speaker="nobody")
        )
        self.assert_problem(
            "missing node 'gone'",
            lambda d, n: n["ask"]["choices"][0].update(next="gone"),
        )
        self.assert_problem(
            "'ch01_typo' is not in story.json",
            lambda d, n: n["good"].update(set={"ch01_typo": True}),
        )
        self.assert_problem(
            "class 'class_z' is not in story.json",
            lambda d, n: n["ask"]["choices"][1].update({"if": {"class": "class_z"}}),
        )
        self.assert_problem("unknown field", lambda d, n: n["good"].update(txt="?"))

    def test_players_cannot_get_stuck(self):
        self.assert_problem(
            "at least one choice",
            lambda d, n: n["ask"]["choices"][0].update({"if": {"class": "class_b"}}),
        )

        def loop(dialogue, nodes):
            del nodes["good"]["end"]
            nodes["good"]["next"] = "ask"

        self.assert_problem("can never reach an end", loop)
        self.assert_problem(
            "can never be reached",
            lambda d, n: n.update(lost={"speaker": "guide", "text": "?", "end": True}),
        )

    def test_text_limits_count_the_longest_player_name(self):
        self.assert_problem(
            "limit is 180",
            lambda d, n: n["good"].update(text="{player_name}" + "a" * 165),
        )
        self.assert_problem(
            "limit is 70", lambda d, n: n["ask"]["choices"][0].update(text="a" * 71)
        )
        self.assert_problem(
            "only {player_name}", lambda d, n: n["good"].update(text="Hi {name}")
        )

    def test_classes_and_limits_come_from_story_json(self):
        for field in ("classes", "limits"):
            story = {key: value for key, value in STORY.items() if key != field}
            self.assertIn(field, self.check(skill_example(), story)[0])
        short = {**STORY, "limits": {"line": 10, "choice": 70, "player_name": 16}}
        self.assert_problem("limit is 10", lambda d, n: None, short)

    def test_flag_that_is_read_must_be_set(self):
        def read_only(dialogue, nodes):
            del nodes["ask"]["choices"][0]["set"]
            nodes["ask"]["choices"][1]["if"] = {"flag": FLAG, "is": True}

        self.assert_problem("no dialogue sets it", read_only)

    def test_malformed_files_are_reported_not_raised(self):
        self.assertIn("duplicate key", self.check(None, raw='{"id": 1, "id": 2}')[0])
        self.assertIn("cannot read", self.check(None, raw="{")[0])
        self.assertTrue(self.check({"nodes": {"a": None, "b": {"choices": [1, {}]}}}))
        self.assertTrue(self.check(skill_example(), story={"format": 1}))


if __name__ == "__main__":
    unittest.main()
