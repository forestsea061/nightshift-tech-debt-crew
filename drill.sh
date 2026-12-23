#!/usr/bin/env bash
# Real kill-and-restart drill ~3h into run2. Logs checkpoint before/after.
set -u
cd "$(dirname "$0")"
sleep "${DRILL_DELAY_SECONDS:-10800}"
{
  echo "$(date -u +%FT%TZ) drill_kill_start"
  echo "checkpoint_before: $(cat runs/checkpoint.json 2>/dev/null | tr -d '\n')"
  pkill -9 -f 'nightshift-run2-20261223/crew/night.py' && echo "$(date -u +%FT%TZ) drill_killed_crew" || pkill -9 -f 'crew/night.py' && echo "$(date -u +%FT%TZ) drill_killed_crew_fallback" || echo "$(date -u +%FT%TZ) drill_no_crew_found"
  sleep 45
  pgrep -af 'crew/night.py' || echo "$(date -u +%FT%TZ) drill_crew_not_back_yet"
  echo "checkpoint_after_45s: $(cat runs/checkpoint.json 2>/dev/null | tr -d '\n')"
  echo "$(date -u +%FT%TZ) drill_done"
} >> runs/drill.log 2>&1
