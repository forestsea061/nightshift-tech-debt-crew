# Night Shift Tech-Debt Crew

An unattended tech-debt crew built for the WeMakeDevs x Sonar x Future AGI
**Night Shift** hackathon (Dec 17-23, 2026; deadline Dec 23 23:59 IST =
Dec 24 02:29 CST).

Each round (~15 minutes, >=6 hours):

1. **SonarQube Cloud** is read via its public API (measures, open issues,
   quality-gate status) — project `forestsea061_nightshift-tech-debt-crew`:
   https://sonarcloud.io/project/overview?id=forestsea061_nightshift-tech-debt-crew
2. **Omega** (Future AGI, explicit `--model glm-4.5-flash`) receives the
   SonarQube Cloud snapshot plus the next queued task and returns a plan.
3. **Tirion** (Sonar) executes the change headlessly via `tirion --prompt`.
4. The target test suite gates the round; only then is the step checkpointed.

Crash safety, stated narrowly: **a step whose completion was checkpointed
is never redone after a restart.** A step interrupted mid-flight may rerun,
so handlers are kept idempotent. A watchdog restarts the crew after any
exit, including a deliberate kill drill during the run.

Every event — round starts, SonarQube Cloud snapshots, model calls with
model name / duration / 429 flags / switches, verification results,
failures — is appended unedited to `runs/events.jsonl` with UTC and CST
timestamps. The crew maintains `runs/morning-report.md` as it goes.

## Layout
- `crew/night.py` — round loop: SonarQube Cloud → Omega → Tirion → verify
- `crew/checkpoint.py` — atomic, fsync'd step ledger
- `crew/sonar.py` — read-only SonarQube Cloud polling
- `tasks.json` — the queued tech-debt tasks
- `target/` — the small codebase the crew improves, with its tests
- `run-night.sh` — watchdog wrapper; `drill.sh` — kill/restart drill
- `runs/` — event log, checkpoint, morning report

## Tools and models
Tirion (coding, Gemini 3.5 Flash-Lite build role), Omega (orchestration,
GLM-4.5-Flash explicit, Gemini fallback on 429/error — switches are logged),
SonarQube Cloud (read each round; gate status recorded as reported).
