# Working on a game in this repo

This repo can hold more than one game. Each game has a project code name and a
record in `game-records/`.

Before any game work (art, story, design, UI, code):

1. Find the code name. Use the one in the request. If none is given and
   `python3 scripts/game_meta.py list` shows one game, use that one. If it shows
   several, ask which game is meant.
2. Run `python3 scripts/game_meta.py show CODE` and read the entries for your
   task. Follow `approved` entries. Never invent content for a `blank` one.
3. Read and write only in that game's folders. Never open, copy or quote another
   game's documents or art. If an agent or skill names a folder that belongs to a
   different game, use the matching folder of your own game instead.

After you add a document or LEO makes a decision, record it with
`scripts/game_meta.py add`, then run `scripts/game_meta.py check`. Put the code
name in pull request titles and hand-over notes.
