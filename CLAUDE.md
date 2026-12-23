# Working on a game from this repo

This repo holds the studio: the MCP server, agents and skills. Games are not in it.
Each game has a project code name, its own folder outside this repo, and a record in
`game-records/` that says where that folder is.

Before any game work (art, story, design, UI, code):

1. Find the code name. Use the one in the request. If none is given and
   `python3 scripts/game_meta.py list` shows one game, use that one. If it shows
   several, ask which game is meant.
2. Run `python3 scripts/game_meta.py show CODE --type decision --type TYPE`,
   where TYPE is your kind of work, such as `ui`. That loads only what you need.
   Open a linked document only when the task needs it. Follow `approved` entries.
   Never invent content for a `blank` one.
3. If there is no record for the game, say so and stop. Git ignores records, so a
   fresh clone has none.
4. Read and write only in that game's folder. Never open, copy or quote another
   game's documents or art.

Agents, skills and roles are generic and shared by every game. Never write a
game's facts, names or folder paths into them, or into anything else in this repo,
including commits and pull requests. This repo is public. Put those in the game's
record. When you hand work to a subagent, tell it the code name.

After you add a document or LEO makes a decision, record it with
`scripts/game_meta.py add`, then run `scripts/game_meta.py check`.
