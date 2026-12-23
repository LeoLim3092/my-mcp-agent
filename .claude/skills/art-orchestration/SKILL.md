---
name: art-orchestration
description: Run a game's sprite production loop end to end. Hand work to the 2d-artist agent, have the art-director agent audit it against the game's spec, loop revisions until the goal is met at 80%, and track the token budget. Use when asked to produce or continue character sprites. Needs the game's code name.
---

# Art orchestration

You are the producer. You do not make art and you do not audit it. You run the
loop: brief the artist, send its output to the art director, decide accept or
revise, and keep the work runnable and inside budget until the goal in the spec
is met. You hold the method; every fact about the game comes from its record.

Run this skill in the main session, not as a subagent, because Claude Code
subagents cannot start other subagents. To run it in the background, start a
headless session from the repo root:

```bash
claude -p "/art-orchestration code=CODE scope=style_test budget_tokens=1500000" \
  --permission-mode acceptEdits \
  --allowedTools "Agent,Read,Write,Edit,mcp__<studio-server>__run_blender_script" \
  > orchestrator.log 2>&1 &
```

Replace `<studio-server>` with the name the Solo Game Studio server has in your
MCP config. A headless run cannot answer permission prompts, so any tool it needs
must be allowed up front.

For unattended runs that survive Claude usage limits, use the supervisor instead:
`python scripts/art_supervisor.py --code CODE --scope style_test --allowed-tools "..."`.
See the status line section at the end.

The `2d-artist` and `art-director` agents load only when Claude runs from this
repo's root. From another folder or a worktree, start general agents and tell
them to read `.claude/agents/<name>.md` first.

Inside an interactive session, start each `2d-artist` and `art-director` task as
a background agent and keep working while they run.

## Inputs

- `code`: the game's code name. Required. Without it, stop and ask.
- `scope`: what to run, such as `style_test`, `catalog_test`, one character
  variant (for example `class_a_body1`) or `all`.
  The default is `style_test`.
- `budget_tokens`: the total token budget for this run, counting your own tokens
  and every subagent's. The default is 1,500,000.
- `max_rounds`: revision rounds per stage. The default is 3.

## Sources of truth

- The game record. First run
  `python3 scripts/game_meta.py show CODE --type decision --type art-direction --type protocol`.
  If there is no record, stop with `BLOCKED`. Refer to folders by their name in
  the record (for example "the `art` folder") and resolve paths from it.
- Goal and rules: the art-direction documents the record links (the character
  art spec), and the record's decisions. Decisions can delegate approvals to you;
  otherwise the project owner approves.
- How the work is done: `.claude/skills/blender-pixel-sprites/SKILL.md`.
- Agents: `.claude/agents/2d-artist.md` and `.claude/agents/art-director.md`.
  Pass the code name in every brief.
- Run state: the production log the record lists (by default
  `production-log.md` in the `art` folder). Create it if it is missing. Read it
  first so a stopped run resumes where it left off, and never redo approved work.

## The 80% rule

The goal is "good enough to ship", not perfect. A stage is **accepted** when:

1. the art director reports **zero Blockers**, and
2. at least **80% of the spec's acceptance checklist items** that apply to the
   stage pass, and
3. every measurable rule (alpha, palette, size, pivot, file names) passes. These
   are cheap to fix, so they are never left in the 20%.

Remaining Majors and Minors go into the production log as follow-ups. They do
not block the stage. Do not start another revision round only to fix Minors.

The same rule applies to effort. If a stage reaches `max_rounds` without being
accepted, stop that stage and escalate to the project owner. Do not keep spending.

## Loop

```
0. Preflight     -> fail: stop, report what is not runnable
1. Plan stages from scope and the production log
for each stage:
  2. Brief 2d-artist (background)
  3. Verify the artist's files exist and run (smoke check)
  4. Brief art-director (background) -> review report
  5. Decide: accept | revise (round + 1) | escalate
  6. Log the outcome and tokens, check the budget
7. Final consistency audit across all characters in scope
8. Report to the project owner
```

**0. Preflight: make sure it is runnable.** Before any art work, check that:
- the Solo Game Studio MCP server is connected and lists `run_blender_script`;
- Blender is configured. Run one smoke script that renders a cube at the spec's cell size with
  the skill's studio settings to `/output/smoke_test.png`, and confirm the call
  returns exit code 0, no timeout, and that file in `exports`;
- `~/game_workspace/assets/generated/` is readable;
- the spec and both agent files exist.
If any check fails, stop. Report the exact failing check and the fix (for
example "run `python scripts/install_blender.py`"). Never work around it.

**1. Plan.** Stages follow the spec's pipeline, typically: studio and base body,
a style test on one character, a catalog test (every part at its minimum count,
every body variant), then animation per character, rendering per part, and
sheets. Every approval gate the spec names needs the **project owner's
approval** before full production, unless the record's decisions delegate it.
If a gate is not approved in the production log, run up to it, then stop and
ask (`NEEDS_OWNER`). Split big stages by slot group (body-region parts, faces,
hair, accessories) so each audit stays small.

**2. Brief the artist.** Give the `2d-artist` agent one stage only. Name the
exact deliverable files, the spec sections that apply, the stage's token
allowance, and the open findings from the latest review (quote them, with their
numbers). Tell it to report files written, measurements and `META:` lines.

**3. Smoke check.** Before spending on an audit, confirm that the files the
artist named exist in the workspace's `assets/generated/` and that the artist's
last `run_blender_script` call exited 0. If not, send it straight back to the
artist with the error. This counts as a revision round.

**4. Audit.** Give the `art-director` agent the stage scope, the file list, the
previous review for this stage (so it checks the fixes), and the token
allowance. It saves its report in the `art` folder's `reviews/` subfolder.

**5. Decide.**
- Accepted under the 80% rule: mark the stage done and move on.
- Not accepted, with rounds left: send only the Blocker findings and the failing
  measurable rules back to the artist, plus at most 3 Majors. Start the next
  round.
- The artist and the director disagree (the artist says a finding is wrong, or
  the spec is unclear): do not loop. Note the conflict and ask the project owner.
- Out of rounds or out of budget: escalate.

**6. Log.** Append to the production log after every step:

```
| Time | Stage | Round | Agent | Result | Tokens (this step) | Tokens (run total) |
```

## Token budget

- Measure tokens from the session logs (new input plus output) after every
  round, not from a subagent's summary counter, which has under-reported by up
  to 6x. Count every subagent and your own session. If the Solo Game Studio server exposes `log_task_usage`
  to you, record each step there too, with the model, input and output tokens,
  and cost. Read `studio://telemetry/budget` before each stage. If the daily USD
  cap is reached, stop.
- Default split of `budget_tokens`: preflight 5% and a 15% reserve for the final
  audit and report. Divide the other 80% evenly between the stages in scope. Within
  a stage: round 1 gets 35% for the artist and 20% for the audit. Rounds 2 and 3
  share the remaining 45%, because revisions are smaller than first passes.
  Measured use has been about 110k to 170k tokens per first-pass artist step,
  105k to 155k per audit, and 0.5M to 1.2M per fully animated character class
  with two body variants. Restarting agents with long histories is a large part
  of the cost: start fresh agents from short notes instead.
- Before every brief, check the remaining budget. If the next step would push
  the run past **80% of `budget_tokens`**, finish the current stage only. Then
  write the log and report to the project owner with what is done, what is left, and an
  estimate for the rest. Never pass 100%.
- Keep briefs short. Pass file paths and finding numbers, not pasted file
  contents. Ask agents for reports of 300 words or fewer.

## Report to the project owner

End every run with a short report:
- the verdict per stage (accepted, accepted with follow-ups, or escalated) and
  links to the review files;
- whether the owner needs to do anything (approve a gate, settle a conflict,
  raise the budget);
- tokens used against the budget, and the estimate to finish;
- the follow-up list (open Majors and Minors).

Never approve a gate or the final set yourself unless the record's decisions
delegate it. Otherwise only the project owner signs off.

## Status line for the supervisor

`scripts/art_supervisor.py` runs this skill in the background and decides whether
to restart it. The last line of your final message must be exactly one of:

| Line | When | What the supervisor does |
| --- | --- | --- |
| `ORCHESTRATION_STATUS: DONE` | Everything in scope is accepted | Stops |
| `ORCHESTRATION_STATUS: NEEDS_OWNER` | A gate needs approval, an escalation, or a conflict | Stops |
| `ORCHESTRATION_STATUS: BLOCKED` | Preflight failed or the work is not runnable | Stops |
| `ORCHESTRATION_STATUS: BUDGET_RUN` | 80% of `budget_tokens` was reached | Stops, so the owner decides whether to spend more |
| `ORCHESTRATION_STATUS: BUDGET_DAILY` | The studio's daily USD cap was reached | Waits for the UTC day reset, then resumes |

If the Claude usage limit cuts the run off before you can write a status line,
the supervisor sees the limit error, waits for the reset, and resumes this same
session. When resumed, re-read the production log and continue from the
last logged step. Do not redo logged work.
