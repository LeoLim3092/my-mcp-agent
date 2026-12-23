#!/usr/bin/env bash
# Runs ui_audit.gd at every supported window size, in parallel.
# Usage: run_ui_audit.sh [game_dir]   (GODOT=/path/to/godot to override)
# Each run writes to a new folder, printed at the end.
set -uo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
game="${1:-game}"
godot="${GODOT:-godot}"
sizes=(1280x720 1920x1080 1024x768 2560x1080)

[ -f "$game/project.godot" ] || { echo "No Godot project in '$game'. Run from the repo root." >&2; exit 2; }
command -v "$godot" >/dev/null || { echo "Godot not found. Set GODOT=/path/to/godot." >&2; exit 2; }
out="$(mktemp -d "${TMPDIR:-/tmp}/ui_audit.XXXXXX")" || exit 2
[ -d "$game/.godot/imported" ] || "$godot" --headless --path "$game" --import >"$out/import.log" 2>&1

run=()
if [ -z "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
  command -v xvfb-run >/dev/null || { echo "No display. Install xvfb." >&2; exit 2; }
  run=(xvfb-run -a -s "-screen 0 2560x1440x24")
fi

pids=()
for s in "${sizes[@]}"; do
  timeout 120 "${run[@]}" "$godot" --path "$game" --audio-driver Dummy \
    --rendering-driver opengl3 --script "$here/ui_audit.gd" -- "$out" "$s" \
    >"$out/$s.log" 2>&1 &
  pids+=($!)
done
status=0
for i in "${!sizes[@]}"; do
  wait "${pids[$i]}" || status=1
  s="${sizes[$i]}"
  echo "== $s"
  if [ -f "$out/$s/findings.json" ]; then
    grep -E '^(ERROR|WARN|AUDIT) ' "$out/$s.log"
    if grep -A2 'SCRIPT ERROR' "$out/$s.log"; then status=1; fi
  else
    echo "The audit did not finish. Last lines of $out/$s.log:"
    tail -15 "$out/$s.log"
    status=1
  fi
done
echo "Screenshots and findings: $out"
exit $status
