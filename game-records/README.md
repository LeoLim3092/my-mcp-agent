# Game records

One JSON file per game, named after the game's project code name. Each record
says which folders belong to that game and lists its art direction, protocols,
proposals, decisions and other documents, with a link to each one.

The record points to documents. It does not copy them, so the document itself is
always the current version.

```
python3 scripts/game_meta.py list
python3 scripts/game_meta.py show CODE
python3 scripts/game_meta.py which docs/art/some-file.md
python3 scripts/game_meta.py new CODE --summary "One line about the game"
python3 scripts/game_meta.py add CODE --id boss-idea --type proposal \
    --title "First boss" --status proposed --summary "One line" \
    --source docs/design/first-boss.md
python3 scripts/game_meta.py rename OLD NEW
python3 scripts/game_meta.py check
```

`add` with an id that already exists replaces that entry.

## Keeping games apart

- Every path in `folders` belongs to exactly one game. A new game gets
  `games/CODE/art`, `games/CODE/design` and so on, unless you choose other
  folders with `--folder NAME=PATH`.
- An entry can only point to a file inside its own game's folders, or to a web
  link.
- `check` fails when two games claim the same folder, when a record or file of
  one game mentions another game's code name, or when a document is missing. It
  cannot spot copied ideas or art that do not carry a code name.
- Files that no game owns, such as the MCP server and the agents, are shared.

## Generic agents

An agent, skill or role holds professional method: how to rig, balance, write,
lay out or test. Everything about one game comes from its record. So an agent:

- loads the record with `show CODE` before it works, and stops if it has no code
  name or no record;
- names folders by their name in the record, such as "the `design` folder", not
  by path;
- reads classes, setting, sizes, look, engine version and player counts from the
  record's entries and the documents they link to;
- uses neutral examples, such as "class A".

`check` scans `.claude/` and `roles/` and fails on any line with a game's code
name, one of its folder paths or one of its `private_terms`. Add the words that
only make sense in your game to that list.

One generic agent is preferred over a copy per game, so that an improvement
reaches every game at once.

## MCP server roles

The server's roles cannot see this repo. Run
`python3 scripts/game_meta.py export CODE ~/game_workspace` after the record
changes. They read it from `studio://memory/architecture`. Use one workspace per
game: `export` refuses a workspace that already holds another game.

## Status

| Status | Meaning |
| --- | --- |
| `approved` | LEO approved it. Follow it. |
| `draft` | In use, but LEO has not approved it. |
| `proposed` | An idea that waits for a decision. |
| `blank` | A place is ready, but there is no content yet. Do not invent it. |
| `superseded` | Replaced. Kept as history only. |

## Not in git

Records (`game-records/*.json`) are ignored by git and stay on LEO's PC, in the
game's own project folder. A cloud checkout does not have them.
