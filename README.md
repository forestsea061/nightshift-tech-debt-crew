# Night Shift Tech-Debt Crew

An unattended tech-debt crew built for the WeMakeDevs x Sonar x Future AGI
**Night Shift** hackathon (Dec 17-23, 2026; deadline Dec 23 23:59 IST =
Dec 24 02:29 CST).

Each round (~15 minutes):

1. **SonarQube Cloud** is read via its public API (measures, open issues,
   quality-gate status) — project `forestsea061_nightshift-tech-debt-crew`:
   https://sonarcloud.io/project/overview?id=forestsea061_nightshift-tech-debt-crew
   This is static-analysis snapshot input only; it is not a per-round gate.
   Latest readback: 272 ncloc, bugs 0, vulnerabilities 0, code_smells 2,
   open issues 2 (shell:S7688 in run-night.sh), quality gate OK,
   revision 663f817.
2. **Omega** (Future AGI, explicit `--model glm-4.5-flash`) receives the
   SonarQube Cloud snapshot plus the next queued task and returns a plan.
   On 429/error it falls back to google:gemini-3.5-flash-lite; switches are
   logged with the actual fallback model name.
3. **Tirion** (Sonar) executes the change headlessly via `tirion --prompt`.
4. The target test suite result decides the round status (`done` or
   `tests_failed`); either way the step is checkpointed and normally not rerun
   (one exception observed in run 2, round-10 — see below).
   A round that throws is likewise checkpointed as failed, not retried.
   Checkpointed `done` therefore does not by itself prove Tirion changed
   code — per-round model return codes are in `runs/events.jsonl`.

Crash safety, stated narrowly: **checkpointing makes a completed step
normally not redone after a restart — run 2 observed exactly one
exception (round-10, below).** A step interrupted mid-flight before
checkpointing may rerun (round-12 started three times that way, which is
in-flight retry, not a redo of completed work), so handlers are kept
idempotent. A watchdog plus a host ensure-hook restart
the crew after exits and host restarts.

Every event — round starts, SonarQube Cloud snapshots, model calls with
model name / duration / 429 flags / switches, verification results,
failures — is appended unedited to `runs/events.jsonl` with UTC and CST
timestamps. The crew maintains `runs/morning-report.md` as it goes.

## The 2026-12-23 run, with the bad numbers left in

Run 1 (started 08:46 CST) was abandoned: a host restart killed the crew
and its watchdog for ~6h09m with no recovery hook, so we restarted from a
fresh queue instead of narrating around the dead zone.

Run 2 started 2026-12-23 15:16:50 CST on the Muse VM (Daytona was only a
verified standby host; it did not carry the long run). Evidence snapshot
cut at 21:45:02 CST (round-22 in progress, not counted):

- Wall-clock span 15:16:50–21:45:02 CST = 23292s (6h28m12s).
- 18 `process_start` events: the host restarted repeatedly and the ensure
  hook relaunched the crew. One exception to no-redo is visible in the log:
  round-10 completed at 17:32:42, was started again at 17:43:48 after an
  operator restart, and failed at 17:44:18; its checkpoint entry stayed
  `done; tirion_rc=1`. All other checkpointed rounds were not redone.
- Where the 23292s went (partitioned from `runs/events.jsonl`):
  planned inter-round waiting 14366s (the 900s round cadence:
  `sleep_until_next_round` intervals up to their declared wake time,
  counted as planned even when the host died during the wait);
  unexpected dead time 7405s (process absent past the planned wake, or
  >120s event gaps mid-round, from repeated host restarts);
  in-round execution 1521s. 14366+7405+1521=23292s. This was not 6
  hours of continuous compute; it was a >6h wall-clock run that kept
  recovering. (An earlier draft called all 14383s of >120s event gaps
  "dead zones"; that conflated planned waiting with host death.)
- Rounds: 21 checkpointed steps — 16 `round_done`, 5 failed outright
  (round-05..09, missing `npx` on PATH after a host restart).
  Full-flow successes (Omega plan + Tirion rc=0 + tests pass): **4/21**.
  The 21:45 snapshot is not 24/24 rounds: round-22 was in progress
  (it checkpointed `done` at 21:45:54, Tirion rc=1, just after the
  snapshot) and round-23/24 had not run.
- Omega returned rc=0 on every attempted round. 5 `model_switch`
  events (round-10/12/18/21/22): the primary glm-4.5-flash call carried
  a 429 flag, so the plan was re-requested from
  google:gemini-3.5-flash-lite; in round-10 the actual plan came from
  the fallback model. Round-22's switch is the snapshot's last event
  (21:45:02); its fallback call returned rc=1 at 21:45:52, after the
  snapshot, and is not counted above.
- Tirion returned rc=0 on only 4 rounds (01/02/03/11); 12 of the 16 done
  rounds rc=1, mostly because host restarts reset home-directory
  permissions that Tirion requires. Human interventions: 3 (PATH fix +
  crew restart 17:30; `chmod go-w ~` 17:34 and 20:58 CST — both because
  a host restart had reset home-directory permissions and Tirion was
  failing rc=1).
- SonarQube Cloud snapshots: 20 ok + 5 timeouts = 25 attempts, one per
  `round_start` (25 starts incl. the round-10 duplicate and round-12's
  three in-flight starts), all logged.
- Target test suite grew as rounds added tests: 3 pass (round-01) →
  4 pass (round-02..10) → 5 pass (round-11 onward).

The honest claim is narrower than "an agent worked all night": the crew
survived repeated host restarts redoing checkpointed work only once (round-10), every
failure is visible in an unedited log, and the morning report states
exactly which rounds actually changed code.

## Layout
- `crew/night.py` — round loop: SonarQube Cloud → Omega → Tirion → verify
- `crew/checkpoint.py` — atomic, fsync'd step ledger
- `crew/sonar.py` — read-only SonarQube Cloud polling
- `tasks.json` — the queued tech-debt tasks
- `target/` — the small codebase the crew improves, with its tests
- `run-night.sh` — watchdog wrapper (env-injected keys); `drill.sh` — kill-drill script (the drill itself was not executed in run 2; self-recovery evidence is the 18 `process_start` relaunches, not a drill log)
- `demo-script.md`, `feedback-form.md` — demo script and submission feedback
- `runs/` — event log, checkpoint, morning report

## Tools and models
Tirion (coding; its headless completion line reports the model actually
used — gemini-3.5-flash-lite in the 2026-12-23 smoke, see
`runs/smoke-20261223.md` — and each round's raw output tail is kept in
`runs/events.jsonl`), Omega (orchestration, GLM-4.5-Flash explicit,
google:gemini-3.5-flash-lite fallback on 429/error), SonarQube Cloud
(static-analysis snapshot read each round; gate status recorded as reported).
