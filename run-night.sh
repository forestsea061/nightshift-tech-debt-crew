#!/usr/bin/env bash
# Watchdog: restart the crew after any exit (incl. kill drill / VM hiccup)
# until runs/DONE exists. Checkpointed steps are not redone.
# Required env: GEMINI_API_KEY, GLM_API_KEY (inject from your secret store).
set -u
cd "$(dirname "$0")"
: "${GEMINI_API_KEY:?set GEMINI_API_KEY in the environment}"
: "${GLM_API_KEY:?set GLM_API_KEY in the environment}"
mkdir -p runs
while [ ! -f runs/DONE ]; do
  echo "$(date -u +%FT%TZ) watchdog_start pid=$$" >> runs/watchdog.log
  python3 crew/night.py >> runs/stdout.log 2>&1
  echo "$(date -u +%FT%TZ) crew_exited rc=$?" >> runs/watchdog.log
  [ -f runs/DONE ] && break
  sleep 10
done
echo "$(date -u +%FT%TZ) watchdog_done" >> runs/watchdog.log
