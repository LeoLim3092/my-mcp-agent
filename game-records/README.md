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

- Every folder in `owns` belongs to exactly one game. A new game gets
  `games/CODE/` unless you choose other folders with `--owns`.
- An entry can only point to a file inside its own game's folders, or to a web
  link.
- `check` fails when two games claim the same folder, when a record or file of
  one game mentions another game's code name, or when a document is missing. It
  cannot spot copied ideas or art that do not carry a code name.
- Files that no game owns, such as the MCP server and the agents, are shared.
  Keep game-specific facts out of them.

## Status

| Status | Meaning |
| --- | --- |
| `approved` | LEO approved it. Follow it. |
| `draft` | In use, but LEO has not approved it. |
| `proposed` | An idea that waits for a decision. |
| `blank` | A place is ready, but there is no content yet. Do not invent it. |
| `superseded` | Replaced. Kept as history only. |
