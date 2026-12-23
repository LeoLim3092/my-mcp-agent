# Narrative

Story files for the game, written by the `narrative-writer` agent
(`.claude/agents/narrative-writer.md`) using the `game-narrative` skill.

Start by giving it your setting, from the repo root in Claude Code:

> Use the narrative-writer agent for game CODE. Here is my setting: ... Record it
> in the story bible and tell me what is missing.

CODE is the game's code name; `python3 scripts/game_meta.py list` shows it.

Then ask for an outline, a chapter, a character or the dialogue for one scene.
New work is marked `draft` until LEO approves it.

`python3 scripts/check_narrative.py games/project-cube/narrative` checks the dialogue files. The
game does not have a dialogue box that plays them yet, so the text limits in
`story.json` are a guess for a 1280 x 720 screen.

The MCP server's Writer role follows the same rules and dialogue format, but
works in `games/project-cube/narrative/` inside the game workspace and cannot run the checker.
Check its files with `python3 scripts/check_narrative.py <workspace>/games/project-cube/narrative`.
