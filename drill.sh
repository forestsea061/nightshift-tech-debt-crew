#!/usr/bin/env bash
# Real kill-and-restart drill ~2h into the run. Logs both sides.
set -u
cd "$(dirname "$0")"
sleep 7200
{
  echo "$(date -u +%FT%TZ) drill_kill_start"
  pkill -9 -f 'crew/night.py' && echo "$(date -u +%FT%TZ) drill_killed_crew" || echo "$(date -u +%FT%TZ) drill_no_crew_found"
  sleep 30
  pgrep -af 'crew/night.py' || echo "$(date -u +%FT%TZ) drill_crew_not_back_yet"
  echo "$(date -u +%FT%TZ) drill_done_watchdog_should_have_restarted"
} >> runs/drill.log 2>&1
