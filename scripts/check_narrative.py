"""Check story.json and the dialogue files the narrative writer produces.

Usage: python3 scripts/check_narrative.py NARRATIVE_FOLDER
The game's record names that folder: python3 scripts/game_meta.py show CODE
Exits 1 and lists every problem if a file breaks the format described in
.claude/skills/game-narrative/SKILL.md. Uses only the standard library.
"""

import json
import re
import sys
from pathlib import Path

LIMITS = {"line", "choice", "player_name"}
FILE_FIELDS = {"format", "id", "chapter", "status", "start", "nodes"}
NODE_FIELDS = {"speaker", "text", "mood", "set", "branch", "next", "choices", "end"}
CHOICE_FIELDS = {"text", "next", "if", "set"}
DIALOGUE_ID = re.compile(r"(ch\d{2})_s\d{2}_[a-z0-9_]+")


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key '{key}'")
        result[key] = value
    return result


def _load(path):
    """Return (object, error). JSON silently keeps the last duplicate, so reject them."""
    try:
        data = json.loads(
            path.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys
        )
    except (OSError, ValueError) as error:
        return None, f"cannot read: {error}"
    if not isinstance(data, dict):
        return None, "must be a JSON object"
    return data, None


def _check_story(story):
    errors = []
    if story.get("format") != 1:
        errors.append("format must be 1")
    classes = story.get("classes")
    if not isinstance(classes, list) or not all(
        isinstance(item, str) and item for item in classes
    ):
        errors.append("classes must be a list of class ids, empty if there are none")
    limits = story.get("limits")
    if (
        not isinstance(limits, dict)
        or limits.keys() != LIMITS
        or not all(type(value) is int and value > 0 for value in limits.values())
    ):
        errors.append("limits must give line, choice and player_name as whole numbers")
    for section in ("speakers", "flags"):
        entries = story.get(section)
        if not isinstance(entries, dict):
            errors.append(f"{section} must be an object")
            continue
        for key, entry in entries.items():
            if not isinstance(entry, dict):
                errors.append(f"{section}.{key} must be an object")
            elif section == "speakers" and not entry.get("name"):
                errors.append(f"speaker '{key}' needs a name")
            elif section == "flags" and (
                not entry.get("description")
                or entry.get("set_by") not in ("dialogue", "game")
            ):
                errors.append(
                    f"flag '{key}' needs a description and set_by: dialogue or game"
                )
    return errors


class _DialogueCheck:
    def __init__(self, data, file_id, story):
        self.data = data
        self.file_id = file_id
        self.classes = story["classes"]
        self.limits = story["limits"]
        self.speakers = story["speakers"]
        self.flags = story["flags"]
        self.errors = []
        self.flags_set = set()
        self.flags_read = set()
        self.links = {}

    def run(self):
        data = self.data
        self._unknown_fields("file", data, FILE_FIELDS)
        if data.get("format") != 1:
            self.errors.append("format must be 1")
        if data.get("id") != self.file_id:
            self.errors.append(f"id must match the file name '{self.file_id}'")
        match = DIALOGUE_ID.fullmatch(self.file_id)
        if not match:
            self.errors.append("file name must look like ch01_s02_short_name.json")
        elif data.get("chapter") != match[1]:
            self.errors.append(f"chapter must be '{match[1]}'")
        if data.get("status") not in ("draft", "approved"):
            self.errors.append("status must be draft or approved")

        nodes = data.get("nodes")
        if not isinstance(nodes, dict) or not nodes:
            self.errors.append("nodes must be a non-empty object")
            return
        for name, node in nodes.items():
            self.links[name] = set()
            if isinstance(node, dict):
                self._node(name, node)
            else:
                self.errors.append(f"node '{name}' must be an object")
        self._flow(data.get("start"), nodes)

    def _unknown_fields(self, where, item, known):
        for field in sorted(item.keys() - known):
            self.errors.append(f"{where}: unknown field '{field}'")

    def _text(self, where, text, limit):
        if not isinstance(text, str) or not text.strip():
            self.errors.append(f"{where}: text is missing")
            return
        shown = text.replace("{player_name}", "x" * self.limits["player_name"])
        if "{" in shown or "}" in shown:
            self.errors.append(f"{where}: only {{player_name}} may be used in braces")
        if len(shown) > limit:
            self.errors.append(f"{where}: {len(shown)} characters, limit is {limit}")

    def _link(self, name, where, target):
        if isinstance(target, str) and target in self.data["nodes"]:
            self.links[name].add(target)
        else:
            self.errors.append(f"{where}: next points to missing node {target!r}")

    def _set(self, where, changes):
        if not isinstance(changes, dict) or not changes:
            self.errors.append(f"{where}: set must be an object of flags")
            return
        for flag, value in changes.items():
            self.flags_set.add(flag)
            if flag not in self.flags:
                self.errors.append(f"{where}: flag '{flag}' is not in story.json")
            if not isinstance(value, bool):
                self.errors.append(f"{where}: flag '{flag}' must be true or false")

    def _condition(self, where, condition):
        if isinstance(condition, dict):
            if condition.keys() == {"class"}:
                if condition["class"] not in self.classes:
                    self.errors.append(
                        f"{where}: class {condition['class']!r} is not in story.json"
                    )
                return
            if (
                condition.keys() == {"flag", "is"}
                and isinstance(condition["flag"], str)
                and isinstance(condition["is"], bool)
            ):
                flag = condition["flag"]
                self.flags_read.add(flag)
                if flag not in self.flags:
                    self.errors.append(f"{where}: flag '{flag}' is not in story.json")
                return
        self.errors.append(f"{where}: if must be a class or a flag with is")

    def _node(self, name, node):
        where = f"node '{name}'"
        self._unknown_fields(where, node, NODE_FIELDS)
        speaker = node.get("speaker")
        if not isinstance(speaker, str) or speaker not in self.speakers:
            self.errors.append(f"{where}: speaker {speaker!r} is not in story.json")
        self._text(where, node.get("text"), self.limits["line"])
        if "mood" in node and not isinstance(node["mood"], str):
            self.errors.append(f"{where}: mood must be text")
        if "set" in node:
            self._set(where, node["set"])
        if len(node.keys() & {"next", "choices", "end"}) != 1:
            self.errors.append(f"{where}: needs exactly one of next, choices or end")
        if "end" in node and node["end"] is not True:
            self.errors.append(f"{where}: end must be true")
        if "next" in node:
            self._link(name, where, node["next"])
        if "branch" in node:
            self._branch(name, where, node)
        if "choices" in node:
            self._choices(name, where, node["choices"])

    def _branch(self, name, where, node):
        if "next" not in node:
            self.errors.append(f"{where}: branch needs next as its fallback")
        branch = node["branch"]
        if not isinstance(branch, list) or not branch:
            self.errors.append(f"{where}: branch must be a non-empty list")
            return
        for number, option in enumerate(branch, start=1):
            spot = f"{where} branch {number}"
            if not isinstance(option, dict) or option.keys() != {"if", "next"}:
                self.errors.append(f"{spot}: needs exactly if and next")
                continue
            self._condition(spot, option["if"])
            self._link(name, spot, option["next"])

    def _choices(self, name, where, choices):
        if not isinstance(choices, list) or not 2 <= len(choices) <= 4:
            self.errors.append(f"{where}: choices must be a list of 2 to 4")
            return
        always_available = False
        for number, choice in enumerate(choices, start=1):
            spot = f"{where} choice {number}"
            if not isinstance(choice, dict):
                self.errors.append(f"{spot}: must be an object")
                continue
            self._unknown_fields(spot, choice, CHOICE_FIELDS)
            self._text(spot, choice.get("text"), self.limits["choice"])
            self._link(name, spot, choice.get("next"))
            if "if" in choice:
                self._condition(spot, choice["if"])
            else:
                always_available = True
            if "set" in choice:
                self._set(spot, choice["set"])
        if not always_available:
            self.errors.append(f"{where}: at least one choice must have no if")

    def _flow(self, start, nodes):
        if not isinstance(start, str) or start not in nodes:
            self.errors.append(f"start points to missing node {start!r}")
            return
        reached = set()
        waiting = [start]
        while waiting:
            name = waiting.pop()
            if name not in reached:
                reached.add(name)
                waiting.extend(self.links[name])
        for name in nodes:
            if name not in reached:
                self.errors.append(f"node '{name}' can never be reached")

        finishes = {
            name
            for name, node in nodes.items()
            if isinstance(node, dict) and node.get("end") is True
        }
        while more := {
            name
            for name, targets in self.links.items()
            if name not in finishes and targets & finishes
        }:
            finishes |= more
        for name in nodes:
            if name in reached and name not in finishes:
                self.errors.append(f"node '{name}' can never reach an end")


def check(root):
    """Return (problems, number of dialogue files) for one narrative folder."""
    root = Path(root)
    story, error = _load(root / "story.json")
    if error:
        return [f"story.json: {error}"], 0
    problems = [f"story.json: {message}" for message in _check_story(story)]
    if problems:
        return problems, 0

    flags_set, flags_read = set(), {}
    paths = sorted((root / "dialogue").glob("*.json"))
    for path in paths:
        data, error = _load(path)
        if error:
            problems.append(f"{path.name}: {error}")
            continue
        result = _DialogueCheck(data, path.stem, story)
        result.run()
        problems.extend(f"{path.name}: {message}" for message in result.errors)
        flags_set |= result.flags_set
        for flag in result.flags_read:
            flags_read.setdefault(flag, path.name)
    for flag, name in sorted(flags_read.items()):
        entry = story["flags"].get(flag)
        if entry and entry["set_by"] == "dialogue" and flag not in flags_set:
            problems.append(f"{name}: flag '{flag}' is read but no dialogue sets it")
    return problems, len(paths)


def main(arguments):
    if len(arguments) != 1:
        print(__doc__)
        return 2
    problems, count = check(arguments[0])
    for problem in problems:
        print(problem)
    print(f"{count} dialogue file(s) checked, {len(problems)} problem(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
