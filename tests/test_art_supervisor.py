import datetime as dt
import importlib.util
import json
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "art_supervisor", ROOT / "scripts/art_supervisor.py"
)
sup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sup)


def test_parse_reset_epoch():
    now = dt.datetime(2026, 12, 10, 17, 0).astimezone()
    reset = sup.parse_reset("Claude AI usage limit reached|1765400000", now)
    assert reset == dt.datetime.fromtimestamp(1765400000).astimezone()


def test_parse_reset_clock_rolls_to_tomorrow():
    now = dt.datetime(2026, 12, 10, 17, 0).astimezone()
    reset = sup.parse_reset("You've hit your limit · resets 3pm", now)
    assert (reset.day, reset.hour) == (11, 15)
    reset = sup.parse_reset("5-hour limit reached, resets 9:30pm", now)
    assert (reset.day, reset.hour, reset.minute) == (10, 21, 30)


def test_classify():
    done = json.dumps({"result": "All good.\nORCHESTRATION_STATUS: DONE"})
    assert sup.classify(0, done)[0] == "DONE"
    assert sup.classify(1, "Claude AI usage limit reached|1765400000")[0] == "LIMIT"
    assert sup.classify(1, "API Error: 529 overloaded")[0] == "TRANSIENT"
    assert sup.classify(0, json.dumps({"result": "hello"}))[0] == "UNKNOWN"


def test_resumes_after_limit_then_stops_on_done(tmp_path, monkeypatch):
    for name in ("STATE_FILE", "LOCK_FILE", "LOG_FILE"):
        monkeypatch.setattr(sup, name, tmp_path / getattr(sup, name).name)
    calls = tmp_path / "calls.txt"
    past = int(dt.datetime.now(dt.UTC).timestamp()) - 600
    fake = tmp_path / "claude"
    fake.write_text(
        f"#!{sys.executable}\n"
        "import sys, json, pathlib\n"
        f"p = pathlib.Path({str(calls)!r})\n"
        "n = len(p.read_text().splitlines()) if p.exists() else 0\n"
        "p.open('a').write(' '.join(sys.argv[1:]) + '\\n')\n"
        f"print('Claude AI usage limit reached|{past}') if n == 0 else "
        "print(json.dumps({'result': 'ORCHESTRATION_STATUS: NEEDS_LEO'}))\n"
    )
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)

    assert sup.main(["--claude", str(fake), "--check-minutes", "1"]) == 0
    lines = calls.read_text().splitlines()
    assert len(lines) == 2
    assert "--session-id" in lines[0] and "/art-orchestration" in lines[0]
    session = json.loads((tmp_path / "supervisor-state.json").read_text())["session_id"]
    assert f"--resume {session}" in lines[1]
    assert not (tmp_path / "supervisor.lock").exists()
