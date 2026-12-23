# Narrative

Story files for the game, written by the `narrative-writer` agent
(`.claude/agents/narrative-writer.md`) using the `game-narrative` skill.

Start by giving it your setting, from the repo root in Claude Code:

> Use the narrative-writer agent. Here is my setting: ... Record it in the story
> bible and tell me what is missing.

Then ask for an outline, a chapter, a character or the dialogue for one scene.
New work is marked `draft` until LEO approves it.

`python3 scripts/check_narrative.py` checks the dialogue files. The game does not
have a dialogue box that plays them yet.

The MCP server's Writer role follows the same rules and dialogue format, but
works in `narrative/` inside the game workspace and cannot run the checker.
Check its files with `python3 scripts/check_narrative.py <workspace>/narrative`.
