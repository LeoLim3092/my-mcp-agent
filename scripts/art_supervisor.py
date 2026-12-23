"""Keep the /art-orchestration run going across Claude usage limits.

Starts the orchestrator headless with `claude -p`, reads how it ended, and:

- DONE, NEEDS_OWNER, BLOCKED or BUDGET_RUN: stops, because a person must act.
- Claude usage limit hit: sleeps until the reset time shown in the error, or
  checks again every --check-minutes when no reset time is given, then resumes
  the same session so no context is lost.
- BUDGET_DAILY (the studio's UTC daily USD cap): sleeps until 00:05 UTC, then resumes.
- API overload or a network error: backs off 5, 10, 20 ... minutes (max 60).

The orchestrator reports how it ended with a final line
`ORCHESTRATION_STATUS: <STATUS>` (see .claude/skills/art-orchestration/SKILL.md).

Usage (from the repo root, in WSL or any shell where `claude` works):

    python scripts/art_supervisor.py --code CODE --scope style_test --budget-tokens 1500000 \
        --allowed-tools "Agent,Read,Write,Edit,mcp__studio__run_blender_script"

Run it in the background with nohup or tmux. Stop it with Ctrl+C, or by deleting
the lock file. State is kept in .supervisor/<CODE>/supervisor-state.json, so a restarted
supervisor resumes the same session.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE_DIR = ROOT / ".supervisor"  # per game: .supervisor/<CODE>/, set in main()
STATE_FILE = STATE_DIR / "supervisor-state.json"
LOCK_FILE = STATE_DIR / "supervisor.lock"
LOG_FILE = STATE_DIR / "supervisor.log"

STATUS_RE = re.compile(r"ORCHESTRATION_STATUS:\s*([A-Z_]+)")
STOP_STATUSES = {"DONE", "NEEDS_OWNER", "BLOCKED", "BUDGET_RUN"}
LIMIT_RE = re.compile(
    r"usage limit|hit your limit|limit reached|rate limit|quota", re.IGNORECASE
)
EPOCH_RE = re.compile(r"\|(\d{10})\b")  # "Claude AI usage limit reached|1765400000"
RESET_CLOCK_RE = re.compile(
    r"resets?\s+(?:at\s+)?(\d{1,2})(?::(\d{2}))?\s*(am|pm)?", re.IGNORECASE
)
TRANSIENT_RE = re.compile(
    r"overloaded|529|502|503|timed? ?out|ECONNRESET|network", re.IGNORECASE
)


def log(message: str) -> None:
    line = f"{dt.datetime.now().astimezone().isoformat(timespec='seconds')} {message}"
    print(line, flush=True)
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as stream:
        stream.write(line + "\n")


def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {}


def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def parse_reset(text: str, now: dt.datetime) -> dt.datetime | None:
    """Return the local reset time named in a usage-limit message, if any."""
    match = EPOCH_RE.search(text)
    if match:
        return dt.datetime.fromtimestamp(int(match.group(1))).astimezone()
    match = RESET_CLOCK_RE.search(text)
    if not match:
        return None
    hour = int(match.group(1))
    minute = int(match.group(2) or 0)
    meridiem = (match.group(3) or "").lower()
    if meridiem == "pm" and hour < 12:
        hour += 12
    if meridiem == "am" and hour == 12:
        hour = 0
    if hour > 23 or minute > 59:
        return None
    reset = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if reset <= now:
        reset += dt.timedelta(days=1)
    return reset


def classify(returncode: int, output: str) -> tuple[str, str]:
    """Return (kind, text): kind is a STATUS, LIMIT, TRANSIENT or UNKNOWN."""
    text = output
    lines = output.strip().splitlines()
    try:  # --output-format json prints one JSON object
        data = json.loads(lines[-1]) if lines else None
    except ValueError:
        data = None
    if isinstance(data, dict):
        text = str(data.get("result", "")) + "\n" + output
    statuses = STATUS_RE.findall(text)
    if statuses:
        return statuses[-1], text
    if LIMIT_RE.search(text):
        return "LIMIT", text
    if TRANSIENT_RE.search(text) or returncode != 0:
        return "TRANSIENT", text
    return "UNKNOWN", text


def next_utc_reset(now: dt.datetime) -> dt.datetime:
    utc = now.astimezone(dt.UTC)
    tomorrow = (utc + dt.timedelta(days=1)).replace(
        hour=0, minute=5, second=0, microsecond=0
    )
    return tomorrow.astimezone()


def sleep_until(when: dt.datetime, check_minutes: int) -> None:
    """Sleep until `when`, waking at least every check_minutes to log a heartbeat."""
    while True:
        if not LOCK_FILE.exists():
            raise KeyboardInterrupt("lock file removed")
        remaining = (when - dt.datetime.now().astimezone()).total_seconds()
        if remaining <= 0:
            return
        log(
            f"waiting until {when.isoformat(timespec='minutes')} ({remaining / 60:.0f} min left)"
        )
        time.sleep(min(remaining, check_minutes * 60))


def build_command(args: argparse.Namespace, state: dict) -> list[str]:
    cmd = [args.claude, "-p", "--output-format", "json"]
    if args.allowed_tools:
        cmd += ["--allowedTools", args.allowed_tools]
    if args.permission_mode:
        cmd += ["--permission-mode", args.permission_mode]
    if state.get("started"):
        cmd += ["--resume", state["session_id"]]
        cmd.append(
            f"Continue the /art-orchestration run for code={args.code} from its production log. "
            "End with the ORCHESTRATION_STATUS line."
        )
    else:
        cmd += ["--session-id", state["session_id"]]
        cmd.append(
            f"/art-orchestration code={args.code} scope={args.scope} "
            f"budget_tokens={args.budget_tokens}"
        )
    return cmd


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--code", required=True, help="the game's code name")
    parser.add_argument("--scope", default="style_test")
    parser.add_argument("--budget-tokens", type=int, default=1_500_000)
    parser.add_argument("--allowed-tools", default="")
    parser.add_argument("--permission-mode", default="acceptEdits")
    parser.add_argument("--check-minutes", type=int, default=30)
    parser.add_argument("--max-restarts", type=int, default=20)
    parser.add_argument("--claude", default="claude", help="path to the claude CLI")
    parser.add_argument("--new", action="store_true", help="ignore saved state")
    args = parser.parse_args(argv)

    global STATE_FILE, LOCK_FILE, LOG_FILE
    if STATE_FILE.parent == STATE_DIR:  # not overridden (tests patch these)
        game_dir = STATE_DIR / args.code
        STATE_FILE = game_dir / STATE_FILE.name
        LOCK_FILE = game_dir / LOCK_FILE.name
        LOG_FILE = game_dir / LOG_FILE.name

    if LOCK_FILE.exists():
        log(f"another supervisor seems to be running ({LOCK_FILE}); delete it if not")
        return 2
    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    LOCK_FILE.write_text(str(os.getpid()), encoding="utf-8")

    state = {} if args.new else load_state()
    if not state.get("session_id") or state.get("scope") != args.scope:
        state = {"session_id": str(uuid.uuid4()), "scope": args.scope, "started": False}
    save_state(state)

    backoff = 5
    try:
        for attempt in range(1, args.max_restarts + 1):
            cmd = build_command(args, state)
            log(f"run {attempt}: session {state['session_id']}")
            proc = subprocess.run(
                cmd,
                cwd=ROOT,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            state["started"] = True
            save_state(state)
            output = (proc.stdout or "") + "\n" + (proc.stderr or "")
            kind, text = classify(proc.returncode, output)
            log(f"run {attempt} ended: exit {proc.returncode}, status {kind}")
            now = dt.datetime.now().astimezone()

            if kind in STOP_STATUSES:
                log(f"stopping: {kind} needs a person. See the production log")
                return 0
            if kind == "BUDGET_DAILY":
                sleep_until(next_utc_reset(now), args.check_minutes)
            elif kind == "LIMIT":
                reset = parse_reset(text, now)
                if reset:
                    sleep_until(reset + dt.timedelta(minutes=2), args.check_minutes)
                else:
                    log("limit hit with no reset time; retrying every check interval")
                    sleep_until(
                        now + dt.timedelta(minutes=args.check_minutes),
                        args.check_minutes,
                    )
            elif kind == "TRANSIENT":
                sleep_until(now + dt.timedelta(minutes=backoff), args.check_minutes)
                backoff = min(backoff * 2, 60)
                continue
            else:  # UNKNOWN: ended without a status line
                log("run ended without ORCHESTRATION_STATUS; last output follows")
                log(text[-2000:])
                sleep_until(
                    now + dt.timedelta(minutes=args.check_minutes), args.check_minutes
                )
            backoff = 5
        log(f"stopping: reached --max-restarts ({args.max_restarts})")
        return 1
    except KeyboardInterrupt:
        log("stopped by user")
        return 130
    finally:
        LOCK_FILE.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
