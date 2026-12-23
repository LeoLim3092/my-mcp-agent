"""Game records stay valid and one game cannot leak into another."""

import contextlib
import importlib.util
import io
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "game_meta", REPO / "scripts/game_meta.py"
)
game_meta = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(game_meta)


class GameMetaTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.games = Path(temporary.name).resolve()
        self.root = self.games / "studio"
        self.root.mkdir()

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = game_meta.main(list(argv), root=self.root)
        return code, out.getvalue()

    def write(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def two_games(self):
        for code in ("iron-comet", "blue-fox"):
            self.assertEqual(self.run_cli("new", code, "--summary", "A game")[0], 0)
            (self.games / code).mkdir()

    def add(self, code, *extra):
        return self.run_cli(
            *("add", code, "--id", "look", "--type", "art-direction"),
            *("--title", "Look", "--status", "draft", "--summary", "Pixels"),
            *extra,
        )

    def test_show_prints_only_the_requested_game(self):
        self.two_games()
        self.assertEqual(self.add("iron-comet")[0], 0)
        code, text = self.run_cli("show", "iron-comet")
        self.assertEqual(code, 0)
        self.assertIn("Look [draft", text)
        self.assertNotIn("blue-fox", text)
        self.assertNotIn(
            "Look [draft", self.run_cli("show", "iron-comet", "--type", "ui")[1]
        )

    def test_unknown_or_unsafe_code_name_is_refused(self):
        for code in ("nope", "../secret", "Iron Comet", ""):
            with self.subTest(code=code):
                self.assertEqual(self.run_cli("show", code)[0], 2)

    def test_entry_cannot_point_into_another_game(self):
        self.two_games()
        for source in (
            "../blue-fox/art/x.md",
            "art/../../blue-fox/art/x.md",
            "music/x.md",
            "/etc/passwd",
        ):
            with self.subTest(source=source):
                self.assertEqual(self.add("iron-comet", "--source", source)[0], 2)
        self.assertEqual(game_meta.load(self.root, "iron-comet")["entries"], [])

    def test_games_cannot_share_a_folder(self):
        self.two_games()
        code, text = self.run_cli(
            "new", "third", "--summary", "x", "--root", "../blue-fox/art"
        )
        self.assertEqual(code, 2)
        self.assertIn("already used by blue-fox", text)
        game = game_meta.load(self.root, "iron-comet")
        game["root"] = "../blue-fox"
        game_meta.save(self.root, game)
        code, text = self.run_cli("check")
        self.assertEqual(code, 1)
        self.assertIn("share a folder", text)

    def test_game_folder_must_be_outside_the_repo(self):
        for home in ("games/x", ".", "..", str(self.root / "x")):
            with self.subTest(home=home):
                code, text = self.run_cli(
                    "new", "third", "--summary", "x", "--root", home
                )
                self.assertEqual(code, 2)
                self.assertIn("outside this repo", text)
        self.assertEqual(game_meta.codes(self.root), [])

    def test_missing_game_folder_is_a_problem(self):
        self.run_cli("new", "iron-comet", "--summary", "x")
        code, text = self.run_cli("check")
        self.assertEqual(code, 1)
        self.assertIn("does not exist", text)

    def test_check_finds_another_games_name_in_files_and_records(self):
        self.two_games()
        self.assertEqual(self.run_cli("check")[0], 0)
        self.write("../iron-comet/art/plan.md", "Reuse the Blue-Fox palette")
        self.write("../iron-comet/art/ok.md", "blue-foxes are animals")
        code, text = self.run_cli("check")
        self.assertEqual(code, 1)
        self.assertIn("plan.md belongs to iron-comet but mentions blue-fox", text)
        self.assertNotIn("ok.md", text)
        self.add("blue-fox", "--decided-by", "the iron-comet team")
        self.assertIn(
            "record of blue-fox mentions iron-comet", self.run_cli("check")[1]
        )

    def test_missing_document_is_a_problem(self):
        self.two_games()
        self.add("iron-comet", "--source", "art/look.md")
        self.assertEqual(self.run_cli("check")[0], 1)
        self.write("../iron-comet/art/look.md", "Look")
        self.assertEqual(self.run_cli("check")[0], 0)

    def test_rename_moves_the_record_and_reports_leftovers(self):
        self.two_games()
        self.write("../iron-comet/art/plan.md", "iron-comet plan")
        self.assertEqual(self.run_cli("rename", "iron-comet", "blue-fox")[0], 2)
        code, text = self.run_cli("rename", "iron-comet", "red-star")
        self.assertEqual(code, 0)
        self.assertIn("art/plan.md", text)
        self.assertEqual(game_meta.codes(self.root), ["blue-fox", "red-star"])

    def test_game_details_in_shared_agents_are_found(self):
        self.two_games()
        game = game_meta.load(self.root, "iron-comet")
        game["private_terms"] = ["Warrior"]
        game_meta.save(self.root, game)
        self.write(
            ".claude/agents/artist.md",
            "Read the record.\nDraw two warriors.\nSave to iron-comet/art/x.png\n"
            "Work on iron-comet.\nA warriorlike pose\n",
        )
        code, text = self.run_cli("check")
        self.assertEqual(code, 1)
        for line in (2, 3, 4):
            self.assertIn(f"artist.md:{line} ", text)
        for line in (1, 5):
            self.assertNotIn(f"artist.md:{line} ", text)

    def test_export_never_replaces_another_games_record(self):
        self.two_games()
        self.add("iron-comet")
        workspace = self.root / "workspace"
        workspace.mkdir()
        for _ in range(2):
            self.assertEqual(self.run_cli("export", "iron-comet", str(workspace))[0], 0)
        text = (workspace / "GAME_RECORD.md").read_text(encoding="utf-8")
        self.assertIn("Look [draft", text)
        code, message = self.run_cli("export", "blue-fox", str(workspace))
        self.assertEqual(code, 2)
        self.assertIn("another game", message)
        self.assertEqual(
            (workspace / "GAME_RECORD.md").read_text(encoding="utf-8"), text
        )

    def test_which_names_the_owner(self):
        self.two_games()
        self.assertIn(
            "blue-fox", self.run_cli("which", str(self.games / "blue-fox/ui/a.md"))[1]
        )
        self.assertIn(
            "shared", self.run_cli("which", str(self.root / "src/server.py"))[1]
        )

    def test_broken_record_is_reported(self):
        self.write("game-records/bad.json", "{")
        self.write("game-records/worse.json", '{"format": 1, "extra": 2}')
        code, text = self.run_cli("check")
        self.assertEqual(code, 1)
        self.assertIn("2 problem(s)", text)

    def test_git_ignores_records_and_keeps_the_readme(self):
        def ignored(path):
            return not subprocess.run(
                ["git", "check-ignore", "-q", "--no-index", path],
                cwd=REPO,
                check=False,
            ).returncode

        self.assertTrue(ignored("game-records/some-game.json"))
        self.assertFalse(ignored("game-records/README.md"))


if __name__ == "__main__":
    unittest.main()
