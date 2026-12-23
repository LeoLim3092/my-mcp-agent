#!/usr/bin/env python3
"""Per-game metadata records: one JSON file per game, keyed by its code name.

Commands:
  list                      every game on record
  show CODE                 one game's record, and nothing about any other game
  which PATH                the game that owns a file
  new CODE --summary TEXT   start a record for a new game
  add CODE --id ... --type ... --title ... --status ...
  rename OLD NEW            change a code name
  export CODE WORKSPACE     give the record to the MCP server's roles
  check                     find broken records, leaks between games, and
                            game details inside shared agents

Records live in game-records/CODE.json, which Git ignores. Each game's own files
live in a folder outside this repo. See game-records/README.md.
"""

import argparse
import json
import os
import re
import sys
import tempfile
from datetime import date, datetime
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
FORMAT = 1
CODE_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
TYPES = (
    "art-direction",
    "protocol",
    "proposal",
    "decision",
    "game-design",
    "narrative",
    "ui",
    "code",
    "other",
)
STATUSES = ("approved", "draft", "proposed", "blank", "superseded")
GAME_FIELDS = {
    "format": int,
    "code_name": str,
    "placeholder_name": bool,
    "summary": str,
    "root": str,
    "folders": dict,
    "private_terms": list,
    "entries": list,
}
ENTRY_REQUIRED = ("id", "type", "title", "status", "date", "summary")
ENTRY_OPTIONAL = ("source", "decided_by")
MAX_SCAN_BYTES = 2_000_000
FOLDER_NAMES = ("code", "art", "design", "narrative", "ui")
# Agents, skills and roles work on every game, so no game's details belong here.
SHARED_AGENT_DIRS = (".claude", "roles")
EXPORT_NAME = "GAME_RECORD.md"
EXPORT_HEADER = "Game record: "


class RecordError(ValueError):
    """A record is missing, malformed or would mix two games."""


def records_dir(root: Path) -> Path:
    return root / "game-records"


def record_path(root: Path, code: str) -> Path:
    if not CODE_NAME.fullmatch(code):
        raise RecordError(
            f"'{code}' is not a code name: use lowercase letters, digits and "
            "single hyphens, such as 'iron-comet'."
        )
    return records_dir(root) / f"{code}.json"


def load(root: Path, code: str) -> dict:
    path = record_path(root, code)
    if not path.is_file():
        raise RecordError(f"No game has the code name '{code}'.")
    try:
        game = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise RecordError(f"{path.name} is not valid JSON: {error}") from error
    problems = validate(game, code)
    if not problems and (problem := root_problem(root, game)):
        problems = [problem]
    if problems:
        raise RecordError(f"{path.name}: " + "; ".join(problems))
    return game


def codes(root: Path) -> list[str]:
    return sorted(path.stem for path in records_dir(root).glob("*.json"))


def save(root: Path, game: dict) -> None:
    """Validate, then replace the file in one step so a crash cannot truncate it."""
    problems = validate(game, game["code_name"])
    if not problems and (problem := root_problem(root, game)):
        problems = [problem]
    if problems:
        raise RecordError("; ".join(problems))
    path = record_path(root, game["code_name"])
    path.parent.mkdir(exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(game, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
        os.chmod(temporary, 0o644)
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def is_url(source: str) -> bool:
    return source.startswith("https://")


def path_problem(text: object) -> str | None:
    if not isinstance(text, str) or not text.strip():
        return "a path must be non-empty text"
    if "\\" in text or ":" in text:
        return f"'{text}' must be a path with forward slashes"
    path = PurePosixPath(text)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        return f"'{text}' must be a path inside the game folder"
    return None


def game_root(root: Path, game: dict) -> Path:
    """The game's own folder. A relative root starts at this repo."""
    return Path(os.path.abspath(root / game["root"]))


def root_problem(root: Path, game: dict) -> str | None:
    home, repo = game_root(root, game), Path(os.path.abspath(root))
    if home.is_relative_to(repo) or repo.is_relative_to(home):
        return f"the game folder {home} must be outside this repo"
    return None


def inside(path: str, folder: str) -> bool:
    return PurePosixPath(path).is_relative_to(PurePosixPath(folder))


def validate(game: object, code: str) -> list[str]:
    """Problems within one record, without looking at the disk or other games."""
    if not isinstance(game, dict):
        return ["the record must be a JSON object"]
    problems = []
    for name, kind in GAME_FIELDS.items():
        if type(game.get(name)) is not kind:
            problems.append(f"'{name}' is missing or has the wrong type")
    problems += [f"unknown field '{name}'" for name in game if name not in GAME_FIELDS]
    if problems:
        return problems
    if game["format"] != FORMAT:
        problems.append(f"format must be {FORMAT}")
    if game["code_name"] != code:
        problems.append(f"code_name '{game['code_name']}' does not match the file name")
    if not game["folders"]:
        problems.append("'folders' must name at least one folder")
    problems += [
        f"folder name '{name}' must be lowercase words joined by hyphens"
        for name in game["folders"]
        if not CODE_NAME.fullmatch(name)
    ]
    if any(
        not isinstance(term, str) or not term.strip() for term in game["private_terms"]
    ):
        problems.append("'private_terms' must be a list of words")
    bad_folders = [
        problem for path in game["folders"].values() if (problem := path_problem(path))
    ]
    if bad_folders:
        return problems + bad_folders

    seen = set()
    for number, entry in enumerate(game["entries"], 1):
        if not isinstance(entry, dict):
            problems.append(f"entry {number} must be an object")
            continue
        label = f"entry '{entry.get('id', number)}'"
        missing = [
            name
            for name in ENTRY_REQUIRED
            if not isinstance(entry.get(name), str) or not entry[name].strip()
        ]
        if missing:
            problems.append(f"{label} needs {', '.join(missing)}")
            continue
        problems += [
            f"{label} has unknown field '{name}'"
            for name in entry
            if name not in ENTRY_REQUIRED + ENTRY_OPTIONAL
        ]
        if not CODE_NAME.fullmatch(entry["id"]):
            problems.append(f"{label}: id must be lowercase words joined by hyphens")
        if entry["id"] in seen:
            problems.append(f"{label} appears twice")
        seen.add(entry["id"])
        if entry["type"] not in TYPES:
            problems.append(f"{label}: type must be one of {', '.join(TYPES)}")
        if entry["status"] not in STATUSES:
            problems.append(f"{label}: status must be one of {', '.join(STATUSES)}")
        try:
            date.fromisoformat(entry["date"])
        except ValueError:
            problems.append(f"{label}: date must look like 2026-12-23")
        if "decided_by" in entry and not isinstance(entry["decided_by"], str):
            problems.append(f"{label}: decided_by must be text")
        if "source" in entry:
            source = entry["source"]
            if isinstance(source, str) and is_url(source):
                continue
            if problem := path_problem(source):
                problems.append(f"{label}: {problem}")
            elif not any(inside(source, folder) for folder in game["folders"].values()):
                problems.append(f"{label}: '{source}' is outside this game's folders")
    return problems


def mentions(code: str, text: str) -> bool:
    return bool(
        re.search(rf"(?<![a-z0-9-]){re.escape(code)}(?![a-z0-9-])", text.casefold())
    )


def owned_files(root: Path, game: dict):
    for owned in game["folders"].values():
        start = game_root(root, game) / owned
        if start.is_file():
            yield start
        elif start.is_dir():
            for path in sorted(start.rglob("*")):
                if path.is_file() and not path.is_symlink():
                    yield path


def files_mentioning(root: Path, game: dict, code: str) -> list[str]:
    found = []
    for path in owned_files(root, game):
        relative = path.relative_to(game_root(root, game)).as_posix()
        if mentions(code, relative):
            found.append(relative)
            continue
        if path.stat().st_size > MAX_SCAN_BYTES:
            continue
        data = path.read_bytes()
        if b"\0" not in data and mentions(code, data.decode("utf-8", "replace")):
            found.append(relative)
    return found


def agent_leaks(root: Path, game: dict) -> list[str]:
    """Lines in shared agents that hold this game's name or own words."""
    words = [re.escape(game["code_name"])]
    words += [re.escape(term) + "s?" for term in game["private_terms"]]
    pattern = re.compile(rf"(?<![\w-])(?:{'|'.join(words)})(?![\w-])", re.IGNORECASE)
    found = []
    for directory in SHARED_AGENT_DIRS:
        for path in sorted((root / directory).rglob("*")):
            if not path.is_file() or path.is_symlink():
                continue
            data = path.read_bytes()
            if b"\0" in data or len(data) > MAX_SCAN_BYTES:
                continue
            for number, line in enumerate(
                data.decode("utf-8", "replace").split("\n"), 1
            ):
                if match := pattern.search(line):
                    found.append(
                        f"{path.relative_to(root).as_posix()}:{number} is shared but "
                        f"contains '{match[0]}' from {game['code_name']}"
                    )
    return found


def roots_overlap(root: Path, one: dict, two: dict) -> bool:
    first, second = game_root(root, one), game_root(root, two)
    return first.is_relative_to(second) or second.is_relative_to(first)


def check(root: Path) -> tuple[list[str], list[str]]:
    """Return (problems, notes). Problems are errors; notes need no action."""
    problems, notes, games = [], [], []
    for code in codes(root):
        try:
            games.append(load(root, code))
        except RecordError as error:
            problems.append(str(error))
    for game in games:
        code = game["code_name"]
        if game["placeholder_name"]:
            notes.append(f"{code}: this is a placeholder code name")
        home = game_root(root, game)
        if not home.is_dir():
            problems.append(f"{code}: the game folder {home} does not exist")
            continue
        for entry in game["entries"]:
            source = entry.get("source", "")
            if not source or is_url(source):
                continue
            if not (home / source).exists():
                problems.append(f"{code}: '{entry['id']}' points to missing {source}")
    for game in games:
        problems += agent_leaks(root, game)
    for index, game in enumerate(games):
        for other in games[index + 1 :]:
            if roots_overlap(root, game, other):
                problems.append(
                    f"{game['code_name']} and {other['code_name']} share a folder: "
                    f"{game_root(root, game)}"
                )
        for other in games:
            if other is game:
                continue
            name = other["code_name"]
            if mentions(name, json.dumps(game, ensure_ascii=False)):
                problems.append(f"the record of {game['code_name']} mentions {name}")
            problems += [
                f"{path} belongs to {game['code_name']} but mentions {name}"
                for path in files_mentioning(root, game, name)
            ]
    return problems, notes


def owner(root: Path, path: str) -> str | None:
    target = Path(os.path.abspath(path))
    for code in codes(root):
        if target.is_relative_to(game_root(root, load(root, code))):
            return code
    return None


def new_game(root: Path, code: str, summary: str, home: str | None = None) -> dict:
    if record_path(root, code).exists():
        raise RecordError(f"'{code}' already has a record.")
    game = {
        "format": FORMAT,
        "code_name": code,
        "placeholder_name": False,
        "summary": summary,
        "root": home or f"../{code}",
        "folders": {name: name for name in FOLDER_NAMES},
        "private_terms": [],
        "entries": [],
    }
    for other in codes(root):
        if roots_overlap(root, game, load(root, other)):
            raise RecordError(f"{game_root(root, game)} is already used by {other}.")
    save(root, game)
    return game


def rename(root: Path, old: str, new: str) -> list[str]:
    """Move the record and return owned files that still use the old name."""
    game = load(root, old)
    if record_path(root, new).exists():
        raise RecordError(f"'{new}' already has a record.")
    game["code_name"] = new
    game["placeholder_name"] = False
    save(root, game)
    record_path(root, old).unlink()
    return files_mentioning(root, game, old)


def export(root: Path, code: str, workspace: Path) -> Path:
    """Write the record where the MCP server's memory resource can read it."""
    game = load(root, code)
    if not workspace.is_dir():
        raise RecordError(f"{workspace} is not a folder.")
    target = workspace / EXPORT_NAME
    if target.is_symlink():
        raise RecordError(f"{target} is a link, so it was not replaced.")
    if target.exists():
        first = target.read_text(encoding="utf-8").partition("\n")[0]
        if first != EXPORT_HEADER + code:
            raise RecordError(
                f"{workspace} already holds another game ({first}). Use a separate "
                "workspace, or clear it and delete that file first."
            )
    text = (
        f"{EXPORT_HEADER}{code}\n\n"
        "Paths below start at the game's own folder and may not be in this workspace.\n\n"
    )
    target.write_text(f"{text}{show(root, game)}\n", encoding="utf-8")
    return target


def show(root: Path, game: dict, kinds: tuple[str, ...] = TYPES) -> str:
    """Format a record; pass kinds to leave out entries a task does not need."""
    name = game["code_name"]
    lines = [
        f"{name}" + (" (placeholder code name)" if game["placeholder_name"] else ""),
        game["summary"],
        "",
        f"Game folder: {game_root(root, game)}",
        "Folders and sources below are inside it:",
        *(f"  {name}: {path}" for name, path in game["folders"].items()),
    ]
    for kind in kinds:
        entries = [entry for entry in game["entries"] if entry["type"] == kind]
        if entries:
            lines += ["", kind]
        for entry in entries:
            by = f", decided by {entry['decided_by']}" if "decided_by" in entry else ""
            lines += [
                f"  {entry['title']} [{entry['status']}, {entry['date']}{by}]",
                f"    {entry['summary']}",
            ]
            if "source" in entry:
                lines.append(f"    {entry['source']}")
    return "\n".join(lines)


def parse(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Per-game metadata records.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="list every game")
    commands.add_parser("check", help="find broken records and leaks between games")
    command = commands.add_parser("show", help="print one game's record")
    command.add_argument("code")
    command.add_argument(
        "--type", action="append", choices=TYPES, help="only these entries; repeatable"
    )
    command.add_argument("--json", action="store_true", help="print the raw record")
    command = commands.add_parser("which", help="say which game owns a path")
    command.add_argument("path")
    command = commands.add_parser("new", help="start a record for a new game")
    command.add_argument("code")
    command.add_argument("--summary", required=True)
    command.add_argument("--root", help="the game's folder; default: ../CODE")
    command = commands.add_parser("export", help="give the record to the MCP roles")
    command.add_argument("code")
    command.add_argument("workspace", type=Path)
    command = commands.add_parser("rename", help="change a code name")
    command.add_argument("old")
    command.add_argument("new")
    command = commands.add_parser("add", help="add an entry, or replace one by id")
    command.add_argument("code")
    command.add_argument("--id", required=True)
    command.add_argument("--type", required=True, choices=TYPES)
    command.add_argument("--title", required=True)
    command.add_argument("--status", required=True, choices=STATUSES)
    command.add_argument("--summary", required=True)
    command.add_argument("--date", default=f"{datetime.now().astimezone():%Y-%m-%d}")
    command.add_argument("--source", help="path in the game folder, or https link")
    command.add_argument("--decided-by", dest="decided_by")
    return parser.parse_args(argv)


def run(arguments: argparse.Namespace, root: Path) -> int:
    if arguments.command == "list":
        for code in codes(root):
            print(f"{code}: {load(root, code)['summary']}")
    elif arguments.command == "show":
        game = load(root, arguments.code)
        print(
            json.dumps(game, indent=2, ensure_ascii=False)
            if arguments.json
            else show(root, game, tuple(arguments.type or TYPES))
        )
    elif arguments.command == "which":
        print(owner(root, arguments.path) or "shared: no game owns this path")
    elif arguments.command == "new":
        print(
            show(
                root, new_game(root, arguments.code, arguments.summary, arguments.root)
            )
        )
    elif arguments.command == "export":
        print(f"Wrote {export(root, arguments.code, arguments.workspace)}")
    elif arguments.command == "rename":
        left = rename(root, arguments.old, arguments.new)
        print(f"Renamed {arguments.old} to {arguments.new}.")
        for path in left:
            print(f"Still uses the old name: {path}")
    elif arguments.command == "add":
        game = load(root, arguments.code)
        entry = {
            name: value
            for name in ENTRY_REQUIRED + ENTRY_OPTIONAL
            if (value := getattr(arguments, name)) is not None
        }
        ids = [existing["id"] for existing in game["entries"]]
        if entry["id"] in ids:
            game["entries"][ids.index(entry["id"])] = entry
        else:
            game["entries"].append(entry)
        save(root, game)
        print(f"Saved '{entry['id']}' in {arguments.code}.")
    else:
        problems, notes = check(root)
        for note in notes:
            print(f"note: {note}")
        for problem in problems:
            print(f"PROBLEM: {problem}")
        print(f"{len(codes(root))} game(s), {len(problems)} problem(s)")
        return 1 if problems else 0
    return 0


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    arguments = parse(argv)
    try:
        return run(arguments, root)
    except RecordError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
