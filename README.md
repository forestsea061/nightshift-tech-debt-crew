# Night Shift Tech-Debt Crew

An unattended night crew built for the WeMakeDevs x Sonar x Future AGI
**Night Shift** hackathon (Dec 17-23, 2026).

- **Omega** (Future AGI) orchestrates the night: it reads SonarQube Cloud
  issues, plans fixes, and verifies results.
- **Tirion** (Sonar) does the coding: every change is made via
  `tirion --prompt` headless runs.
- **SonarQube Cloud** is the gate: a fix only counts when the main-branch
  quality gate passes.

The runner is crash-safe: each completed step is checkpointed atomically,
so pulling the plug mid-run and restarting never redoes finished work.
Every event is written to a timestamped JSONL run log, and the crew ends
the night with a morning report.

## Layout
- `crew/checkpoint.py` - atomic step ledger
- `crew/runner.py` - pull-the-plug-safe step runner + JSONL logging
- `tests/` - unit tests (`python3 -m unittest discover tests`)
- `runs/` - unattended run logs

## Tools used
Tirion (primary coding agent), Omega (orchestration), SonarQube Cloud
(quality gate). Models: GLM-4.5-Flash (free) with Gemini Flash-Lite fallback.
