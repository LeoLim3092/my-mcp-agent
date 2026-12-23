"""Art supervisor: usage-limit parsing, status handling and session resume."""

import datetime as dt
import importlib.util
import json
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "art_supervisor", ROOT / "scripts/art_supervisor.py"
)
sup = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sup)


class ParseResetTests(unittest.TestCase):
    def setUp(self):
        self.now = dt.datetime(2026, 12, 10, 17, 0).astimezone()

    def test_epoch(self):
        reset = sup.parse_reset("Claude AI usage limit reached|1765400000", self.now)
        self.assertEqual(reset, dt.datetime.fromtimestamp(1765400000).astimezone())

    def test_clock_rolls_to_tomorrow(self):
        reset = sup.parse_reset("You've hit your limit · resets 3pm", self.now)
        self.assertEqual((reset.day, reset.hour), (11, 15))

    def test_clock_later_today(self):
        reset = sup.parse_reset("5-hour limit reached, resets 9:30pm", self.now)
        self.assertEqual((reset.day, reset.hour, reset.minute), (10, 21, 30))


class ClassifyTests(unittest.TestCase):
    def test_kinds(self):
        done = json.dumps({"result": "All good.\nORCHESTRATION_STATUS: DONE"})
        self.assertEqual(sup.classify(0, done)[0], "DONE")
        limit = "Claude AI usage limit reached|1765400000"
        self.assertEqual(sup.classify(1, limit)[0], "LIMIT")
        self.assertEqual(sup.classify(1, "API Error: 529 overloaded")[0], "TRANSIENT")
        self.assertEqual(sup.classify(0, json.dumps({"result": "hi"}))[0], "UNKNOWN")


class ResumeTests(unittest.TestCase):
    def test_resumes_after_limit_then_stops_when_a_person_is_needed(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            calls = tmp / "calls.txt"
            past = int(dt.datetime.now(dt.UTC).timestamp()) - 600
            fake = tmp / "claude"
            fake.write_text(
                f"#!{sys.executable}\n"
                "import sys, json, pathlib\n"
                f"p = pathlib.Path({str(calls)!r})\n"
                "n = len(p.read_text().splitlines()) if p.exists() else 0\n"
                "p.open('a').write(' '.join(sys.argv[1:]) + '\\n')\n"
                f"print('Claude AI usage limit reached|{past}') if n == 0 else "
                "print(json.dumps({'result': 'ORCHESTRATION_STATUS: NEEDS_OWNER'}))\n"
            )
            fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
            files = {
                name: tmp / getattr(sup, name).name
                for name in ("STATE_FILE", "LOCK_FILE", "LOG_FILE")
            }
            with (
                patch.object(sup, "STATE_FILE", files["STATE_FILE"]),
                patch.object(sup, "LOCK_FILE", files["LOCK_FILE"]),
                patch.object(sup, "LOG_FILE", files["LOG_FILE"]),
            ):
                code = sup.main(
                    ["--code", "game-x", "--claude", str(fake), "--check-minutes", "1"]
                )

            self.assertEqual(code, 0)
            lines = calls.read_text().splitlines()
            self.assertEqual(len(lines), 2)
            self.assertIn("--session-id", lines[0])
            self.assertIn("/art-orchestration code=game-x", lines[0])
            state = json.loads(files["STATE_FILE"].read_text())
            self.assertIn(f"--resume {state['session_id']}", lines[1])
            self.assertFalse(files["LOCK_FILE"].exists())


if __name__ == "__main__":
    unittest.main()
